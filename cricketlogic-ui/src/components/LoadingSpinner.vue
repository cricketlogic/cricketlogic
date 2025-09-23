<template>
  <div class="flex items-center justify-center" :class="containerClass">
    <div class="relative">
      <div
        class="animate-spin rounded-full border-4 border-gray-200"
        :class="[
          sizeClass,
          `border-t-${color}-500`
        ]"
      ></div>
      <div v-if="text" class="mt-2 text-center">
        <p class="text-sm text-gray-600 dark:text-gray-400">{{ text }}</p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'

interface Props {
  size?: 'sm' | 'md' | 'lg' | 'xl'
  color?: string
  text?: string
  overlay?: boolean
}

const props = withDefaults(defineProps<Props>(), {
  size: 'md',
  color: 'blue',
  overlay: false
})

const sizeClass = computed(() => {
  const sizes = {
    sm: 'h-4 w-4',
    md: 'h-8 w-8',
    lg: 'h-12 w-12',
    xl: 'h-16 w-16'
  }
  return sizes[props.size]
})

const containerClass = computed(() => {
  if (props.overlay) {
    return 'fixed inset-0 bg-white bg-opacity-75 dark:bg-gray-900 dark:bg-opacity-75 z-50'
  }
  return 'p-4'
})
</script>