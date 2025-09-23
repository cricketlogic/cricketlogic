<template>
  <div class="space-y-6">
    <!-- Header -->
    <div class="bg-white dark:bg-surface-800 rounded-lg border border-surface-200 dark:border-surface-700 p-6">
      <div class="flex items-center justify-between">
        <div>
          <h1 class="text-2xl font-bold text-surface-900 dark:text-surface-100">Views Manager</h1>
          <p class="text-surface-600 dark:text-surface-400 mt-1">Manage predefined and custom database views</p>
        </div>
        <div class="flex space-x-2">
          <button
            @click="showCreateModal = true"
            class="btn variant-filled-primary"
          >
            <PlusIcon class="w-4 h-4 mr-2" />
            Create View
          </button>
          <button
            @click="refreshViews"
            class="btn variant-outline-secondary"
          >
            <ArrowPathIcon class="w-4 h-4 mr-2" />
            Refresh
          </button>
        </div>
      </div>
    </div>

    <!-- Views Tabs -->
    <div class="bg-white dark:bg-surface-800 rounded-lg border border-surface-200 dark:border-surface-700">
      <div class="border-b border-surface-200 dark:border-surface-700">
        <nav class="flex space-x-8 px-6">
          <button
            @click="activeTab = 'predefined'"
            :class="activeTab === 'predefined'
              ? 'border-primary-500 text-primary-600 dark:text-primary-400'
              : 'border-transparent text-surface-500 hover:text-surface-700 dark:hover:text-surface-300'"
            class="py-4 px-1 border-b-2 font-medium text-sm transition-colors"
          >
            Predefined Views ({{ predefinedViews.length }})
          </button>
          <button
            @click="activeTab = 'custom'"
            :class="activeTab === 'custom'
              ? 'border-primary-500 text-primary-600 dark:text-primary-400'
              : 'border-transparent text-surface-500 hover:text-surface-700 dark:hover:text-surface-300'"
            class="py-4 px-1 border-b-2 font-medium text-sm transition-colors"
          >
            Custom Views ({{ customViews.length }})
          </button>
        </nav>
      </div>

      <!-- Views Content -->
      <div class="p-6">
        <!-- Predefined Views -->
        <div v-if="activeTab === 'predefined'" class="space-y-4">
          <div v-for="view in predefinedViews" :key="view.name" class="border border-surface-200 dark:border-surface-700 rounded-lg p-4">
            <div class="flex items-start justify-between">
              <div class="flex-1">
                <div class="flex items-center space-x-3">
                  <h3 class="text-lg font-semibold text-surface-900 dark:text-surface-100">{{ view.name }}</h3>
                  <span class="px-2 py-1 bg-primary-100 dark:bg-primary-900 text-primary-700 dark:text-primary-300 text-xs font-medium rounded">
                    Predefined
                  </span>
                </div>
                <p class="text-surface-600 dark:text-surface-400 mt-2">{{ view.description }}</p>

                <div class="mt-3 flex flex-wrap gap-2">
                  <span v-for="column in view.columns" :key="column"
                        class="px-2 py-1 bg-surface-100 dark:bg-surface-700 text-surface-700 dark:text-surface-300 text-xs rounded">
                    {{ column }}
                  </span>
                </div>
              </div>

              <div class="flex space-x-2 ml-4">
                <button
                  @click="queryView(view)"
                  class="btn btn-sm variant-outline-primary"
                >
                  <EyeIcon class="w-4 h-4 mr-1" />
                  Query
                </button>
                <button
                  @click="showViewDefinition(view)"
                  class="btn btn-sm variant-outline-secondary"
                >
                  <CodeBracketIcon class="w-4 h-4 mr-1" />
                  Definition
                </button>
              </div>
            </div>
          </div>
        </div>

        <!-- Custom Views -->
        <div v-if="activeTab === 'custom'" class="space-y-4">
          <div v-if="customViews.length === 0" class="text-center py-8">
            <TableCellsIcon class="w-12 h-12 text-surface-400 mx-auto mb-4" />
            <h3 class="text-lg font-medium text-surface-900 dark:text-surface-100 mb-2">No custom views yet</h3>
            <p class="text-surface-600 dark:text-surface-400 mb-4">Create your first custom view to get started</p>
            <button
              @click="showCreateModal = true"
              class="btn variant-filled-primary"
            >
              <PlusIcon class="w-4 h-4 mr-2" />
              Create Your First View
            </button>
          </div>

          <div v-for="view in customViews" :key="view.name" class="border border-surface-200 dark:border-surface-700 rounded-lg p-4">
            <div class="flex items-start justify-between">
              <div class="flex-1">
                <div class="flex items-center space-x-3">
                  <h3 class="text-lg font-semibold text-surface-900 dark:text-surface-100">{{ view.name }}</h3>
                  <span class="px-2 py-1 bg-secondary-100 dark:bg-secondary-900 text-secondary-700 dark:text-secondary-300 text-xs font-medium rounded">
                    Custom
                  </span>
                </div>
                <p class="text-surface-600 dark:text-surface-400 mt-2">{{ view.description }}</p>
                <div class="text-sm text-surface-500 dark:text-surface-400 mt-1">
                  Created {{ formatDate(view.created_at) }}
                </div>
              </div>

              <div class="flex space-x-2 ml-4">
                <button
                  @click="queryView(view)"
                  class="btn btn-sm variant-outline-primary"
                >
                  <EyeIcon class="w-4 h-4 mr-1" />
                  Query
                </button>
                <button
                  @click="editView(view)"
                  class="btn btn-sm variant-outline-secondary"
                >
                  <PencilIcon class="w-4 h-4 mr-1" />
                  Edit
                </button>
                <button
                  @click="deleteView(view)"
                  class="btn btn-sm variant-outline-error"
                >
                  <TrashIcon class="w-4 h-4 mr-1" />
                  Delete
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Create/Edit View Modal -->
    <div v-if="showCreateModal || editingView" class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div class="bg-white dark:bg-surface-800 rounded-lg border border-surface-200 dark:border-surface-700 w-full max-w-4xl max-h-[90vh] overflow-hidden">
        <div class="p-6 border-b border-surface-200 dark:border-surface-700">
          <div class="flex items-center justify-between">
            <h2 class="text-xl font-semibold">
              {{ editingView ? 'Edit View' : 'Create New View' }}
            </h2>
            <button
              @click="closeModal"
              class="text-surface-400 hover:text-surface-600 dark:hover:text-surface-300"
            >
              <XMarkIcon class="w-6 h-6" />
            </button>
          </div>
        </div>

        <div class="p-6 overflow-y-auto max-h-[calc(90vh-120px)]">
          <div class="space-y-4">
            <!-- View Details -->
            <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label class="block text-sm font-medium text-surface-900 dark:text-surface-100 mb-2">
                  View Name
                </label>
                <input
                  v-model="viewForm.name"
                  type="text"
                  class="w-full p-3 border border-surface-300 dark:border-surface-600 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
                  placeholder="my_custom_view"
                />
              </div>
              <div>
                <label class="block text-sm font-medium text-surface-900 dark:text-surface-100 mb-2">
                  Creation Method
                </label>
                <select
                  v-model="viewForm.method"
                  class="w-full p-3 border border-surface-300 dark:border-surface-600 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
                >
                  <option value="sql">SQL Definition</option>
                  <option value="natural">Natural Language</option>
                </select>
              </div>
            </div>

            <div>
              <label class="block text-sm font-medium text-surface-900 dark:text-surface-100 mb-2">
                Description
              </label>
              <input
                v-model="viewForm.description"
                type="text"
                class="w-full p-3 border border-surface-300 dark:border-surface-600 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
                placeholder="Describe what this view shows..."
              />
            </div>

            <!-- SQL or Natural Language Input -->
            <div v-if="viewForm.method === 'sql'">
              <label class="block text-sm font-medium text-surface-900 dark:text-surface-100 mb-2">
                SQL Definition
              </label>
              <textarea
                v-model="viewForm.sql"
                rows="10"
                class="w-full p-3 border border-surface-300 dark:border-surface-600 rounded-lg font-mono text-sm focus:ring-2 focus:ring-primary-500 focus:border-transparent"
                placeholder="SELECT &#10;  column1,&#10;  column2&#10;FROM table_name&#10;WHERE condition"
              ></textarea>
            </div>

            <div v-if="viewForm.method === 'natural'">
              <label class="block text-sm font-medium text-surface-900 dark:text-surface-100 mb-2">
                Natural Language Description
              </label>
              <textarea
                v-model="viewForm.naturalDescription"
                rows="4"
                class="w-full p-3 border border-surface-300 dark:border-surface-600 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
                placeholder="Describe the view you want to create, e.g., 'Show me batsmen with strike rate above 150 in T20 matches'"
              ></textarea>
              <button
                @click="generateSQLFromNatural"
                :disabled="!viewForm.naturalDescription.trim() || isGenerating"
                class="mt-2 btn variant-outline-primary"
              >
                <SparklesIcon class="w-4 h-4 mr-2" />
                {{ isGenerating ? 'Generating...' : 'Generate SQL' }}
              </button>

              <div v-if="viewForm.sql" class="mt-4">
                <label class="block text-sm font-medium text-surface-900 dark:text-surface-100 mb-2">
                  Generated SQL
                </label>
                <textarea
                  v-model="viewForm.sql"
                  rows="8"
                  class="w-full p-3 border border-surface-300 dark:border-surface-600 rounded-lg font-mono text-sm focus:ring-2 focus:ring-primary-500 focus:border-transparent"
                ></textarea>
              </div>
            </div>
          </div>
        </div>

        <div class="p-6 border-t border-surface-200 dark:border-surface-700 flex justify-end space-x-2">
          <button
            @click="closeModal"
            class="btn variant-outline-secondary"
          >
            Cancel
          </button>
          <button
            @click="saveView"
            :disabled="!canSave"
            class="btn variant-filled-primary"
          >
            {{ editingView ? 'Update' : 'Create' }} View
          </button>
        </div>
      </div>
    </div>

    <!-- View Definition Modal -->
    <div v-if="showDefinitionModal" class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div class="bg-white dark:bg-surface-800 rounded-lg border border-surface-200 dark:border-surface-700 w-full max-w-4xl max-h-[90vh] overflow-hidden">
        <div class="p-6 border-b border-surface-200 dark:border-surface-700">
          <div class="flex items-center justify-between">
            <h2 class="text-xl font-semibold">View Definition: {{ selectedView?.name }}</h2>
            <button
              @click="showDefinitionModal = false"
              class="text-surface-400 hover:text-surface-600 dark:hover:text-surface-300"
            >
              <XMarkIcon class="w-6 h-6" />
            </button>
          </div>
        </div>
        <div class="p-6">
          <pre class="bg-surface-50 dark:bg-surface-900 p-4 rounded-lg font-mono text-sm overflow-x-auto">{{ selectedView?.definition }}</pre>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import {
  PlusIcon,
  ArrowPathIcon,
  EyeIcon,
  CodeBracketIcon,
  PencilIcon,
  TrashIcon,
  XMarkIcon,
  TableCellsIcon,
  SparklesIcon
} from '@heroicons/vue/24/outline'
import { apiService } from '@/services/api'

