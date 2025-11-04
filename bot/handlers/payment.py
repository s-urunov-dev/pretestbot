"""Payment handling for Telegram bot"""
from datetime import datetime, timedelta
import httpx
import logging

from aiogram import Bot, F, Router
from aiogram.types import CallbackQuery, Message
from aiogram.utils.keyboard import InlineKeyboardBuilder

from bot.database.models.channel import ChannelAccess
from bot.database.models.user import User
from bot.handlers.utils import safe_edit
from bot.config import API_URL

router = Router()
CHANNEL_ID = -1002158049245
logger = logging.getLogger(__name__)

SERVICES = {
    "buy_test": {"name": "Mock Test", "price": 250000},
    "buy_advice": {"name": "Examiner Advice", "price": 200000},
}


# -------------------------
# Step 1: Payment boshlanishi
# -------------------------
@router.callback_query(F.data.in_({"buy_test", "buy_advice"}))
async def payment_start(cb: CallbackQuery):
    """Show payment options"""
    service_key = cb.data
    service = SERVICES.get(service_key)

    if not service:
        await cb.answer("Service not found", show_alert=True)
        return

    kb = InlineKeyboardBuilder()
    kb.button(text="💳 Card orqali", callback_data=f"pay_card_{service_key}")
    kb.button(text="💰 Cash (Naql)", callback_data=f"pay_cash_{service_key}")
    kb.button(text="📱 Mobile Money", callback_data=f"pay_mobile_{service_key}")
    kb.button(text="🔙 Orqaga", callback_data="back_main")
    kb.adjust(2)

    await safe_edit(
        cb,
        f"💳 Xizmat: <b>{service['name']}</b>\n"
        f"Narxi: <b>{service['price']:,} so'm</b>\n\n"
        f"To'lov usulini tanlang:",
        kb.as_markup()
    )


# -------------------------
# Step 2: Card payment
# -------------------------
@router.callback_query(F.data.startswith("pay_card_"))
async def card_payment_start(cb: CallbackQuery):
    """Start card payment process"""
    service_key = cb.data.split("_")[2]
    service = SERVICES.get(service_key)

    if not service:
        await cb.answer("Service not found", show_alert=True)
        return

    kb = InlineKeyboardBuilder()
    kb.button(text="🔙 Orqaga", callback_data=f"buy_{service_key}")
    kb.adjust(1)

    await safe_edit(
        cb,
        f"💳 Karta to'lovi\n"
        f"Narxi: <b>{service['price']:,} so'm</b>\n\n"
        f"Iltimos, karta raqamini kiriting:\n"
        f"<code>8600 1234 5678 9999</code>",
        kb.as_markup()
    )

    cb.message.from_user.id  # Store for next step


# -------------------------
# Step 2b: Cash payment
# -------------------------
@router.callback_query(F.data.startswith("pay_cash_"))
async def cash_payment_start(cb: CallbackQuery, bot: Bot):
    """Start cash payment process"""
    service_key = cb.data.split("_")[2]
    service = SERVICES.get(service_key)

    if not service:
        await cb.answer("Service not found", show_alert=True)
        return

    user = await User.get(telegram_id=cb.from_user.id)
    if not user:
        await cb.answer("User not found", show_alert=True)
        return

    kb = InlineKeyboardBuilder()
    kb.button(text="✅ Soddiyam to'laydim", callback_data=f"confirm_cash_{service_key}")
    kb.button(text="🔙 Orqaga", callback_data=f"buy_{service_key}")
    kb.adjust(1)

    await safe_edit(
        cb,
        f"💰 Naql to'lovi\n"
        f"Narxi: <b>{service['price']:,} so'm</b>\n\n"
        f"Operator bilan bog'lanish uchun /support buyrug'ini ishlating.\n"
        f"Operatorga quyidagini ayting:\n"
        f"<code>Cash payment for {service['name']}</code>",
        kb.as_markup()
    )


