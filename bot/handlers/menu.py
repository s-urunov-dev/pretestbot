from aiogram import Router, F, types
from bot.database.models.user import User
from bot.keyboards.reply import main_button, language_buttons, main_keyboard_buttons
from bot.i18n.translations import get_text

router = Router()


@router.message(F.text.contains("✨"))
async def something_handler(message: types.Message):
    bot_user = await User.get(telegram_id=message.from_user.id)
    user_language = bot_user.language if bot_user else "en"
    
    await message.answer(get_text(user_language, "something_text"))
    await message.answer(get_text(user_language, "main_menu"), reply_markup=main_button(user_language))


# @router.message(F.text.contains("🛠"))
# async def support_handler(message: types.Message):
#     bot_user = await User.get(telegram_id=message.from_user.id)
#     user_language = bot_user.language if bot_user else "en"
#
#     await message.answer(get_text(user_language, "support_text"))
#     await message.answer(get_text(user_language, "main_menu"), reply_markup=main_button(user_language))


@router.message(F.text.contains("🌐"))
async def language_handler(message: types.Message):
    bot_user = await User.get(telegram_id=message.from_user.id)
    user_language = bot_user.language if bot_user else "en"
    
    await message.answer(get_text(user_language, "select_language"), reply_markup=language_buttons())


@router.callback_query(F.data.startswith("lang"))
async def set_language_en(callback: types.CallbackQuery):
    bot_user = await User.get(telegram_id=callback.from_user.id)
    await bot_user.update(language="en")
    await callback.message.answer(get_text("en", "language_changed"))
    await callback.message.answer(get_text("en", "main_menu"), reply_markup=main_keyboard_buttons())
    await callback.answer()
