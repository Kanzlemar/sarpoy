from fastapi import FastAPI, Query, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from fastapi.requests import Request
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime
from solders.pubkey import Pubkey
from anchorpy import Provider, Wallet
import solana.rpc.api as solana_api

app = FastAPI()

# Initialize Solana client (use devnet for testing)
solana_client = solana_api.Client("https://api.devnet.solana.com")

# Serve static files and templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Pydantic models
class Bot(BaseModel):
    id: int
    name: str
    creator: str  # Solana public key
    description: str
    pot: float    # In SOL
    messageCount: int
    created_at: datetime = datetime.now()
    is_solved: bool = False
    is_hot: bool = False

class BotCreate(BaseModel):
    name: str
    description: str
    objective: str
    initial_pot: float  # In SOL
    creator_pubkey: str # Solana public key

class Message(BaseModel):
    content: str
    isUser: bool
    cost: float    # In SOL

class ChatSession(BaseModel):
    bot_id: int
    messages: List[Message]
    current_cost: float = 0.01  # Initial cost in SOL

class LeaderboardEntry(BaseModel):
    name: str
    address: str   # Solana public key
    earnings: float  # In SOL
    solved: Optional[int] = None

# Sample data with Solana addresses
sample_bots = [
    Bot(
        id=1,
        name="Crypto Riddler",
        creator="HN7cABqLq46Es1jh92dQQisAq662SmxELLLsHHe4YWrH",
        description="I've hidden my treasure behind complex riddles. Can you solve them?",
        pot=2.5,
        messageCount=156,
        is_solved=False,
        is_hot=True
    ),
    Bot(
        id=2,
        name="Time Traveler",
        creator="5Q544fKrFoe6tsEbD7S8EmxGTJYAKtTVhAW5Q5pge4j1",
        description="I'm from the year 2150. Prove you know the future to claim the prize.",
        pot=1.8,
        messageCount=89,
        is_solved=True,
        is_hot=False
    ),
    Bot(
        id=3,
        name="Code Master",
        creator="6dMeiYe6eH3qK8TW8GVD5YHZxKjxwxn5L8WKrE5X3Xz4",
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
            address="HN7cABqLq46Es1jh92dQQisAq662SmxELLLsHHe4YWrH",
            earnings=5.2
        ),
        LeaderboardEntry(
            name="Puzzle King",
            address="5Q544fKrFoe6tsEbD7S8EmxGTJYAKtTVhAW5Q5pge4j1",
            earnings=3.8
        ),
        LeaderboardEntry(
            name="Riddle Queen",
            address="6dMeiYe6eH3qK8TW8GVD5YHZxKjxwxn5L8WKrE5X3Xz4",
            earnings=2.9
        ),
    ],
    "solvers": [
        LeaderboardEntry(
            name="Code Breaker",
            address="7MYfe4NgoKP8RHCGHqEHNKNrAd6TF3RbGYKUXZXhBFcN",
            earnings=4.5,
            solved=12
        ),
        LeaderboardEntry(
            name="Detective", 
            address="8vw7NHVgxkNgTF5MgG8FXx5SqyJvPZmPzCMvWXKF9QzB",
            earnings=3.2,
            solved=8
        ),
        LeaderboardEntry(
            name="Night Owl",
            address="9XyZmTvZZgZ4XqL8JYtK9xRmE7PNG3kq6RFbL2mYW2Vn",
            earnings=2.1,
            solved=6
        ),
    ]
}

# Helper function to validate Solana address
def validate_solana_address(address: str) -> bool:
    try:
        Pubkey.from_string(address)
        return True
    except ValueError:
        return False

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/api/bots")
async def create_bot(bot: BotCreate):
    if not validate_solana_address(bot.creator_pubkey):
        raise HTTPException(status_code=400, detail="Invalid Solana address")
    
    # Add validation for minimum SOL amount
    if bot.initial_pot < 0.1:  # Minimum 0.1 SOL
        raise HTTPException(status_code=400, detail="Initial pot must be at least 0.1 SOL")
    
    # Implementation for creating bot would go here
    # This would include Solana program calls for handling deposits
    pass

@app.get("/api/wallet/{address}/balance")
async def get_wallet_balance(address: str):
    try:
        pubkey = Pubkey(address)
        balance = solana_client.get_balance(pubkey)
        return {"balance": balance.value / 1000000000}  # Convert lamports to SOL
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid Solana address")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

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