@router.callback_query(F.data.startswith("confirm_cash_"))
async def confirm_cash_payment(cb: CallbackQuery, bot: Bot):
    """Confirm cash payment request"""
    service_key = cb.data.split("_")[2]
    service = SERVICES.get(service_key)

    user = await User.get(telegram_id=cb.from_user.id)
    if not user:
        await cb.answer("User not found", show_alert=True)
        return

    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{API_URL}/payments/process-mock-payment",
                json={
                    "amount": service["price"],
                    "payment_method": "cash"
                },
                headers={"Authorization": f"Bearer {user.telegram_id}"},
                timeout=10.0
            )

            if response.status_code == 200:
                transaction = response.json()

                kb = InlineKeyboardBuilder()
                kb.button(text="🔙 Orqaga", callback_data="back_main")
                kb.adjust(1)

                await safe_edit(
                    cb,
                    f"✅ Cash payment so'rovi yuborildi!\n\n"
                    f"📊 To'lov ID: <code>{transaction['id']}</code>\n"
                    f"Narxi: <b>{service['price']:,} so'm</b>\n"
                    f"Status: <b>Tekshirilmoqda</b>\n\n"
                    f"⏳ Admin yoki operator sizni tezda tasdiqlaydi.",
                    kb.as_markup()
                )

                # Notify admins about pending cash payment
                admins = await User.filter(type="admin")
                admin_kb = InlineKeyboardBuilder()
                admin_kb.button(
                    text="✅ Tasdiqlash",
                    callback_data=f"admin_verify_{transaction['id']}"
                )
                admin_kb.button(
                    text="❌ Rad etish",
                    callback_data=f"admin_reject_{transaction['id']}"
                )
                admin_kb.adjust(2)

                for admin in admins:
                    await bot.send_message(
                        admin.telegram_id,
                        f"💰 <b>Yangi Cash To'lov So'rovi</b>\n\n"
                        f"👤 {user.full_name or user.username}\n"
                        f"📞 {user.telegram_id}\n"
                        f"💵 {service['price']:,} so'm\n"
                        f"📝 {service['name']}\n"
                        f"🔖 ID: {transaction['id']}",
                        reply_markup=admin_kb.as_markup()
                    )
            else:
                await cb.answer("To'lov yaratishda xatolik", show_alert=True)

    except Exception as e:
        logger.error(f"[v0] Cash payment error: {e}")
        await cb.answer("Xatolik yuz berdi", show_alert=True)


# -------------------------
# Step 2c: Mobile Money payment
# -------------------------
@router.callback_query(F.data.startswith("pay_mobile_"))
async def mobile_payment_start(cb: CallbackQuery):
    """Start mobile money payment"""
    service_key = cb.data.split("_")[2]
    service = SERVICES.get(service_key)

    if not service:
        await cb.answer("Service not found", show_alert=True)
        return

    kb = InlineKeyboardBuilder()
    kb.button(text="🔙 Orqaga", callback_data=f"buy_{service_key}")
    kb.adjust(1)

    await safe_edit(
        cb,
        f"📱 Mobile Money To'lovi\n"
        f"Narxi: <b>{service['price']:,} so'm</b>\n\n"
        f"<b>Quyidagi raqamga to'lang:</b>\n"
        f"<code>+998 90 123 45 67</code>\n\n"
        f"To'lash keyin /support orqali bizga xabar bering.",
        kb.as_markup()
    )


# -------------------------
# Admin payment verification
# -------------------------
@router.callback_query(F.data.startswith("admin_verify_"))
async def admin_verify_payment(cb: CallbackQuery, bot: Bot):
    """Admin verifies cash payment"""
    transaction_id = int(cb.data.split("_")[2])

    try:
        async with httpx.AsyncClient() as client:
            response = await client.put(
                f"{API_URL}/payments/transactions/{transaction_id}/status",
                json={"new_status": "completed"},
                timeout=10.0
            )

            if response.status_code == 200:
                await cb.answer("✅ To'lov tasdiqlandi", show_alert=True)
                await cb.message.delete()
            else:
                await cb.answer("❌ Xatolik", show_alert=True)

    except Exception as e:
        logger.error(f"[v0] Payment verification error: {e}")
        await cb.answer("❌ Xatolik yuz berdi", show_alert=True)


