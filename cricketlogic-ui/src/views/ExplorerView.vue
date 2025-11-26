<template>
  <div class="space-y-6">
    <!-- Query Builder Header -->
    <div class="explorer-card p-6">
      <div class="flex items-center justify-between">
        <div>
          <h1 class="text-2xl font-bold card-title">Data Explorer</h1>
          <p class="card-subtitle mt-1">Query and explore cricket data with SQL</p>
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
    <div v-if="showSchemaInfo" class="explorer-card">
      <div class="p-6 border-b card-border">
        <h3 class="text-lg font-semibold card-title">Database Schema</h3>
      </div>
      <div class="p-6">
        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          <div v-for="table in schemaInfo" :key="table.name" class="schema-table-card">
            <h4 class="font-semibold card-title mb-2">{{ table.name }}</h4>
            <p class="text-sm card-subtitle mb-3">{{ table.description }}</p>
            <div class="space-y-1">
              <div v-for="column in table.columns" :key="column" class="column-tag">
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
        <div class="explorer-card">
          <div class="p-4 border-b card-border">
            <div class="flex items-center justify-between">
              <h3 class="font-semibold card-title">SQL Query</h3>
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
              class="sql-textarea"
              placeholder="Enter your SQL query here..."
            ></textarea>
          </div>
        </div>

        <!-- Query Results -->
        <div class="explorer-card">
          <div class="p-4 border-b card-border">
            <div class="flex items-center justify-between">
              <h3 class="font-semibold card-title">Results</h3>
              <div v-if="queryResults.length > 0" class="text-sm card-subtitle">
                {{ queryResults.length }} rows • {{ executionTime }}ms
              </div>
            </div>
          </div>
          <div class="p-4">
            <div v-if="isExecuting" class="flex items-center justify-center py-8 card-title">
              <div class="animate-spin rounded-full h-8 w-8 border-b-2" style="border-color: #10b981;"></div>
              <span class="ml-2">Executing query...</span>
            </div>

            <div v-else-if="queryError" class="error-box">
              <div class="flex items-center">
                <ExclamationTriangleIcon class="w-5 h-5 mr-2" style="color: #dc2626;" />
                <span class="font-semibold" style="color: #991b1b;">Query Error</span>
              </div>
              <pre class="mt-2 text-sm" style="color: #b91c1c;">{{ queryError }}</pre>
            </div>

            <div v-else-if="queryResults.length > 0" class="overflow-x-auto">
              <table class="results-table">
                <thead>
                  <tr>
                    <th v-for="column in queryColumns" :key="column">
                      {{ column }}
                    </th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="(row, index) in paginatedResults" :key="index">
                    <td v-for="column in queryColumns" :key="column">
                      {{ row[column] }}
                    </td>
                  </tr>
                </tbody>
              </table>

              <!-- Pagination -->
              <div v-if="queryResults.length > pageSize" class="pagination-bar">
                <div class="text-sm card-subtitle">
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

            <div v-else class="text-center py-8 card-subtitle">
              No query executed yet. Enter a SQL query above and click Execute.
            </div>
          </div>
        </div>
      </div>

      <!-- Sidebar with predefined views and sample queries -->
      <div class="space-y-4">
        <!-- Predefined Views -->
        <div class="explorer-card">
          <div class="p-4 border-b card-border">
            <h3 class="font-semibold card-title">Predefined Views</h3>
          </div>
          <div class="p-4">
            <div class="space-y-2">
              <button
                v-for="view in predefinedViews"
                :key="view.name"
                @click="selectView(view)"
                class="sidebar-button"
              >
                <div class="font-medium card-title">{{ view.name }}</div>
                <div class="text-sm card-subtitle">{{ view.description }}</div>
              </button>
            </div>
          </div>
        </div>

        <!-- Sample Queries -->
        <div class="explorer-card">
          <div class="p-4 border-b card-border">
            <h3 class="font-semibold card-title">Sample Queries</h3>
          </div>
          <div class="p-4">
            <div class="space-y-2">
              <button
                v-for="sample in sampleQueries"
                :key="sample.title"
                @click="loadSampleQuery(sample.query)"
                class="sidebar-button"
              >
                <div class="font-medium text-sm card-title">{{ sample.title }}</div>
                <div class="text-xs card-subtitle mt-1">{{ sample.description }}</div>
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

<style scoped>
.explorer-card {
  background-color: var(--bg-card);
  border: 1px solid var(--border-default);
  border-radius: 0.75rem;
}

.card-title {
  color: var(--text-primary);
}

.card-subtitle {
  color: var(--text-muted);
}

.card-border {
  border-color: var(--border-default);
}

.schema-table-card {
  border: 1px solid var(--border-default);
  border-radius: 0.5rem;
  padding: 1rem;
}

.column-tag {
  font-size: 0.75rem;
  font-family: ui-monospace, monospace;
  background-color: var(--bg-muted);
  color: var(--text-primary);
  padding: 0.25rem 0.5rem;
  border-radius: 0.25rem;
}

.sql-textarea {
  width: 100%;
  padding: 0.75rem;
  border: 1px solid var(--border-default);
  border-radius: 0.5rem;
  font-family: ui-monospace, monospace;
  font-size: 0.875rem;
  resize: none;
  background-color: var(--bg-card);
  color: var(--text-primary);
}

.sql-textarea:focus {
  outline: none;
  border-color: #10b981;
  box-shadow: 0 0 0 3px rgba(16, 185, 129, 0.15);
}

.error-box {
  background-color: #fef2f2;
  border: 1px solid #fecaca;
  border-radius: 0.5rem;
  padding: 1rem;
}

:global(.dark) .error-box {
  background-color: #450a0a;
  border-color: #7f1d1d;
}

.results-table {
  width: 100%;
  font-size: 0.875rem;
}

.results-table thead {
  background-color: var(--bg-muted);
}

.results-table th {
  text-align: left;
  padding: 0.5rem 0.75rem;
  font-weight: 600;
  color: var(--text-primary);
  border-bottom: 1px solid var(--border-default);
}

.results-table td {
  padding: 0.5rem 0.75rem;
  color: var(--text-primary);
  border-bottom: 1px solid var(--border-muted);
}

.results-table tbody tr:hover {
  background-color: var(--bg-muted);
}

.pagination-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-top: 1rem;
  padding-top: 1rem;
  border-top: 1px solid var(--border-default);
}

.sidebar-button {
  width: 100%;
  text-align: left;
  padding: 0.75rem;
  border-radius: 0.5rem;
  border: 1px solid var(--border-default);
  background-color: transparent;
  transition: background-color 0.15s ease;
}

.sidebar-button:hover {
  background-color: var(--bg-muted);
}
</style>