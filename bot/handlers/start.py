from aiogram import Router, types
from aiogram.filters import CommandStart
from aiogram.types import Message
from aiogram.utils.keyboard import InlineKeyboardBuilder

from bot.database.models.user import User
from bot.i18n.translations import get_text
from bot.keyboards.reply import register_button, main_button, main_keyboard_buttons

router = Router()

async def register_user_main_section(message: Message):
    # text = f"👋 {get_text(user_language, 'start_welcome')}\n{get_text(user_language, 'start_message')}"
    kb = InlineKeyboardBuilder()
    kb.button(text="🧾 Mock Test — 250 000 so‘m", callback_data="buy_test")
    kb.button(text="💬 Examiner Advice — 200 000 so‘m", callback_data="buy_advice")
    kb.button(text="ℹ️ Help", callback_data="help")
    kb.button(text="🎟 My Access", callback_data="my_access")
    kb.adjust(1)


    await message.answer(
        f"👋 Salom, {message.from_user.first_name}!\n\n"
        "Bu bot orqali siz IELTS uchun <b>Mock Test</b> yoki <b>Examiner Advice</b> sotib olishingiz mumkin.",
        reply_markup=main_keyboard_buttons()
    )
    await message.answer("Quyidagilardan birini tanlang 👇", reply_markup=kb.as_markup())


@router.message(CommandStart())
async def start_handler(message: types.Message):
    user, created = await User.get_or_create(
        telegram_id=message.from_user.id,
        defaults={
            "username": message.from_user.username,
            "full_name": message.from_user.full_name,
            "language_code": message.from_user.language_code,
            "language": "en",
        },
    )

    # Determine user language
    user_language = user.language or "en"

    if user.is_registered == False:
        text = f"👋 {get_text(user_language, 'start_welcome')}\n{get_text(user_language, 'main_menu')}"
        await message.answer(text, reply_markup=main_button(user_language))
        await message.answer(get_text(user_language, "register_button"), reply_markup=register_button())
    else:
        await register_user_main_section(message)
