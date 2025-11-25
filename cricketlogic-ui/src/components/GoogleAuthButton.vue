<template>
  <div v-if="clientId" class="flex items-center space-x-3">
    <div v-if="isAuthenticated" class="flex items-center space-x-2">
      <img
        v-if="profile?.picture"
        :src="profile.picture"
        class="w-8 h-8 rounded-full border border-surface-200 dark:border-surface-600"
        alt="Profile image"
      />
      <div class="text-sm text-surface-800 dark:text-surface-200">
        <div class="font-semibold">{{ profile?.name || 'Signed in' }}</div>
        <div class="text-xs text-surface-500 dark:text-surface-400">{{ profile?.email }}</div>
      </div>
      <button class="btn btn-sm variant-outline-secondary" @click="signOut">
        Sign out
      </button>
    </div>
    <div v-else>
      <div ref="buttonRef"></div>
    </div>
  </div>
  <div v-else class="text-xs text-surface-500">
    <span class="text-surface-400">Optional:</span> Set <code>VITE_GOOGLE_CLIENT_ID</code> for AI Agent features
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { storeToRefs } from 'pinia'
import { useAuthStore } from '@/stores/auth'

const authStore = useAuthStore()
const { isAuthenticated, profile, clientId } = storeToRefs(authStore)
const buttonRef = ref<HTMLDivElement | null>(null)

const renderButton = () => {
  if (!clientId.value || !buttonRef.value) return
  const google = window.google
  if (!google || !google.accounts || !google.accounts.id) return
  google.accounts.id.initialize({
    client_id: clientId.value,
    callback: (response: google.accounts.id.CredentialResponse) => {
      authStore.handleCredential(response.credential)
    }
  })
  google.accounts.id.renderButton(buttonRef.value, {
    theme: 'outline',
    size: 'medium',
    type: 'standard',
  })
}

const waitForGoogle = () => {
  if (typeof window === 'undefined') return
  if (window.google && window.google.accounts?.id) {
    renderButton()
    return
  }
  setTimeout(waitForGoogle, 300)
}

const signOut = () => {
  authStore.signOut()
  renderButton()
}

onMounted(() => {
  if (!clientId.value || isAuthenticated.value) return
  waitForGoogle()
})
</script>
