from typing import Optional

from fastapi import APIRouter, HTTPException

from ....core.solana import get_sarpoy_client
from ....schemas.chat import ChatSession, Message, SendMessageRequest, SubmitSolutionRequest
from ....services.sample_data import active_chats, sample_bots

router = APIRouter()


@router.get("/{bot_id}", response_model=ChatSession)
async def get_chat(bot_id: int) -> ChatSession:
    """Get or create a chat session for a bot."""
    if bot_id not in active_chats:
        bot = next((bot for bot in sample_bots if bot.id == bot_id), None)
        if not bot:
            raise HTTPException(status_code=404, detail="Bot not found")

        active_chats[bot_id] = ChatSession(
            bot_id=bot_id,
            messages=[
                Message(
                    content="Welcome! Try to figure out my secret objective.",
                    is_user=False,
                    cost=0,
                )
            ],
            current_cost=0.01,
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
    """Send a message to a bot. The user must provide a transaction signature as proof of payment."""
    if bot_id not in active_chats:
        raise HTTPException(status_code=404, detail="Chat session not found")

    chat = active_chats[bot_id]

    # Add user message
    user_msg = Message(
        content=payload.content,
        is_user=True,
        cost=chat.current_cost,
    )
    chat.messages.append(user_msg)

    # In production, verify the transaction signature here
    # For now, just update the cost
    chat.current_cost = round(chat.current_cost * 1.05, 6)

    # Simulated bot response
    bot_response = Message(
        content="Interesting approach! Keep trying...",
        is_user=False,
        cost=0,
    )
    chat.messages.append(bot_response)

    return chat


@router.post("/{bot_id}/submit-solution", response_model=ChatSession)
async def submit_solution(bot_id: int, payload: SubmitSolutionRequest) -> ChatSession:
    """Submit a solution to the bot. Only the creator can verify solutions."""
    if bot_id not in active_chats:
        raise HTTPException(status_code=404, detail="Chat session not found")

    chat = active_chats[bot_id]

    # Add solution attempt
    solution_msg = Message(
        content=f"Solution attempted: {payload.solution}",
        is_user=True,
        cost=0,
    )
    chat.messages.append(solution_msg)

    if payload.is_correct:
        # Mark as solved
        bot_response = Message(
            content="🎉 Correct! You've solved the puzzle! The prize has been transferred to you.",
            is_user=False,
            cost=0,
        )
    else:
        bot_response = Message(
            content="That's not quite right. Keep trying!",
            is_user=False,
            cost=0,
        )
    chat.messages.append(bot_response)

    return chat
