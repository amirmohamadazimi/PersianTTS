from slowapi import Limiter
from slowapi.util import get_remote_address
from redis.asyncio import Redis

# Redis-backed limiter for distributed/prod
async def redis_limiter(request):
    redis = Redis(host='redis', port=6379, db=0, decode_responses=True)
    limiter = Limiter(
        key_func=lambda: get_remote_address(request),
        storage_uri="redis://redis:6379",
        default_limits=["100/minute", "10/second"]
    )
    return limiter