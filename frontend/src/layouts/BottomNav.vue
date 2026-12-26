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

      <CollapsibleRoot
        v-model:open="draftsOpen"
        class="nav-drafts"
      >
        <CollapsibleTrigger class="nav-drafts__heading">
          <span>Drafts</span>
          <ChevronDown
            class="nav-drafts__chevron"
            :size="16"
            aria-hidden="true"
          />
        </CollapsibleTrigger>
        <CollapsibleContent
          class="nav-drafts__list"
          @scroll="loadMore"
        >
          <router-link
            v-for="draft in drafts"
            :key="draft.id"
            :to="{ path: '/duty-slips/create/trip', query: { draft: draft.id } }"
            class="nav-drafts__item"
            :class="{ 'is-active': route.query.draft === draft.id }"
          >
            <DutySlipIcon
              :size="16"
              aria-hidden="true"
            />
            <span>
              <strong>{{ [draft.data.companyName, draft.data.form?.guest_name].filter(Boolean).join(' - ') }}</strong>
              <small>{{ formatDate(draft.data.form?.date) }}</small>
            </span>
          </router-link>
          <p
            v-if="loading"
            class="nav-drafts__note"
          >
            Loading...
          </p>
          <p
            v-else-if="failed"
            class="nav-drafts__note error"
          >
            Could not load drafts.
          </p>
          <p
            v-else-if="!drafts.length"
            class="nav-drafts__note"
          >
            No drafts.
          </p>
        </CollapsibleContent>
      </CollapsibleRoot>
    </div>
  </nav>
</template>

<script setup>
import { formatDate } from '../shared/utils/date'
import { onUnmounted, ref, watch, watchEffect } from 'vue'
import { Building2, Car, ChevronDown, House, PanelLeftClose, PanelLeftOpen, Plus, Settings } from '@lucide/vue'
import DutySlipIcon from '../features/duty-slips/components/DutySlipIcon.vue'
import InvoiceIcon from '../features/invoices/components/InvoiceIcon.vue'
import brandLogo from '../assets/brand-logo.png'
import { drafts, failed, hasMore, loadDrafts, loading } from '../features/duty-slips/draft'
import {
  CollapsibleContent, CollapsibleRoot, CollapsibleTrigger,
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

// Folded until asked for; fetched a page at a time
const draftsOpen = ref(false)

watch(draftsOpen, open => {
  if (open) loadDrafts({ restart: true })
})

function loadMore({ target }) {
  if (hasMore.value && target.scrollTop + target.clientHeight >= target.scrollHeight - 16) loadDrafts()
}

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
  { label: 'Duty Slips', to: '/duty-slips', match: ['/duty-slips', '/duty-slips/create'], dynamic: /^\/duty-slips\/(create\/)?[^/]+$/, icon: DutySlipIcon },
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

<style scoped>
.nav-drafts {
  margin-top: 1rem;
}

.nav-drafts__heading {
  display: flex;
  width: 100%;
  align-items: center;
  justify-content: space-between;
  padding: 0.5rem 0.75rem;
  font-size: 0.75rem;
  font-weight: 700;
  text-transform: uppercase;
  opacity: 0.7;
}

.nav-drafts__heading[data-state="closed"] .nav-drafts__chevron {
  transform: rotate(-90deg);
}

.nav-drafts__list {
  max-height: 30vh;
  overflow-y: auto;
}

.nav-drafts__note {
  padding: 0.25rem 0.75rem;
  font-size: 0.8125rem;
  opacity: 0.7;
}

.nav-drafts__item {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.5rem 0.75rem;
  border-radius: var(--radius-field);
  font-size: 0.8125rem;
}

.nav-drafts__item:hover,
.nav-drafts__item.is-active {
  background: var(--fill);
}

.nav-drafts__item span {
  display: flex;
  min-width: 0;
  flex-direction: column;
}

.nav-drafts__item strong,
.nav-drafts__item small {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.nav-drafts__item small {
  opacity: 0.6;
}

/* No room in the icon-only sidebar or the phone's bottom bar */
:global(.nav-collapsed .nav-drafts) {
  display: none;
}

@media (max-width: 767px) {
  .nav-drafts {
    display: none;
  }
}
</style>
