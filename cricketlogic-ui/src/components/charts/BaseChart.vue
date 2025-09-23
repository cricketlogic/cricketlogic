<template>
  <div class="w-full h-full">
    <canvas ref="chartCanvas"></canvas>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onBeforeUnmount, watch } from 'vue'
import { Chart, registerables, type ChartConfiguration } from 'chart.js'

// Register Chart.js components
Chart.register(...registerables)

interface Props {
  config: ChartConfiguration
  data?: any
  options?: any
}

const props = defineProps<Props>()
const emit = defineEmits<{
  chartCreated: [chart: Chart]
  chartDestroyed: []
}>()

const chartCanvas = ref<HTMLCanvasElement>()
let chart: Chart | null = null

const createChart = () => {
  if (!chartCanvas.value) return

  // Destroy existing chart
  if (chart) {
    chart.destroy()
  }

  // Create new chart
  chart = new Chart(chartCanvas.value, {
    ...props.config,
    data: props.data || props.config.data,
    options: {
      responsive: true,
      maintainAspectRatio: false,
      ...props.config.options,
      ...props.options,
    },
  })

  emit('chartCreated', chart)
}

const destroyChart = () => {
  if (chart) {
    chart.destroy()
    chart = null
    emit('chartDestroyed')
  }
}

const updateChart = () => {
  if (chart && props.data) {
    chart.data = props.data
    chart.update()
  }
}

// Watch for data changes
watch(() => props.data, updateChart, { deep: true })
watch(() => props.config, createChart, { deep: true })

onMounted(() => {
  createChart()
})

onBeforeUnmount(() => {
  destroyChart()
})

// Expose methods
defineExpose({
  chart: () => chart,
  updateChart,
  destroyChart,
})
</script>