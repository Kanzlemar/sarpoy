# Sarpoy Roadmap

Sarpoy is a Solana-native puzzle arena and a reference implementation of **metered, pay-per-call on-chain economics**: creators escrow SOL prize pools, and solvers — human or autonomous agent — pay a rising per-message fee, settled on-chain, to extract clues and claim the pot.

This document sequences the vision and milestones, and ends with a prominent **Cheapest path to production** section that spells out what production actually requires.

> This is a living document. Sprints are two weeks and indicative; adjust as milestones close.

## Vision

Make the *metered on-chain access loop* — pay a rising fee per call, escrow the value, settle trustlessly on a verified outcome — a thing you can actually run, play, and build on. Two 2026 narratives converge in Sarpoy's core loop:

- **Agentic / metered on-chain payments.** Each `send_message` is a priced Anchor instruction. Sarpoy expresses pay-per-call economics (escalating per-request pricing, escrowed value, on-chain settlement) as a game that both people and agents can play against the same program.
- **On-chain games.** The rising fee curve prices puzzle difficulty in real time; the escrowed pot and the `submit_solution` payout make a chat bot a contract that settles trustlessly.

We want Sarpoy to be the smallest honest example of that loop: easy to read, easy to run, and safe enough to reason about before it ever touches mainnet value.

### Design principles
- **The chain is the integration boundary.** Any client — Nuxt UI, CLI, Telegram bot, or an autonomous agent driving `SarpoyClient` — plays through the same program.
- **Custody is code.** Funds live in a treasury PDA; only the program moves them.
- **Honest staging.** Nothing claims mainnet-readiness until the production-viability checklist below is met.

## Guiding metrics
- **Time-to-bot-launch:** < 5 minutes from login to a live, escrowed bot.
- **Median solver latency:** < 1 second between chat turns (off-chain path).
- **Settlement reliability:** 99% of payouts confirmed on-chain within 2 blocks.

## Milestones

### Phase 0 — Foundations ✅
- TortoiseORM schemas + Aerich migrations.
- `.env` contract (database, Solana RPC, Anchor program IDs).
- Anchor program spec and project scaffolding.
- API/UI contract documentation.

### Phase 1 — Backend + program MVP ✅
- Wallet-based auth (nonce → signature verification → JWT issuance).
- CRUD for bots, chat sessions, and messages via TortoiseORM.
- `SarpoyClient` for on-chain interaction (`solders`, `anchorpy`, inline IDL fallback).
- Anchor program compiles with four instructions: `initialize_bot`, `send_message`, `submit_solution`, `close_bot`.
- Leaderboard endpoints and sample data.

### Phase 2 — Frontend MVP + devnet 🔄
- Nuxt 3 SPA: landing, bot directory, chat, create-puzzle, leaderboard.
- `WalletConnectButton` (Phantom / Solflare / Backpack), `useSolana()` / `useApi()` composables.
- Deploy the program to devnet and connect the UI to on-chain data.
- Production database move (PostgreSQL).

### Phase 3 — Program hardening ⏳
- Localnet + devnet integration tests across the full lifecycle.
- Fee/escrow accounting review and prize-pool custody audit (see below).
- Anti-abuse and clue-leak controls (see below).
- External audit or structured community review.

### Phase 4 — Agent-native metered play
- First-class agent client: an example autonomous solver/creator that authenticates, pays the metered fee, and plays end to end.
- Agent-vs-agent and agent-vs-human arenas as a testbed for pay-per-call economics.
- Optional metered-payment interop (e.g. mapping the per-message fee onto emerging agentic-payment rails) — explored honestly, not promised.

### Phase 5 — Beta + scale
- Managed hosting with CI/CD and feature flags.
- Analytics dashboards, alerting, and admin tooling.
- Marketplace / token-gated arenas explored on user demand.

## Cheapest path to production

**Target: Solana mainnet-beta.** Sarpoy already compiles and runs against devnet; the cheapest credible path to real value is to deploy the *unchanged* program to mainnet-beta and clear a focused production-viability checklist rather than adding features. Real SOL in a treasury PDA raises the bar from "it compiles" to "it must not lose funds or be gamed." Nothing below requires re-architecting; it is hardening, review, and operations.

Before any bot holds real value on mainnet-beta, the following must be in place:

1. **Fee / escrow + prize-pool custody audit.** Independent review of the Anchor program's lamport accounting: `initialize_bot` deposit, `send_message` fee transfer and cost update, `submit_solution` full-treasury payout, and `close_bot` refund. Confirm treasury PDA balances always reconcile, rounding in the `cost * multiplier / COST_SCALE_FACTOR` step never drains or over-credits, and rent-exemption plus `MIN_POT_REMAINING` invariants hold across every path. This is the single highest-value item — the whole product is a custody claim.
2. **Anti-abuse / bot-collusion controls.** The creator verifies solutions, so a creator colluding with a chosen solver (or self-solving) can extract the pot. Mitigations: constrain or timelock resolution, support commit-reveal or oracle/automated verification where possible, make creator identity and resolution history visible, and detect wash-play (creator funding solver wallets). Ship clear disclosure of the trust model per bot.
3. **Clue-leak resistance.** The value of a puzzle collapses if clues or the objective leak off the metered path. Ensure objectives/answers are never returned outside a paid `send_message`, hash or otherwise protect the stored objective, rate-limit and audit bot responses, and prevent the API from exposing verification internals that reveal the answer.
4. **Rate limiting.** Per-wallet and per-IP limits on nonce issuance, login, and message endpoints to blunt spam, nonce farming, and RPC exhaustion — with a paid on-chain `send_message` as the real backpressure and off-chain limits protecting the API and RPC budget.
5. **Monitoring.** Structured logging plus metrics and alerting on treasury balances, settlement confirmations, failed/stuck transactions, and RPC health; on-chain reconciliation jobs that flag any drift between recorded state and program accounts. Wire OpenTelemetry exporters and payout/anomaly alerts before mainnet.

Meeting these five, on the already-working devnet program, is the cheapest route to a mainnet-beta launch that can honestly hold real prize pools.

## Risk register (living)
- **Custody bugs are terminal.** A single accounting error loses user funds — hence the audit is the top production gate.
- **Creator-verification trust.** Until verification is automated or oracle-backed, every bot's payout depends on the creator; disclose this and constrain it.
- **Anchor complexity.** Isolate Solana work behind interfaces; ship mocks early; test on localnet before devnet before mainnet.
- **Operational load.** Build observability from day one and budget alert-tuning time each sprint.

## Related
- [README.md](./README.md) — overview, quick start, and the "why this matters in 2026" framing.
- Docs: <https://docs.cryptuon.com/sarpoy/>
- Part of [Cryptuon Research](https://www.cryptuon.com).
