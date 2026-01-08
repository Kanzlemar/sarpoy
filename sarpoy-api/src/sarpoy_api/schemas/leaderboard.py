from __future__ import annotations

from typing import Optional

from .base import CamelModel


class LeaderboardEntry(CamelModel):
    name: str
    address: str
    earnings: float
    solved: Optional[int] = None


class RecentSolve(CamelModel):
    id: int
    bot_name: str
    solver: str
    prize: float
    time_ago: str
