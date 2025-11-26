<template>
  <div class="space-y-6">
    <!-- Welcome Section -->
    <div class="rounded-xl p-6 text-white" style="background: linear-gradient(135deg, #10b981 0%, #059669 100%);">
      <h1 class="text-3xl font-bold mb-2">Welcome to CricketLogic</h1>
      <p class="text-lg opacity-90">
        Explore cricket data with powerful analytics and AI-driven insights
      </p>
    </div>

    <!-- Quick Actions -->
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
      <div class="dashboard-card cursor-pointer" @click="$router.push('/explorer')">
        <div class="flex items-center">
          <div class="p-3 rounded-lg" style="background-color: #d1fae5;">
            <MagnifyingGlassIcon class="w-6 h-6" style="color: #059669;" />
          </div>
          <div class="ml-4">
            <h3 class="text-lg font-semibold card-title">Explore Data</h3>
            <p class="text-sm card-subtitle">Browse and query cricket data</p>
          </div>
        </div>
      </div>

      <div class="dashboard-card cursor-pointer" @click="$router.push('/agents')">
        <div class="flex items-center">
          <div class="p-3 rounded-lg" style="background-color: #dbeafe;">
            <ChatBubbleLeftRightIcon class="w-6 h-6" style="color: #2563eb;" />
          </div>
          <div class="ml-4">
            <h3 class="text-lg font-semibold card-title">Ask AI</h3>
            <p class="text-sm card-subtitle">Natural language queries</p>
          </div>
        </div>
      </div>

      <div class="dashboard-card cursor-pointer" @click="$router.push('/views')">
        <div class="flex items-center">
          <div class="p-3 rounded-lg" style="background-color: #fce7f3;">
            <TableCellsIcon class="w-6 h-6" style="color: #db2777;" />
          </div>
          <div class="ml-4">
            <h3 class="text-lg font-semibold card-title">Manage Views</h3>
            <p class="text-sm card-subtitle">Create custom data views</p>
          </div>
        </div>
      </div>

      <div class="dashboard-card">
        <div class="flex items-center">
          <div class="p-3 rounded-lg" style="background-color: #fef3c7;">
            <ChartBarIcon class="w-6 h-6" style="color: #d97706;" />
          </div>
          <div class="ml-4">
            <h3 class="text-lg font-semibold card-title">Analytics</h3>
            <p class="text-sm card-subtitle">View performance metrics</p>
          </div>
        </div>
      </div>
    </div>

    <!-- Statistics Cards -->
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
      <div class="dashboard-card">
        <div class="flex items-center justify-between">
          <div>
            <p class="text-sm font-medium card-subtitle">Total Matches</p>
            <p class="text-2xl font-bold card-title">{{ stats.totalMatches }}</p>
          </div>
          <div class="p-3 rounded-lg" style="background-color: #d1fae5;">
            <svg class="w-6 h-6" style="color: #059669;" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z"></path>
            </svg>
          </div>
        </div>
        <div class="mt-4">
          <span class="text-sm font-medium" style="color: #059669;">+12% from last month</span>
        </div>
      </div>

      <div class="dashboard-card">
        <div class="flex items-center justify-between">
          <div>
            <p class="text-sm font-medium card-subtitle">Total Players</p>
            <p class="text-2xl font-bold card-title">{{ stats.totalPlayers }}</p>
          </div>
          <div class="p-3 rounded-lg" style="background-color: #dbeafe;">
            <svg class="w-6 h-6" style="color: #2563eb;" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4.354a4 4 0 110 5.292M15 21H3v-1a6 6 0 0112 0v1zm0 0h6v-1a6 6 0 00-9-5.197m13.5-9a2.5 2.5 0 11-5 0 2.5 2.5 0 015 0z"></path>
            </svg>
          </div>
        </div>
        <div class="mt-4">
          <span class="text-sm font-medium" style="color: #059669;">+5% from last month</span>
        </div>
      </div>

      <div class="dashboard-card">
        <div class="flex items-center justify-between">
          <div>
            <p class="text-sm font-medium card-subtitle">Data Views</p>
            <p class="text-2xl font-bold card-title">{{ stats.totalViews }}</p>
          </div>
          <div class="p-3 rounded-lg" style="background-color: #fce7f3;">
            <TableCellsIcon class="w-6 h-6" style="color: #db2777;" />
          </div>
        </div>
        <div class="mt-4">
          <span class="text-sm font-medium" style="color: #059669;">{{ stats.predefinedViews }} predefined</span>
        </div>
      </div>

      <div class="dashboard-card">
        <div class="flex items-center justify-between">
          <div>
            <p class="text-sm font-medium card-subtitle">AI Queries</p>
            <p class="text-2xl font-bold card-title">{{ stats.aiQueries }}</p>
          </div>
          <div class="p-3 rounded-lg" style="background-color: #fef3c7;">
            <ChatBubbleLeftRightIcon class="w-6 h-6" style="color: #d97706;" />
          </div>
        </div>
        <div class="mt-4">
          <span class="text-sm font-medium" style="color: #059669;">This session</span>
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
        <div v-if="loadingCharts" class="absolute inset-0 flex items-center justify-center rounded-lg" style="background: rgba(255,255,255,0.75);">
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
        <div v-if="loadingCharts" class="absolute inset-0 flex items-center justify-center rounded-lg" style="background: rgba(255,255,255,0.75);">
          <LoadingSpinner size="lg" text="Loading chart data..." />
        </div>
      </div>
    </div>

    <!-- Recent Activity & Data Summary -->
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <!-- Recent Queries -->
      <div class="dashboard-card">
        <div class="pb-4 mb-4 border-b" style="border-color: var(--border-default);">
          <h3 class="text-lg font-semibold card-title">Recent AI Queries</h3>
        </div>
        <div class="space-y-4">
          <div v-for="query in recentQueries" :key="query.id" class="flex items-start space-x-3">
            <div class="p-2 rounded-lg" style="background-color: #d1fae5;">
              <ChatBubbleLeftRightIcon class="w-4 h-4" style="color: #059669;" />
            </div>
            <div class="flex-1">
              <p class="text-sm font-medium card-title">{{ query.question }}</p>
              <p class="text-xs card-subtitle mt-1">{{ query.timestamp }}</p>
            </div>
          </div>
        </div>
      </div>

      <!-- Data Summary -->
      <div class="dashboard-card">
        <div class="pb-4 mb-4 border-b" style="border-color: var(--border-default);">
          <h3 class="text-lg font-semibold card-title">Data Summary</h3>
        </div>
        <div class="space-y-4">
          <div class="flex justify-between items-center">
            <span class="text-sm card-subtitle">Test Matches</span>
            <span class="font-semibold card-title">{{ stats.testMatches }}</span>
          </div>
          <div class="flex justify-between items-center">
            <span class="text-sm card-subtitle">ODI Matches</span>
            <span class="font-semibold card-title">{{ stats.odiMatches }}</span>
          </div>
          <div class="flex justify-between items-center">
            <span class="text-sm card-subtitle">T20 Matches</span>
            <span class="font-semibold card-title">{{ stats.t20Matches }}</span>
          </div>
          <div class="pt-4 border-t" style="border-color: var(--border-default);">
            <div class="flex justify-between items-center">
              <span class="text-sm font-medium card-title">Total Deliveries</span>
              <span class="text-lg font-bold" style="color: #10b981;">{{ stats.totalDeliveries }}</span>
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

<style scoped>
.dashboard-card {
  background-color: var(--bg-card);
  border: 1px solid var(--border-default);
  border-radius: 0.75rem;
  padding: 1.5rem;
  transition: box-shadow 0.2s ease;
}

.dashboard-card:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
}

.card-title {
  color: var(--text-primary);
}

.card-subtitle {
  color: var(--text-muted);
}

/* Dark mode adjustments for icon backgrounds */
:global(.dark) .dashboard-card [style*="background-color: #d1fae5"] {
  background-color: #064e3b !important;
}

:global(.dark) .dashboard-card [style*="background-color: #dbeafe"] {
  background-color: #1e3a8a !important;
}

:global(.dark) .dashboard-card [style*="background-color: #fce7f3"] {
  background-color: #831843 !important;
}

:global(.dark) .dashboard-card [style*="background-color: #fef3c7"] {
  background-color: #78350f !important;
}
</style>
