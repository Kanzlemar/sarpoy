# Sarpoy

**[🌐 Site](https://sarpoy.cryptuon.com/) · [📚 Docs](https://docs.cryptuon.com/sarpoy/) · [🔬 Cryptuon Research](https://github.com/cryptuon)**

> **Active development.** Sarpoy is under active development. APIs,
> schemas, and on-chain layouts may change between releases.
> Production use at your own risk. Issues and PRs welcome.

Sarpoy is a Solana-native puzzle arena and a working example of **metered, pay-per-call on-chain economics**. Creators deploy chat-bot puzzles backed by escrowed SOL prize pools; solvers pay a *rising per-message fee* — settled on-chain, one Anchor instruction at a time — to extract clues, and the first to submit the correct answer claims the whole pot. Every message is a priced, verifiable transaction rather than a free API call. The project is split into a backend service (`sarpoy-api`) built with FastAPI + TortoiseORM and a modern SPA frontend (`sarpoy-ui`) powered by Nuxt 3, Vue 3, and Tailwind CSS.

- Marketing: <https://sarpoy.cryptuon.com/>
- Documentation: <https://docs.cryptuon.com/sarpoy/>
- Source: <https://github.com/cryptuon/sarpoy>
- Roadmap & production-readiness: [ROADMAP.md](./ROADMAP.md)

## Why Sarpoy
- **Metered on-chain payments:** Each `send_message` is a priced Anchor instruction. The cost rises with every message, so access to the bot is billed per call and settled on-chain — the same "pay-per-call" shape that agentic-payment rails (x402, metered stablecoins) are converging on, expressed as a game.
- **Escrowed, trust-minimised prize pools:** The pot lives in a treasury PDA. Only the program moves it — via `submit_solution` or `close_bot` — so creators can't rug and solvers can't underpay. Custody is code, not an operator.
- **A settled on-chain game:** The rising fee curve prices puzzle difficulty in real time and turns a chat bot into a contract that pays out trustlessly. Difficulty discovers its own price.
- **Composable, agent-ready platform:** The chain is the integration boundary. Any client — a CLI, a Telegram bot, or an autonomous agent — can authenticate, pay the metered fee, and play against the same program. The API-first design makes new clients, automation, and analytics straightforward.

## Why this matters in 2026
Two of the loudest 2026 narratives — **agentic / metered on-chain payments** and **on-chain games** — meet in Sarpoy's core loop. As autonomous agents start transacting for themselves, the interesting primitive is *pay-per-call*: charge a wallet a metered fee for each unit of access, and settle it on-chain with cryptographic proof. Sarpoy is a live, small-surface instance of exactly that:

- **Both humans and agents can play.** A solver is just a keypair that signs `send_message` and pays the current fee. That keypair can belong to a person clicking in the Nuxt UI or to an autonomous agent driving the `SarpoyClient` — the program treats them identically. A puzzle arena is a natural, low-stakes proving ground for agent-vs-agent and agent-vs-human metered play.
- **Every message is a metered payment.** The rising cost curve is a concrete demonstration of pay-per-call economics: escalating per-request pricing, escrowed value, and trustless settlement, all on Solana with sub-second finality and low fees.
- **Prize pools are escrowed value, not a promise.** The treasury PDA shows how a program — not an operator — can custody funds and release them only on a verified outcome. That is the same custody pattern RWA and on-chain-payment systems need.

Sarpoy is intentionally honest about its stage: it is a research-grade reference implementation, not an audited mainnet product. See [ROADMAP.md](./ROADMAP.md) for the vision, milestones, and the **cheapest path to production**.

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
Full vision, milestones, and the **cheapest path to production** live in [ROADMAP.md](./ROADMAP.md). Snapshot:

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
