from __future__ import annotations

from typing import Optional

from .base import CamelModel


class LeaderboardEntry(CamelModel):
    name: str
    address: str
    earnings: float
    solved: Optional[int] = None
