<template>
  <div class="space-y-6">
    <!-- Query Builder Header -->
    <div class="bg-white dark:bg-surface-800 rounded-lg border border-surface-200 dark:border-surface-700 p-6">
      <div class="flex items-center justify-between">
        <div>
          <h1 class="text-2xl font-bold text-surface-900 dark:text-surface-100">Data Explorer</h1>
          <p class="text-surface-600 dark:text-surface-400 mt-1">Query and explore cricket data with SQL</p>
        </div>
        <div class="flex space-x-2">
          <button
            @click="showSchemaInfo = !showSchemaInfo"
            class="btn variant-outline-secondary"
          >
            <InformationCircleIcon class="w-4 h-4 mr-2" />
            Schema Info
          </button>
          <button
            @click="loadSampleQueries"
            class="btn variant-outline-primary"
          >
            <LightBulbIcon class="w-4 h-4 mr-2" />
            Sample Queries
          </button>
        </div>
      </div>
    </div>

    <!-- Schema Information Panel -->
    <div v-if="showSchemaInfo" class="bg-white dark:bg-surface-800 rounded-lg border border-surface-200 dark:border-surface-700">
      <div class="p-6 border-b border-surface-200 dark:border-surface-700">
        <h3 class="text-lg font-semibold">Database Schema</h3>
      </div>
      <div class="p-6">
        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          <div v-for="table in schemaInfo" :key="table.name" class="border border-surface-200 dark:border-surface-700 rounded-lg p-4">
            <h4 class="font-semibold text-surface-900 dark:text-surface-100 mb-2">{{ table.name }}</h4>
            <p class="text-sm text-surface-600 dark:text-surface-400 mb-3">{{ table.description }}</p>
            <div class="space-y-1">
              <div v-for="column in table.columns" :key="column" class="text-xs font-mono bg-surface-100 dark:bg-surface-700 px-2 py-1 rounded">
                {{ column }}
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- SQL Query Interface -->
    <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
      <!-- Query Editor -->
      <div class="lg:col-span-2 space-y-4">
        <div class="bg-white dark:bg-surface-800 rounded-lg border border-surface-200 dark:border-surface-700">
          <div class="p-4 border-b border-surface-200 dark:border-surface-700">
            <div class="flex items-center justify-between">
              <h3 class="font-semibold">SQL Query</h3>
              <div class="flex space-x-2">
                <button
                  @click="formatQuery"
                  class="btn btn-sm variant-outline-secondary"
                >
                  <DocumentIcon class="w-4 h-4 mr-1" />
                  Format
                </button>
                <button
                  @click="executeQuery"
                  :disabled="!sqlQuery.trim() || isExecuting"
                  class="btn btn-sm variant-filled-primary"
                >
                  <PlayIcon class="w-4 h-4 mr-1" />
                  {{ isExecuting ? 'Running...' : 'Execute' }}
                </button>
              </div>
            </div>
          </div>
          <div class="p-4">
            <textarea
              v-model="sqlQuery"
              rows="8"
              class="w-full p-3 border border-surface-300 dark:border-surface-600 rounded-lg font-mono text-sm resize-none focus:ring-2 focus:ring-primary-500 focus:border-transparent"
              placeholder="Enter your SQL query here..."
            ></textarea>
          </div>
        </div>

        <!-- Query Results -->
        <div class="bg-white dark:bg-surface-800 rounded-lg border border-surface-200 dark:border-surface-700">
          <div class="p-4 border-b border-surface-200 dark:border-surface-700">
            <div class="flex items-center justify-between">
              <h3 class="font-semibold">Results</h3>
              <div v-if="queryResults.length > 0" class="text-sm text-surface-600 dark:text-surface-400">
                {{ queryResults.length }} rows • {{ executionTime }}ms
              </div>
            </div>
          </div>
          <div class="p-4">
            <div v-if="isExecuting" class="flex items-center justify-center py-8">
              <div class="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-500"></div>
              <span class="ml-2">Executing query...</span>
            </div>

            <div v-else-if="queryError" class="bg-error-100 dark:bg-error-900 border border-error-300 dark:border-error-700 rounded-lg p-4">
              <div class="flex items-center">
                <ExclamationTriangleIcon class="w-5 h-5 text-error-600 dark:text-error-400 mr-2" />
                <span class="font-semibold text-error-800 dark:text-error-200">Query Error</span>
              </div>
              <pre class="mt-2 text-sm text-error-700 dark:text-error-300">{{ queryError }}</pre>
            </div>

            <div v-else-if="queryResults.length > 0" class="overflow-x-auto">
              <table class="w-full text-sm">
                <thead>
                  <tr class="border-b border-surface-200 dark:border-surface-700">
                    <th v-for="column in queryColumns" :key="column" class="text-left py-2 px-3 font-semibold">
                      {{ column }}
                    </th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="(row, index) in paginatedResults" :key="index" class="border-b border-surface-100 dark:border-surface-700 hover:bg-surface-50 dark:hover:bg-surface-700">
                    <td v-for="column in queryColumns" :key="column" class="py-2 px-3">
                      {{ row[column] }}
                    </td>
                  </tr>
                </tbody>
              </table>

              <!-- Pagination -->
              <div v-if="queryResults.length > pageSize" class="flex items-center justify-between mt-4 pt-4 border-t border-surface-200 dark:border-surface-700">
                <div class="text-sm text-surface-600 dark:text-surface-400">
                  Showing {{ (currentPage - 1) * pageSize + 1 }} to {{ Math.min(currentPage * pageSize, queryResults.length) }} of {{ queryResults.length }} results
                </div>
                <div class="flex space-x-2">
                  <button
                    @click="currentPage--"
                    :disabled="currentPage === 1"
                    class="btn btn-sm variant-outline-secondary"
                  >
                    Previous
                  </button>
                  <button
                    @click="currentPage++"
                    :disabled="currentPage * pageSize >= queryResults.length"
                    class="btn btn-sm variant-outline-secondary"
                  >
                    Next
                  </button>
                </div>
              </div>
            </div>

            <div v-else class="text-center py-8 text-surface-500 dark:text-surface-400">
              No query executed yet. Enter a SQL query above and click Execute.
            </div>
          </div>
        </div>
      </div>

      <!-- Sidebar with predefined views and sample queries -->
      <div class="space-y-4">
        <!-- Predefined Views -->
        <div class="bg-white dark:bg-surface-800 rounded-lg border border-surface-200 dark:border-surface-700">
          <div class="p-4 border-b border-surface-200 dark:border-surface-700">
            <h3 class="font-semibold">Predefined Views</h3>
          </div>
          <div class="p-4">
            <div class="space-y-2">
              <button
                v-for="view in predefinedViews"
                :key="view.name"
                @click="selectView(view)"
                class="w-full text-left p-3 rounded-lg border border-surface-200 dark:border-surface-700 hover:bg-surface-50 dark:hover:bg-surface-700 transition-colors"
              >
                <div class="font-medium">{{ view.name }}</div>
                <div class="text-sm text-surface-600 dark:text-surface-400">{{ view.description }}</div>
              </button>
            </div>
          </div>
        </div>

        <!-- Sample Queries -->
        <div class="bg-white dark:bg-surface-800 rounded-lg border border-surface-200 dark:border-surface-700">
          <div class="p-4 border-b border-surface-200 dark:border-surface-700">
            <h3 class="font-semibold">Sample Queries</h3>
          </div>
          <div class="p-4">
            <div class="space-y-2">
              <button
                v-for="sample in sampleQueries"
                :key="sample.title"
                @click="loadSampleQuery(sample.query)"
                class="w-full text-left p-3 rounded-lg border border-surface-200 dark:border-surface-700 hover:bg-surface-50 dark:hover:bg-surface-700 transition-colors"
              >
                <div class="font-medium text-sm">{{ sample.title }}</div>
                <div class="text-xs text-surface-600 dark:text-surface-400 mt-1">{{ sample.description }}</div>
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import {
  InformationCircleIcon,
  LightBulbIcon,
  DocumentIcon,
  PlayIcon,
  ExclamationTriangleIcon
} from '@heroicons/vue/24/outline'
import { apiService } from '@/services/api'

