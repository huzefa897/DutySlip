<template>
  <FilterBar
    v-model="filters"
    v-model:sort="sort"
    :badges="badges"
    :sort-orders="invoiceSortOrders"
    search-placeholder="Search company, guest, number or date"
    :legend="legend"
  >
    <label
      v-for="choice in choices"
      :key="choice.key"
      class="filter-popover__field"
    >
      {{ choice.label }}
      <select
        v-model="filters[choice.key]"
        class="input"
        :aria-label="choice.label"
      >
        <option value="">Any</option>
        <option
          v-for="[value, text] in choice.options"
          :key="value"
          :value="value"
        >{{ text }}</option>
      </select>
    </label>
  </FilterBar>
</template>

<script setup>
import { CircleCheck, Clock, FileCheck, FilePen } from '@lucide/vue'
import FilterBar from '../../../shared/components/FilterBar.vue'
import { invoiceSortOrders } from '../invoiceFilters'

const filters = defineModel({ type: Object, required: true })
const sort = defineModel('sort', { type: String, default: '' })

// The same icons as the status column
const legend = [
  { icon: FilePen, label: 'Draft' },
  { icon: FileCheck, label: 'Finalised' },
  { icon: Clock, label: 'Unpaid' },
  { icon: CircleCheck, label: 'Paid', class: 'status-icons__item--paid' },
]

const badges = [
  { scope: 'company', label: 'Company' },
  { scope: 'guest', label: 'Guest' },
  { scope: 'number', label: 'Number' },
]

const choices = [
  { key: 'status', label: 'Status', options: [['draft', 'Draft'], ['finalised', 'Finalised']] },
  { key: 'payment_status', label: 'Payment', options: [['unpaid', 'Unpaid'], ['paid', 'Paid']] },
  { key: 'duty_type', label: 'Duty type', options: [['regular', 'Regular'], ['outstation', 'Outstation']] },
]
</script>
