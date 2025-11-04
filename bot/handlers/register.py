from aiogram import F
from aiogram import Router
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from aiogram.types import Message, CallbackQuery, KeyboardButton
from aiogram.utils.keyboard import ReplyKeyboardBuilder

from bot.database.models.user import User
from bot.handlers.start import start_handler, register_user_main_section
from bot.keyboards.reply import rm_button, source_buttons, main_button
from bot.i18n.translations import get_text

router = Router()


class RegisterForm(StatesGroup):
    full_name = State()
    phone_number = State()
    source = State()


@router.callback_query(F.data == "register")
async def register_callback(callback: CallbackQuery, state: FSMContext):
    bot_user = await User.get(telegram_id=callback.from_user.id)
    user_language = bot_user.language if bot_user else "en"

    await callback.message.edit_text(get_text(user_language, "start_message"))
    await state.set_state(RegisterForm.full_name)
    await state.update_data(language=user_language)
    msg = await callback.message.answer(get_text(user_language, "register_name"), reply_markup=rm_button())
    await state.update_data(last_bot_message=msg.message_id)


@router.message(RegisterForm.full_name)
async def full_name_step(message: Message, state: FSMContext):
    data = await state.get_data()
    user_language = data.get("language", "en")

    if "last_bot_message" in data:
        try:
            await message.bot.delete_message(message.chat.id, data["last_bot_message"])
        except:
            pass

    if len(message.text) < 3 or not all(x.isalpha() or x.isspace() for x in message.text):
        msg = await message.answer(get_text(user_language, "register_name"))
        await state.update_data(last_bot_message=msg.message_id)
        await message.delete()
        return

    await state.update_data(full_name=message.text)
    await message.delete()
    await state.set_state(RegisterForm.phone_number)
    kb = ReplyKeyboardBuilder()
    kb.add(KeyboardButton(text="📞 Share contact", request_contact=True))
    msg = await message.answer(get_text(user_language, "register_phone"), reply_markup=kb.as_markup())
    await state.update_data(last_bot_message=msg.message_id)


@router.message(RegisterForm.phone_number, F.contact)
async def phone_contact_step(message: Message, state: FSMContext):
    data = await state.get_data()
    user_language = data.get("language", "en")

    if "last_bot_message" in data:
        try:
            await message.bot.delete_message(message.chat.id, data["last_bot_message"])
        except:
            pass

    phone = message.contact.phone_number
    if not phone.startswith("+"):
        phone = "+" + phone
    await state.update_data(phone_number=phone)
    await message.delete()
    await state.set_state(RegisterForm.source)
    msg = await message.answer(get_text(user_language, "register_source"), reply_markup=source_buttons().as_markup())
    await state.update_data(last_bot_message=msg.message_id)


@router.callback_query(F.data.startswith("src_"))
async def source_step(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    user_language = data.get("language", "en")

    sources = {
        "src_telegram": "Telegram",
        "src_friend": "Friend",
        "src_google": "Google",
        "src_other": "Other",
        "src_instagram": "Instagram"
    }
    source = sources.get(callback.data, "Unknown")
    await state.update_data(source=source)
    user_data = await state.get_data()
    await callback.message.delete()

    user = await User.get(telegram_id=callback.from_user.id)

    await user.update(
        full_name=user_data["full_name"],
        phone_number=user_data["phone_number"],
        is_registered=True,
        source=source,
    )
    await register_user_main_section(callback.message)
    # await callback.message.answer('Successfully registered!' ,reply_markup=main_button(user_language))
    await state.clear()
    await callback.answer()
