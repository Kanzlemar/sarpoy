<template>
  <div class="container mx-auto px-4 py-16">
    <!-- Hero Section -->
    <div class="text-center mb-16">
      <h1 class="text-5xl md:text-7xl font-bold mb-6">
        <span class="gradient-text">Solve Puzzles.</span>
        <br />
        <span class="text-white">Win SOL.</span>
      </h1>
      <p class="text-xl text-slate-400 max-w-2xl mx-auto mb-8">
        Create and solve cryptographic puzzles on Solana. Each puzzle has a prize pool
        that goes to the first solver. Can you crack the code?
      </p>
      <div class="flex items-center justify-center gap-4">
        <NuxtLink to="/bots" class="btn-primary">
          Explore Puzzles
        </NuxtLink>
        <NuxtLink to="/create" class="btn-secondary">
          Create Puzzle
        </NuxtLink>
      </div>
    </div>

    <!-- Stats Section -->
    <div class="grid grid-cols-1 md:grid-cols-3 gap-6 mb-16">
      <div class="card text-center">
        <div class="text-4xl font-bold gradient-text mb-2">{{ stats.activeBots }}</div>
        <div class="text-slate-400">Active Puzzles</div>
      </div>
      <div class="card text-center">
        <div class="text-4xl font-bold gradient-text mb-2">{{ stats.totalVolume }}</div>
        <div class="text-slate-400">SOL Volume</div>
      </div>
      <div class="card text-center">
        <div class="text-4xl font-bold gradient-text mb-2">{{ stats.puzzlesSolved }}</div>
        <div class="text-slate-400">Puzzles Solved</div>
      </div>
    </div>

    <!-- Featured Bots -->
    <div class="mb-16">
      <div class="flex items-center justify-between mb-6">
        <h2 class="text-2xl font-bold">Featured Puzzles</h2>
        <NuxtLink to="/bots" class="text-solana-400 hover:text-solana-300">
          View All →
        </NuxtLink>
      </div>
      <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        <div v-for="bot in featuredBots" :key="bot.id" class="card group cursor-pointer">
          <div class="flex items-start justify-between mb-4">
            <div>
              <h3 class="text-lg font-bold group-hover:text-solana-400 transition-colors">
                {{ bot.name }}
              </h3>
              <p class="text-sm text-slate-400">{{ bot.creator.slice(0, 8) }}...</p>
            </div>
            <span v-if="bot.isSolved" class="px-2 py-1 bg-green-500/20 text-green-400 text-xs rounded-full">
              Solved
            </span>
            <span v-else class="px-2 py-1 bg-solana-500/20 text-solana-400 text-xs rounded-full">
              Active
            </span>
          </div>
          <p class="text-slate-300 text-sm mb-4 line-clamp-2">{{ bot.description }}</p>
          <div class="flex items-center justify-between">
            <div class="flex items-center gap-2">
              <span class="text-yellow-400">🏆</span>
              <span class="font-semibold">{{ bot.pot }} SOL</span>
            </div>
            <div class="text-sm text-slate-400">
              {{ bot.messageCount }} messages
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- How It Works -->
    <div>
      <h2 class="text-2xl font-bold text-center mb-8">How It Works</h2>
      <div class="grid grid-cols-1 md:grid-cols-3 gap-8">
        <div class="text-center">
          <div class="w-16 h-16 mx-auto mb-4 rounded-2xl bg-gradient-to-br from-solana-500/20 to-purple-500/20 flex items-center justify-center">
            <span class="text-2xl">1</span>
          </div>
          <h3 class="text-lg font-bold mb-2">Create a Puzzle</h3>
          <p class="text-slate-400">Set up a puzzle with a secret objective and lock up a SOL prize pool.</p>
        </div>
        <div class="text-center">
          <div class="w-16 h-16 mx-auto mb-4 rounded-2xl bg-gradient-to-br from-solana-500/20 to-purple-500/20 flex items-center justify-center">
            <span class="text-2xl">2</span>
          </div>
          <h3 class="text-lg font-bold mb-2">Chat to Solve</h3>
          <p class="text-slate-400">Chat with the puzzle bot. Each message costs SOL, and the price increases with each attempt.</p>
        </div>
        <div class="text-center">
          <div class="w-16 h-16 mx-auto mb-4 rounded-2xl bg-gradient-to-br from-solana-500/20 to-purple-500/20 flex items-center justify-center">
            <span class="text-2xl">3</span>
          </div>
          <h3 class="text-lg font-bold mb-2">Win the Prize</h3>
          <p class="text-slate-400">Figure out the secret objective and submit the correct solution to claim the prize.</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
// Homepage
const stats = ref({
  activeBots: 42,
  totalVolume: '1,234',
  puzzlesSolved: 567
})

const featuredBots = ref([
  {
    id: 1,
    name: 'Mystery Number',
    description: 'Guess the secret number between 1-1000',
    creator: '7nYhPEvPm4YxS3Rf4kVR8F7YvZ3X9m2',
    pot: 0.5,
    isSolved: false,
    messageCount: 23
  },
  {
    id: 2,
    name: 'Word Cipher',
    description: 'Decode the secret message hidden in the clues',
    creator: '8mZiJSwZx5B4Tf5gY9T2a8Wc1D6E7F',
    pot: 1.2,
    isSolved: false,
    messageCount: 45
  },
  {
    id: 3,
    name: 'Pattern Recognition',
    description: 'Find the pattern in the sequence',
    creator: '9oNqKTxAb6C5Ug6hZ0U3B9Xc2E8G4H',
    pot: 2.5,
    isSolved: true,
    messageCount: 89
  }
])

useHead({
  title: 'Sarpoy - Solana Puzzle Arena'
})
</script>
