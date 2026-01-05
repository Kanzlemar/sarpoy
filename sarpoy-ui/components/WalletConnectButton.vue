<template>
  <div class="flex items-center gap-2">
    <!-- Connected -->
    <template v-if="connected">
      <div class="flex items-center gap-2 px-3 py-2 bg-slate-800/80 rounded-lg">
        <div class="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
        <span class="text-sm text-slate-300">{{ formatAddress(publicKey) }}</span>
      </div>
      <span class="text-sm text-slate-400">{{ balance }} SOL</span>
      <button @click="disconnect" class="btn-secondary text-sm">
        Disconnect
      </button>
    </template>

    <!-- Not Connected -->
    <template v-else>
      <button @click="connect" class="btn-primary flex items-center gap-2">
        <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2"
            d="M13 10V3L4 14h7v7l9-11h-7z" />
        </svg>
        Connect Wallet
      </button>
    </template>

    <!-- Error Toast -->
    <div v-if="error" class="absolute bottom-4 right-4 px-4 py-2 bg-red-500/20 text-red-400 rounded-lg">
      {{ error }}
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { Connection, PublicKey, Transaction } from '@solana/web3.js'

const config = useRuntimeConfig()

const connected = ref(false)
const publicKey = ref<PublicKey | null>(null)
const balance = ref('0.00')
const error = ref('')
const wallet = ref<any>(null)

const formatAddress = (key: PublicKey | null) => {
  if (!key) return ''
  const keyStr = key.toString()
  return `${keyStr.slice(0, 4)}...${keyStr.slice(-4)}`
}

const fetchBalance = async () => {
  if (!publicKey.value) return
  try {
    const connection = new Connection(config.public.solanaRpcUrl)
    const balanceLamports = await connection.getBalance(publicKey.value)
    balance.value = (balanceLamports / 1e9).toFixed(4)
  } catch (e) {
    console.error('Failed to fetch balance:', e)
  }
}

const connect = async () => {
  error.value = ''
  try {
    // Check if Phantom is available
    if ('solana' in window) {
      const solana = (window as any).solana
      if (solana && solana.isPhantom) {
        const response = await solana.connect()
        publicKey.value = new PublicKey(response.publicKey)
        connected.value = true
        await fetchBalance()
        return
      }
    }

    // Fallback: use a demo mode (for development)
    console.log('No wallet detected, using demo mode')
    publicKey.value = new PublicKey('11111111111111111111111111111111')
    connected.value = true
    balance.value = '100.00'
  } catch (e: any) {
    error.value = e.message || 'Failed to connect wallet'
  }
}

const disconnect = () => {
  try {
    if ('solana' in window) {
      const solana = (window as any).solana
      if (solana && solana.isPhantom) {
        solana.disconnect()
      }
    }
  } catch (e) {
    console.error('Disconnect error:', e)
  }
  connected.value = false
  publicKey.value = null
  balance.value = '0.00'
}

// Check for existing connection on mount
onMounted(async () => {
  if ('solana' in window) {
    const solana = (window as any).solana
    if (solana && solana.isPhantom) {
      try {
        const response = await solana.connect({ onlyIfTrusted: true })
        publicKey.value = new PublicKey(response.publicKey)
        connected.value = true
        await fetchBalance()
      } catch (e) {
        // User hasn't authorized before
      }
    }
  }
})

// Expose for parent components
defineExpose({
  connected,
  publicKey,
  connect,
  disconnect
})
</script>
