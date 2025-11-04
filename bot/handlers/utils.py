from aiogram.exceptions import TelegramBadRequest


async def safe_edit(cb, text, reply_markup=None):
    try:
        await cb.message.edit_text(text, reply_markup=reply_markup)
    except TelegramBadRequest:
        pass
