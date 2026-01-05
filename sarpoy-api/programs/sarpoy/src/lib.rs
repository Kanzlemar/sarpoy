use anchor_lang::prelude::*;

// Program ID: sarpoy11111111111111111111111111111
pub static ID: Pubkey = Pubkey::new_from_array([
    115, 97, 114, 112, 111, 121, 49, 49, 49, 49, 49, 49, 49, 49, 49, 49,
    49, 49, 49, 49, 49, 49, 49, 49, 49, 49, 49, 49, 49, 49, 49, 49,
]);

// Constants
const BOT_SEED: &[u8] = b"bot";
const TREASURY_SEED: &[u8] = b"treasury";
const COST_SCALE_FACTOR: u64 = 1000; // 1.0 = 1000
const MIN_INITIAL_POT: u64 = 100_000_000; // 0.1 SOL in lamports
const MIN_POT_REMAINING: u64 = 10_000_000; // 0.01 SOL

#[program]
pub mod sarpoy {
    use super::*;

    /// Initialize a new bot with treasury
    /// The creator deposits initial_pot lamports into the bot's treasury
    pub fn initialize_bot(
        ctx: Context<InitializeBot>,
        bot_id: u64,
        name: String,
        description: String,
        objective: String,
        initial_pot: u64,
        base_cost: u64,
        cost_multiplier: u64,
    ) -> Result<()> {
        require!(initial_pot >= MIN_INITIAL_POT, ErrorCode::InsufficientPayment);
        require!(base_cost > 0, ErrorCode::InvalidCostCalculation);
        require!(cost_multiplier <= 5000, ErrorCode::CostMultiplierTooHigh);

        let bot = &mut ctx.accounts.bot;
        let clock = Clock::get()?;

        // Initialize bot account
        bot.bot_id = bot_id;
        bot.creator = ctx.accounts.creator.key();
        bot.name = name;
        bot.description = description;
        bot.objective = objective;
        bot.initial_pot = initial_pot;
        bot.current_pot = initial_pot;
        bot.message_count = 0;
        bot.current_cost = base_cost;
        bot.base_cost = base_cost;
        bot.cost_multiplier = cost_multiplier;
        bot.min_pot_for_close = 0;
        bot.is_solved = false;
        bot.is_closed = false;
        bot.winner = None;
        bot.created_at = clock.unix_timestamp;
        bot.solved_at = None;
        bot.bump = ctx.bumps.bot;

        // Transfer initial pot to treasury
        anchor_lang::system_program::transfer(
            CpiContext::new(
                ctx.accounts.system_program.to_account_info(),
                anchor_lang::system_program::Transfer {
                    from: ctx.accounts.creator.to_account_info(),
                    to: ctx.accounts.treasury.to_account_info(),
                },
            ),
            initial_pot,
        )?;

        msg!("Bot {} initialized with pot: {} lamports", bot_id, initial_pot);
        Ok(())
    }

    /// Send a message to a bot (pays the current cost)
    /// The solver pays the current message cost, which goes to the treasury
    pub fn send_message(ctx: Context<SendMessage>, bot_id: u64) -> Result<()> {
        let bot = &mut ctx.accounts.bot;
        let solver = &ctx.accounts.solver;
        let treasury = &ctx.accounts.treasury;

        require!(!bot.is_solved, ErrorCode::BotAlreadySolved);
        require!(!bot.is_closed, ErrorCode::BotIsClosed);

        let required_payment = bot.current_cost;

        // Transfer SOL from solver to treasury
        anchor_lang::system_program::transfer(
            CpiContext::new(
                ctx.accounts.system_program.to_account_info(),
                anchor_lang::system_program::Transfer {
                    from: solver.to_account_info(),
                    to: treasury.to_account_info(),
                },
            ),
            required_payment,
        )?;

        // Update bot state
        bot.current_pot += required_payment;
        bot.message_count += 1;

        // Calculate new cost: cost * multiplier / scale
        let new_cost = (bot.current_cost as u128 * bot.cost_multiplier as u128 / COST_SCALE_FACTOR as u128) as u64;
        bot.current_cost = new_cost;

        msg!("Message {} sent. Cost: {} lamports. New pot: {}", bot.message_count, required_payment, bot.current_pot);
        Ok(())
    }

    /// Submit a solution (creator verifies and releases funds)
    /// The creator marks the solution as correct, transferring the pot to the winner
    pub fn submit_solution(ctx: Context<SubmitSolution>, bot_id: u64, is_correct: bool) -> Result<()> {
        let bot = &mut ctx.accounts.bot;
        let solver = &ctx.accounts.solver;
        let creator = &ctx.accounts.creator;
        let treasury = &ctx.accounts.treasury;
        let clock = Clock::get()?;

        require!(bot.creator == creator.key(), ErrorCode::UnauthorizedCreator);
        require!(!bot.is_solved, ErrorCode::BotAlreadySolved);

        if is_correct {
            // Mark bot as solved
            bot.is_solved = true;
            bot.solved_at = Some(clock.unix_timestamp);
            bot.winner = Some(solver.key());

            // Get treasury balance and transfer to winner
            let treasury_lamports = treasury.get_lamports();
            let bot_seeds: &[&[u8]] = &[
                BOT_SEED,
                &bot_id.to_le_bytes(),
                &[bot.bump],
            ];

            anchor_lang::system_program::transfer(
                CpiContext::new_with_signer(
                    ctx.accounts.system_program.to_account_info(),
                    anchor_lang::system_program::Transfer {
                        from: treasury.to_account_info(),
                        to: solver.to_account_info(),
                    },
                    &[bot_seeds],
                ),
                treasury_lamports,
            )?;

            bot.current_pot = 0;
            msg!("Solution accepted! Winner: {} received {} lamports", solver.key(), treasury_lamports);
        }

        Ok(())
    }

