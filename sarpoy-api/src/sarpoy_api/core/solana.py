from __future__ import annotations

import asyncio
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, Optional

from anchorpy import Program, Provider, Idl
from solders.keypair import Keypair
from solders.pubkey import Pubkey
from solana.rpc.api import Client
from solana.rpc.commitment import Confirmed
from solana.system_program import transfer, TransferParams
from solana.transaction import Transaction

from .config import settings


@lru_cache
def get_solana_client() -> Client:
    """Return a cached Solana RPC client."""
    return Client(settings.solana_rpc_url)


def validate_solana_address(address: str) -> bool:
    """Return True if the provided string is a valid Solana public key."""
    try:
        Pubkey.from_string(address)
        return True
    except ValueError:
        return False


# PDA seeds constants (must match Rust program)
BOT_SEED = b"bot"
TREASURY_SEED = b"treasury"


@dataclass
class BotPDA:
    """Bot and treasury PDA addresses."""
    bot: Pubkey
    treasury: Pubkey
    bot_bump: int
    treasury_bump: int


class SarpoyClient:
    """Client for interacting with the Sarpoy Anchor program."""

    def __init__(self):
        self._program: Optional[Program] = None
        self._idl: Optional[Idl] = None

    async def _get_program(self) -> Program:
        """Get or create the program instance."""
        if self._program is not None:
            return self._program

        program_id = self.get_program_id()
        if not program_id:
            raise ValueError("Solana program ID not configured")

        # Load IDL from file or use inline
        idl_path = Path(__file__).parent.parent.parent / "programs" / "sarpoy" / "target" / "idl" / "sarpoy.json"
        if idl_path.exists():
            self._idl = Idl.from_json(idl_path.read_text())
        else:
            # Fallback: use inline IDL
            self._idl = self._get_inline_idl()

        provider = Provider(self.get_rpc_client(), Provider.default_options())
        self._program = Program(self._idl, program_id, provider)
        return self._program

    def _get_inline_idl(self) -> Idl:
        """Get inline IDL for development without built program."""
        idl_dict = {
            "version": "0.1.0",
            "name": "sarpoy",
            "instructions": [
                {
                    "name": "initializeBot",
                    "accounts": [
                        {"name": "bot", "isMut": True, "isSigner": True},
                        {"name": "treasury", "isMut": True, "isSigner": True},
                        {"name": "creator", "isMut": True, "isSigner": True},
                        {"name": "systemProgram", "isMut": False, "isSigner": False},
                        {"name": "rent", "isMut": False, "isSigner": False},
                    ],
                    "args": [
                        {"name": "botId", "type": "u64"},
                        {"name": "name", "type": "string"},
                        {"name": "description", "type": "string"},
                        {"name": "objective", "type": "string"},
                        {"name": "initialPot", "type": "u64"},
                        {"name": "baseCost", "type": "u64"},
                        {"name": "costMultiplier", "type": "u64"},
                    ],
                },
                {
                    "name": "sendMessage",
                    "accounts": [
                        {"name": "bot", "isMut": True, "isSigner": False},
                        {"name": "treasury", "isMut": True, "isSigner": False},
                        {"name": "solver", "isMut": True, "isSigner": True},
                        {"name": "systemProgram", "isMut": False, "isSigner": False},
                    ],
                    "args": [
                        {"name": "botId", "type": "u64"},
                    ],
                },
                {
                    "name": "submitSolution",
                    "accounts": [
                        {"name": "bot", "isMut": True, "isSigner": False},
                        {"name": "treasury", "isMut": True, "isSigner": False},
                        {"name": "solver", "isMut": True, "isSigner": False},
                        {"name": "creator", "isMut": True, "isSigner": True},
                        {"name": "systemProgram", "isMut": False, "isSigner": False},
                    ],
                    "args": [
                        {"name": "botId", "type": "u64"},
                        {"name": "isCorrect", "type": "bool"},
                    ],
                },
                {
                    "name": "closeBot",
                    "accounts": [
                        {"name": "bot", "isMut": True, "isSigner": False},
                        {"name": "treasury", "isMut": True, "isSigner": False},
                        {"name": "creator", "isMut": True, "isSigner": True},
                        {"name": "refundTo", "isMut": True, "isSigner": False},
                        {"name": "systemProgram", "isMut": False, "isSigner": False},
                    ],
                    "args": [
                        {"name": "botId", "type": "u64"},
                    ],
                },
            ],
            "accounts": [
                {
                    "name": "Bot",
                    "type": {
                        "kind": "struct",
                        "fields": [
                            {"name": "botId", "type": "u64"},
                            {"name": "creator", "type": "pubkey"},
                            {"name": "name", "type": "string"},
                            {"name": "description", "type": "string"},
                            {"name": "objective", "type": "string"},
                            {"name": "initialPot", "type": "u64"},
                            {"name": "currentPot", "type": "u64"},
                            {"name": "messageCount", "type": "u32"},
                            {"name": "currentCost", "type": "u64"},
                            {"name": "baseCost", "type": "u64"},
                            {"name": "costMultiplier", "type": "u64"},
                            {"name": "minPotForClose", "type": "u64"},
                            {"name": "isSolved", "type": "bool"},
                            {"name": "isClosed", "type": "bool"},
                            {"name": "winner", "type": { "option": "pubkey" }},
                            {"name": "createdAt", "type": "i64"},
                            {"name": "solvedAt", "type": { "option": "i64" }},
                            {"name": "bump", "type": "u8"},
                        ],
                    },
                },
            ],
            "errors": [
                {"code": 6000, "name": "BotAlreadySolved", "msg": "Bot has already been solved"},
                {"code": 6001, "name": "BotIsClosed", "msg": "Bot is closed and cannot accept new messages"},
                {"code": 6002, "name": "InsufficientPayment", "msg": "Insufficient payment for message"},
                {"code": 6003, "name": "InvalidCostCalculation", "msg": "Invalid cost calculation"},
                {"code": 6004, "name": "UnauthorizedCreator", "msg": "Only the bot creator can perform this action"},
                {"code": 6005, "name": "CannotCloseWithFunds", "msg": "Cannot close bot - prize pool still has funds"},
                {"code": 6006, "name": "CostMultiplierTooHigh", "msg": "Cost multiplier exceeds maximum allowed"},
            ],
        }
        return Idl.from_json(idl_dict)

    def get_rpc_client(self) -> Client:
        """Get the Solana RPC client."""
        return get_solana_client()

    def derive_bot_pda(self, bot_id: int) -> BotPDA:
        """Derive bot and treasury PDA addresses for a given bot_id."""
        program_id = self.get_program_id()
        if not program_id:
            # Return placeholder if program ID not configured
            return BotPDA(
                bot=Pubkey.new_unique(),
                treasury=Pubkey.new_unique(),
                bot_bump=0,
                treasury_bump=0,
            )

        bot_id_bytes = bot_id.to_bytes(8, "little")

        # Bot PDA: seeds = [b"bot", bot_id.to_bytes(8, "little")]
        bot_pubkey, bot_bump, _ = Pubkey.find_program_address(
            [BOT_SEED, bot_id_bytes],
            program_id
        )

        # Treasury PDA: seeds = [b"treasury", bot_id.to_bytes(8, "little")]
        treasury_pubkey, treasury_bump, _ = Pubkey.find_program_address(
            [TREASURY_SEED, bot_id_bytes],
            program_id
        )

        return BotPDA(
            bot=bot_pubkey,
            treasury=treasury_pubkey,
            bot_bump=bot_bump,
            treasury_bump=treasury_bump,
        )

    def get_program_id(self) -> Optional[Pubkey]:
        """Get the program ID as Pubkey."""
        if not settings.solana_program_id:
            return None
        return Pubkey.from_string(settings.solana_program_id)

    async def get_bot_account(self, bot_id: int) -> Optional[Dict[str, Any]]:
        """Fetch bot account data from the blockchain."""
        try:
            program = await self._get_program()
            pda = self.derive_bot_pda(bot_id)

            # Try to fetch the account
            account = await program.account["Bot"].fetch(pda.bot)
            return {
                "bot_id": account.bot_id,
                "creator": str(account.creator),
                "name": account.name,
                "description": account.description,
                "objective": account.objective,
                "initial_pot": account.initial_pot,
                "current_pot": account.current_pot,
                "message_count": account.message_count,
                "current_cost": account.current_cost,
                "base_cost": account.base_cost,
                "cost_multiplier": account.cost_multiplier,
                "is_solved": account.is_solved,
                "is_closed": account.is_closed,
                "winner": str(account.winner) if account.winner else None,
                "created_at": account.created_at,
                "solved_at": account.solved_at,
            }
        except Exception:
            return None

    async def initialize_bot(
        self,
        bot_id: int,
        creator: Keypair,
        name: str,
        description: str,
        objective: str,
        initial_pot: int,
        base_cost: int,
        cost_multiplier: int,
    ) -> str:
        """Initialize a new bot on-chain."""
        program = await self._get_program()
        pda = self.derive_bot_pda(bot_id)

        tx = await program.rpc["initializeBot"](
            bot_id,
            name,
            description,
            objective,
            initial_pot,
            base_cost,
            cost_multiplier,
            ctx=program.context(
                accounts={
                    "bot": pda.bot,
                    "treasury": pda.treasury,
                    "creator": creator.pubkey(),
                    "system_program": Pubkey.from_string("11111111111111111111111111111111"),
                    "rent": Pubkey.from_string("SysvarRent111111111111111111111111111111111"),
                },
                signers=[creator],
            ),
        )
        return tx

    async def send_message(
        self,
        bot_id: int,
        solver: Keypair,
    ) -> str:
        """Send a message to a bot (pay the current cost)."""
        program = await self._get_program()
        pda = self.derive_bot_pda(bot_id)

        # Get the bot account to know the current cost
        bot = await self.get_bot_account(bot_id)
        if not bot:
            raise ValueError(f"Bot {bot_id} not found")

        # First, create a transaction to transfer SOL to treasury
        rpc_client = self.get_rpc_client()
        transfer_tx = Transaction()
        transfer_tx.add(
            transfer(
                TransferParams(
                    from_pubkey=solver.pubkey(),
                    to_pubkey=pda.treasury,
                    lamports=bot["current_cost"],
                )
            )
        )

        # Sign and send the transfer
        await rpc_client.send_transaction(transfer_tx, solver)

        # Then send the on-chain instruction
        tx = await program.rpc["sendMessage"](
            bot_id,
            ctx=program.context(
                accounts={
                    "bot": pda.bot,
                    "treasury": pda.treasury,
                    "solver": solver.pubkey(),
                    "system_program": Pubkey.from_string("11111111111111111111111111111111"),
                },
            ),
        )
        return tx

    async def submit_solution(
        self,
        bot_id: int,
        creator: Keypair,
        solver_address: str,
        is_correct: bool,
    ) -> str:
        """Submit a solution (creator verifies and releases funds)."""
        program = await self._get_program()
        pda = self.derive_bot_pda(bot_id)
        solver_pubkey = Pubkey.from_string(solver_address)

        tx = await program.rpc["submitSolution"](
            bot_id,
            is_correct,
            ctx=program.context(
                accounts={
                    "bot": pda.bot,
                    "treasury": pda.treasury,
                    "solver": solver_pubkey,
                    "creator": creator.pubkey(),
                    "system_program": Pubkey.from_string("11111111111111111111111111111111"),
                },
                signers=[creator],
            ),
        )
        return tx

    async def close_bot(
        self,
        bot_id: int,
        creator: Keypair,
    ) -> str:
        """Close a bot and refund remaining (if unsolved)."""
        program = await self._get_program()
        pda = self.derive_bot_pda(bot_id)

        tx = await program.rpc["closeBot"](
            bot_id,
            ctx=program.context(
                accounts={
                    "bot": pda.bot,
                    "treasury": pda.treasury,
                    "creator": creator.pubkey(),
                    "refund_to": creator.pubkey(),
                    "system_program": Pubkey.from_string("11111111111111111111111111111111"),
                },
                signers=[creator],
            ),
        )
        return tx


# Global client instance
_sarpoy_client: Optional[SarpoyClient] = None


def get_sarpoy_client() -> SarpoyClient:
    """Get the global Sarpoy client instance."""
    global _sarpoy_client
    if _sarpoy_client is None:
        _sarpoy_client = SarpoyClient()
    return _sarpoy_client
