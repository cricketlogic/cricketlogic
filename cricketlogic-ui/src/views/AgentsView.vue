<template>
  <div class="space-y-6">
    <!-- Header -->
    <div class="bg-white dark:bg-surface-800 rounded-lg border border-surface-200 dark:border-surface-700 p-6">
      <div class="flex items-center justify-between">
        <div>
          <h1 class="text-2xl font-bold text-surface-900 dark:text-surface-100">AI Agents</h1>
          <p class="text-surface-600 dark:text-surface-400 mt-1">
            Ask questions in natural language and create custom views
            <span class="text-warning-600 dark:text-warning-400 ml-2">⚠️ Authentication required</span>
          </p>
        </div>
        <div class="flex space-x-2">
          <button
            @click="activeAgent = 'query'"
            :class="activeAgent === 'query' ? 'btn variant-filled-primary' : 'btn variant-outline-primary'"
          >
            <MagnifyingGlassIcon class="w-4 h-4 mr-2" />
            Query Agent
          </button>
          <button
            @click="activeAgent = 'view'"
            :class="activeAgent === 'view' ? 'btn variant-filled-secondary' : 'btn variant-outline-secondary'"
          >
            <TableCellsIcon class="w-4 h-4 mr-2" />
            View Creator
          </button>
        </div>
      </div>
    </div>

    <!-- Agent Interface -->
    <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
      <!-- Chat Interface -->
      <div class="lg:col-span-2">
        <div class="bg-white dark:bg-surface-800 rounded-lg border border-surface-200 dark:border-surface-700 h-[600px] flex flex-col">
          <!-- Chat Header -->
          <div class="p-4 border-b border-surface-200 dark:border-surface-700">
            <div class="flex items-center">
              <div class="w-8 h-8 bg-primary-100 dark:bg-primary-900 rounded-full flex items-center justify-center mr-3">
                <ChatBubbleLeftRightIcon class="w-4 h-4 text-primary-600 dark:text-primary-400" />
              </div>
              <div>
                <h3 class="font-semibold">
                  {{ activeAgent === 'query' ? 'Cricket Query Agent' : 'View Creation Agent' }}
                </h3>
                <p class="text-sm text-surface-600 dark:text-surface-400">
                  {{ activeAgent === 'query' ? 'Ask questions about cricket data' : 'Create custom database views' }}
                </p>
              </div>
            </div>
          </div>

          <!-- Chat Messages -->
          <div ref="chatContainer" class="flex-1 overflow-y-auto p-4 space-y-4">
            <div v-for="message in chatMessages" :key="message.id" class="flex" :class="message.role === 'user' ? 'justify-end' : 'justify-start'">
              <div class="max-w-xs lg:max-w-md">
                <div v-if="message.role === 'user'" class="bg-primary-500 text-white rounded-lg p-3">
                  <p class="text-sm">{{ message.content }}</p>
                </div>
                <div v-else class="bg-surface-100 dark:bg-surface-700 rounded-lg p-3">
                  <div v-if="message.loading" class="flex items-center space-x-2">
                    <div class="animate-spin rounded-full h-4 w-4 border-b-2 border-primary-500"></div>
                    <span class="text-sm">Thinking...</span>
                  </div>
                  <div v-else>
                    <p class="text-sm whitespace-pre-wrap">{{ message.content }}</p>
                    <div v-if="message.sql" class="mt-3 p-3 bg-surface-50 dark:bg-surface-800 rounded border">
                      <div class="flex items-center justify-between mb-2">
                        <span class="text-xs font-semibold text-surface-600 dark:text-surface-400">Generated SQL</span>
                        <button @click="copyToClipboard(message.sql)" class="text-xs text-primary-600 hover:text-primary-700">
                          Copy
                        </button>
                      </div>
                      <pre class="text-xs font-mono text-surface-800 dark:text-surface-200 whitespace-pre-wrap">{{ message.sql }}</pre>
                    </div>
                    <div v-if="message.results" class="mt-3">
                      <div class="text-xs font-semibold text-surface-600 dark:text-surface-400 mb-2">Results</div>
                      <div class="overflow-x-auto">
                        <table class="w-full text-xs">
                          <thead>
                            <tr class="border-b border-surface-200 dark:border-surface-600">
                              <th v-for="column in Object.keys(message.results[0] || {})" :key="column" class="text-left py-1 px-2">
                                {{ column }}
                              </th>
                            </tr>
                          </thead>
                          <tbody>
                            <tr v-for="(row, index) in message.results.slice(0, 5)" :key="index" class="border-b border-surface-100 dark:border-surface-700">
                              <td v-for="column in Object.keys(row)" :key="column" class="py-1 px-2">
                                {{ row[column] }}
                              </td>
                            </tr>
                          </tbody>
                        </table>
                        <div v-if="message.results.length > 5" class="text-xs text-surface-500 mt-2">
                          ... and {{ message.results.length - 5 }} more rows
                        </div>
                      </div>
                    </div>
                  </div>
                  <div class="text-xs text-surface-500 mt-2">{{ formatTime(message.timestamp) }}</div>
                </div>
              </div>
            </div>
          </div>

          <!-- Chat Input -->
          <div class="p-4 border-t border-surface-200 dark:border-surface-700">
            <form @submit.prevent="sendMessage" class="flex space-x-2">
              <input
                v-model="currentMessage"
                type="text"
                :placeholder="activeAgent === 'query' ? 'Ask about cricket data...' : 'Describe the view you want to create...'"
                class="flex-1 p-3 border border-surface-300 dark:border-surface-600 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
                :disabled="isProcessing"
              />
              <button
                type="submit"
                :disabled="!currentMessage.trim() || isProcessing"
                class="btn variant-filled-primary"
              >
                <PaperAirplaneIcon class="w-4 h-4" />
              </button>
            </form>
          </div>
        </div>
      </div>

      <!-- Sidebar -->
      <div class="space-y-4">
        <!-- Agent Info -->
        <div class="bg-white dark:bg-surface-800 rounded-lg border border-surface-200 dark:border-surface-700 p-4">
          <h3 class="font-semibold mb-3">
            {{ activeAgent === 'query' ? 'Query Agent' : 'View Creator' }}
          </h3>
          <p class="text-sm text-surface-600 dark:text-surface-400 mb-4">
            {{ activeAgent === 'query'
              ? 'Ask natural language questions about cricket data. The agent will convert your questions into SQL queries and return results.'
              : 'Describe the custom view you want to create. The agent will generate the SQL view definition for you.'
            }}
          </p>
          <div class="space-y-2">
            <div class="flex items-center text-sm">
              <CheckCircleIcon class="w-4 h-4 text-success-500 mr-2" />
              <span>Natural language processing</span>
            </div>
            <div class="flex items-center text-sm">
              <CheckCircleIcon class="w-4 h-4 text-success-500 mr-2" />
              <span>SQL generation</span>
            </div>
            <div class="flex items-center text-sm">
              <CheckCircleIcon class="w-4 h-4 text-success-500 mr-2" />
              <span>Context-aware responses</span>
            </div>
          </div>
        </div>

        <!-- Example Questions/Requests -->
        <div class="bg-white dark:bg-surface-800 rounded-lg border border-surface-200 dark:border-surface-700 p-4">
          <h3 class="font-semibold mb-3">
            {{ activeAgent === 'query' ? 'Example Questions' : 'Example Requests' }}
          </h3>
          <div class="space-y-2">
            <button
              v-for="example in currentExamples"
              :key="example"
              @click="currentMessage = example"
              class="w-full text-left p-2 text-sm bg-surface-50 dark:bg-surface-700 rounded hover:bg-surface-100 dark:hover:bg-surface-600 transition-colors"
            >
              {{ example }}
            </button>
          </div>
        </div>

        <!-- Recent Conversations -->
        <div class="bg-white dark:bg-surface-800 rounded-lg border border-surface-200 dark:border-surface-700 p-4">
          <h3 class="font-semibold mb-3">Recent Conversations</h3>
          <div class="space-y-2">
            <div v-for="conversation in recentConversations" :key="conversation.id" class="p-2 bg-surface-50 dark:bg-surface-700 rounded">
              <div class="text-sm font-medium truncate">{{ conversation.title }}</div>
              <div class="text-xs text-surface-600 dark:text-surface-400">{{ conversation.timestamp }}</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, nextTick, onMounted } from 'vue'