    /// Close a bot and refund remaining (if unsolved and pot is minimal)
    /// Creator can close an unsolved bot if the pot has been depleted
    pub fn close_bot(ctx: Context<CloseBot>, bot_id: u64) -> Result<()> {
        let bot = &mut ctx.accounts.bot;
        let creator = &ctx.accounts.creator;
        let treasury = &ctx.accounts.treasury;

        require!(bot.creator == creator.key(), ErrorCode::UnauthorizedCreator);
        require!(!bot.is_closed, ErrorCode::BotIsClosed);

        let remaining_balance = treasury.get_lamports();

        // If unsolved, only allow closing if pot is minimal
        if !bot.is_solved {
            require!(remaining_balance <= MIN_POT_REMAINING, ErrorCode::CannotCloseWithFunds);
        }

        // Transfer remaining to creator
        if remaining_balance > 0 {
            let bot_seeds: &[&[u8]] = &[
                BOT_SEED,
                &bot_id.to_le_bytes(),
                &[bot.bump],
            ];

            anchor_lang::system_program::transfer(
                CpiContext::new_with_signer(
                    ctx.accounts.system_program.to_account_info(),
                    anchor_lang::system_program::Transfer {
                        from: treasury.to_account_info(),
                        to: ctx.accounts.refund_to.to_account_info(),
                    },
                    &[bot_seeds],
                ),
                remaining_balance,
            )?;
        }

        bot.is_closed = true;
        msg!("Bot {} closed. Refunded {} lamports", bot_id, remaining_balance);
        Ok(())
    }
}

// Error codes
#[error_code]
pub enum ErrorCode {
    #[msg("Bot has already been solved")]
    BotAlreadySolved,
    #[msg("Bot is closed and cannot accept new messages")]
    BotIsClosed,
    #[msg("Insufficient payment for message")]
    InsufficientPayment,
    #[msg("Invalid cost calculation")]
    InvalidCostCalculation,
    #[msg("Only the bot creator can perform this action")]
    UnauthorizedCreator,
    #[msg("Cannot close bot - prize pool still has funds")]
    CannotCloseWithFunds,
    #[msg("Cost multiplier exceeds maximum allowed")]
    CostMultiplierTooHigh,
}

// Account structures
#[derive(Accounts)]
#[instruction(bot_id: u64)]
pub struct InitializeBot<'info> {
    #[account(init, payer = creator, space = Bot::MAX_SIZE, seeds = [BOT_SEED, &bot_id.to_le_bytes()], bump)]
    pub bot: Account<'info, Bot>,
    #[account(init, payer = creator, space = 8, seeds = [TREASURY_SEED, &bot_id.to_le_bytes()], bump)]
    /// CHECK: Treasury PDA for holding SOL
    pub treasury: UncheckedAccount<'info>,
    #[account(mut)]
    pub creator: Signer<'info>,
    pub system_program: Program<'info, System>,
    pub rent: Sysvar<'info, Rent>,
}

#[derive(Accounts)]
#[instruction(bot_id: u64)]
pub struct SendMessage<'info> {
    #[account(mut, seeds = [BOT_SEED, &bot_id.to_le_bytes()], bump = bot.bump)]
    pub bot: Account<'info, Bot>,
    #[account(mut, seeds = [TREASURY_SEED, &bot_id.to_le_bytes()], bump)]
    /// CHECK: Treasury PDA
    pub treasury: UncheckedAccount<'info>,
    #[account(mut)]
    pub solver: Signer<'info>,
    pub system_program: Program<'info, System>,
}

#[derive(Accounts)]
#[instruction(bot_id: u64)]
pub struct SubmitSolution<'info> {
    #[account(mut, seeds = [BOT_SEED, &bot_id.to_le_bytes()], bump = bot.bump)]
    pub bot: Account<'info, Bot>,
    #[account(mut, seeds = [TREASURY_SEED, &bot_id.to_le_bytes()], bump)]
    /// CHECK: Treasury PDA
    pub treasury: UncheckedAccount<'info>,
    /// CHECK: Winner receives the pot
    pub solver: UncheckedAccount<'info>,
    pub creator: Signer<'info>,
    pub system_program: Program<'info, System>,
}

#[derive(Accounts)]
#[instruction(bot_id: u64)]
pub struct CloseBot<'info> {
    #[account(mut, seeds = [BOT_SEED, &bot_id.to_le_bytes()], bump = bot.bump)]
    pub bot: Account<'info, Bot>,
    #[account(mut, seeds = [TREASURY_SEED, &bot_id.to_le_bytes()], bump)]
    /// CHECK: Treasury PDA
    pub treasury: UncheckedAccount<'info>,
    #[account(mut)]
    pub creator: Signer<'info>,
    /// CHECK: Creator receives refund
    pub refund_to: UncheckedAccount<'info>,
    pub system_program: Program<'info, System>,
}

#[account]
pub struct Bot {
    pub bot_id: u64,
    pub creator: Pubkey,
    pub name: String,
    pub description: String,
    pub objective: String,
    pub initial_pot: u64,
    pub current_pot: u64,
    pub message_count: u32,
    pub current_cost: u64,
    pub base_cost: u64,
    pub cost_multiplier: u64,
    pub min_pot_for_close: u64,
    pub is_solved: bool,
    pub is_closed: bool,
    pub winner: Option<Pubkey>,
    pub created_at: i64,
    pub solved_at: Option<i64>,
    pub bump: u8,
}

impl Bot {
    pub const MAX_SIZE: usize = 8 + 32 + 64 + 1024 + 2048 + 8 + 8 + 4 + 8 + 8 + 8 + 8 + 1 + 1 + 33 + 8 + 9 + 1 + 64;
}