interface View {
  name: string
  description: string
  columns?: string[]
  definition?: string
  created_at?: Date
  is_predefined?: boolean
}

// Reactive data
const activeTab = ref<'predefined' | 'custom'>('predefined')
const showCreateModal = ref(false)
const showDefinitionModal = ref(false)
const editingView = ref<View | null>(null)
const selectedView = ref<View | null>(null)
const isGenerating = ref(false)

const viewForm = ref({
  name: '',
  description: '',
  method: 'sql',
  sql: '',
  naturalDescription: ''
})

const predefinedViews = ref<View[]>([])
const customViews = ref<View[]>([])
const loadingViews = ref(true)

// Load views from API
const loadViews = async () => {
  try {
    loadingViews.value = true

    // Load predefined views
    const predefinedData = await apiService.getPredefinedViews()
    predefinedViews.value = predefinedData.map(view => ({
      ...view,
      is_predefined: true
    }))

    // For now, custom views are stored locally
    // In a real app, you'd load these from the backend too
    customViews.value = JSON.parse(localStorage.getItem('customViews') || '[]')

  } catch (error) {
    console.error('Failed to load views:', error)
    // Fallback data
    predefinedViews.value = [
      {
        name: 'batting_performance',
        description: 'Comprehensive batting statistics including runs, average, strike rate, fours, sixes, etc.',
        columns: ['batsman', 'team', 'runs_scored', 'average', 'strike_rate', 'fours', 'sixes', 'matches'],
        is_predefined: true
      },
      {
        name: 'bowling_performance',
        description: 'Detailed bowling statistics including wickets, economy, average, strike rate, etc.',
        columns: ['bowler', 'team', 'wickets_taken', 'economy_rate', 'bowling_average', 'balls_bowled'],
        is_predefined: true
      }
    ]
  } finally {
    loadingViews.value = false
  }
}