import {
  MagnifyingGlassIcon,
  TableCellsIcon,
  ChatBubbleLeftRightIcon,
  PaperAirplaneIcon,
  CheckCircleIcon
} from '@heroicons/vue/24/outline'
import { apiService } from '@/services/api'

interface ChatMessage {
  id: number
  role: 'user' | 'assistant'
  content: string
  timestamp: Date
  loading?: boolean
  sql?: string
  results?: any[]
}

// Reactive data
const activeAgent = ref<'query' | 'view'>('query')
const currentMessage = ref('')
const isProcessing = ref(false)
const chatContainer = ref<HTMLElement>()
const chatMessages = ref<ChatMessage[]>([
  {
    id: 1,
    role: 'assistant',
    content: activeAgent.value === 'query'
      ? "Hi! I'm your Cricket Query Agent. Ask me anything about cricket data and I'll help you find the answers."
      : "Hello! I'm the View Creation Agent. Describe the custom view you'd like to create and I'll generate the SQL for you.",
    timestamp: new Date()
  }
])

const queryExamples = [
  "Who are the top 10 batsmen by runs scored in ODI matches?",
  "Show me the best bowling figures in Test matches",
  "Which venues have hosted the most matches?",
  "What are the highest partnerships in T20 cricket?",
  "Compare batting averages between different formats"
]

