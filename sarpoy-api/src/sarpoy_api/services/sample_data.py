from __future__ import annotations

from datetime import datetime
from typing import Dict, List

from ..schemas.bot import Bot
from ..schemas.chat import ChatSession, Message
from ..schemas.leaderboard import LeaderboardEntry

# Free demo bots for users to try
demo_bots: List[Bot] = [
    Bot(
        id=1001,
        name="Mystery Number",
        creator="DemoBot111111111111111111111111111111",
        description="I'm thinking of a number between 1-100. Guess it! No SOL needed, just logic.",
        pot=0,
        message_count=0,
        created_at=datetime.utcnow(),
        is_solved=False,
        is_hot=True,
        is_free=True,
    ),
    Bot(
        id=1002,
        name="Word Cipher",
        creator="DemoBot222222222222222222222222222222",
        description="I spell things in a weird way. A is Z, B is Y... figure out my secret!",
        pot=0,
        message_count=0,
        created_at=datetime.utcnow(),
        is_solved=False,
        is_hot=True,
        is_free=True,
    ),
    Bot(
        id=1003,
        name="Pattern Seeker",
        creator="DemoBot333333333333333333333333333333",
        description="2, 4, 8, 16, ? What comes next? Find the pattern and solve the riddle!",
        pot=0,
        message_count=0,
        created_at=datetime.utcnow(),
        is_solved=False,
        is_hot=False,
        is_free=True,
    ),
    Bot(
        id=1004,
        name="Riddle Me This",
        creator="DemoBot444444444444444444444444444444",
        description="I speak without a mouth and hear without ears. What am I? Free to play!",
        pot=0,
        message_count=0,
        created_at=datetime.utcnow(),
        is_solved=False,
        is_hot=False,
        is_free=True,
    ),
    Bot(
        id=1005,
        name="Prime Detective",
        creator="DemoBot555555555555555555555555555555",
        description="What's the 10th prime number? Prove you're a math genius!",
        pot=0,
        message_count=0,
        created_at=datetime.utcnow(),
        is_solved=False,
        is_hot=False,
        is_free=True,
    ),
    Bot(
        id=1006,
        name="Binary Puzzle",
        creator="DemoBot666666666666666666666666666666",
        description="01101 11100 01010 ? Decode the binary message!",
        pot=0,
        message_count=0,
        created_at=datetime.utcnow(),
        is_solved=False,
        is_hot=False,
        is_free=True,
    ),
]

demo_bot_objectives: Dict[int, str] = {
    1001: "You are a friendly puzzle master who thinks of the number 50. Encourage the solver to guess and respond with hints like 'higher' or 'lower'. Once they guess 50, congratulate them warmly.",
    1002: "You are a cipher expert whose secret word is 'HELLO'. Each letter is encoded backwards (A=Z). Encourage the user to decode your hints and only reveal the answer when they solve it.",
    1003: "You love number sequences. The objective is the power-of-two pattern leading to 32. Provide hints about doubling until the solver reaches 32.",
    1004: "You are a riddle-loving spirit whose answer is 'echo'. Guide the solver with mystical hints about sound, caves, and repetition.",
    1005: "You are a math mentor guarding the 10th prime number (29). Offer clues about prime sequences until the solver deduces 29.",
    1006: "You speak in binary that decodes to the word CODE. Prompt the solver to translate binary groups into letters and celebrate when they find CODE.",
}

# Prize bots (real SOL puzzles)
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
        is_free=False,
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
        is_free=False,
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
        is_free=False,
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

__all__ = ["sample_bots", "demo_bots", "demo_bot_objectives", "active_chats", "sample_leaderboard"]
