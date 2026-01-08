<template>
  <div class="container mx-auto px-4 py-8">
    <h1 class="text-3xl font-bold mb-2">Leaderboard</h1>
    <p class="text-slate-400 mb-8">Top solvers and creators on Sarpoy</p>

    <!-- Loading State -->
    <div v-if="loading" class="grid grid-cols-1 lg:grid-cols-2 gap-8">
      <div v-for="i in 2" :key="i" class="card animate-pulse">
        <div class="h-6 bg-slate-800 rounded w-1/3 mb-4"></div>
        <div class="space-y-3">
          <div v-for="j in 5" :key="j" class="h-16 bg-slate-800 rounded"></div>
        </div>
      </div>
    </div>

    <!-- Empty State (no leaderboard data yet) -->
    <div v-else-if="topSolvers.length === 0 && topCreators.length === 0" class="text-center py-16">
      <div class="text-6xl mb-4">🏆</div>
      <h2 class="text-2xl font-bold mb-2">No leaderboard data yet</h2>
      <p class="text-slate-400 mb-6">Be the first to solve a puzzle and claim your spot!</p>
      <NuxtLink to="/bots" class="btn-primary">
        Explore Puzzles
      </NuxtLink>
    </div>

    <!-- Data -->
    <div v-else class="grid grid-cols-1 lg:grid-cols-2 gap-8">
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
    <div v-if="recentSolves.length > 0" class="card mt-8">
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
const api = useApi()

const topSolvers = ref<any[]>([])
const topCreators = ref<any[]>([])
const recentSolves = ref<any[]>([])
const loading = ref(true)

const formatAddress = (address: string) => {
  return `${address.slice(0, 6)}...${address.slice(-4)}`
}

const fetchData = async () => {
  try {
    const [solvers, creators, recent] = await Promise.all([
      api.fetchLeaderboard('solvers'),
      api.fetchLeaderboard('creators'),
      api.fetchRecentSolves()
    ])

    topSolvers.value = solvers.map((s: any) => ({
      address: s.address,
      solvedCount: s.solved || 0,
      totalWinnings: s.earnings
    }))

    topCreators.value = creators.map((c: any) => ({
      address: c.address,
      botCount: 0, // API doesn't return this yet
      totalVolume: c.earnings
    }))

    recentSolves.value = recent
  } catch (e) {
    console.error('Failed to fetch leaderboard data:', e)
    // Leave arrays empty - user will see empty state
  } finally {
    loading.value = false
  }
}

fetchData()

useHead({
  title: 'Leaderboard - Sarpoy'
})
</script>
