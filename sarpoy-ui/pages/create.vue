<template>
  <div class="container mx-auto px-4 py-8 max-w-2xl">
    <h1 class="text-3xl font-bold mb-2">Create a Puzzle</h1>
    <p class="text-slate-400 mb-8">Set up a new puzzle with a locked prize pool</p>

    <form @submit.prevent="handleSubmit" class="space-y-6">
      <!-- Bot Name -->
      <div>
        <label class="block text-sm font-medium mb-2">Puzzle Name</label>
        <input
          v-model="form.name"
          type="text"
          placeholder="e.g., Mystery Number"
          class="input-field"
          required
        />
      </div>

      <!-- Description -->
      <div>
        <label class="block text-sm font-medium mb-2">Description</label>
        <textarea
          v-model="form.description"
          placeholder="Describe your puzzle without giving away the answer..."
          class="input-field h-24 resize-none"
          required
        ></textarea>
      </div>

      <!-- Objective -->
      <div>
        <label class="block text-sm font-medium mb-2">Secret Objective</label>
        <textarea
          v-model="form.objective"
          placeholder="The secret objective that solvers need to discover..."
          class="input-field h-24 resize-none"
          required
        ></textarea>
        <p class="text-xs text-slate-500 mt-1">
          💡 This is kept secret. Only visible to you until someone solves it.
        </p>
      </div>

      <!-- Initial Pot -->
      <div>
        <label class="block text-sm font-medium mb-2">Initial Prize Pool (SOL)</label>
        <input
          v-model.number="form.initialPot"
          type="number"
          min="0.1"
          step="0.1"
          class="input-field"
          required
        />
        <p class="text-xs text-slate-500 mt-1">
          Minimum 0.1 SOL. This will be locked in the treasury.
        </p>
      </div>

      <!-- Base Cost -->
      <div>
        <label class="block text-sm font-medium mb-2">Base Message Cost (SOL)</label>
        <input
          v-model.number="form.baseCost"
          type="number"
          min="0.001"
          step="0.001"
          class="input-field"
          required
        />
        <p class="text-xs text-slate-500 mt-1">
          How much each message costs. Suggested: 0.01 SOL
        </p>
      </div>

      <!-- Cost Multiplier -->
      <div>
        <label class="block text-sm font-medium mb-2">Cost Multiplier</label>
        <input
          v-model.number="form.costMultiplier"
          type="number"
          min="1000"
          max="5000"
          class="input-field"
          required
        />
        <p class="text-xs text-slate-500 mt-1">
          Price increases by this factor (1000 = 1.0 = no change, 1500 = 1.5x)
        </p>
      </div>

      <!-- Summary -->
      <div class="card bg-slate-900/50">
        <h3 class="font-bold mb-4">Summary</h3>
        <div class="space-y-2 text-sm">
          <div class="flex justify-between">
            <span class="text-slate-400">Initial Pot</span>
            <span class="font-semibold">{{ form.initialPot }} SOL</span>
          </div>
          <div class="flex justify-between">
            <span class="text-slate-400">Message Cost</span>
            <span>{{ form.baseCost }} SOL (base)</span>
          </div>
          <div class="flex justify-between">
            <span class="text-slate-400">Price Growth</span>
            <span>{{ (form.costMultiplier / 1000).toFixed(2) }}x per message</span>
          </div>
          <div class="border-t border-slate-800 pt-2 mt-2">
            <div class="flex justify-between">
              <span class="text-slate-400">Message 1</span>
              <span>{{ form.baseCost }} SOL</span>
            </div>
            <div class="flex justify-between">
              <span class="text-slate-400">Message 10</span>
              <span>{{ calculateCost(10) }} SOL</span>
            </div>
            <div class="flex justify-between">
              <span class="text-slate-400">Message 50</span>
              <span>{{ calculateCost(50) }} SOL</span>
            </div>
          </div>
        </div>
      </div>

      <!-- Submit -->
      <div class="flex items-center gap-4">
        <button
          type="submit"
          class="btn-primary flex-1"
          :disabled="submitting || !connected"
        >
          <span v-if="submitting">Creating...</span>
          <span v-else>Create Puzzle (Deploy on Solana)</span>
        </button>
      </div>

      <p v-if="!connected" class="text-center text-yellow-400 text-sm">
        ⚠️ Connect your wallet to create a puzzle
      </p>
    </form>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'

// State
const submitting = ref(false)
const form = ref({
  name: '',
  description: '',
  objective: '',
  initialPot: 0.5,
  baseCost: 0.01,
  costMultiplier: 1050
})

// Wallet
const solana = useSolana()
const connected = computed(() => solana.isConnected.value)

// Calculate cost after n messages
const calculateCost = (n: number) => {
  const cost = form.value.baseCost * Math.pow(form.value.costMultiplier / 1000, n - 1)
  return cost.toFixed(6)
}

// Submit
const handleSubmit = async () => {
  if (!solana.publicKey.value) return

  submitting.value = true
  try {
    // In production, this would:
    // 1. Create the on-chain accounts
    // 2. Transfer the initial pot to treasury
    // 3. Return the bot ID

    // For now, just log and show success
    console.log('Creating bot:', {
      ...form.value,
      creator: solana.publicKey.value.toString()
    })

    // Simulate API call
    await new Promise(resolve => setTimeout(resolve, 2000))

    // Navigate to the bot page (mock)
    navigateTo('/bots/1')
  } catch (e) {
    console.error('Failed to create bot:', e)
  } finally {
    submitting.value = false
  }
}

useHead({
  title: 'Create Puzzle - Sarpoy'
})
</script>
