<template>
  <div class="space-y-6">
    <!-- Welcome Section -->
    <div class="bg-gradient-to-r from-primary-500 to-secondary-500 rounded-lg p-6 text-white">
      <h1 class="text-3xl font-bold mb-2">Welcome to CricketLogic</h1>
      <p class="text-lg opacity-90">
        Explore cricket data with powerful analytics and AI-driven insights
      </p>
    </div>

    <!-- Quick Actions -->
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
      <div class="bg-white dark:bg-surface-800 p-6 rounded-lg border border-surface-200 dark:border-surface-700 hover:shadow-lg transition-shadow cursor-pointer"
           @click="$router.push('/explorer')">
        <div class="flex items-center">
          <div class="p-3 bg-primary-100 dark:bg-primary-900 rounded-lg">
            <MagnifyingGlassIcon class="w-6 h-6 text-primary-600 dark:text-primary-400" />
          </div>
          <div class="ml-4">
            <h3 class="text-lg font-semibold">Explore Data</h3>
            <p class="text-sm text-surface-600 dark:text-surface-400">Browse and query cricket data</p>
          </div>
        </div>
      </div>

      <div class="bg-white dark:bg-surface-800 p-6 rounded-lg border border-surface-200 dark:border-surface-700 hover:shadow-lg transition-shadow cursor-pointer"
           @click="$router.push('/agents')">
        <div class="flex items-center">
          <div class="p-3 bg-secondary-100 dark:bg-secondary-900 rounded-lg">
            <ChatBubbleLeftRightIcon class="w-6 h-6 text-secondary-600 dark:text-secondary-400" />
          </div>
          <div class="ml-4">
            <h3 class="text-lg font-semibold">Ask AI</h3>
            <p class="text-sm text-surface-600 dark:text-surface-400">Natural language queries</p>
          </div>
        </div>
      </div>

      <div class="bg-white dark:bg-surface-800 p-6 rounded-lg border border-surface-200 dark:border-surface-700 hover:shadow-lg transition-shadow cursor-pointer"
           @click="$router.push('/views')">
        <div class="flex items-center">
          <div class="p-3 bg-tertiary-100 dark:bg-tertiary-900 rounded-lg">
            <TableCellsIcon class="w-6 h-6 text-tertiary-600 dark:text-tertiary-400" />
          </div>
          <div class="ml-4">
            <h3 class="text-lg font-semibold">Manage Views</h3>
            <p class="text-sm text-surface-600 dark:text-surface-400">Create custom data views</p>
          </div>
        </div>
      </div>

      <div class="bg-white dark:bg-surface-800 p-6 rounded-lg border border-surface-200 dark:border-surface-700">
        <div class="flex items-center">
          <div class="p-3 bg-success-100 dark:bg-success-900 rounded-lg">
            <ChartBarIcon class="w-6 h-6 text-success-600 dark:text-success-400" />
          </div>
          <div class="ml-4">
            <h3 class="text-lg font-semibold">Analytics</h3>
            <p class="text-sm text-surface-600 dark:text-surface-400">View performance metrics</p>
          </div>
        </div>
      </div>
    </div>

    <!-- Statistics Cards -->
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
      <div class="bg-white dark:bg-surface-800 p-6 rounded-lg border border-surface-200 dark:border-surface-700">
        <div class="flex items-center justify-between">
          <div>
            <p class="text-sm font-medium text-surface-600 dark:text-surface-400">Total Matches</p>
            <p class="text-2xl font-bold text-surface-900 dark:text-surface-100">{{ stats.totalMatches }}</p>
          </div>
          <div class="p-3 bg-primary-100 dark:bg-primary-900 rounded-lg">
            <svg class="w-6 h-6 text-primary-600 dark:text-primary-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z"></path>
            </svg>
          </div>
        </div>
        <div class="mt-4">
          <span class="text-success-600 text-sm font-medium">+12% from last month</span>
        </div>
      </div>

      <div class="bg-white dark:bg-surface-800 p-6 rounded-lg border border-surface-200 dark:border-surface-700">
        <div class="flex items-center justify-between">
          <div>
            <p class="text-sm font-medium text-surface-600 dark:text-surface-400">Total Players</p>
            <p class="text-2xl font-bold text-surface-900 dark:text-surface-100">{{ stats.totalPlayers }}</p>
          </div>
          <div class="p-3 bg-secondary-100 dark:bg-secondary-900 rounded-lg">
            <svg class="w-6 h-6 text-secondary-600 dark:text-secondary-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4.354a4 4 0 110 5.292M15 21H3v-1a6 6 0 0112 0v1zm0 0h6v-1a6 6 0 00-9-5.197m13.5-9a2.5 2.5 0 11-5 0 2.5 2.5 0 015 0z"></path>
            </svg>
          </div>
        </div>
        <div class="mt-4">
          <span class="text-success-600 text-sm font-medium">+5% from last month</span>
        </div>
      </div>

      <div class="bg-white dark:bg-surface-800 p-6 rounded-lg border border-surface-200 dark:border-surface-700">
        <div class="flex items-center justify-between">
          <div>
            <p class="text-sm font-medium text-surface-600 dark:text-surface-400">Data Views</p>
            <p class="text-2xl font-bold text-surface-900 dark:text-surface-100">{{ stats.totalViews }}</p>
          </div>
          <div class="p-3 bg-tertiary-100 dark:bg-tertiary-900 rounded-lg">
            <TableCellsIcon class="w-6 h-6 text-tertiary-600 dark:text-tertiary-400" />
          </div>
        </div>
        <div class="mt-4">
          <span class="text-success-600 text-sm font-medium">{{ stats.predefinedViews }} predefined</span>
        </div>
      </div>

      <div class="bg-white dark:bg-surface-800 p-6 rounded-lg border border-surface-200 dark:border-surface-700">
        <div class="flex items-center justify-between">
          <div>
            <p class="text-sm font-medium text-surface-600 dark:text-surface-400">AI Queries</p>
            <p class="text-2xl font-bold text-surface-900 dark:text-surface-100">{{ stats.aiQueries }}</p>
          </div>
          <div class="p-3 bg-warning-100 dark:bg-warning-900 rounded-lg">
            <ChatBubbleLeftRightIcon class="w-6 h-6 text-warning-600 dark:text-warning-400" />
          </div>
        </div>
        <div class="mt-4">
          <span class="text-success-600 text-sm font-medium">This session</span>
        </div>
      </div>
    </div>

    <!-- Charts and Analytics -->
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <!-- Match Types Distribution -->
      <div class="relative">
        <StatsChart
          title="Match Types Distribution"
          :data="matchTypesData"
          type="doughnut"
          :loading="loadingCharts"
        />
        <div v-if="loadingCharts" class="absolute inset-0 bg-white bg-opacity-75 flex items-center justify-center rounded-lg">
          <LoadingSpinner size="lg" text="Loading chart data..." />
        </div>
      </div>

      <!-- Top Venues -->
      <div class="relative">
        <StatsChart
          title="Top Venues by Matches"
          :data="venuesData"
          type="bar"
          :loading="loadingCharts"
        />
        <div v-if="loadingCharts" class="absolute inset-0 bg-white bg-opacity-75 flex items-center justify-center rounded-lg">
          <LoadingSpinner size="lg" text="Loading chart data..." />
        </div>
      </div>
    </div>

    <!-- Recent Activity & Data Summary -->
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <!-- Recent Queries -->
      <div class="bg-white dark:bg-surface-800 rounded-lg border border-surface-200 dark:border-surface-700">
        <div class="p-6 border-b border-surface-200 dark:border-surface-700">
          <h3 class="text-lg font-semibold">Recent AI Queries</h3>
        </div>
        <div class="p-6">
          <div class="space-y-4">
            <div v-for="query in recentQueries" :key="query.id" class="flex items-start space-x-3">
              <div class="p-2 bg-primary-100 dark:bg-primary-900 rounded-lg">
                <ChatBubbleLeftRightIcon class="w-4 h-4 text-primary-600 dark:text-primary-400" />
              </div>
              <div class="flex-1">
                <p class="text-sm font-medium text-surface-900 dark:text-surface-100">{{ query.question }}</p>
                <p class="text-xs text-surface-600 dark:text-surface-400 mt-1">{{ query.timestamp }}</p>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Data Summary -->
      <div class="bg-white dark:bg-surface-800 rounded-lg border border-surface-200 dark:border-surface-700">
        <div class="p-6 border-b border-surface-200 dark:border-surface-700">
          <h3 class="text-lg font-semibold">Data Summary</h3>
        </div>
        <div class="p-6">
          <div class="space-y-4">
            <div class="flex justify-between items-center">
              <span class="text-sm text-surface-600 dark:text-surface-400">Test Matches</span>
              <span class="font-semibold">{{ stats.testMatches }}</span>
            </div>
            <div class="flex justify-between items-center">
              <span class="text-sm text-surface-600 dark:text-surface-400">ODI Matches</span>
              <span class="font-semibold">{{ stats.odiMatches }}</span>
            </div>
            <div class="flex justify-between items-center">
              <span class="text-sm text-surface-600 dark:text-surface-400">T20 Matches</span>
              <span class="font-semibold">{{ stats.t20Matches }}</span>
            </div>
            <div class="border-t border-surface-200 dark:border-surface-700 pt-4">
              <div class="flex justify-between items-center">
                <span class="text-sm font-medium">Total Deliveries</span>
                <span class="text-lg font-bold">{{ stats.totalDeliveries }}</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Error Notification -->
    <ErrorNotification
      :show="showError"
      :title="errorTitle"
      :message="errorMessage"
      @close="showError = false"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import {
  MagnifyingGlassIcon,
  ChatBubbleLeftRightIcon,
  TableCellsIcon,
  ChartBarIcon
} from '@heroicons/vue/24/outline'
import StatsChart from '@/components/charts/StatsChart.vue'
import LoadingSpinner from '@/components/LoadingSpinner.vue'
import ErrorNotification from '@/components/ErrorNotification.vue'
import { apiService } from '@/services/api'

