<template>
  <section class="filter-box">
    <div class="filter-box__row">
      <div class="filter-box__search">
        <Search
          :size="16"
          aria-hidden="true"
        />
        <input
          v-model="filters.search"
          type="search"
          :aria-label="placeholder"
          :placeholder="placeholder"
        >
      </div>

      <select
        v-model="sort"
        class="filter-box__button"
        aria-label="Sort by"
      >
        <option value="">
          Sort by
        </option>
        <option
          v-for="(order, key) in sortOrders"
          :key="key"
          :value="key"
        >
          {{ order.label }}
        </option>
      </select>

      <PopoverRoot>
        <PopoverTrigger
          class="filter-box__button"
          :class="{ 'filter-box__button--active': isFiltering }"
          aria-label="Filter"
        >
          <SlidersHorizontal :size="16" />
          Filter
        </PopoverTrigger>
        <PopoverPortal>
          <PopoverContent
            class="nav-menu filter-popover"
            align="end"
            :side-offset="6"
          >
            <!-- Each list's own choices; the date range is common to all -->
            <slot />
            <label class="filter-popover__field">
              From
              <input
                v-model="filters.date_from"
                type="date"
                class="input"
              >
            </label>
            <label class="filter-popover__field">
              To
              <input
                v-model="filters.date_to"
                type="date"
                class="input"
              >
            </label>
            <button
              v-if="isFiltering"
              type="button"
              class="clear-filters"
              @click="clear"
            >
              Clear filters
            </button>
          </PopoverContent>
        </PopoverPortal>
      </PopoverRoot>
    </div>

    <div class="filter-box__under">
      <div
        class="filter-box__badges"
        role="group"
        aria-label="Search in"
      >
        <button
          v-for="badge in badges"
          :key="badge.scope"
          type="button"
          class="filter-badge"
          :class="{ 'filter-badge--active': filters.scope === badge.scope }"
          :aria-pressed="filters.scope === badge.scope"
          @click="pick(badge.scope)"
        >
          {{ badge.label }}
        </button>
      </div>

      <CollapsibleRoot
        v-if="legend.length"
        class="filter-box__legend"
      >
        <CollapsibleContent class="legend-panel">
          <ul class="legend">
            <li
              v-for="item in legend"
              :key="item.label"
            >
              <component
                :is="item.icon"
                :size="16"
                :class="item.class"
                aria-hidden="true"
              />
              {{ item.label }}
            </li>
          </ul>
        </CollapsibleContent>
        <CollapsibleTrigger class="legend-toggle">
          Legend
          <ChevronLeft
            :size="14"
            aria-hidden="true"
          />
        </CollapsibleTrigger>
      </CollapsibleRoot>
    </div>
  </section>
</template>

<script setup>
import { ChevronLeft, Search, SlidersHorizontal } from '@lucide/vue'
import {
  CollapsibleContent, CollapsibleRoot, CollapsibleTrigger,
  PopoverContent, PopoverPortal, PopoverRoot, PopoverTrigger,
} from 'reka-ui'
import { computed } from 'vue'

const props = defineProps({
  // [{ scope, label }]: what the search can be aimed at
  badges: { type: Array, required: true },
  // { key: { label } }
  sortOrders: { type: Object, required: true },
  searchPlaceholder: { type: String, required: true },
  // [{ icon, label, class }]: what the list's icons mean
  legend: { type: Array, default: () => [] },
})

// Holds search, scope, date_from, date_to and the list's own choices, all strings
const filters = defineModel({ type: Object, required: true })
const sort = defineModel('sort', { type: String, default: '' })

const placeholder = computed(() =>
  filters.value.scope ? `Search by ${filters.value.scope}` : props.searchPlaceholder)

// The search text and badge are visible already; this is about what the popover holds
const isFiltering = computed(() =>
  Object.entries(filters.value).some(([key, value]) => key !== 'search' && key !== 'scope' && value))

// Picking the active badge again searches everything
function pick(scope) {
  filters.value.scope = filters.value.scope === scope ? '' : scope
}

function clear() {
  const { search, scope } = filters.value
  const cleared = Object.fromEntries(Object.keys(filters.value).map(key => [key, '']))
  filters.value = { ...cleared, search, scope }
}
</script>
