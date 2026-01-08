from __future__ import annotations

from enum import Enum

from tortoise import fields
from tortoise.models import Model


class NetworkType(str, Enum):
    SOLANA = "solana"
    ETHEREUM = "ethereum"
    POLYGON = "polygon"


class TimeStampedModel(Model):
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)

    class Meta:
        abstract = True


class User(TimeStampedModel):
    id = fields.IntField(pk=True)
    address = fields.CharField(max_length=64, unique=True)
    network = fields.CharEnumField(NetworkType)
    username = fields.CharField(max_length=150, null=True)

    created_bots: fields.ReverseRelation["Bot"]
    solved_bots: fields.ReverseRelation["BotSolution"]
    messages: fields.ReverseRelation["Message"]
    chat_sessions: fields.ReverseRelation["ChatSession"]


class Bot(TimeStampedModel):
    id = fields.IntField(pk=True)
    name = fields.CharField(max_length=200)
    creator: fields.ForeignKeyRelation[User] = fields.ForeignKeyField(
        "models.User", related_name="created_bots"
    )
    description = fields.TextField()
    objective = fields.TextField()
    network = fields.CharEnumField(NetworkType, default=NetworkType.SOLANA)
    initial_pot = fields.FloatField()
    current_pot = fields.FloatField()
    message_count = fields.IntField(default=0)
    is_solved = fields.BooleanField(default=False)
    is_hot = fields.BooleanField(default=False)
    is_free = fields.BooleanField(default=False)

    messages: fields.ReverseRelation["Message"]
    solutions: fields.ReverseRelation["BotSolution"]
    chat_sessions: fields.ReverseRelation["ChatSession"]


class ChatSession(TimeStampedModel):
    id = fields.IntField(pk=True)
    bot: fields.ForeignKeyRelation[Bot] = fields.ForeignKeyField(
        "models.Bot", related_name="chat_sessions"
    )
    user: fields.ForeignKeyRelation[User] = fields.ForeignKeyField(
        "models.User", related_name="chat_sessions"
    )
    current_cost = fields.FloatField(default=0.01)
    last_activity = fields.DatetimeField(auto_now_add=True)

    messages: fields.ReverseRelation["Message"]


class Message(TimeStampedModel):
    id = fields.IntField(pk=True)
    chat_session: fields.ForeignKeyRelation[ChatSession] = fields.ForeignKeyField(
        "models.ChatSession", related_name="messages"
    )
    bot: fields.ForeignKeyRelation[Bot] = fields.ForeignKeyField(
        "models.Bot", related_name="messages"
    )
    user: fields.ForeignKeyRelation[User] = fields.ForeignKeyField(
        "models.User", related_name="messages", null=True
    )
    content = fields.TextField()
    cost = fields.FloatField()
    is_user = fields.BooleanField(default=True)
    tx_signature = fields.CharField(max_length=200, null=True)


class BotSolution(TimeStampedModel):
    id = fields.IntField(pk=True)
    bot: fields.ForeignKeyRelation[Bot] = fields.ForeignKeyField(
        "models.Bot", related_name="solutions"
    )
    solver: fields.ForeignKeyRelation[User] = fields.ForeignKeyField(
        "models.User", related_name="solved_bots"
    )
    reward_amount = fields.FloatField()
    solved_at = fields.DatetimeField(auto_now_add=True)


class NetworkTransaction(TimeStampedModel):
    id = fields.IntField(pk=True)
    network = fields.CharEnumField(NetworkType, default=NetworkType.SOLANA)
    tx_hash = fields.CharField(max_length=200)
    from_address = fields.CharField(max_length=64)
    to_address = fields.CharField(max_length=64)
    amount = fields.FloatField()
    status = fields.CharField(max_length=20)  # pending, confirmed, failed
    confirmed_at = fields.DatetimeField(null=True)
