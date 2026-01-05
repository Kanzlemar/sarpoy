from fastapi import APIRouter

from .routes import bots, chats, leaderboard, wallet

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(bots.router, prefix="/bots", tags=["bots"])
api_router.include_router(chats.router, prefix="/chats", tags=["chats"])
api_router.include_router(leaderboard.router, prefix="/leaderboard", tags=["leaderboard"])
api_router.include_router(wallet.router, prefix="/wallet", tags=["wallet"])

__all__ = ["api_router"]
