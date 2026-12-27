<template>
  <div class="flex h-screen" :style="{ backgroundColor: isDark ? '#0f172a' : '#f8fafc' }">
    <!-- Sidebar -->
    <aside class="w-64 flex flex-col border-r" :style="sidebarStyle">
      <!-- Logo Section -->
      <div class="p-5 border-b" :style="{ borderColor: isDark ? '#334155' : '#e2e8f0' }">
        <div class="flex items-center gap-3">
          <div class="w-10 h-10 rounded-xl flex items-center justify-center" :style="{ background: 'linear-gradient(135deg, #10b981 0%, #059669 100%)' }">
            <svg class="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
            </svg>
          </div>
          <div>
            <h1 class="text-lg font-bold" :style="{ color: isDark ? '#f1f5f9' : '#0f172a' }">
              CricketLogic
            </h1>
            <p class="text-xs" :style="{ color: isDark ? '#94a3b8' : '#64748b' }">
              Analytics Dashboard
            </p>
          </div>
        </div>
      </div>

      <!-- Navigation -->
      <nav class="flex-1 p-4 space-y-1 overflow-y-auto">
        <RouterLink
          v-for="item in navItems"
          :key="item.path"
          :to="item.path"
          class="nav-link"
          :class="{ 'active': $route.path === item.path }"
        >
          <component :is="item.icon" class="w-5 h-5" />
          {{ item.label }}
        </RouterLink>
      </nav>

      <!-- Stats Section -->
      <div class="p-4 border-t" :style="{ borderColor: isDark ? '#334155' : '#e2e8f0' }">
        <h3 class="text-xs font-semibold uppercase tracking-wider mb-3" :style="{ color: isDark ? '#94a3b8' : '#64748b' }">
          Quick Stats
        </h3>
        <div class="space-y-2">
          <div class="stat-card">
            <div class="stat-value">{{ stats.totalMatches }}</div>
            <div class="stat-label">Total Matches</div>
          </div>
          <div class="stat-card">
            <div class="stat-value">{{ stats.totalPlayers }}</div>
            <div class="stat-label">Players</div>
          </div>
        </div>
      </div>
    </aside>

    <!-- Main Content -->
    <main class="flex-1 flex flex-col overflow-hidden">
      <!-- Top Header -->
      <header class="h-16 flex items-center justify-between px-6 border-b" :style="headerStyle">
        <div class="flex items-center gap-4">
          <h2 class="text-xl font-semibold" :style="{ color: isDark ? '#f1f5f9' : '#0f172a' }">
            {{ pageTitle }}
          </h2>
        </div>

        <div class="flex items-center gap-4">
          <GoogleAuthButton />

          <!-- Theme Toggle -->
          <button
            @click="toggleTheme"
            class="p-2.5 rounded-lg transition-all duration-200"
            :style="themeButtonStyle"
            :title="isDark ? 'Switch to light mode' : 'Switch to dark mode'"
          >
            <SunIcon v-if="isDark" class="w-5 h-5" style="color: #fbbf24" />
            <MoonIcon v-else class="w-5 h-5" style="color: #64748b" />
          </button>

          <!-- Connection Status -->
          <div
            class="flex items-center gap-2 px-3 py-1.5 rounded-full"
            :style="{ backgroundColor: isConnected ? (isDark ? '#022c22' : '#ecfdf5') : (isDark ? '#450a0a' : '#fef2f2') }"
          >
            <span class="relative flex h-2 w-2">
              <span
                v-if="isConnected"
                class="animate-ping absolute inline-flex h-full w-full rounded-full opacity-75"
                :style="{ backgroundColor: '#34d399' }"
              ></span>
              <span
                class="relative inline-flex rounded-full h-2 w-2"
                :style="{ backgroundColor: isConnected ? '#10b981' : '#ef4444' }"
              ></span>
            </span>
            <span
              class="text-xs font-medium"
              :style="{ color: isConnected ? (isDark ? '#6ee7b7' : '#047857') : (isDark ? '#fca5a5' : '#dc2626') }"
            >
              {{ isConnected ? 'Connected' : 'Disconnected' }}
            </span>
          </div>
        </div>
      </header>

      <!-- Page Content -->
      <div class="flex-1 overflow-auto p-6" :style="{ backgroundColor: isDark ? '#0f172a' : '#f8fafc' }">
        <div class="animate-in">
          <slot />
        </div>
        <footer class="mt-6 text-sm" :style="{ color: isDark ? '#cbd5e1' : '#475569' }">
          Data from <a class="underline" href="https://cricsheet.org/">Cricsheet</a>, used under the
          <a class="underline" href="https://opendatacommons.org/licenses/by/1.0/">Open Data Commons Attribution License</a>.
        </footer>
      </div>
    </main>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, markRaw } from 'vue'
