import json
import redis.asyncio as redis
from bot.config import REDIS_URL


class RedisStorage:
    def __init__(self, url: str = REDIS_URL, db: int = 0):
        self._redis = redis.from_url(url, db=db, decode_responses=True)

    async def set_json(self, key: str, value: dict, expire: int = None):
        await self._redis.set(key, json.dumps(value, default=str), ex=expire)

    async def get_json(self, key: str):
        data = await self._redis.get(key)
        return json.loads(data) if data else None

    async def delete(self, key: str):
        await self._redis.delete(key)

    # ---------------------------
    # SESSION MANAGEMENT
    # ---------------------------
    async def start_chat(self, admin_id: int, user_id: int):
        """Chatni boshlaydi va eski holatlarni tozalaydi"""
        await self.end_chat(admin_id)
        await self.end_chat(user_id)
        await self._redis.mset({
            f"chat:{admin_id}": json.dumps({"partner": user_id, "role": "admin"}),
            f"chat:{user_id}": json.dumps({"partner": admin_id, "role": "user"})
        })

    async def get_partner(self, user_id: int):
        data = await self.get_json(f"chat:{user_id}")
        return data["partner"] if data else None

    async def get_active_chat(self, user_id: int):
        return await self.get_json(f"chat:{user_id}")

    async def end_chat(self, user_id: int):
        """Chatni faqat bitta user uchun tozalaydi va partnerini ham tozalaydi"""
        data = await self.get_json(f"chat:{user_id}")
        if not data:
            return
        partner = data["partner"]
        await self.delete(f"chat:{user_id}")
        await self.delete(f"chat:{partner}")

    async def clear_user_state(self, user_id: int):
        await self.delete(f"pending:{user_id}")
        await self.delete(f"chat:{user_id}")


redis_db = RedisStorage()
