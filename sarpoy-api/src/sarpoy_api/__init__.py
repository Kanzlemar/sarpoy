"""
Sarpoy API package.

This module exposes :func:`create_app` to support future custom ASGI factories
while keeping the default FastAPI instance available as ``app``.
"""

from __future__ import annotations

from fastapi import FastAPI

from .api.api_v1 import api_router
from .api.routes import health_router
from .core.config import settings
from .db.init import close_db, init_db


def create_app() -> FastAPI:
    """Build and configure the FastAPI application."""
    application = FastAPI(
        title=settings.project_name,
        version="0.1.0",
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/api/openapi.json",
    )

    @application.on_event("startup")
    async def _startup() -> None:  # pragma: no cover - wiring
        await init_db()

    @application.on_event("shutdown")
    async def _shutdown() -> None:  # pragma: no cover - wiring
        await close_db()

    application.include_router(api_router)
    application.include_router(health_router)

    @application.get("/", tags=["system"])
    async def root() -> dict[str, str]:
        return {
            "service": settings.project_name,
            "environment": settings.environment,
            "documentation": "/docs",
        }

    return application


app = create_app()

__all__ = ["app", "create_app"]
