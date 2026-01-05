<template>
  <div class="min-h-screen flex flex-col">
    <!-- Header -->
    <header class="glass sticky top-0 z-50">
      <nav class="container mx-auto px-4 py-4 flex items-center justify-between">
        <!-- Logo -->
        <NuxtLink to="/" class="flex items-center gap-2">
          <div class="w-10 h-10 rounded-xl bg-gradient-to-br from-solana-500 to-purple-500 flex items-center justify-center">
            <span class="text-xl font-bold">S</span>
          </div>
          <span class="text-xl font-bold gradient-text">Sarpoy</span>
        </NuxtLink>

        <!-- Navigation -->
        <div class="hidden md:flex items-center gap-6">
          <NuxtLink to="/bots" class="text-slate-300 hover:text-white transition-colors">
            Explore Bots
          </NuxtLink>
          <NuxtLink to="/leaderboard" class="text-slate-300 hover:text-white transition-colors">
            Leaderboard
          </NuxtLink>
          <NuxtLink to="/create" class="text-slate-300 hover:text-white transition-colors">
            Create Bot
          </NuxtLink>
        </div>

        <!-- Wallet Connection -->
        <WalletConnectButton />
      </nav>
    </header>

    <!-- Main Content -->
    <main class="flex-1">
      <slot />
    </main>

    <!-- Footer -->
    <footer class="glass mt-auto py-8">
      <div class="container mx-auto px-4 text-center text-slate-400">
        <p>Built on Solana</p>
        <p class="text-sm mt-2">Sarpoy - Puzzle Arena</p>
      </div>
    </footer>
  </div>
</template>

<script setup lang="ts">
// Layout setup
</script>
