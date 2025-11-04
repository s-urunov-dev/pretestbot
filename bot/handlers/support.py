from aiogram import F, Router, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder

from bot.database.models.user import User, UserType
from bot.service.chat import redis_db

router = Router()


# -------------------------
# Yordamchi funksiyalar
# -------------------------
def create_rating_keyboard():
    kb = InlineKeyboardBuilder()
    for i in range(1, 6):
        kb.button(text=f"{i} ⭐️", callback_data=f"rate_{i}")
    kb.adjust(5)
    return kb.as_markup()


# -------------------------
# USER: Support so‘rovi
# -------------------------
@router.message(F.text.contains("🛠"))
async def start_support(message: Message):
    user_id = message.from_user.id

    await redis_db.clear_user_state(user_id)

    await redis_db.set_json(f"pending:{user_id}", {"message_id": None})
    await message.answer("✉️ Iltimos, savolingizni yozing va yuboring. Operatorlar uni ko‘rib chiqadi.")


@router.callback_query(F.data.startswith("accept_"))
async def admin_accept(cb: CallbackQuery, bot: Bot):
    operator_id = cb.from_user.id
    user_id = int(cb.data.split("_")[1])
    operators = await User.filter(type=UserType.operator)

    if operator_id not in [admin.telegram_id for admin in operators]:
        await cb.answer("Siz operator emassiz.", show_alert=True)
        return

    existing_chat = await redis_db.get_active_chat(operator_id)
    if existing_chat:
        await cb.answer("Siz allaqachon chatdasiz.", show_alert=True)
        return

    await redis_db.start_chat(operator_id, user_id)
    await redis_db.delete(f"pending:{user_id}")

    # Tugmani olib tashlaymiz
    await cb.message.edit_reply_markup(reply_markup=None)

    await bot.send_message(user_id, "👨‍💼 Operator siz bilan bog‘landi! Endi yozishingiz mumkin.")
    await cb.message.answer("✅ Chat boshlandi! /stop yozib tugatishingiz mumkin.")


# -------------------------
# CHATNI TO‘XTATISH
# -------------------------
@router.message(F.text == "/stop")
async def stop_chat(message: Message, bot: Bot):
    user_id = message.from_user.id
    partner_id = await redis_db.get_partner(user_id)
    if not partner_id:
        await message.answer("Sizda aktiv chat yo‘q.")
        return

    await redis_db.end_chat(user_id)

    await message.answer("🛑 Chat to‘xtatildi.")
    await bot.send_message(
        partner_id,
        "💬 Suhbat yakunlandi.\n\nIltimos, Operatorni baholang 👇",
        reply_markup=create_rating_keyboard()
    )


# -------------------------
# BAHOLASH TIZIMI
# -------------------------
@router.callback_query(F.data.startswith("rate_"))
async def handle_rating(cb: CallbackQuery, bot: Bot):
    rating = int(cb.data.split("_")[1])
    user_id = cb.from_user.id

    await redis_db.set_json(f"rating:{user_id}", {"rating": rating})
    admins = await User.filter(type=UserType.admin)
    for admin in admins:
        await bot.send_message(admin.telegram_id, f"⭐️ Foydalanuvchi {user_id} {rating} yulduz bilan baholadi!")

    await cb.message.edit_text("🙏 Rahmat! Sizning bahoingiz qabul qilindi.")


@router.message(F.text)
async def handle_support_request(message: Message, bot: Bot):
    user_id = message.from_user.id
    pending = await redis_db.get_json(f"pending:{user_id}")

    # faqat yangi so‘rovlar uchun
    if not pending or pending.get("message_id") is not None:
        # chat ichidagi yozishlar relay_message’da ushlanadi
        active_chat = await redis_db.get_active_chat(user_id)
        if active_chat:
            partner_id = active_chat["partner"]
            await bot.send_message(partner_id, f"💬 {message.text}")
        return

    # foydalanuvchi so‘rov yubordi
    await redis_db.set_json(f"pending:{user_id}", {"message_id": message.message_id})

    kb = InlineKeyboardBuilder()
    kb.button(text="✅ Chatni boshlash", callback_data=f"accept_{user_id}")
    kb.adjust(1)

    # Adminlarga xabar yuborish
    operators = await User.filter(type=UserType.operator)
    for operator in operators:
        await bot.send_message(
            operator.telegram_id,
            f"📩 <b>Yangi support so‘rov</b>\n"
            f"👤 Foydalanuvchi: {message.from_user.full_name} ({user_id})\n"
            f"💬 Xabar: {message.text}",
            reply_markup=kb.as_markup()
        )

    await message.answer("📨 So‘rovingiz yuborildi. Operator javob berishini kuting.")