// Reactive data
const sqlQuery = ref('')
const queryResults = ref<any[]>([])
const queryColumns = ref<string[]>([])
const queryError = ref('')
const isExecuting = ref(false)
const executionTime = ref(0)
const showSchemaInfo = ref(false)
const currentPage = ref(1)
const pageSize = ref(50)

// Dynamic data from API
const schemaInfo = ref([
  {
    name: 'Loading...',
    description: 'Loading schema information...',
    columns: ['Loading...']
  }
])

const predefinedViews = ref([
  {
    name: 'Loading...',
    description: 'Loading views...',
    query: 'SELECT 1'
  }
])

// Load schema and views data
const loadSchemaData = async () => {
  try {
    const [tables, views] = await Promise.all([
      apiService.getTables(),
      apiService.getPredefinedViews()
    ])

    // Load schema info for each table
    const schemaPromises = tables.map(async (tableName) => {
      try {
        const schema = await apiService.getTableSchema(tableName)
        return {
          name: tableName,
          description: getTableDescription(tableName),
          columns: Array.isArray(schema) ? schema.map((col: any) =>
            typeof col === 'string' ? col : col.name || col.column_name || 'unknown'
          ) : ['Unable to load columns']
        }
      } catch (error) {
        console.error(`Failed to load schema for ${tableName}:`, error)
        return {
          name: tableName,
          description: getTableDescription(tableName),
          columns: ['Schema unavailable']
        }
      }
    })

    schemaInfo.value = await Promise.all(schemaPromises)

    // Update predefined views
    predefinedViews.value = views.map(view => ({
      name: view.name,
      description: view.description,
      query: `SELECT * FROM ${view.name} LIMIT 20`
    }))

  } catch (error) {
    console.error('Failed to load schema data:', error)
    schemaInfo.value = [
      {
        name: 'Error',
        description: 'Failed to load schema information',
        columns: ['API connection failed']
      }
    ]
  }
}

