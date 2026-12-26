<template>
  <nav class="floating-nav">
    <div class="floating-nav__inner">
      <div
        v-for="item in items"
        :key="item.label"
        class="floating-nav__item"
      >
        <router-link
          :to="item.to"
          class="floating-nav__link"
          :class="{ 'is-active': isActive(item) }"
        >
          <component
            :is="item.icon"
            class="floating-nav__icon"
            :stroke-width="1.8"
            aria-hidden="true"
          />
          <span class="floating-nav__label">{{ item.label }}</span>
        </router-link>
      </div>
    </div>
  </nav>
</template>

<script setup>
import { Building2, Car, FileText, House, List, Settings } from '@lucide/vue'
import { useRoute } from 'vue-router'

const route = useRoute()

const items = [
  { label: 'Home', to: '/', match: ['/'], icon: House },
  { label: 'Duty Slips', to: '/duty-slips', match: ['/duty-slips', '/duty-slips/create'], icon: List },
  { label: 'Invoices', to: '/invoices', match: ['/invoices', '/invoices/create'], dynamic: /^\/invoices\/[^/]+$/, icon: FileText },
  { label: 'Cars', to: '/cars', match: ['/cars'], icon: Car },
  { label: 'Companies', to: '/companies', match: ['/companies'], icon: Building2 },
  { label: 'Settings', to: '/settings', match: ['/settings'], icon: Settings },
]

function isActive(item) {
  if (item.match.includes(route.path)) return true
  if (item.dynamic && item.dynamic.test(route.path)) return true
  return false
}
</script>
