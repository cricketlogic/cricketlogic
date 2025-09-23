<script setup lang="ts">
import { RouterView } from 'vue-router'
import DashboardLayout from './components/DashboardLayout.vue'
</script>

<template>
  <div class="min-h-screen bg-surface-50 dark:bg-surface-900">
    <DashboardLayout>
      <RouterView />
    </DashboardLayout>
  </div>
</template>
