from fastapi import APIRouter, HTTPException, Query

from ....schemas.leaderboard import LeaderboardEntry
from ....services.sample_data import sample_leaderboard

router = APIRouter()


@router.get("/{board_type}", response_model=list[LeaderboardEntry])
async def get_leaderboard(
    board_type: str,
    period: str = Query("all", regex="^(day|week|month|all)$"),
) -> list[LeaderboardEntry]:
    if board_type not in sample_leaderboard:
        raise HTTPException(status_code=400, detail="Invalid board type")

    # Period filtering will rely on persisted stats once Tortoise models land.
    return sample_leaderboard[board_type]
