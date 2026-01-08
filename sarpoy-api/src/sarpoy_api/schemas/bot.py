from __future__ import annotations

from datetime import datetime

from pydantic import Field

from .base import CamelModel


class Bot(CamelModel):
    id: int
    name: str
    creator: str
    description: str
    pot: float
    message_count: int = Field(default=0)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    is_solved: bool = False
    is_hot: bool = False
    is_free: bool = False


class BotCreate(CamelModel):
    name: str
    description: str
    objective: str
    initial_pot: float
    creator_pubkey: str


class Stats(CamelModel):
    active_bots: int
    total_volume: float
    puzzles_solved: int
