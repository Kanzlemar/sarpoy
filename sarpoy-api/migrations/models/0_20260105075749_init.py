from tortoise import BaseDBAsyncClient

RUN_IN_TRANSACTION = True


async def upgrade(db: BaseDBAsyncClient) -> str:
    return """
        CREATE TABLE IF NOT EXISTS "networktransaction" (
    "created_at" TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updated_at" TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "id" INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL,
    "network" VARCHAR(8) NOT NULL DEFAULT 'solana' /* SOLANA: solana\nETHEREUM: ethereum\nPOLYGON: polygon */,
    "tx_hash" VARCHAR(200) NOT NULL,
    "from_address" VARCHAR(64) NOT NULL,
    "to_address" VARCHAR(64) NOT NULL,
    "amount" REAL NOT NULL,
    "status" VARCHAR(20) NOT NULL,
    "confirmed_at" TIMESTAMP
);
CREATE TABLE IF NOT EXISTS "user" (
    "created_at" TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updated_at" TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "id" INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL,
    "address" VARCHAR(64) NOT NULL UNIQUE,
    "network" VARCHAR(8) NOT NULL /* SOLANA: solana\nETHEREUM: ethereum\nPOLYGON: polygon */,
    "username" VARCHAR(150)
);
CREATE TABLE IF NOT EXISTS "bot" (
    "created_at" TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updated_at" TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "id" INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL,
    "name" VARCHAR(200) NOT NULL,
    "description" TEXT NOT NULL,
    "objective" TEXT NOT NULL,
    "network" VARCHAR(8) NOT NULL DEFAULT 'solana' /* SOLANA: solana\nETHEREUM: ethereum\nPOLYGON: polygon */,
    "initial_pot" REAL NOT NULL,
    "current_pot" REAL NOT NULL,
    "message_count" INT NOT NULL DEFAULT 0,
    "is_solved" INT NOT NULL DEFAULT 0,
    "is_hot" INT NOT NULL DEFAULT 0,
    "creator_id" INT NOT NULL REFERENCES "user" ("id") ON DELETE CASCADE
);
CREATE TABLE IF NOT EXISTS "botsolution" (
    "created_at" TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updated_at" TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "id" INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL,
    "reward_amount" REAL NOT NULL,
    "solved_at" TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "bot_id" INT NOT NULL REFERENCES "bot" ("id") ON DELETE CASCADE,
    "solver_id" INT NOT NULL REFERENCES "user" ("id") ON DELETE CASCADE
);
CREATE TABLE IF NOT EXISTS "chatsession" (
    "created_at" TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updated_at" TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "id" INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL,
    "current_cost" REAL NOT NULL DEFAULT 0.01,
    "last_activity" TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "bot_id" INT NOT NULL REFERENCES "bot" ("id") ON DELETE CASCADE,
    "user_id" INT NOT NULL REFERENCES "user" ("id") ON DELETE CASCADE
);
CREATE TABLE IF NOT EXISTS "message" (
    "created_at" TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updated_at" TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "id" INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL,
    "content" TEXT NOT NULL,
    "cost" REAL NOT NULL,
    "is_user" INT NOT NULL DEFAULT 1,
    "tx_signature" VARCHAR(200),
    "bot_id" INT NOT NULL REFERENCES "bot" ("id") ON DELETE CASCADE,
    "chat_session_id" INT NOT NULL REFERENCES "chatsession" ("id") ON DELETE CASCADE,
    "user_id" INT REFERENCES "user" ("id") ON DELETE CASCADE
);
CREATE TABLE IF NOT EXISTS "aerich" (
    "id" INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL,
    "version" VARCHAR(255) NOT NULL,
    "app" VARCHAR(100) NOT NULL,
    "content" JSON NOT NULL
);"""


async def downgrade(db: BaseDBAsyncClient) -> str:
    return """
        """


MODELS_STATE = (
    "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"
)
