from __future__ import annotations

from collections.abc import AsyncIterator

from redis.asyncio import Redis

from app.core.config import Settings, get_settings


def create_redis_client(settings: Settings | None = None) -> Redis:
    settings = settings or get_settings()
    return Redis.from_url(
        settings.redis_url,
        socket_timeout=settings.redis_socket_timeout_seconds,
        decode_responses=True,
    )


async def redis_client_dependency() -> AsyncIterator[Redis]:
    client = create_redis_client()
    try:
        yield client
    finally:
        await client.aclose()


async def check_redis_connection(settings: Settings | None = None) -> None:
    client = create_redis_client(settings)
    try:
        await client.ping()
    finally:
        await client.aclose()