// Computed properties
const canSave = computed(() => {
  return viewForm.value.name.trim() && viewForm.value.description.trim() && viewForm.value.sql.trim()
})

// Methods
const refreshViews = () => {
  loadViews()
}

const queryView = (view: View) => {
  // Navigate to explorer with this view
  console.log('Querying view:', view.name)
}

const showViewDefinition = async (view: View) => {
  selectedView.value = view

  // Try to load the actual definition from API
  if (!view.definition && view.is_predefined) {
    try {
      const definition = await apiService.getViewDefinition(view.name)
      view.definition = definition
    } catch (error) {
      console.error('Failed to load view definition:', error)
      view.definition = 'View definition not available'
    }
  }

  showDefinitionModal.value = true
}

const editView = (view: View) => {
  editingView.value = view
  viewForm.value = {
    name: view.name,
    description: view.description,
    method: 'sql',
    sql: view.definition || '',
    naturalDescription: ''
  }
}

const deleteView = (view: View) => {
  if (confirm(`Are you sure you want to delete the view "${view.name}"?`)) {
    const index = customViews.value.findIndex(v => v.name === view.name)
    if (index > -1) {
      customViews.value.splice(index, 1)
    }
  }
}

const closeModal = () => {
  showCreateModal.value = false
  editingView.value = null
  viewForm.value = {
    name: '',
    description: '',
    method: 'sql',
    sql: '',
    naturalDescription: ''
  }
}

