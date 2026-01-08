from datetime import datetime
from typing import Optional

from fastapi import APIRouter, HTTPException, Query, status

from ....core.solana import get_sarpoy_client, validate_solana_address
from ....schemas.bot import Bot, BotCreate, Stats
from ....services.sample_data import sample_bots, demo_bots

router = APIRouter()


@router.get("/stats", response_model=Stats)
async def get_stats() -> Stats:
    """Get platform statistics."""
    active_bots = len([bot for bot in sample_bots if not bot.is_solved])
    total_volume = sum(bot.pot for bot in sample_bots)
    puzzles_solved = len([bot for bot in sample_bots if bot.is_solved])

    return Stats(
        active_bots=active_bots,
        total_volume=total_volume,
        puzzles_solved=puzzles_solved,
    )


@router.get("/featured", response_model=list[Bot])
async def get_featured_bots() -> list[Bot]:
    """Get featured/hot bots for homepage."""
    return [bot for bot in sample_bots if bot.is_hot][:6]


@router.get("/demo", response_model=list[Bot])
async def get_demo_bots() -> list[Bot]:
    """Get free demo bots for users to try."""
    return demo_bots


@router.get("", response_model=list[Bot])
async def list_bots(
    search: Optional[str] = Query(None, description="Filter by name or description"),
    sort_by: Optional[str] = Query(
        None,
        regex="^(newest|pot-size|popularity)$",
        description="Sort by newest, pot-size, or popularity",
    ),
    show_solved: bool = Query(False, description="Include solved bots"),
) -> list[Bot]:
    """List all bots, optionally filtered and sorted."""
    bots = sample_bots.copy()

    if search:
        needle = search.lower()
        bots = [
            bot
            for bot in bots
            if needle in bot.name.lower() or needle in bot.description.lower()
        ]

    if not show_solved:
        bots = [bot for bot in bots if not bot.is_solved]

    if sort_by == "pot-size":
        bots.sort(key=lambda bot: bot.pot, reverse=True)
    elif sort_by == "popularity":
        bots.sort(key=lambda bot: bot.message_count, reverse=True)
    elif sort_by == "newest":
        bots.sort(key=lambda bot: bot.created_at, reverse=True)

    return bots


@router.get("/onchain", response_model=list[Bot])
async def list_onchain_bots(
    show_solved: bool = Query(False, description="Include solved bots"),
) -> list[Bot]:
    """Fetch real bots from the Solana blockchain."""
    client = get_sarpoy_client()
    bots = []

    # Try to fetch bots from chain for IDs 1-100
    for bot_id in range(1, 101):
        try:
            bot_data = await client.get_bot_account(bot_id)
            if bot_data:
                # Convert lamports to SOL
                pot_sol = bot_data["current_pot"] / 1_000_000_000

                if not show_solved and bot_data["is_solved"]:
                    continue

                bots.append(Bot(
                    id=bot_data["bot_id"],
                    name=bot_data["name"],
                    creator=bot_data["creator"],
                    description=bot_data["description"],
                    pot=pot_sol,
                    message_count=bot_data["message_count"],
                    created_at=datetime.fromtimestamp(bot_data["created_at"]),
                    is_solved=bot_data["is_solved"],
                    is_hot=False,
                ))
        except Exception:
            continue

    return sorted(bots, key=lambda b: b.created_at, reverse=True)


@router.post("", response_model=Bot, status_code=status.HTTP_201_CREATED)
async def create_bot(payload: BotCreate) -> Bot:
    """Create a new bot. For on-chain creation, use the wallet to sign the transaction."""
    if not validate_solana_address(payload.creator_pubkey):
        raise HTTPException(status_code=400, detail="Invalid Solana address")

    if payload.initial_pot < 0.1:
        raise HTTPException(status_code=400, detail="Initial pot must be at least 0.1 SOL")

    next_id = max([bot.id for bot in sample_bots], default=0) + 1
    bot = Bot(
        id=next_id,
        name=payload.name,
        creator=payload.creator_pubkey,
        description=payload.description,
        pot=payload.initial_pot,
        message_count=0,
        created_at=datetime.utcnow(),
        is_solved=False,
        is_hot=False,
    )
    sample_bots.append(bot)
    return bot


@router.get("/{bot_id}", response_model=Bot)
async def get_bot(bot_id: int) -> Bot:
    """Get a bot by ID. Checks both prize bots and demo bots."""
    # First check prize bots
    bot = next((bot for bot in sample_bots if bot.id == bot_id), None)
    if bot:
        return bot

    # Then check demo bots
    demo_bot = next((bot for bot in demo_bots if bot.id == bot_id), None)
    if demo_bot:
        return demo_bot

    raise HTTPException(status_code=404, detail="Bot not found")


@router.get("/{bot_id}/onchain", response_model=Bot)
async def get_onchain_bot(bot_id: int) -> Bot:
    """Fetch a bot's real data from the Solana blockchain."""
    client = get_sarpoy_client()
    bot_data = await client.get_bot_account(bot_id)

    if not bot_data:
        raise HTTPException(status_code=404, detail="Bot not found on-chain")

    # Convert lamports to SOL
    pot_sol = bot_data["current_pot"] / 1_000_000_000

    return Bot(
        id=bot_data["bot_id"],
        name=bot_data["name"],
        creator=bot_data["creator"],
        description=bot_data["description"],
        pot=pot_sol,
        message_count=bot_data["message_count"],
        created_at=datetime.fromtimestamp(bot_data["created_at"]),
        is_solved=bot_data["is_solved"],
        is_hot=False,
    )
