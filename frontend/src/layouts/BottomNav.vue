<template>
  <nav class="floating-nav">
    <div class="nav-brand">
      <img
        class="nav-brand__logo"
        :src="brandLogo"
        alt="ST logo"
      >
      <button
        type="button"
        class="icon-btn nav-brand__toggle"
        :aria-label="collapsed ? 'Expand sidebar' : 'Collapse sidebar'"
        :aria-expanded="!collapsed"
        @click="collapsed = !collapsed"
      >
        <component
          :is="collapsed ? PanelLeftOpen : PanelLeftClose"
          :size="16"
        />
      </button>
    </div>
    <div class="floating-nav__inner">
      <div class="floating-nav__item">
        <DropdownMenuRoot>
          <DropdownMenuTrigger
            class="floating-nav__link nav-create"
            aria-label="Create"
            :title="collapsed ? 'Create' : undefined"
          >
            <Plus
              class="floating-nav__icon"
              :stroke-width="2"
              aria-hidden="true"
            />
            <span class="floating-nav__label">Create</span>
            <ChevronDown
              class="nav-create__chevron"
              :size="16"
              aria-hidden="true"
            />
          </DropdownMenuTrigger>
          <DropdownMenuPortal>
            <DropdownMenuContent
              class="nav-menu"
              :side="isNarrow ? 'top' : 'right'"
              align="start"
              :side-offset="12"
            >
              <DropdownMenuItem
                v-for="action in createActions"
                :key="action.to"
                as-child
              >
                <router-link
                  :to="action.to"
                  class="nav-menu__item"
                >
                  <component
                    :is="action.icon"
                    :size="16"
                    aria-hidden="true"
                  />
                  {{ action.label }}
                </router-link>
              </DropdownMenuItem>
            </DropdownMenuContent>
          </DropdownMenuPortal>
        </DropdownMenuRoot>
      </div>
      <div
        v-for="item in items"
        :key="item.label"
        class="floating-nav__item"
      >
        <router-link
          :to="item.to"
          class="floating-nav__link"
          :class="{ 'is-active': isActive(item) }"
          :title="collapsed ? item.label : undefined"
          :aria-label="item.label"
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
import { onUnmounted, ref, watchEffect } from 'vue'
import { Building2, Car, ChevronDown, House, PanelLeftClose, PanelLeftOpen, Plus, Settings } from '@lucide/vue'
import DutySlipIcon from '../features/duty-slips/components/DutySlipIcon.vue'
import InvoiceIcon from '../features/invoices/components/InvoiceIcon.vue'
import brandLogo from '../assets/brand-logo.png'
import {
  DropdownMenuContent, DropdownMenuItem, DropdownMenuPortal, DropdownMenuRoot, DropdownMenuTrigger,
} from 'reka-ui'
import { useRoute } from 'vue-router'

const route = useRoute()

// Remembered between visits; the width itself is set in style.css
const collapsed = ref(localStorage.getItem('nav-collapsed') === 'true')

watchEffect(() => {
  localStorage.setItem('nav-collapsed', collapsed.value)
  document.documentElement.classList.toggle('nav-collapsed', collapsed.value)
})

const createActions = [
  { label: 'Duty Slip', to: '/duty-slips/create', icon: DutySlipIcon },
  { label: 'Invoice', to: '/invoices/create', icon: InvoiceIcon },
]

// On phones the nav is a bottom bar, so the menu opens upwards
const narrow = window.matchMedia('(max-width: 767px)')
const isNarrow = ref(narrow.matches)
const onResize = event => { isNarrow.value = event.matches }
narrow.addEventListener('change', onResize)
onUnmounted(() => narrow.removeEventListener('change', onResize))

const items = [
  { label: 'Home', to: '/', match: ['/'], icon: House },
  { label: 'Duty Slips', to: '/duty-slips', match: ['/duty-slips', '/duty-slips/create'], dynamic: /^\/duty-slips\/[^/]+$/, icon: DutySlipIcon },
  { label: 'Invoices', to: '/invoices', match: ['/invoices', '/invoices/create'], dynamic: /^\/invoices\/[^/]+(\/edit)?$/, icon: InvoiceIcon },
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