const generateSQLFromNatural = async () => {
  if (!viewForm.value.naturalDescription.trim()) return

  isGenerating.value = true
  try {
    // Use the real API to generate SQL from natural language
    const response = await apiService.createViewFromNaturalLanguage(viewForm.value.naturalDescription)
    viewForm.value.sql = response.sql || response.definition || ''
  } catch (error) {
    console.error('Failed to generate SQL:', error)
    // Provide a helpful error message
    alert('Failed to generate SQL from description. Please try rephrasing your request or write the SQL manually.')
  } finally {
    isGenerating.value = false
  }
}

const saveView = async () => {
  try {
    const viewData = {
      name: viewForm.value.name,
      sql: viewForm.value.sql
    }

    // Try to create the view on the backend
    await apiService.createView(viewData)

    const newView: View = {
      name: viewForm.value.name,
      description: viewForm.value.description,
      definition: viewForm.value.sql,
      created_at: new Date(),
      is_predefined: false
    }

    if (editingView.value) {
      // Update existing view
      const index = customViews.value.findIndex(v => v.name === editingView.value!.name)
      if (index > -1) {
        customViews.value[index] = newView
      }
    } else {
      // Add new view
      customViews.value.push(newView)
    }

    // Save to localStorage as backup
    localStorage.setItem('customViews', JSON.stringify(customViews.value))

    closeModal()
  } catch (error) {
    console.error('Failed to save view:', error)
    alert('Failed to save view. Please check your SQL syntax and try again.')
  }
}

onMounted(() => {
  loadViews()
})

const formatDate = (date: Date | undefined) => {
  if (!date) return 'Unknown'
  return date.toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric'
  })
}
</script>