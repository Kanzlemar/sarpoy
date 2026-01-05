from __future__ import annotations

from .base import CamelModel


class HealthCheck(CamelModel):
    status: str
    environment: str
    database_connected: bool
