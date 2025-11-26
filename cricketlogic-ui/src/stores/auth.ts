import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { setAuthToken } from '@/services/api'

interface TokenProfile {
  name?: string
  email?: string
  picture?: string
}

const STORAGE_KEY = 'cricketlogic_id_token'
const CLIENT_ID = import.meta.env.VITE_GOOGLE_CLIENT_ID

function parseJwt(token: string): TokenProfile | null {
  try {
    const payload = token.split('.')[1]
    const normalized = payload.replace(/-/g, '+').replace(/_/g, '/')
    const decoded = decodeURIComponent(
      atob(normalized)
        .split('')
        .map((c) => `%${`00${c.charCodeAt(0).toString(16)}`.slice(-2)}`)
        .join('')
    )
    return JSON.parse(decoded)
  } catch {
    return null
  }
}

export const useAuthStore = defineStore('auth', () => {
  const idToken = ref<string | null>(null)
  const profile = ref<TokenProfile | null>(null)
  const isAuthenticated = computed(() => !!idToken.value)

  const applyToken = (token: string | null) => {
    idToken.value = token
    setAuthToken(token)
    if (token) {
      localStorage.setItem(STORAGE_KEY, token)
      profile.value = parseJwt(token)
    } else {
      localStorage.removeItem(STORAGE_KEY)
      profile.value = null
    }
  }

  const initialize = () => {
    if (typeof window === 'undefined') return
    const stored = localStorage.getItem(STORAGE_KEY)
    if (stored) {
      console.log('Restoring auth token from localStorage')
      applyToken(stored)
    } else {
      console.log('No stored auth token found')
    }
  }

  const handleCredential = (credential: string) => {
    applyToken(credential)
  }

  const signOut = () => {
    applyToken(null)
    if (typeof window !== 'undefined' && window.google && window.google.accounts?.id) {
      window.google.accounts.id.disableAutoSelect()
    }
  }

  const clientId = ref(CLIENT_ID)

  return {
    idToken,
    profile,
    isAuthenticated,
    initialize,
    handleCredential,
    signOut,
    clientId
  }
})
