from aiogram.types import KeyboardButton, ReplyKeyboardRemove, InlineKeyboardButton
from aiogram.utils.keyboard import ReplyKeyboardBuilder, InlineKeyboardBuilder
from bot.i18n.translations import get_text


def main_button(language: str = "en"):
    kb = ReplyKeyboardBuilder()
    kb.add(KeyboardButton(text=get_text(language, "something_button")))
    kb.add(KeyboardButton(text=get_text(language, "support_button")))
    kb.add(KeyboardButton(text=get_text(language, "language_button")))
    return kb.adjust(1).as_markup()


def rm_button():
    return ReplyKeyboardRemove()


def source_buttons():
    builder = InlineKeyboardBuilder()
    builder.button(text="📱 Telegram", callback_data="src_telegram")
    builder.button(text="👫 Friend", callback_data="src_friend")
    builder.button(text="🔍 Google", callback_data="src_google")
    builder.button(text="📷 Instagram", callback_data="src_instagram")
    builder.button(text="❓ Other", callback_data="src_other")
    builder.adjust(2)
    return builder


def register_button():
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="📝 Register now", callback_data="register"))
    return builder.as_markup()


def language_buttons():
    builder = InlineKeyboardBuilder()
    builder.button(text="🇬🇧 English", callback_data="lang_en")
    builder.button(text="🇺🇿 O'zbekcha", callback_data="lang_uz")
    builder.button(text="🇷🇺 Русский", callback_data="lang_ru")
    builder.adjust(1)
    return builder.as_markup()


def main_keyboard_buttons():
    builder = ReplyKeyboardBuilder()
    builder.add(KeyboardButton(text="⚙️ Settings"))
    builder.add(KeyboardButton(text="🛠 Support"))
    return builder.as_markup()
