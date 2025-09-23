<template>
  <div class="bg-white dark:bg-surface-800 rounded-lg border border-surface-200 dark:border-surface-700 p-6">
    <div class="flex items-center justify-between mb-4">
      <h3 class="text-lg font-semibold text-surface-900 dark:text-surface-100">{{ title }}</h3>
      <div class="flex space-x-2">
        <select
          v-model="selectedType"
          @change="updateChartType"
          class="text-sm border border-surface-300 dark:border-surface-600 rounded px-2 py-1"
        >
          <option value="bar">Bar Chart</option>
          <option value="line">Line Chart</option>
          <option value="pie">Pie Chart</option>
          <option value="doughnut">Doughnut Chart</option>
        </select>
      </div>
    </div>

    <div class="h-64">
      <BaseChart
        ref="baseChart"
        :config="chartConfig"
        :data="chartData"
        @chart-created="onChartCreated"
      />
    </div>

    <div v-if="loading" class="absolute inset-0 bg-white dark:bg-surface-800 bg-opacity-75 flex items-center justify-center rounded-lg">
      <div class="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-500"></div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import BaseChart from './BaseChart.vue'
import type { ChartConfiguration, ChartOptions } from 'chart.js'

interface DataPoint {
  label: string
  value: number
  color?: string
}

interface Props {
  title: string
  data: DataPoint[]
  type?: 'bar' | 'line' | 'pie' | 'doughnut'
  loading?: boolean
  colors?: string[]
}

const props = withDefaults(defineProps<Props>(), {
  type: 'bar',
  loading: false,
  colors: () => [
    '#3B82F6', // blue
    '#EF4444', // red
    '#10B981', // green
    '#F59E0B', // yellow
    '#8B5CF6', // purple
    '#F97316', // orange
    '#06B6D4', // cyan
    '#84CC16', // lime
  ]
})

const baseChart = ref()
const selectedType = ref(props.type)

const chartData = computed(() => {
  const labels = props.data.map(item => item.label)
  const values = props.data.map(item => item.value)
  const colors = props.data.map((item, index) =>
    item.color || props.colors[index % props.colors.length]
  )

  return {
    labels,
    datasets: [{
      label: props.title,
      data: values,
      backgroundColor: selectedType.value === 'line' ? colors[0] + '20' : colors,
      borderColor: colors,
      borderWidth: selectedType.value === 'line' ? 2 : 1,
      fill: selectedType.value === 'line' ? false : true,
    }]
  }
})

const chartConfig = computed((): ChartConfiguration => {
  const baseOptions: ChartOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        display: ['pie', 'doughnut'].includes(selectedType.value),
        position: 'bottom' as const,
      },
      title: {
        display: false,
      },
    },
  }

  // Type-specific configurations
  if (['bar', 'line'].includes(selectedType.value)) {
    (baseOptions as any).scales = {
      y: {
        beginAtZero: true,
        grid: {
          color: 'rgba(156, 163, 175, 0.2)',
        },
        ticks: {
          color: 'rgba(107, 114, 128, 0.8)',
        },
      },
      x: {
        grid: {
          color: 'rgba(156, 163, 175, 0.2)',
        },
        ticks: {
          color: 'rgba(107, 114, 128, 0.8)',
        },
      },
    }
  }

  return {
    type: selectedType.value as any,
    data: chartData.value,
    options: baseOptions
  }
})

const updateChartType = () => {
  // Chart will be recreated due to config reactivity
}

const onChartCreated = (chart: any) => {
  // Chart created callback
  console.log('Chart created:', chart)
}

// Watch for theme changes and update colors
watch(() => selectedType.value, () => {
  // Force chart recreation when type changes
})
</script>