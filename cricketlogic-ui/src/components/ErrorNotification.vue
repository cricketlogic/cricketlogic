<template>
  <div
    v-if="visible"
    class="fixed top-4 right-4 z-50 max-w-sm bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded-lg shadow-lg"
  >
    <div class="flex items-start">
      <ExclamationTriangleIcon class="w-5 h-5 mr-2 mt-0.5 flex-shrink-0" />
      <div class="flex-1">
        <p class="font-medium text-sm">{{ title }}</p>
        <p v-if="message" class="text-sm mt-1">{{ message }}</p>
      </div>
      <button
        @click="close"
        class="ml-2 text-red-500 hover:text-red-700"
      >
        <XMarkIcon class="w-4 h-4" />
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue'
import { ExclamationTriangleIcon, XMarkIcon } from '@heroicons/vue/24/outline'

interface Props {
  show: boolean
  title: string
  message?: string
  autoClose?: boolean
  duration?: number
}

const props = withDefaults(defineProps<Props>(), {
  autoClose: true,
  duration: 5000
})

const emit = defineEmits<{
  close: []
}>()

const visible = ref(false)
let timeoutId: number | null = null

const close = () => {
  visible.value = false
  emit('close')
}

watch(() => props.show, (newValue) => {
  visible.value = newValue

  if (newValue && props.autoClose) {
    if (timeoutId) {
      clearTimeout(timeoutId)
    }
    timeoutId = window.setTimeout(() => {
      close()
    }, props.duration)
  }
})
</script>