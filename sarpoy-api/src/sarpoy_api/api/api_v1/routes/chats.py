from typing import Optional
import random

from fastapi import APIRouter, HTTPException

from ....core.solana import get_sarpoy_client
from ....schemas.chat import ChatSession, Message, SendMessageRequest, SubmitSolutionRequest
from ....services.sample_data import active_chats, sample_bots, demo_bots

router = APIRouter()

# Context-aware hints for demo bots
DEMO_BOT_HINTS = {
    1001: ["Higher!", "Lower!", "You're getting warmer!", "Cold...", "Almost there!"],
    1002: ["A=0, B=1, C=2, D=3...", "Think about the pattern...", "It spells a word!"],
    1003: ["It's a power of 2...", "Think doubling...", "32 comes next!"],
    1004: ["An echo!", "You hear it in canyons!", "The answer is echo!"],
    1005: ["2, 3, 5, 7, 11, 13, 17, 19, 23...", "29 is the 10th!"],
    1006: ["Each group of 5 bits is a letter...", "A=00001, B=00002...", "It spells 'CODE'!"],
}

# Correct answers for demo bots
DEMO_BOT_ANSWERS = {
    1001: ["50", "fifty"],  # Secret number (would be random in real implementation)
    1002: ["hello", "HELLO"],  # A=0, B=1, C=2... spells "HELLO"
    1003: ["32", "thirty-two"],  # 2, 4, 8, 16, 32
    1004: ["echo", "an echo"],  # Classic riddle
    1005: ["29", "twenty-nine"],  # 10th prime
    1006: ["10011", "CODE"],  # Binary spells "CODE"
}


@router.get("/{bot_id}", response_model=ChatSession)
async def get_chat(bot_id: int) -> ChatSession:
    """Get or create a chat session for a bot. Works for both prize and demo bots."""
    if bot_id not in active_chats:
        # Check prize bots first
        bot = next((bot for bot in sample_bots if bot.id == bot_id), None)
        if not bot:
            # Then check demo bots
            bot = next((bot for bot in demo_bots if bot.id == bot_id), None)
            if not bot:
                raise HTTPException(status_code=404, detail="Bot not found")

        # Demo bots are free, prize bots cost SOL
        initial_cost = 0 if bot.is_free else 0.01

        # Custom welcome messages for demo bots
        welcome_messages = {
            1001: "I'm thinking of a number between 1-100. Take a guess!",
            1002: "A=0, B=1, C=2... Decode my message!",
            1003: "2, 4, 8, 16, ? What's next in the sequence?",
            1004: "I speak without a mouth and hear without ears. What am I?",
            1005: "What's the 10th prime number?",
            1006: "01101 11100 01010 ? What comes next?",
        }

        active_chats[bot_id] = ChatSession(
            bot_id=bot_id,
            messages=[
                Message(
                    content=welcome_messages.get(bot_id, f"Welcome! I'm the {bot.name}. Try to figure out my secret objective."),
                    is_user=False,
                    cost=0,
                )
            ],
            current_cost=initial_cost,
        )

    return active_chats[bot_id]


@router.get("/{bot_id}/onchain", response_model=ChatSession)
async def get_onchain_chat(bot_id: int) -> ChatSession:
    """Get chat session with real on-chain data."""
    client = get_sarpoy_client()
    bot_data = await client.get_bot_account(bot_id)

    if not bot_data:
        raise HTTPException(status_code=404, detail="Bot not found on-chain")

    # Initialize chat if not exists
    if bot_id not in active_chats:
        active_chats[bot_id] = ChatSession(
            bot_id=bot_id,
            messages=[
                Message(
                    content="Welcome! Try to figure out my secret objective.",
                    is_user=False,
                    cost=0,
                )
            ],
            current_cost=bot_data["current_cost"] / 1_000_000_000,
        )

    # Update current cost from chain
    active_chats[bot_id].current_cost = bot_data["current_cost"] / 1_000_000_000

    return active_chats[bot_id]


@router.post("/{bot_id}/messages", response_model=ChatSession)
async def send_message(bot_id: int, payload: SendMessageRequest) -> ChatSession:
    """Send a message to a bot. Demo bots are free, prize bots require payment."""
    if bot_id not in active_chats:
        raise HTTPException(status_code=404, detail="Chat session not found")

    chat = active_chats[bot_id]

    # Check if this is a demo bot (free) or prize bot
    is_demo = any(bot.id == bot_id for bot in demo_bots)

    # Add user message
    user_msg = Message(
        content=payload.content,
        is_user=True,
        cost=0 if is_demo else chat.current_cost,
    )
    chat.messages.append(user_msg)

    # Demo bots stay free, prize bots increase in cost
    if not is_demo:
        chat.current_cost = round(chat.current_cost * 1.05, 6)

    # Simulated bot response with context-aware hints
    bot_response = Message(
        content=random.choice(DEMO_BOT_HINTS.get(bot_id, ["Interesting approach! Keep trying...", "Not quite, but you're on the right track!", "Think about it differently...", "Read my description again..."])),
        is_user=False,
        cost=0,
    )
    chat.messages.append(bot_response)

    return chat


@router.post("/{bot_id}/submit-solution", response_model=ChatSession)
async def submit_solution(bot_id: int, payload: SubmitSolutionRequest) -> ChatSession:
    """Submit a solution to the bot. Demo bots auto-verify, prize bots need creator verification."""
    if bot_id not in active_chats:
        raise HTTPException(status_code=404, detail="Chat session not found")

    chat = active_chats[bot_id]

    # Check if this is a demo bot
    is_demo = any(bot.id == bot_id for bot in demo_bots)

    # For demo bots, auto-verify the solution
    if is_demo and not payload.is_correct:
        # Check if the submitted solution matches the expected answer
        expected = DEMO_BOT_ANSWERS.get(bot_id, [])
        solution_lower = payload.solution.lower().strip()
        is_correct = any(sol.lower() == solution_lower for sol in expected)
    else:
        is_correct = payload.is_correct

    # Add solution attempt
    solution_msg = Message(
        content=f"Solution attempted: {payload.solution}",
        is_user=True,
        cost=0,
    )
    chat.messages.append(solution_msg)

    if is_correct:
        # Mark as solved
        bot_response = Message(
            content="🎉 Correct! You've solved the puzzle! Well done!",
            is_user=False,
            cost=0,
        )
        # Mark the demo bot as solved
        for bot in demo_bots:
            if bot.id == bot_id:
                bot.is_solved = True
    else:
        bot_response = Message(
            content="That's not quite right. Keep trying!",
            is_user=False,
            cost=0,
        )
    chat.messages.append(bot_response)

    return chat
