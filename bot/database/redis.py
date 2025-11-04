import redis.asyncio as redis
import os

redis_client: redis.Redis = None

async def init_redis():
    global redis_client
    redis_client = redis.from_url(
        os.getenv("REDIS_URL"),
        decode_responses=True
    )
    return redis_client
