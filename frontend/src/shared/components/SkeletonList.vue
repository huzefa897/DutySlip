<template>
  <div
    class="skeleton-list"
    :class="{ 'stats-grid': grid }"
    role="status"
    aria-label="Loading"
  >
    <ContentLoader
      v-for="row in rows"
      :key="row"
      :view-box="`0 0 400 ${height}`"
      :height="height"
      width="100%"
      preserve-aspect-ratio="none"
      primary-color="var(--skeleton-base)"
      secondary-color="var(--skeleton-shine)"
    >
      <rect
        width="400"
        :height="height"
        rx="8"
      />
    </ContentLoader>
  </div>
</template>

<script setup>
import { ContentLoader } from 'vue-content-loader'

defineProps({
  rows: { type: Number, default: 5 },
  height: { type: Number, default: 72 },
  grid: { type: Boolean, default: false },
})
</script>
