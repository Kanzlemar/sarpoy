from fastapi import APIRouter

from ...core.config import settings
from ...db.init import is_db_connected
from ...schemas.system import HealthCheck

router = APIRouter(tags=["system"])


@router.get("/health", response_model=HealthCheck)
async def healthcheck() -> HealthCheck:
    """Simple health endpoint used for readiness probes."""
    return HealthCheck(
        status="ok",
        environment=settings.environment,
        database_connected=is_db_connected(),
    )