const getTableDescription = (tableName: string): string => {
  const descriptions: Record<string, string> = {
    matches: 'Basic match information including teams, venue, competition details',
    innings: 'Innings data for each match with team totals',
    deliveries: 'Ball-by-ball delivery data with batsman, bowler, and scoring details',
    players: 'Player information and metadata',
    teams: 'Team information and metadata'
  }
  return descriptions[tableName] || `${tableName} table data`
}

const sampleQueries = ref([
  {
    title: 'Top Batsmen by Runs',
    description: 'Highest run scorers in ODI matches',
    query: `SELECT batsman, team, SUM(runs_scored) as total_runs, AVG(strike_rate) as avg_sr
FROM batting_performance
WHERE match_type = 'ODI' AND balls_faced >= 20
GROUP BY batsman, team
ORDER BY total_runs DESC
LIMIT 10`
  },
  {
    title: 'Best Economy Bowlers',
    description: 'Bowlers with best economy in Test matches',
    query: `SELECT bowler, team, economy_rate, wickets_taken, balls_bowled
FROM bowling_performance
WHERE match_type = 'Test' AND balls_bowled >= 100
ORDER BY economy_rate ASC
LIMIT 10`
  },
  {
    title: 'Match Winners',
    description: 'Teams and their win counts',
    query: `SELECT
  CASE
    WHEN outcome->>'winner' IS NOT NULL THEN outcome->>'winner'
    ELSE 'No Result'
  END as winner,
  COUNT(*) as wins
FROM matches
GROUP BY winner
ORDER BY wins DESC`
  },
  {
    title: 'Venue Analysis',
    description: 'Matches played at each venue',
    query: `SELECT venue, city, COUNT(*) as matches_played,
  COUNT(DISTINCT competition) as competitions
FROM matches
WHERE venue IS NOT NULL
GROUP BY venue, city
ORDER BY matches_played DESC
LIMIT 15`
  }
])

// Computed properties
const paginatedResults = computed(() => {
  const start = (currentPage.value - 1) * pageSize.value
  const end = start + pageSize.value
  return queryResults.value.slice(start, end)
})

// Methods
const executeQuery = async () => {
  if (!sqlQuery.value.trim()) return

  isExecuting.value = true
  queryError.value = ''
  queryResults.value = []
  queryColumns.value = []

  try {
    const startTime = Date.now()

    // Execute real query via API
    const result = await apiService.executeQuery(sqlQuery.value)

    queryResults.value = result.results || []
    queryColumns.value = result.columns || []
    executionTime.value = result.execution_time_ms || (Date.now() - startTime)
    currentPage.value = 1

  } catch (error) {
    queryError.value = error instanceof Error ? error.message : 'Query execution failed'
    console.error('Query execution error:', error)
  } finally {
    isExecuting.value = false
  }
}

const formatQuery = () => {
  // Basic SQL formatting
  sqlQuery.value = sqlQuery.value
    .replace(/\s+/g, ' ')
    .replace(/\s*,\s*/g, ',\n  ')
    .replace(/\bFROM\b/gi, '\nFROM')
    .replace(/\bWHERE\b/gi, '\nWHERE')
    .replace(/\bGROUP BY\b/gi, '\nGROUP BY')
    .replace(/\bORDER BY\b/gi, '\nORDER BY')
    .replace(/\bLIMIT\b/gi, '\nLIMIT')
    .trim()
}

const selectView = (view: any) => {
  sqlQuery.value = view.query
}

const loadSampleQuery = (query: string) => {
  sqlQuery.value = query
}

const loadSampleQueries = () => {
  // Could open a modal or expand sample queries section
  console.log('Loading sample queries...')
}

onMounted(() => {
  // Initialize with a default query
  sqlQuery.value = 'SELECT * FROM matches LIMIT 10'

  // Load schema and views data
  loadSchemaData()
})
</script>