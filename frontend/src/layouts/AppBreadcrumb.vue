<template>
  <nav
    v-if="crumbs.length"
    class="breadcrumb no-print"
    aria-label="Breadcrumb"
  >
    <ol>
      <li
        v-for="(crumb, index) in crumbs"
        :key="crumb.to"
      >
        <ChevronRight
          v-if="index"
          :size="12"
          aria-hidden="true"
        />
        <router-link
          v-if="index < crumbs.length - 1"
          :to="{ path: crumb.to, query: crumb.to.startsWith('/duty-slips/create') ? route.query : {} }"
        >
          {{ crumb.label }}
        </router-link>
        <span
          v-else
          aria-current="page"
        >{{ crumb.label }}</span>
      </li>
    </ol>
  </nav>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { ChevronRight } from '@lucide/vue'

const route = useRoute()

const labels = {
  '/duty-slips': 'Duty Slips',
  '/duty-slips/create': 'New Duty Slip',
  '/duty-slips/create/guest': 'Guest',
  '/duty-slips/create/trip': 'Trip',
  '/duty-slips/print': 'Print',
  '/invoices': 'Invoices',
  '/invoices/create': 'New Invoice',
  '/cars': 'Cars',
  '/cars/new': 'New Car',
  '/companies': 'Companies',
  '/settings': 'Settings',
  '/settings/backup': 'Backup',
}

// One crumb per path segment, after Home. The dashboard itself shows none.
const crumbs = computed(() => {
  const parts = route.path.split('/').filter(Boolean)
  if (!parts.length) return []

  return [
    { to: '/', label: 'Home' },
    ...parts.map((_, index) => {
      const to = `/${parts.slice(0, index + 1).join('/')}`
      return { to, label: labels[to] || (parts[index] === 'edit' ? 'Edit' : 'Details') }
    }),
  ]
})
</script>
