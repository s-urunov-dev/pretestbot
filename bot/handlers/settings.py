from aiogram import F, Router
from aiogram.types import Message, CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder

from bot.handlers.utils import safe_edit

router = Router()
user_access = {}


@router.callback_query(F.data == "help")
async def help_menu(cb: CallbackQuery):
    kb = InlineKeyboardBuilder()
    kb.button(text="🔙 Orqaga", callback_data="back_main")
    await safe_edit(cb, "ℹ️ Yordam markaziga xush kelibsiz!\n\nSavolingiz bo‘lsa, Support tugmasini bosing.",
                    kb.as_markup())


@router.callback_query(F.data == "my_access")
async def my_access(cb: CallbackQuery):
    uid = cb.from_user.id
    if uid in user_access:
        exp = user_access[uid].strftime("%d.%m.%Y %H:%M")
        msg = f"🎟 Sizning kanalga kirish ruxsatingiz <b>{exp}</b> gacha amal qiladi ✅"
    else:
        msg = "❌ Sizda faol ruxsat mavjud emas."
    kb = InlineKeyboardBuilder()
    kb.button(text="🔙 Orqaga", callback_data="back_main")
    await safe_edit(cb, msg, kb.as_markup())


@router.callback_query(F.data == "back_main")
async def back_main(cb: CallbackQuery):
    kb = InlineKeyboardBuilder()
    kb.button(text="🧾 Mock Test — 250 000 so‘m", callback_data="buy_test")
    kb.button(text="💬 Examiner Advice — 200 000 so‘m", callback_data="buy_advice")
    kb.button(text="ℹ️ Help", callback_data="help")
    kb.button(text="🎟 My Access", callback_data="my_access")
    kb.adjust(1)
    await safe_edit(cb, "🏠 Asosiy menyu:", kb.as_markup())



@router.message(F.text == "⚙️ Settings")
async def settings_menu(message: Message):
    kb = InlineKeyboardBuilder()
    kb.button(text="🌐 Language", callback_data="settings_lang")
    kb.button(text="🎟 My Access", callback_data="my_access")
    kb.button(text="🔙 Orqaga", callback_data="back_main")
    kb.adjust(1)
    await message.answer("⚙️ Sozlamalar menyusi:", reply_markup=kb.as_markup())


@router.callback_query(F.data == "settings_lang")
async def settings_lang(cb: CallbackQuery):
    kb = InlineKeyboardBuilder()
    kb.button(text="🇺🇿 O‘zbekcha", callback_data="lang_uz")
    kb.button(text="🇬🇧 English", callback_data="lang_en")
    kb.button(text="🇷🇺 Русский", callback_data="lang_ru")
    kb.button(text="🔙 Orqaga", callback_data="back_main")
    kb.adjust(1)
    await safe_edit(cb, "🌐 Tilni tanlang:", kb.as_markup())
