<script setup lang="ts">
import { RouterView } from 'vue-router'
import DashboardLayout from './components/DashboardLayout.vue'
</script>

<template>
  <div class="min-h-screen">
    <DashboardLayout>
      <RouterView />
    </DashboardLayout>
  </div>
</template>
