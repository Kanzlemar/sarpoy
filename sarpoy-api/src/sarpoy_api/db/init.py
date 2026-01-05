from __future__ import annotations

import asyncio
import logging
from typing import Any, Dict

from tortoise import Tortoise

from ..core.config import settings

logger = logging.getLogger(__name__)
_db_initialized = False

# Aerich requires TORTOISE_CONFIG to be a module-level dict
TORTOISE_CONFIG = {
    "connections": {"default": settings.database_url},
    "apps": {
        "models": {
            "models": ["sarpoy_api.db.models"],
            "default_connection": "default",
        },
    },
}


async def init_db() -> None:
    """Initialise Tortoise ORM if a DATABASE_URL is available."""
    global _db_initialized
    if _db_initialized:
        return

    if not settings.database_url:
        logger.info("DATABASE_URL not provided, skipping Tortoise initialisation.")
        return

    await Tortoise.init(config=TORTOISE_CONFIG)
    _db_initialized = True
    logger.info("Connected to database.")


async def close_db() -> None:
    """Close active Tortoise connections."""
    global _db_initialized
    if not _db_initialized:
        return
    await Tortoise.close_connections()
    _db_initialized = False
    logger.info("Database connections closed.")


def is_db_connected() -> bool:
    return _db_initialized and bool(Tortoise._connections)


def init_db_sync() -> None:
    """Convenience helper for scripts."""
    asyncio.run(init_db())
