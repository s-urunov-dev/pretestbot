# bot/services/scheduler.py
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from datetime import datetime
from bot.database.models.channel import ChannelAccess


CHANNEL_ID = -1002158049245


async def check_expired_access(bot):
    now = datetime.now()
    expired_list = await ChannelAccess.filter(is_active=True)

    for access in expired_list:
        if access.expire_at and access.expire_at < now:
            try:
                await bot.ban_chat_member(chat_id=CHANNEL_ID, user_id=access.user_id)
                await bot.unban_chat_member(chat_id=CHANNEL_ID, user_id=access.user_id)
                await access.update(is_active=False)
                print(f"👋 User {access.user_id} kanaldan chiqarildi.")
            except Exception as e:
                print(f"❌ Chiqarishda xato ({access.user_id}):", e)


def setup_scheduler(bot):
    scheduler = AsyncIOScheduler(timezone="Asia/Tashkent")
    scheduler.add_job(check_expired_access, "interval", minutes=10, args=[bot])
    scheduler.start()
    return scheduler
