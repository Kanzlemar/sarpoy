import { ref, computed } from 'vue'
import { Connection, PublicKey, Transaction, SystemProgram } from '@solana/web3.js'

export function useSolana() {
  const config = useRuntimeConfig()
  const connected = ref(false)
  const publicKey = ref<PublicKey | null>(null)
  const balance = ref(0)

  const isConnected = computed(() => connected.value && publicKey.value !== null)

  const formatAddress = (key: PublicKey | string | null) => {
    if (!key) return ''
    const keyStr = typeof key === 'string' ? key : key.toString()
    return `${keyStr.slice(0, 4)}...${keyStr.slice(-4)}`
  }

  const connect = async () => {
    if ('solana' in window) {
      const solana = (window as any).solana
      if (solana?.isPhantom) {
        const response = await solana.connect()
        publicKey.value = new PublicKey(response.publicKey)
        connected.value = true
        await fetchBalance()
        return true
      }
    }
    return false
  }

  const disconnect = async () => {
    if ('solana' in window) {
      const solana = (window as any).solana
      if (solana?.isPhantom) {
        await solana.disconnect()
      }
    }
    connected.value = false
    publicKey.value = null
  }

  const fetchBalance = async () => {
    if (!publicKey.value) return
    try {
      const connection = new Connection(config.public.solanaRpcUrl)
      const lamports = await connection.getBalance(publicKey.value)
      balance.value = lamports / 1e9
    } catch (e) {
      console.error('Failed to fetch balance:', e)
    }
  }

  const sendTransaction = async (transaction: Transaction) => {
    if (!publicKey.value) throw new Error('Not connected')

    if ('solana' in window) {
      const solana = (window as any).solana
      if (solana?.isPhantom) {
        const { blockhash, lastValidBlockHeight } = await new Connection(
          config.public.solanaRpcUrl
        ).getLatestBlockhash()

        transaction.recentBlockhash = blockhash
        transaction.feePayer = publicKey.value

        const signed = await solana.signTransaction(transaction)
        const signature = await new Connection(config.public.solanaRpcUrl).sendRawTransaction(
          signed.serialize(),
          { skipPreflight: false }
        )

        await new Connection(config.public.solanaRpcUrl).confirmTransaction({
          signature,
          blockhash,
          lastValidBlockHeight
        })

        return signature
      }
    }

    throw new Error('No wallet available')
  }

  const transferSol = async (to: PublicKey, lamports: number) => {
    if (!publicKey.value) throw new Error('Not connected')

    const connection = new Connection(config.public.solanaRpcUrl)
    const transaction = new Transaction().add(
      SystemProgram.transfer({
        fromPubkey: publicKey.value,
        toPubkey: to,
        lamports
      })
    )

    return sendTransaction(transaction)
  }

  return {
    connected,
    publicKey,
    balance,
    isConnected,
    formatAddress,
    connect,
    disconnect,
    fetchBalance,
    sendTransaction,
    transferSol
  }
}