import { useRoute } from 'vue-router'
import {
  ChartBarIcon,
  MagnifyingGlassIcon,
  ChatBubbleLeftRightIcon,
  TableCellsIcon,
  SunIcon,
  MoonIcon
} from '@heroicons/vue/24/outline'
import GoogleAuthButton from './GoogleAuthButton.vue'

const route = useRoute()
const isDark = ref(false)

import { useApi, useAutoHealthCheck } from '@/composables/useApi'
import { apiService } from '@/services/api'

const { isConnected } = useApi()
const { startHealthCheck } = useAutoHealthCheck()

const THEME_KEY = 'cricketlogic_theme'

const navItems = [
  { path: '/', label: 'Dashboard', icon: markRaw(ChartBarIcon) },
  { path: '/explorer', label: 'Data Explorer', icon: markRaw(MagnifyingGlassIcon) },
  { path: '/agents', label: 'AI Agents', icon: markRaw(ChatBubbleLeftRightIcon) },
  { path: '/views', label: 'Views Manager', icon: markRaw(TableCellsIcon) },
]

const stats = ref({
  totalMatches: '...',
  totalPlayers: '...'
})

// Computed styles for dynamic theming
const sidebarStyle = computed(() => ({
  backgroundColor: isDark.value ? '#1e293b' : '#ffffff',
  borderColor: isDark.value ? '#334155' : '#e2e8f0'
}))

const headerStyle = computed(() => ({
  backgroundColor: isDark.value ? '#1e293b' : '#ffffff',
  borderColor: isDark.value ? '#334155' : '#e2e8f0'
}))

const themeButtonStyle = computed(() => ({
  backgroundColor: isDark.value ? '#334155' : '#f1f5f9'
}))

const loadStats = async () => {
  try {
    const statsData = await apiService.getStats()
    stats.value.totalMatches = statsData.totalMatches?.toLocaleString() || 'N/A'
    stats.value.totalPlayers = statsData.totalPlayers?.toLocaleString() || 'N/A'
  } catch (error) {
    console.error('Failed to load stats:', error)
    stats.value.totalMatches = 'N/A'
    stats.value.totalPlayers = 'N/A'
  }
}

const pageTitle = computed(() => {
  const titles: Record<string, string> = {
    '/': 'Dashboard Overview',
    '/explorer': 'Data Explorer',
    '/agents': 'AI Agents',
    '/views': 'Views Manager'
  }
  return titles[route.path] || 'CricketLogic'
})

const toggleTheme = () => {
  isDark.value = !isDark.value
  document.documentElement.classList.toggle('dark', isDark.value)
  localStorage.setItem(THEME_KEY, isDark.value ? 'dark' : 'light')
}

onMounted(() => {
  // Check saved preference first, then system preference
  const saved = localStorage.getItem(THEME_KEY)
  if (saved) {
    isDark.value = saved === 'dark'
  } else {
    isDark.value = window.matchMedia('(prefers-color-scheme: dark)').matches
  }
  document.documentElement.classList.toggle('dark', isDark.value)

  // Start health check and load stats
  startHealthCheck()
  loadStats()
})
</script>
