<template>
  <div class="container mx-auto px-4 py-8">
    <h1 class="text-3xl font-bold mb-2">Leaderboard</h1>
    <p class="text-slate-400 mb-8">Top solvers and creators on Sarpoy</p>

    <div class="grid grid-cols-1 lg:grid-cols-2 gap-8">
      <!-- Top Solvers -->
      <div class="card">
        <h2 class="text-xl font-bold mb-4 flex items-center gap-2">
          🏆 Top Solvers
        </h2>
        <div class="space-y-3">
          <div
            v-for="(solver, i) in topSolvers"
            :key="solver.address"
            class="flex items-center gap-4 p-3 bg-slate-800/50 rounded-lg"
          >
            <div
              :class="i === 0 ? 'bg-yellow-500' : i === 1 ? 'bg-slate-400' : 'bg-orange-700'"
              class="w-8 h-8 rounded-full flex items-center justify-center font-bold"
            >
              {{ i + 1 }}
            </div>
            <div class="flex-1">
              <p class="font-mono text-sm">{{ formatAddress(solver.address) }}</p>
              <p class="text-xs text-slate-400">{{ solver.solvedCount }} puzzles solved</p>
            </div>
            <div class="text-right">
              <p class="font-bold text-yellow-400">{{ solver.totalWinnings }} SOL</p>
            </div>
          </div>
        </div>
      </div>

      <!-- Top Creators -->
      <div class="card">
        <h2 class="text-xl font-bold mb-4 flex items-center gap-2">
          🎨 Top Creators
        </h2>
        <div class="space-y-3">
          <div
            v-for="(creator, i) in topCreators"
            :key="creator.address"
            class="flex items-center gap-4 p-3 bg-slate-800/50 rounded-lg"
          >
            <div
              :class="i === 0 ? 'bg-yellow-500' : i === 1 ? 'bg-slate-400' : 'bg-orange-700'"
              class="w-8 h-8 rounded-full flex items-center justify-center font-bold"
            >
              {{ i + 1 }}
            </div>
            <div class="flex-1">
              <p class="font-mono text-sm">{{ formatAddress(creator.address) }}</p>
              <p class="text-xs text-slate-400">{{ creator.botCount }} puzzles created</p>
            </div>
            <div class="text-right">
              <p class="font-bold text-solana-400">{{ creator.totalVolume }} SOL volume</p>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Recent Solves -->
    <div class="card mt-8">
      <h2 class="text-xl font-bold mb-4 flex items-center gap-2">
        ⚡ Recent Solves
      </h2>
      <div class="space-y-3">
        <div
          v-for="solve in recentSolves"
          :key="solve.id"
          class="flex items-center gap-4 p-3 bg-slate-800/50 rounded-lg"
        >
          <div class="w-10 h-10 rounded-full bg-gradient-to-br from-green-500 to-emerald-500 flex items-center justify-center">
            ✓
          </div>
          <div class="flex-1">
            <p class="font-semibold">{{ solve.botName }}</p>
            <p class="text-xs text-slate-400">
              Solved by {{ formatAddress(solve.solver) }}
            </p>
          </div>
          <div class="text-right">
            <p class="font-bold text-yellow-400">+{{ solve.prize }} SOL</p>
            <p class="text-xs text-slate-400">{{ solve.timeAgo }}</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
// Top Solvers mock data
const topSolvers = ref([
  { address: '7nYhPEvPm4YxS3Rf4kVR8F7YvZ3X9m2', solvedCount: 42, totalWinnings: 15.5 },
  { address: '8mZiJSwZx5B4Tf5gY9T2a8Wc1D6E7F', solvedCount: 38, totalWinnings: 12.3 },
  { address: '9oNqKTxAb6C5Ug6hZ0U3B9Xc2E8G4H', solvedCount: 31, totalWinnings: 10.8 },
  { address: '1pQrS2d8mL7j4nV9t2w6xZ3yB5c7e', solvedCount: 25, totalWinnings: 8.2 },
  { address: '2qRtU9e5nA6k5oP8s3xV1w9zA4d6f', solvedCount: 22, totalWinnings: 7.5 }
])

// Top Creators mock data
const topCreators = ref([
  { address: '3sTuV0f7pB7l4qR6t2yW8xZ0c5e8g', botCount: 15, totalVolume: 45.2 },
  { address: '4vUwA1g8qC8i3kR7u3zX9c1f5h7j2l', botCount: 12, totalVolume: 38.9 },
  { address: '5wVxB2h9dD9j4kS6v2aW4b8x0z4n6p', botCount: 10, totalVolume: 32.1 },
  { address: '6xWyC3i0eE0kL7mP9s4bT6yA2d8f0h', botCount: 8, totalVolume: 25.6 },
  { address: '7yYzD4j1fF1nM8qR5t3cV7xA1b9e4i', botCount: 6, totalVolume: 18.3 }
])

// Recent Solves mock data
const recentSolves = ref([
  { id: 1, botName: 'Pattern Recognition', solver: '7nYhPEvPm4YxS3Rf4kVR8F7YvZ3X9m2', prize: 2.5, timeAgo: '2 hours ago' },
  { id: 2, botName: 'Binary Puzzle', solver: '8mZiJSwZx5B4Tf5gY9T2a8Wc1D6E7F', prize: 1.5, timeAgo: '5 hours ago' },
  { id: 3, botName: 'Prime Finder', solver: '9oNqKTxAb6C5Ug6hZ0U3B9Xc2E8G4H', prize: 0.8, timeAgo: '1 day ago' },
  { id: 4, botName: 'Word Cipher', solver: '1pQrS2d8mL7j4nV9t2w6xZ3yB5c7e', prize: 1.2, timeAgo: '2 days ago' },
  { id: 5, botName: 'Mystery Number', solver: '2qRtU9e5nA6k5oP8s3xV1w9zA4d6f', prize: 0.5, timeAgo: '3 days ago' }
])

const formatAddress = (address: string) => {
  return `${address.slice(0, 6)}...${address.slice(-4)}`
}

useHead({
  title: 'Leaderboard - Sarpoy'
})
</script>
