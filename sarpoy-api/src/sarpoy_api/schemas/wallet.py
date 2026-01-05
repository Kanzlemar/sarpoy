from __future__ import annotations

from .base import CamelModel


class WalletBalance(CamelModel):
    address: str
    balance: float