@router.callback_query(F.data.startswith("admin_reject_"))
async def admin_reject_payment(cb: CallbackQuery, bot: Bot):
    """Admin rejects cash payment"""
    transaction_id = int(cb.data.split("_")[2])

    try:
        async with httpx.AsyncClient() as client:
            response = await client.put(
                f"{API_URL}/payments/transactions/{transaction_id}/status",
                json={"new_status": "failed"},
                timeout=10.0
            )

            if response.status_code == 200:
                await cb.answer("✅ To'lov rad etildi", show_alert=True)
                await cb.message.delete()
            else:
                await cb.answer("❌ Xatolik", show_alert=True)

    except Exception as e:
        logger.error(f"[v0] Payment rejection error: {e}")
        await cb.answer("❌ Xatolik yuz berdi", show_alert=True)


# -------------------------
# Step 3: User karta yuboradi (for existing card flow)
# -------------------------
@router.message(F.text.regexp(r"\b\d{4}\s?\d{4}\s?\d{4}\s?\d{4}\b"))
async def fake_payment(message: Message, bot: Bot):
    """Process card payment"""
    user = await User.get(telegram_id=message.from_user.id)
    if not user:
        await message.answer("⚠️ Siz ro'yxatdan o'tmagansiz.")
        return

    await ChannelAccess.create(user_id=user.id)

    await message.answer(
        "✅ To'lov qabul qilindi!\n"
        "📨 Kanalga kirish uchun so'rov yuborildi. Admin sizni kanalga qo'shadi."
    )

    # Adminlarga xabar
    kb = InlineKeyboardBuilder()
    kb.button(text="✅ Tasdiqlash", callback_data=f"approve_{user.id}")
    kb.adjust(1)

    admins = await User.filter(type="admin")
    for admin in admins:
        await bot.send_message(
            admin.telegram_id,
            f"📩 <b>Yangi kanalga kirish so'rovi</b>\n"
            f"👤 {user.full_name or user.username} ({user.telegram_id})",
            reply_markup=kb.as_markup()
        )


# -------------------------
# Step 3: Admin tasdiqlaydi
# -------------------------
@router.callback_query(F.data.startswith("approve_"))
async def approve_channel(cb: CallbackQuery, bot: Bot):
    user_id = int(cb.data.split("_")[1])
    user = await User.get(id=user_id)
    if not user:
        await cb.answer("User topilmadi.", show_alert=True)
        return

    access_list = await ChannelAccess.filter(user_id=user_id, is_active=False)
    if not access_list:
        await cb.answer("So'rov topilmadi yoki allaqachon tasdiqlangan.", show_alert=True)
        return

    access = access_list[-1]
    expire = datetime.now() + timedelta(days=1)
    await access.update(approved_at=datetime.now(), expire_at=expire, is_active=True)

    try:
        invite = await bot.create_chat_invite_link(chat_id=CHANNEL_ID, member_limit=1)
        await bot.send_message(
            user.telegram_id,
            f"✅ Kanalga kirish tasdiqlandi!\n"
            f"⏳ Amal qilish muddati: {expire.strftime('%d.%m.%Y %H:%M')}\n"
            f"📥 Kirish: {invite.invite_link}"
        )
        await cb.message.answer(f"✅ User kanalga qo'shildi: {user.telegram_id}")
    except Exception as e:
        await cb.message.answer("⚠️ Kanalga kirish havolasi yaratishda xatolik.")
        print("Invite link error:", e)
