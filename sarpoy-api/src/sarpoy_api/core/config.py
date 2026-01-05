from __future__ import annotations

import os
from pathlib import Path
from typing import List, Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    project_name: str = "sarpoy-api"
    environment: str = "local"
    database_url: Optional[str] = Field(
        default_factory=lambda: f"sqlite:///{Path(__file__).parent.parent.parent / 'data.db'}",
        description="SQLite for local dev, use postgres for production"
    )
    solana_rpc_url: str = "https://api.devnet.solana.com"
    solana_program_id: Optional[str] = None
    jwt_secret: str = Field(default_factory=lambda: os.getenv("JWT_SECRET", "dev-secret-change-in-prod"))
    tortoise_apps: List[str] = Field(default_factory=lambda: ["sarpoy_api.db.models"])


settings = Settings()

__all__ = ["settings"]
