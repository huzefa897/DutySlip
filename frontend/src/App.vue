<template>
  <div class="app-shell">
    <BottomNav />

    <div
      v-if="notification.message.value"
      class="app-banner px-6 py-3 flex items-center justify-between text-sm"
      :class="notification.type.value === 'success'
        ? 'text-[var(--success)]'
        : 'text-[var(--danger)]'"
    >
      <span>{{ notification.message.value }}</span>
      <button
        class="text-lg leading-none opacity-60 hover:opacity-100 transition-opacity"
        @click="clearNotification"
      >
        <X :size="18" />
      </button>
    </div>

    <!-- Page Content -->
    <main class="app-main">
      <AppBreadcrumb />
      <router-view v-slot="{ Component, route }">
        <div
          :key="route.meta.viewKey ? `${route.meta.viewKey}:${route.query.draft}` : route.fullPath"
          class="app-route-view"
        >
          <component :is="Component" />
        </div>
      </router-view>
    </main>
  </div>
</template>

<script setup>
import { X } from '@lucide/vue'
import { onMounted } from 'vue'
import BottomNav from './layouts/BottomNav.vue'
import AppBreadcrumb from './layouts/AppBreadcrumb.vue'
import { notification, clearNotification } from './shared/stores/notification'
import { setCurrency } from './shared/stores/currency'
import { getSettings } from './features/settings/api'

onMounted(async () => {
  try {
    const res = await getSettings()
    setCurrency(res.data.currency || 'USD')
  } catch {
    // settings not configured yet
  }
})
</script>
