<template>
  <div class="flex h-screen">
    <!-- Sidebar -->
    <aside class="w-64 bg-surface-100 dark:bg-surface-800 border-r border-surface-300 dark:border-surface-600">
      <div class="p-4">
        <h1 class="text-2xl font-bold text-primary-600 dark:text-primary-400">
          CricketLogic
        </h1>
        <p class="text-sm text-surface-600 dark:text-surface-400 mt-1">
          Cricket Analytics Dashboard
        </p>
      </div>

      <nav class="mt-6">
        <ul class="space-y-1 px-4">
          <li>
            <RouterLink
              to="/"
              class="flex items-center px-4 py-2 text-sm font-medium rounded-md hover:bg-surface-200 dark:hover:bg-surface-700 transition-colors"
              :class="{ 'bg-primary-100 text-primary-700 dark:bg-primary-900 dark:text-primary-300': $route.path === '/' }"
            >
              <ChartBarIcon class="w-5 h-5 mr-3" />
              Dashboard
            </RouterLink>
          </li>
          <li>
            <RouterLink
              to="/explorer"
              class="flex items-center px-4 py-2 text-sm font-medium rounded-md hover:bg-surface-200 dark:hover:bg-surface-700 transition-colors"
              :class="{ 'bg-primary-100 text-primary-700 dark:bg-primary-900 dark:text-primary-300': $route.path === '/explorer' }"
            >
              <MagnifyingGlassIcon class="w-5 h-5 mr-3" />
              Data Explorer
            </RouterLink>
          </li>
          <li>
            <RouterLink
              to="/agents"
              class="flex items-center px-4 py-2 text-sm font-medium rounded-md hover:bg-surface-200 dark:hover:bg-surface-700 transition-colors"
              :class="{ 'bg-primary-100 text-primary-700 dark:bg-primary-900 dark:text-primary-300': $route.path === '/agents' }"
            >
              <ChatBubbleLeftRightIcon class="w-5 h-5 mr-3" />
              AI Agents
            </RouterLink>
          </li>
          <li>
            <RouterLink
              to="/views"
              class="flex items-center px-4 py-2 text-sm font-medium rounded-md hover:bg-surface-200 dark:hover:bg-surface-700 transition-colors"
              :class="{ 'bg-primary-100 text-primary-700 dark:bg-primary-900 dark:text-primary-300': $route.path === '/views' }"
            >
              <TableCellsIcon class="w-5 h-5 mr-3" />
              Views Manager
            </RouterLink>
          </li>
        </ul>
      </nav>

      <!-- Stats Section -->
      <div class="mt-8 px-4">
        <h3 class="text-xs font-semibold text-surface-500 uppercase tracking-wider">
          Quick Stats
        </h3>
        <div class="mt-3 space-y-2">
          <div class="bg-surface-200 dark:bg-surface-700 rounded-lg p-3">
            <div class="text-lg font-semibold text-surface-900 dark:text-surface-100">
              {{ stats.totalMatches }}
            </div>
            <div class="text-xs text-surface-600 dark:text-surface-400">
              Total Matches
            </div>
          </div>
          <div class="bg-surface-200 dark:bg-surface-700 rounded-lg p-3">
            <div class="text-lg font-semibold text-surface-900 dark:text-surface-100">
              {{ stats.totalPlayers }}
            </div>
            <div class="text-xs text-surface-600 dark:text-surface-400">
              Players
            </div>
          </div>
        </div>
      </div>
    </aside>

    <!-- Main Content -->
    <main class="flex-1 overflow-auto">
      <!-- Top Header -->
      <header class="bg-white dark:bg-surface-800 border-b border-surface-200 dark:border-surface-700 px-6 py-4">
        <div class="flex items-center justify-between">
          <div class="flex items-center space-x-4">
            <h2 class="text-xl font-semibold text-surface-900 dark:text-surface-100">
              {{ pageTitle }}
            </h2>
          </div>

          <div class="flex items-center space-x-4">
            <GoogleAuthButton />

            <button
              @click="toggleTheme"
              class="p-2 rounded-md hover:bg-surface-100 dark:hover:bg-surface-700 transition-colors"
            >
              <SunIcon v-if="isDark" class="w-5 h-5" />
              <MoonIcon v-else class="w-5 h-5" />
            </button>

            <div class="flex items-center space-x-2">
              <div :class="isConnected ? 'bg-success-500' : 'bg-error-500'" class="w-2 h-2 rounded-full"></div>
              <span class="text-sm text-surface-600 dark:text-surface-400">
                {{ isConnected ? 'API Connected' : 'API Disconnected' }}
              </span>
            </div>
          </div>
        </div>
      </header>

      <!-- Page Content -->
      <div class="p-6">
        <slot />
      </div>
    </main>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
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

const stats = ref({
  totalMatches: 'Loading...',
  totalPlayers: 'Loading...'
})

const loadStats = async () => {
  try {
    const statsData = await apiService.getStats()
    stats.value.totalMatches = statsData.totalMatches
    stats.value.totalPlayers = statsData.totalPlayers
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
}

onMounted(() => {
  // Check system preference
  isDark.value = window.matchMedia('(prefers-color-scheme: dark)').matches
  document.documentElement.classList.toggle('dark', isDark.value)

  // Start health check and load stats
  startHealthCheck()
  loadStats()
})
</script>
