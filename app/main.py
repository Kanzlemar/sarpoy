from fastapi import FastAPI, Query, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from fastapi.requests import Request
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime

app = FastAPI()

# Serve static files and templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Pydantic models
class Bot(BaseModel):
    id: int
    name: str
    creator: str
    description: str
    pot: float
    messageCount: int
    created_at: datetime = datetime.now()
    is_solved: bool = False
    is_hot: bool = False  # Based on recent activity/messages

class BotCreate(BaseModel):
    name: str
    description: str
    objective: str
    initial_pot: float

class Message(BaseModel):
    content: str
    isUser: bool
    cost: float

class ChatSession(BaseModel):
    bot_id: int
    messages: List[Message]
    current_cost: float = 0.01

class LeaderboardEntry(BaseModel):
    name: str
    address: str
    earnings: float
    solved: Optional[int] = None

# In-memory database (replace with real database in production)
sample_bots = [
    Bot(
        id=1,
        name="Crypto Riddler",
        creator="0x1234...5678",
        description="I've hidden my treasure behind complex riddles. Can you solve them?",
        pot=2.5,
        messageCount=156,
        is_solved=False,
        is_hot=True
    ),
    Bot(
        id=2,
        name="Time Traveler",
        creator="0x8765...4321",
        description="I'm from the year 2150. Prove you know the future to claim the prize.",
        pot=1.8,
        messageCount=89,
        is_solved=True,
        is_hot=False
    ),
    Bot(
        id=3,
        name="Code Master",
        creator="0x9876...1234",
        description="Only a true programmer can unlock my secrets.",
        pot=3.2,
        messageCount=234
    )
]

active_chats: dict[int, ChatSession] = {}

sample_leaderboard = {
    "creators": [
        LeaderboardEntry(
            name="Crypto Master",
            address="0x1234567890123456789012345678901234567890",
            earnings=5.2
        ),
        LeaderboardEntry(
            name="Puzzle King",
            address="0x2345678901234567890123456789012345678901",
            earnings=3.8
        ),
        LeaderboardEntry(
            name="Riddle Queen",
            address="0x3456789012345678901234567890123456789012",
            earnings=2.9
        ),
    ],
    "solvers": [
        LeaderboardEntry(
            name="Code Breaker",
            address="0x4567890123456789012345678901234567890123",
            earnings=4.5,
            solved=12
        ),
        LeaderboardEntry(
            name="Detective",
            address="0x5678901234567890123456789012345678901234",
            earnings=3.2,
            solved=8
        ),
        LeaderboardEntry(
            name="Night Owl",
            address="0x6789012345678901234567890123456789012345",
            earnings=2.1,
            solved=6
        ),
    ]
}

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/api/bots", response_model=List[Bot])
async def get_bots(
    search: Optional[str] = Query(None),
    sort_by: Optional[str] = Query(None, regex="^(newest|pot-size|popularity)$"),
    show_solved: Optional[bool] = Query(False)
):
    # Filter bots based on search term and solved status
    filtered_bots = sample_bots
    if search:
        search = search.lower()
        filtered_bots = [
            bot for bot in filtered_bots
            if search in bot.name.lower() or search in bot.description.lower()
        ]
    
    # Filter solved/unsolved
    filtered_bots = [bot for bot in filtered_bots if show_solved == bot.is_solved]

    # Sort bots based on criteria
    if sort_by:
        if sort_by == "pot-size":
            filtered_bots.sort(key=lambda x: x.pot, reverse=True)
        elif sort_by == "popularity":
            filtered_bots.sort(key=lambda x: x.messageCount, reverse=True)
        elif sort_by == "newest":
            filtered_bots.sort(key=lambda x: x.created_at, reverse=True)

    return filtered_bots

@app.get("/api/bots/{bot_id}", response_model=Bot)
async def get_bot(bot_id: int):
    bot = next((bot for bot in sample_bots if bot.id == bot_id), None)
    if bot is None:
        raise HTTPException(status_code=404, detail="Bot not found")
    return bot

@app.get("/api/chats/{bot_id}", response_model=ChatSession)
async def get_chat(bot_id: int):
    if bot_id not in active_chats:
        # Initialize new chat session
        bot = next((bot for bot in sample_bots if bot.id == bot_id), None)
        if not bot:
            raise HTTPException(status_code=404, detail="Bot not found")
            
        active_chats[bot_id] = ChatSession(
            bot_id=bot_id,
            messages=[
                Message(
                    content=f"Welcome! Try to figure out my secret objective.",
                    isUser=False,
                    cost=0
                )
            ]
        )
    return active_chats[bot_id]

@app.post("/api/chats/{bot_id}/messages")
async def send_message(bot_id: int, message: Message):
    if bot_id not in active_chats:
        raise HTTPException(status_code=404, detail="Chat session not found")
        
    chat = active_chats[bot_id]
    chat.messages.append(message)
    
    # Simulate bot response
    bot_response = Message(
        content="Interesting approach! Keep trying...",
        isUser=False,
        cost=0
    )
    chat.messages.append(bot_response)
    
    # Update message cost for next message
    chat.current_cost = round(chat.current_cost * 1.5, 3)
    
    return chat

@app.get("/api/leaderboard/{board_type}")
async def get_leaderboard(
    board_type: str,
    period: Optional[str] = Query("all", regex="^(day|week|month|all)$")
):
    if board_type not in ["creators", "solvers"]:
        raise HTTPException(status_code=400, detail="Invalid board type")
        
    # In a real application, you would filter based on the time period
    # For now, we'll return the same data regardless of period
    return sample_leaderboard[board_type]
