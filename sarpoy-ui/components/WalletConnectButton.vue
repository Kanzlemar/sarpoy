<template>
  <div class="flex items-center gap-2 relative">
    <!-- Connected -->
    <template v-if="connected.value">
      <div class="flex items-center gap-2 px-3 py-2 bg-slate-800/80 rounded-lg">
        <div class="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
        <span class="text-sm text-slate-300">{{ walletAddress }}</span>
      </div>
      <span class="text-sm text-slate-400">{{ formattedBalance }} SOL</span>
      <button @click="disconnect" class="btn-secondary text-sm">
        Disconnect
      </button>
    </template>

    <!-- Not Connected -->
    <template v-else>
      <button
        @click="connect"
        class="btn-primary flex items-center gap-2"
        :disabled="connecting"
      >
        <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
            d="M13 10V3L4 14h7v7l9-11h-7z" />
        </svg>
        <span>{{ connecting ? 'Connecting...' : 'Connect Wallet' }}</span>
      </button>
    </template>

    <!-- Error Toast -->
    <div v-if="error" class="absolute bottom-4 right-4 px-4 py-2 bg-red-500/20 text-red-400 rounded-lg">
      {{ error }}
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'

const solana = useSolana()
const error = ref('')
const connecting = ref(false)

const connected = solana.connected

const walletAddress = computed(() => solana.formatAddress(solana.publicKey.value))
const formattedBalance = computed(() => solana.balance.value.toFixed(4))

const connect = async () => {
  if (connecting.value) return
  error.value = ''
  connecting.value = true
  try {
    const success = await solana.connect()
    if (!success) {
      error.value = 'Wallet not available in this environment'
    }
  } catch (e: any) {
    error.value = e?.message || 'Failed to connect wallet'
  } finally {
    connecting.value = false
  }
}

const disconnect = async () => {
  error.value = ''
  try {
    await solana.disconnect()
  } catch (e: any) {
    error.value = e?.message || 'Failed to disconnect wallet'
  }
}
</script>
