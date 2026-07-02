# Sarpoy

**[🌐 Site](https://sarpoy.cryptuon.com/) · [📚 Docs](https://docs.cryptuon.com/sarpoy/) · [🔬 Cryptuon Research](https://github.com/cryptuon)**

> **Active development.** Sarpoy is under active development. APIs,
> schemas, and on-chain layouts may change between releases.
> Production use at your own risk. Issues and PRs welcome.

Sarpoy is a Solana-native puzzle arena where creators launch challenge bots backed by on-chain prize pools and solvers pay per message to uncover each bot's hidden objective. The project is split into a backend service (`sarpoy-api`) built with FastAPI + TortoiseORM and a modern SPA frontend (`sarpoy-ui`) powered by Nuxt 3, Vue 3, and Tailwind CSS.

- Marketing: <https://sarpoy.cryptuon.com/>
- Documentation: <https://docs.cryptuon.com/sarpoy/>
- Source: <https://github.com/cryptuon/sarpoy>

## Why Sarpoy
- **On-chain incentives:** Prize pools and payouts move through a Solana program so creators and solvers get cryptographic assurances.
- **Conversational puzzles:** Each bot enforces rising message costs, creating a game-theoretic meta as solvers trade SOL for clues.
- **Composable platform:** An API-first approach makes it easy to build new clients, automation, and analytics on top of the same core.

## Component Overview
| Component | Path | Responsibilities | Status |
| --- | --- | --- | --- |
| `sarpoy-api` | `sarpoy-api/src/sarpoy_api/` | FastAPI service, TortoiseORM models, Solana RPC/program integration, wallet authentication | Core routes, auth, and Solana client implemented; services and background workers partial |
| `sarpoy-ui` | `sarpoy-ui/` | Nuxt 3 SPA, wallet-connect, chat UX, leaderboards, create puzzle | Scaffolding complete |
| Solana Program | `sarpoy-api/programs/sarpoy/` | Escrow deposits, message-fee accounting, reward settlement | Implemented and compiles |

## Tech Stack
- **Backend:** FastAPI, TortoiseORM, SQLite (dev), Pydantic v2, Solana RPC (`solders`, `anchorpy`). Dependencies and virtualenv are managed with [`uv`](https://docs.astral.sh/uv/).
- **Frontend:** Nuxt 3 + Vue 3 + Vite, Tailwind CSS, `@solana/web3.js`, Solana wallet adapters.
- **On-chain:** Anchor 0.29.0, Solana SDK 1.18.

## Quick Start

### Backend API
```bash
cd sarpoy-api
uv sync
cp .env.example .env   # configure Solana RPC and program ID
uv run uvicorn sarpoy_api.main:app --reload
```

### Frontend UI
```bash
cd sarpoy-ui
npm install
npm run dev
```

### Solana Program
```bash
cd sarpoy-api/programs/sarpoy
anchor build
anchor deploy --provider.cluster devnet
```

## Current Features

### Backend API (`sarpoy-api/`)
- **Wallet Authentication:** Nonce-based signature verification with JWT tokens
- **Bot Management:** Create, list, and fetch bots (sample data + on-chain integration)
- **Chat Sessions:** Message history with cost tracking
- **Solana Integration:** `SarpoyClient` class for on-chain program interaction
- **Database:** SQLite with Aerich migrations (ready for PostgreSQL)

### Solana Program (`programs/sarpoy/`)
- **Instructions:**
  - `initialize_bot` — Create bot PDA + treasury, lock initial pot
  - `send_message` — Transfer SOL, update message cost
  - `submit_solution` — Creator verifies, transfers pot to winner
  - `close_bot` — Refund remaining to creator (if unsolved)
- **Economics:** Configurable base cost and cost multiplier per bot
- **PDA Accounts:** Bot and treasury accounts with proper seed derivation

### Frontend UI (`sarpoy-ui/`)
- **Pages:**
  - `/` — Homepage with stats, featured puzzles, how it works
  - `/bots` — Browse and search puzzles
  - `/bots/[id]` — Interactive chat interface
  - `/create` — Create new puzzle with SOL economics
  - `/leaderboard` — Top solvers and creators
- **Components:** WalletConnectButton, Chat interface, Bot cards
- **Composables:** `useSolana()` for wallet ops, `useApi()` for backend

## Directory Structure
```
sarpoy/
├── sarpoy-api/
│   ├── programs/sarpoy/       # Anchor Solana program
│   │   ├── Cargo.toml
│   │   └── src/lib.rs
│   ├── src/sarpoy_api/
│   │   ├── api/               # FastAPI routes
│   │   ├── core/              # Config, Solana client
│   │   ├── schemas/           # Pydantic models
│   │   ├── services/          # Auth, sample data
│   │   └── db/                # Tortoise models
│   └── migrations/            # Aerich migrations
├── sarpoy-ui/                 # Nuxt 3 application
│   ├── pages/                 # Route views
│   ├── components/            # Vue components
│   ├── composables/           # useSolana, useApi
│   ├── layouts/               # Default layout
│   └── assets/css/            # Tailwind styles
└── docs/                      # Architecture docs
```

## Roadmap
- [x] Phase 0: Design and plan
- [x] Phase 1: Implement Solana program
- [x] Phase 1: Implement backend API with wallet auth
- [x] Phase 1: Scaffold Nuxt UI
- [ ] Phase 2: Deploy program to devnet
- [ ] Phase 2: Connect UI to on-chain data
- [ ] Phase 2: Add production database (PostgreSQL)
- [ ] Phase 2: Add analytics and monitoring

## Documentation
Full docs live at <https://docs.cryptuon.com/sarpoy/>. Source markdown is in this repo:

- `docs/architecture.md` — Component breakdown and data flows
- `docs/sarpoy-api.md` — Backend stack and API reference
- `docs/sarpoy-ui.md` — UX flows and state management
- `docs/roadmap.md` — Phased delivery plan

## Contributing

This is an early-stage, actively-developed project. Bug reports, design feedback, and PRs are all welcome via the [issue tracker](https://github.com/cryptuon/sarpoy/issues).

---

## Part of Cryptuon Research

`sarpoy` is one of [20 open-source blockchain-infrastructure projects](https://www.cryptuon.com/projects) from **[Cryptuon Research](https://www.cryptuon.com)** — blockchain theory, shipped as protocols.

**Related projects:** [Mentat](https://mentat.cryptuon.com/) · [Njord](https://njord.cryptuon.com/) · [SolanaLM](https://solanalm.cryptuon.com/)

Docs: [docs.cryptuon.com/sarpoy](https://docs.cryptuon.com/sarpoy/) · Contact: [contact@cryptuon.com](mailto:contact@cryptuon.com)
