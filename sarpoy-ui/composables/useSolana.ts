import { computed, onMounted } from 'vue'
import { Connection, PublicKey, Transaction, SystemProgram } from '@solana/web3.js'

const DEMO_PUBLIC_KEY = '11111111111111111111111111111111'

export function useSolana() {
  const config = useRuntimeConfig()
  const connected = useState('solana-connected', () => false)
  const publicKeyString = useState<string | null>('solana-public-key', () => null)
  const balance = useState('solana-balance', () => 0)
  const autoConnectAttempted = useState('solana-auto-connect', () => false)

  const publicKey = computed<PublicKey | null>(() => {
    if (!publicKeyString.value) return null
    try {
      return new PublicKey(publicKeyString.value)
    } catch (e) {
      console.error('Invalid public key:', e)
      return null
    }
  })

  const isConnected = computed(() => connected.value && publicKey.value !== null)

  const formatAddress = (key: PublicKey | string | null) => {
    if (!key) return ''
    const keyStr = typeof key === 'string' ? key : key.toString()
    return `${keyStr.slice(0, 4)}...${keyStr.slice(-4)}`
  }

  const setPublicKey = (key: PublicKey | string | null) => {
    if (!key) {
      publicKeyString.value = null
      connected.value = false
      return
    }
    publicKeyString.value = typeof key === 'string' ? key : key.toString()
    connected.value = true
  }

  const hasPhantom = () =>
    typeof window !== 'undefined' && (window as any).solana && (window as any).solana.isPhantom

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

  const connect = async () => {
    if (typeof window === 'undefined') return false
    try {
      if (hasPhantom()) {
        const solana = (window as any).solana
        const response = await solana.connect()
        setPublicKey(response.publicKey ?? response?.publicKey?.toString?.() ?? null)
        await fetchBalance()
        return true
      }

      console.log('No wallet detected, using demo mode')
      setPublicKey(DEMO_PUBLIC_KEY)
      balance.value = 100
      return true
    } catch (e) {
      await disconnect()
      throw e
    }
  }

  const disconnect = async () => {
    if (typeof window !== 'undefined' && hasPhantom()) {
      const solana = (window as any).solana
      try {
        await solana.disconnect()
      } catch (e) {
        console.error('Disconnect error:', e)
      }
    }
    setPublicKey(null)
    balance.value = 0
  }

  const sendTransaction = async (transaction: Transaction) => {
    if (!publicKey.value) throw new Error('Not connected')

    if (typeof window !== 'undefined' && hasPhantom()) {
      const solana = (window as any).solana
      const connection = new Connection(config.public.solanaRpcUrl)
      const { blockhash, lastValidBlockHeight } = await connection.getLatestBlockhash()

      transaction.recentBlockhash = blockhash
      transaction.feePayer = publicKey.value

      const signed = await solana.signTransaction(transaction)
      const signature = await connection.sendRawTransaction(signed.serialize(), {
        skipPreflight: false
      })

      await connection.confirmTransaction({
        signature,
        blockhash,
        lastValidBlockHeight
      })

      return signature
    }

    throw new Error('No wallet available')
  }

  const transferSol = async (to: PublicKey, lamports: number) => {
    if (!publicKey.value) throw new Error('Not connected')

    const transaction = new Transaction().add(
      SystemProgram.transfer({
        fromPubkey: publicKey.value,
        toPubkey: to,
        lamports
      })
    )

    return sendTransaction(transaction)
  }

  if (process.client) {
    onMounted(async () => {
      if (autoConnectAttempted.value) return
      autoConnectAttempted.value = true
      if (!hasPhantom()) return

      try {
        const solana = (window as any).solana
        const response = await solana.connect({ onlyIfTrusted: true })
        if (response?.publicKey) {
          setPublicKey(response.publicKey)
          await fetchBalance()
        }
      } catch {
        // User has not previously approved the connection
      }
    })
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