const viewExamples = [
  "Create a view showing batsmen with strike rate above 150 in T20 matches",
  "Show me bowlers with economy rate under 5.0 in ODI cricket",
  "Create a view of matches played in specific cities",
  "Show player performance in ICC tournaments only",
  "Create a view of close matches (decided by less than 5 runs)"
]

const recentConversations = ref([
  { id: 1, title: "Top batsmen analysis", timestamp: "2 hours ago" },
  { id: 2, title: "Bowling performance in Tests", timestamp: "Yesterday" },
  { id: 3, title: "Venue statistics", timestamp: "2 days ago" }
])

// Computed properties
const currentExamples = computed(() => {
  return activeAgent.value === 'query' ? queryExamples : viewExamples
})

// Methods
const sendMessage = async () => {
  if (!currentMessage.value.trim()) return

  const userMessage: ChatMessage = {
    id: Date.now(),
    role: 'user',
    content: currentMessage.value,
    timestamp: new Date()
  }

  chatMessages.value.push(userMessage)
  currentMessage.value = ''
  isProcessing.value = true

  // Add loading message
  const loadingMessage: ChatMessage = {
    id: Date.now() + 1,
    role: 'assistant',
    content: '',
    timestamp: new Date(),
    loading: true
  }
  chatMessages.value.push(loadingMessage)

  await nextTick()
  scrollToBottom()

  try {
    // Remove loading message
    chatMessages.value.pop()

    let response: ChatMessage

    if (activeAgent.value === 'query') {
      // Use the real AI agent for queries
      try {
        const agentResponse = await apiService.askQuestion(userMessage.content)

        response = {
          id: Date.now() + 2,
          role: 'assistant',
          content: agentResponse.answer || 'I was able to process your query.',
          timestamp: new Date(),
          sql: agentResponse.sql,
          results: agentResponse.results
        }
      } catch (error) {
        response = {
          id: Date.now() + 2,
          role: 'assistant',
          content: 'I apologize, but I encountered an error while processing your question. This might be due to the AI agent not being available or a connection issue.',
          timestamp: new Date()
        }
      }
    } else {
      // Use view creation agent
      try {
        const viewResponse = await apiService.createViewFromNaturalLanguage(userMessage.content)

        response = {
          id: Date.now() + 2,
          role: 'assistant',
          content: viewResponse.message || "I've created a custom view based on your requirements. Here's the SQL definition:",
          timestamp: new Date(),
          sql: viewResponse.sql || viewResponse.definition
        }
      } catch (error) {
        response = {
          id: Date.now() + 2,
          role: 'assistant',
          content: 'I apologize, but I encountered an error while creating the view. This might be due to the AI agent not being available or a connection issue.',
          timestamp: new Date()
        }
      }
    }

    chatMessages.value.push(response)

  } catch (error) {
    chatMessages.value.push({
      id: Date.now() + 2,
      role: 'assistant',
      content: 'Sorry, I encountered an error processing your request. Please check your connection and try again.',
      timestamp: new Date()
    })
  } finally {
    isProcessing.value = false
    await nextTick()
    scrollToBottom()
  }
}


const scrollToBottom = () => {
  if (chatContainer.value) {
    chatContainer.value.scrollTop = chatContainer.value.scrollHeight
  }
}

const formatTime = (date: Date) => {
  return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
}

const copyToClipboard = async (text: string) => {
  try {
    await navigator.clipboard.writeText(text)
    // Could show a toast notification here
  } catch (err) {
    console.error('Failed to copy text: ', err)
  }
}

onMounted(() => {
  scrollToBottom()
})
</script>