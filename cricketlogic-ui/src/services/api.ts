import axios from 'axios'

const API_TOKEN = import.meta.env.VITE_API_TOKEN
let dynamicToken: string | null = null

export const setAuthToken = (token: string | null) => {
  dynamicToken = token
}

// Create axios instance with base configuration
const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000',
  timeout: 30000, // 30 seconds timeout
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor
api.interceptors.request.use(
  (config) => {
    console.log(`API Request: ${config.method?.toUpperCase()} ${config.url}`)

    // Priority: dynamicToken (Google ID token) > API_TOKEN (static token) > localStorage
    let bearer = dynamicToken || API_TOKEN

    // Fallback: check localStorage directly in case token wasn't loaded yet
    if (!bearer && typeof window !== 'undefined') {
      const stored = localStorage.getItem('cricketlogic_id_token')
      if (stored) {
        bearer = stored
        dynamicToken = stored // Update dynamicToken for future requests
      }
    }

    if (bearer) {
      config.headers = config.headers || {}
      config.headers.Authorization = `Bearer ${bearer}`
      console.log('Auth token attached to request')
    } else {
      console.log('No auth token available')
    }

    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Response interceptor
api.interceptors.response.use(
  (response) => {
    return response
  },
  (error) => {
    console.error('API Error:', error.response?.data || error.message)
    return Promise.reject(error)
  }
)

// API service functions
export const apiService = {
  // Health check
  async healthCheck(): Promise<HealthResponse> {
    try {
      const response = await api.get('/health')
      return response.data
    } catch (error) {
      console.error('Health check failed:', error)
      throw new Error('Backend service unavailable')
    }
  },

  // Database info
  async getDatabaseInfo(): Promise<DatabaseInfo> {
    try {
      const response = await api.get('/info')
      return response.data
    } catch (error) {
      console.error('Failed to get database info:', error)
      // Return fallback data if API is not available
      return {
        tables: ['matches', 'innings', 'deliveries', 'players', 'teams'],
        views: ['batting_performance', 'bowling_performance', 'partnerships', 'match_summary', 'fantasy_points'],
        total_matches: 0,
        total_players: 0,
        schema_info: 'Database schema information unavailable'
      }
    }
  },

  // Tables
  async getTables(): Promise<string[]> {
    try {
      const response = await api.get('/tables')
      return response.data.tables || response.data
    } catch (error) {
      console.error('Failed to get tables:', error)
      return ['matches', 'innings', 'deliveries', 'players', 'teams']
    }
  },

  async getTableSchema(tableName: string) {
    try {
      const response = await api.get(`/schema/${tableName}`)
      return response.data.schema || response.data
    } catch (error) {
      console.error(`Failed to get schema for ${tableName}:`, error)
      throw error
    }
  },

  // Views
  async getViews(): Promise<string[]> {
    try {
      const response = await api.get('/views')
      return response.data.views || response.data
    } catch (error) {
      console.error('Failed to get views:', error)
      return ['batting_performance', 'bowling_performance', 'partnerships', 'match_summary', 'fantasy_points']
    }
  },

  async getPredefinedViews(): Promise<ViewInfo[]> {
    try {
      const response = await api.get('/views/predefined')
      return response.data.views || response.data
    } catch (error) {
      console.error('Failed to get predefined views:', error)
      // Return fallback data
      return [
        {
          name: 'batting_performance',
          description: 'Comprehensive batting statistics including runs, average, strike rate, fours, sixes, etc.',
          columns: ['batsman', 'team', 'runs_scored', 'matches', 'average', 'strike_rate', 'fours', 'sixes']
        },
        {
          name: 'bowling_performance',
          description: 'Detailed bowling statistics including wickets, economy, average, strike rate, etc.',
          columns: ['bowler', 'team', 'wickets_taken', 'economy_rate', 'bowling_average', 'balls_bowled']
        },
        {
          name: 'partnerships',
          description: 'Partnership data between batsmen',
          columns: ['batsman1', 'batsman2', 'partnership_runs', 'balls_faced', 'match_id']
        },
        {
          name: 'match_summary',
          description: 'Summary information for each match',
          columns: ['match_id', 'competition', 'venue', 'date', 'teams', 'winner', 'margin']
        },
        {
          name: 'fantasy_points',
          description: 'Fantasy cricket points calculation for players',
          columns: ['player', 'team', 'batting_points', 'bowling_points', 'total_fantasy_points']
        }
      ]
    }
  },

  async getViewDefinition(viewName: string): Promise<string> {
    try {
      const response = await api.get(`/views/${viewName}`)
      return response.data.definition || response.data
    } catch (error) {
      console.error(`Failed to get definition for ${viewName}:`, error)
      throw error
    }
  },

  async createView(viewData: { name: string; sql: string }) {
    try {
      const response = await api.post('/views', viewData)
      return response.data
    } catch (error) {
      console.error('Failed to create view:', error)
      throw error
    }
  },

  async createViewFromNaturalLanguage(description: string) {
    try {
      const response = await api.post('/views/natural-language', { description })
      return response.data
    } catch (error) {
      console.error('Failed to create view from natural language:', error)
      throw error
    }
  },

  // Query execution
  async executeQuery(sql: string): Promise<QueryResponse> {
    try {
      const response = await api.post('/query', { sql })
      return response.data
    } catch (error) {
      console.error('Query execution failed:', error)
      throw error
    }
  },

  // AI Agent interactions
  async askQuestion(question: string): Promise<AgentResponse> {
    try {
      const response = await api.post('/ask', { question })
      return response.data
    } catch (error) {
      console.error('Failed to ask question:', error)
      throw error
    }
  },

  // Additional utility methods
  async getStats() {
    try {
      const [info, tables] = await Promise.all([
        this.getDatabaseInfo(),
        this.getTables()
      ])

      return {
        totalMatches: info.total_matches?.toLocaleString() || '0',
        totalPlayers: info.total_players?.toLocaleString() || '0',
        totalTables: tables.length.toString(),
        totalViews: info.views?.length.toString() || '0'
      }
    } catch (error) {
      console.error('Failed to get stats:', error)
      return {
        totalMatches: '0',
        totalPlayers: '0',
        totalTables: '0',
        totalViews: '0'
      }
    }
  }
}

// Types for API responses
export interface HealthResponse {
  status: string
  timestamp: string
}

export interface DatabaseInfo {
  tables: string[]
  views: string[]
  total_matches: number
  total_players: number
  schema_info: string
}

export interface QueryResponse {
  results: any[]
  columns: string[]
  execution_time_ms: number
  row_count: number
}

export interface ViewInfo {
  name: string
  description: string
  columns?: string[]
}

export interface AgentResponse {
  answer: string
  sql?: string
  results?: any[]
  execution_time_ms?: number
  note?: string
}

export default api
