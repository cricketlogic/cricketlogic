import { ref, computed } from 'vue'
import { apiService, type DatabaseInfo, type QueryResponse, type AgentResponse } from '@/services/api'

// Global state for API status
const isConnected = ref(false)
const lastHealthCheck = ref<Date | null>(null)
const apiError = ref<string | null>(null)

export function useApi() {
  const loading = ref(false)
  const error = ref<string | null>(null)

  // Health check
  const checkHealth = async () => {
    try {
      loading.value = true
      error.value = null

      const response = await apiService.healthCheck()
      isConnected.value = true
      lastHealthCheck.value = new Date()
      apiError.value = null

      return response
    } catch (err) {
      isConnected.value = false
      apiError.value = err instanceof Error ? err.message : 'Health check failed'
      error.value = apiError.value
      throw err
    } finally {
      loading.value = false
    }
  }

  // Database operations
  const getDatabaseInfo = async (): Promise<DatabaseInfo> => {
    try {
      loading.value = true
      error.value = null

      const response = await apiService.getDatabaseInfo()
      return response
    } catch (err) {
      error.value = err instanceof Error ? err.message : 'Failed to get database info'
      throw err
    } finally {
      loading.value = false
    }
  }

  const getTables = async () => {
    try {
      loading.value = true
      error.value = null

      const response = await apiService.getTables()
      return response
    } catch (err) {
      error.value = err instanceof Error ? err.message : 'Failed to get tables'
      throw err
    } finally {
      loading.value = false
    }
  }

  const getTableSchema = async (tableName: string) => {
    try {
      loading.value = true
      error.value = null

      const response = await apiService.getTableSchema(tableName)
      return response
    } catch (err) {
      error.value = err instanceof Error ? err.message : `Failed to get schema for ${tableName}`
      throw err
    } finally {
      loading.value = false
    }
  }

  // Views operations
  const getViews = async () => {
    try {
      loading.value = true
      error.value = null

      const response = await apiService.getViews()
      return response
    } catch (err) {
      error.value = err instanceof Error ? err.message : 'Failed to get views'
      throw err
    } finally {
      loading.value = false
    }
  }

  const getPredefinedViews = async () => {
    try {
      loading.value = true
      error.value = null

      const response = await apiService.getPredefinedViews()
      return response
    } catch (err) {
      error.value = err instanceof Error ? err.message : 'Failed to get predefined views'
      throw err
    } finally {
      loading.value = false
    }
  }

  const getViewDefinition = async (viewName: string) => {
    try {
      loading.value = true
      error.value = null

      const response = await apiService.getViewDefinition(viewName)
      return response
    } catch (err) {
      error.value = err instanceof Error ? err.message : `Failed to get definition for ${viewName}`
      throw err
    } finally {
      loading.value = false
    }
  }

  const createView = async (viewData: { name: string; sql: string }) => {
    try {
      loading.value = true
      error.value = null

      const response = await apiService.createView(viewData)
      return response
    } catch (err) {
      error.value = err instanceof Error ? err.message : 'Failed to create view'
      throw err
    } finally {
      loading.value = false
    }
  }

  const createViewFromNaturalLanguage = async (description: string) => {
    try {
      loading.value = true
      error.value = null

      const response = await apiService.createViewFromNaturalLanguage(description)
      return response
    } catch (err) {
      error.value = err instanceof Error ? err.message : 'Failed to create view from description'
      throw err
    } finally {
      loading.value = false
    }
  }

  // Query operations
  const executeQuery = async (sql: string): Promise<QueryResponse> => {
    try {
      loading.value = true
      error.value = null

      const response = await apiService.executeQuery(sql)
      return response
    } catch (err) {
      error.value = err instanceof Error ? err.message : 'Query execution failed'
      throw err
    } finally {
      loading.value = false
    }
  }

  // AI Agent operations
  const askQuestion = async (question: string): Promise<AgentResponse> => {
    try {
      loading.value = true
      error.value = null

      const response = await apiService.askQuestion(question)
      return response
    } catch (err) {
      error.value = err instanceof Error ? err.message : 'Failed to get answer from AI agent'
      throw err
    } finally {
      loading.value = false
    }
  }

  // Utility functions
  const clearError = () => {
    error.value = null
    apiError.value = null
  }

  const retry = async (operation: () => Promise<any>, maxRetries = 3) => {
    let lastError: Error | null = null

    for (let i = 0; i < maxRetries; i++) {
      try {
        return await operation()
      } catch (err) {
        lastError = err instanceof Error ? err : new Error('Unknown error')
        if (i === maxRetries - 1) break

        // Wait before retrying (exponential backoff)
        await new Promise(resolve => setTimeout(resolve, Math.pow(2, i) * 1000))
      }
    }

    throw lastError
  }

  return {
    // State
    loading: computed(() => loading.value),
    error: computed(() => error.value),
    isConnected: computed(() => isConnected.value),
    lastHealthCheck: computed(() => lastHealthCheck.value),
    apiError: computed(() => apiError.value),

    // Health
    checkHealth,

    // Database
    getDatabaseInfo,
    getTables,
    getTableSchema,

    // Views
    getViews,
    getPredefinedViews,
    getViewDefinition,
    createView,
    createViewFromNaturalLanguage,

    // Queries
    executeQuery,

    // AI Agents
    askQuestion,

    // Utilities
    clearError,
    retry,
  }
}

// Auto health check composable
export function useAutoHealthCheck(intervalMs = 30000) {
  const { checkHealth } = useApi()
  let interval: number | null = null

  const startHealthCheck = () => {
    // Initial check
    checkHealth().catch(() => {
      // Ignore errors for auto health check
    })

    // Set up interval
    interval = window.setInterval(() => {
      checkHealth().catch(() => {
        // Ignore errors for auto health check
      })
    }, intervalMs)
  }

  const stopHealthCheck = () => {
    if (interval) {
      clearInterval(interval)
      interval = null
    }
  }

  return {
    startHealthCheck,
    stopHealthCheck,
  }
}