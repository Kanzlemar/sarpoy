from __future__ import annotations

from datetime import datetime
from typing import Dict, List

from ..schemas.bot import Bot
from ..schemas.chat import ChatSession, Message
from ..schemas.leaderboard import LeaderboardEntry

sample_bots: List[Bot] = [
    Bot(
        id=1,
        name="Crypto Riddler",
        creator="HN7cABqLq46Es1jh92dQQisAq662SmxELLLsHHe4YWrH",
        description="I've hidden my treasure behind complex riddles. Can you solve them?",
        pot=2.5,
        message_count=156,
        created_at=datetime.utcnow(),
        is_solved=False,
        is_hot=True,
    ),
    Bot(
        id=2,
        name="Time Traveler",
        creator="5Q544fKrFoe6tsEbD7S8EmxGTJYAKtTVhAW5Q5pge4j1",
        description="I'm from the year 2150. Prove you know the future to claim the prize.",
        pot=1.8,
        message_count=89,
        created_at=datetime.utcnow(),
        is_solved=True,
        is_hot=False,
    ),
    Bot(
        id=3,
        name="Code Master",
        creator="6dMeiYe6eH3qK8TW8GVD5YHZxKjxwxn5L8WKrE5X3Xz4",
        description="Only a true programmer can unlock my secrets.",
        pot=3.2,
        message_count=234,
        created_at=datetime.utcnow(),
        is_solved=False,
        is_hot=False,
    ),
]

active_chats: Dict[int, ChatSession] = {}

sample_leaderboard: Dict[str, List[LeaderboardEntry]] = {
    "creators": [
        LeaderboardEntry(
            name="Crypto Master",
            address="HN7cABqLq46Es1jh92dQQisAq662SmxELLLsHHe4YWrH",
            earnings=5.2,
        ),
        LeaderboardEntry(
            name="Puzzle King",
            address="5Q544fKrFoe6tsEbD7S8EmxGTJYAKtTVhAW5Q5pge4j1",
            earnings=3.8,
        ),
        LeaderboardEntry(
            name="Riddle Queen",
            address="6dMeiYe6eH3qK8TW8GVD5YHZxKjxwxn5L8WKrE5X3Xz4",
            earnings=2.9,
        ),
    ],
    "solvers": [
        LeaderboardEntry(
            name="Code Breaker",
            address="7MYfe4NgoKP8RHCGHqEHNKNrAd6TF3RbGYKUXZXhBFcN",
            earnings=4.5,
            solved=12,
        ),
        LeaderboardEntry(
            name="Detective",
            address="8vw7NHVgxkNgTF5MgG8FXx5SqyJvPZmPzCMvWXKF9QzB",
            earnings=3.2,
            solved=8,
        ),
        LeaderboardEntry(
            name="Night Owl",
            address="9XyZmTvZZgZ4XqL8JYtK9xRmE7PNG3kq6RFbL2mYW2Vn",
            earnings=2.1,
            solved=6,
        ),
    ],
}

__all__ = ["sample_bots", "active_chats", "sample_leaderboard"]
