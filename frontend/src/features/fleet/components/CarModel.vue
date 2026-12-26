<template>
  <figure class="summary-card car-model">
    <div
      v-if="!id"
      class="car-model__empty"
    >
      <Car
        :size="40"
        aria-hidden="true"
      />
      <p>No 3D model yet. Press Edit to add a Sketchfab link.</p>
    </div>

    <template v-else>
      <div
        v-if="waiting"
        class="car-model__empty"
      >
        <Car
          :size="40"
          aria-hidden="true"
        />
        <p>Your connection looks slow.</p>
        <button
          type="button"
          class="btn-secondary"
          @click="load"
        >
          Load 3D model
        </button>
      </div>
      <iframe
        v-else
        ref="frame"
        :title="`3D model: ${name}`"
        :src="fallback"
        sandbox="allow-scripts allow-same-origin allow-popups"
        allow="autoplay; fullscreen; xr-spatial-tracking"
        allowfullscreen
        referrerpolicy="no-referrer"
      />
      <figcaption>
        <a
          :href="`https://sketchfab.com/models/${id}`"
          target="_blank"
          rel="noopener noreferrer"
        >View on Sketchfab</a>
      </figcaption>
    </template>
  </figure>
</template>

<script setup>
import { nextTick, onMounted, ref } from 'vue'
import { Car } from '@lucide/vue'
import { isSlowConnection } from '../../../shared/utils/connection'
import { showModel } from '../sketchfabViewer'

const props = defineProps({
  // The saved link; give the component a new key when it changes
  link: { type: String, default: '' },
  name: { type: String, required: true },
})

// Only the model's own id is used, never the link as typed
const id = /[0-9a-f]{32}/.exec(props.link)?.[0]
const frame = ref(null)
const waiting = ref(isSlowConnection())
// Only set if the viewer script is unavailable; the zoom is then Sketchfab's own
const fallback = ref(undefined)

async function load() {
  waiting.value = false
  await nextTick()
  showModel(frame.value, id, () => {
    fallback.value = `https://sketchfab.com/models/${id}/embed?autostart=1&autospin=0.2`
  })
}

onMounted(() => {
  if (id && !waiting.value) load()
})
</script>

<style scoped>
.car-model {
  margin: 0;
}

.car-model iframe,
.car-model__empty {
  width: 100%;
  aspect-ratio: 16 / 9;
  border: 0;
  border-radius: var(--radius-field);
}

.car-model__empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 0.75rem;
  padding: 1rem;
  border: 2px dashed var(--border-strong);
  text-align: center;
  font-size: 0.875rem;
  opacity: 0.8;
}

.car-model figcaption {
  margin-top: 0.5rem;
  font-size: 0.75rem;
  opacity: 0.7;
}

.car-model a {
  text-decoration: underline;
}
</style>
