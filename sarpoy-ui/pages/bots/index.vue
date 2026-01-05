<template>
  <div class="container mx-auto px-4 py-8">
    <!-- Header -->
    <div class="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-8">
      <div>
        <h1 class="text-3xl font-bold mb-2">Explore Puzzles</h1>
        <p class="text-slate-400">Find and solve puzzles to win SOL prizes</p>
      </div>

      <!-- Filters -->
      <div class="flex items-center gap-4">
        <div class="relative">
          <input
            v-model="search"
            type="text"
            placeholder="Search puzzles..."
            class="input-field pl-10 w-64"
            @input="debouncedSearch"
          />
          <svg class="w-5 h-5 absolute left-3 top-1/2 -translate-y-1/2 text-slate-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
          </svg>
        </div>

        <select v-model="sortBy" class="input-field w-40">
          <option value="newest">Newest</option>
          <option value="pot-size">Pot Size</option>
          <option value="popularity">Most Active</option>
        </select>
      </div>
    </div>

    <!-- Loading State -->
    <div v-if="loading" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
      <div v-for="i in 6" :key="i" class="card animate-pulse">
        <div class="h-6 bg-slate-800 rounded w-1/2 mb-4"></div>
        <div class="h-4 bg-slate-800 rounded w-full mb-2"></div>
        <div class="h-4 bg-slate-800 rounded w-2/3 mb-4"></div>
        <div class="flex justify-between">
          <div class="h-4 bg-slate-800 rounded w-20"></div>
          <div class="h-4 bg-slate-800 rounded w-16"></div>
        </div>
      </div>
    </div>

    <!-- Empty State -->
    <div v-else-if="bots.length === 0" class="text-center py-16">
      <div class="text-6xl mb-4">🧩</div>
      <h2 class="text-2xl font-bold mb-2">No puzzles found</h2>
      <p class="text-slate-400 mb-6">Be the first to create a puzzle!</p>
      <NuxtLink to="/create" class="btn-primary">
        Create Puzzle
      </NuxtLink>
    </div>

    <!-- Bot Grid -->
    <div v-else class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
      <NuxtLink
        v-for="bot in bots"
        :key="bot.id"
        :to="`/bots/${bot.id}`"
        class="card group hover:border-solana-500/30"
      >
        <div class="flex items-start justify-between mb-3">
          <h3 class="text-lg font-bold group-hover:text-solana-400 transition-colors">
            {{ bot.name }}
          </h3>
          <span
            :class="bot.isSolved
              ? 'bg-green-500/20 text-green-400'
              : 'bg-solana-500/20 text-solana-400'"
            class="px-2 py-1 text-xs rounded-full"
          >
            {{ bot.isSolved ? 'Solved' : 'Active' }}
          </span>
        </div>

        <p class="text-slate-400 text-sm mb-4 line-clamp-2">{{ bot.description }}</p>

        <div class="flex items-center justify-between text-sm">
          <div class="flex items-center gap-1">
            <span class="text-yellow-400">🏆</span>
            <span class="font-semibold">{{ bot.pot }} SOL</span>
          </div>
          <div class="text-slate-400">
            {{ bot.messageCount }} messages
          </div>
        </div>

        <div class="mt-3 pt-3 border-t border-slate-800 flex items-center justify-between text-xs text-slate-500">
          <span>{{ formatDate(bot.createdAt) }}</span>
          <span>{{ bot.creator.slice(0, 8) }}...</span>
        </div>
      </NuxtLink>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'

// Types
interface Bot {
  id: number
  name: string
  description: string
  creator: string
  pot: number
  messageCount: number
  createdAt: string
  isSolved: boolean
}

// State
const search = ref('')
const sortBy = ref('newest')
const loading = ref(true)
const bots = ref<Bot[]>([])

// API
const api = useApi()

// Methods
const formatDate = (dateStr: string) => {
  return new Date(dateStr).toLocaleDateString('en-US', {
    month: 'short',
    day: 'numeric'
  })
}

const fetchBots = async () => {
  loading.value = true
  try {
    bots.value = await api.fetchBots({
      search: search.value,
      showSolved: true
    })
  } catch (e) {
    console.error('Failed to fetch bots:', e)
    // Use mock data for demo
    bots.value = getMockBots()
  } finally {
    loading.value = false
  }
}

// Debounced search
let searchTimeout: any = null
const debouncedSearch = () => {
  clearTimeout(searchTimeout)
  searchTimeout = setTimeout(fetchBots, 300)
}

// Mock data for demo
const getMockBots = (): Bot[] => [
  {
    id: 1,
    name: 'Mystery Number',
    description: 'Guess the secret number between 1-1000. Each guess costs SOL!',
    creator: '7nYhPEvPm4YxS3Rf4kVR8F7YvZ3X9m2',
    pot: 0.5,
    messageCount: 23,
    createdAt: new Date().toISOString(),
    isSolved: false
  },
  {
    id: 2,
    name: 'Word Cipher',
    description: 'Decode the secret message hidden in my clues. Can you break the cipher?',
    creator: '8mZiJSwZx5B4Tf5gY9T2a8Wc1D6E7F',
    pot: 1.2,
    messageCount: 45,
    createdAt: new Date(Date.now() - 86400000).toISOString(),
    isSolved: false
  },
  {
    id: 3,
    name: 'Pattern Recognition',
    description: 'Find the pattern in the sequence: 2, 4, 8, 16, ?',
    creator: '9oNqKTxAb6C5Ug6hZ0U3B9Xc2E8G4H',
    pot: 2.5,
    messageCount: 89,
    createdAt: new Date(Date.now() - 172800000).toISOString(),
    isSolved: true
  },
  {
    id: 4,
    name: 'Prime Finder',
    description: 'Find the 10th prime number. Hints available at a cost!',
    creator: '1pQrS2d8mL7j4nV9t2w6xZ3yB5c7e',
    pot: 0.8,
    messageCount: 12,
    createdAt: new Date(Date.now() - 259200000).toISOString(),
    isSolved: false
  },
  {
    id: 5,
    name: 'Riddle Me This',
    description: 'I speak without a mouth and hear without ears. What am I?',
    creator: '2qRtU9e5nA6k5oP8s3xV1w9zA4d6f',
    pot: 0.3,
    messageCount: 156,
    createdAt: new Date(Date.now() - 345600000).toISOString(),
    isSolved: false
  },
  {
    id: 6,
    name: 'Binary Puzzle',
    description: 'Solve the binary puzzle to reveal the hidden message.',
    creator: '3sTuV0f7pB7l4qR6t2yW8xZ0c5e8g',
    pot: 1.5,
    messageCount: 67,
    createdAt: new Date(Date.now() - 432000000).toISOString(),
    isSolved: true
  }
]

// Fetch on load
fetchBots()

useHead({
  title: 'Explore Puzzles - Sarpoy'
})
</script>