const stats = ref({
  totalMatches: 'Loading...',
  totalPlayers: 'Loading...',
  totalViews: 'Loading...',
  predefinedViews: '5',
  aiQueries: '0',
  testMatches: 'Loading...',
  odiMatches: 'Loading...',
  t20Matches: 'Loading...',
  totalDeliveries: 'Loading...'
})

const loadingCharts = ref(true)
const loadingStats = ref(true)
const showError = ref(false)
const errorTitle = ref('')
const errorMessage = ref('')

const showErrorNotification = (title: string, message: string) => {
  errorTitle.value = title
  errorMessage.value = message
  showError.value = true
}

// Chart data
const matchTypesData = ref([
  { label: 'Test', value: 0, color: '#3B82F6' },
  { label: 'ODI', value: 0, color: '#EF4444' },
  { label: 'T20', value: 0, color: '#10B981' }
])

const venuesData = ref([
  { label: 'Loading...', value: 0 }
])

const loadDashboardData = async () => {
  try {
    loadingStats.value = true
    loadingCharts.value = true

    // Load basic stats
    const [statsData, views] = await Promise.all([
      apiService.getStats(),
      apiService.getViews()
    ])

    // Update stats
    stats.value.totalMatches = statsData.totalMatches
    stats.value.totalPlayers = statsData.totalPlayers
    stats.value.totalViews = views.length.toString()

    // Load match type distribution
    try {
      const matchTypeQuery = `
        SELECT
          match_type,
          COUNT(*) as count
        FROM matches
        WHERE match_type IS NOT NULL
        GROUP BY match_type
        ORDER BY count DESC
      `
      const matchTypeResult = await apiService.executeQuery(matchTypeQuery)

      if (matchTypeResult.results && matchTypeResult.results.length > 0) {
        matchTypesData.value = matchTypeResult.results.map((row: any, index: number) => ({
          label: row.match_type || 'Unknown',
          value: parseInt(row.count) || 0,
          color: ['#3B82F6', '#EF4444', '#10B981', '#F59E0B', '#8B5CF6'][index % 5]
        }))

        // Update individual stats
        const typeStats = matchTypeResult.results.reduce((acc: any, row: any) => {
          acc[row.match_type?.toLowerCase()] = row.count
          return acc
        }, {})

        stats.value.testMatches = typeStats.test?.toLocaleString() || '0'
        stats.value.odiMatches = typeStats.odi?.toLocaleString() || '0'
        stats.value.t20Matches = (typeStats.t20 || typeStats['t20i'])?.toLocaleString() || '0'
      }
    } catch (error) {
      console.error('Failed to load match type data:', error)
    }

    // Load venue data
    try {
      const venueQuery = `
        SELECT
          venue,
          COUNT(*) as matches_count
        FROM matches
        WHERE venue IS NOT NULL AND venue != ''
        GROUP BY venue
        ORDER BY matches_count DESC
        LIMIT 5
      `
      const venueResult = await apiService.executeQuery(venueQuery)

      if (venueResult.results && venueResult.results.length > 0) {
        venuesData.value = venueResult.results.map((row: any) => ({
          label: row.venue || 'Unknown Venue',
          value: parseInt(row.matches_count) || 0
        }))
      }
    } catch (error) {
      console.error('Failed to load venue data:', error)
    }

    // Load delivery count
    try {
      const deliveryQuery = `SELECT COUNT(*) as total_deliveries FROM deliveries`
      const deliveryResult = await apiService.executeQuery(deliveryQuery)

      if (deliveryResult.results && deliveryResult.results.length > 0) {
        const count = parseInt(deliveryResult.results[0].total_deliveries) || 0
        stats.value.totalDeliveries = count > 1000000
          ? (count / 1000000).toFixed(1) + 'M'
          : count > 1000
          ? (count / 1000).toFixed(1) + 'K'
          : count.toLocaleString()
      }
    } catch (error) {
      console.error('Failed to load delivery count:', error)
      stats.value.totalDeliveries = 'N/A'
    }

  } catch (error) {
    console.error('Failed to load dashboard data:', error)
    stats.value.totalMatches = 'N/A'
    stats.value.totalPlayers = 'N/A'
    stats.value.totalViews = 'N/A'
  } finally {
    loadingStats.value = false
    loadingCharts.value = false
  }
}

const recentQueries = ref([
  {
    id: 1,
    question: "Who are the top batsmen by runs scored in ODI matches?",
    timestamp: "2 minutes ago"
  },
  {
    id: 2,
    question: "Show me bowling performance in Test matches",
    timestamp: "15 minutes ago"
  },
  {
    id: 3,
    question: "What are the best partnerships in T20 cricket?",
    timestamp: "1 hour ago"
  }
])

onMounted(() => {
  // Load dashboard data
  console.log('Dashboard loaded')
  loadDashboardData()
})
</script>