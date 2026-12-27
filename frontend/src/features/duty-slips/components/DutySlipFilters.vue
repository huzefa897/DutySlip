<template>
  <FilterBar
    v-model="filters"
    v-model:sort="sort"
    :badges="badges"
    :sort-orders="sortOrders"
    search-placeholder="Search guest, company, car or date"
    :legend="forInvoice ? [] : legend"
  >
    <!-- An invoice's slips share one invoice and duty type, so only dates apply -->
    <template v-if="!forInvoice">
      <label class="filter-popover__field">
        Invoice
        <select
          v-model="filters.invoice"
          class="input"
          aria-label="Invoice"
        >
          <option value="">Any</option>
          <option value="assigned">Assigned</option>
          <option value="unassigned">Unassigned</option>
        </select>
      </label>
      <label class="filter-popover__field">
        Duty type
        <select
          v-model="filters.duty_type"
          class="input"
          aria-label="Duty type"
        >
          <option value="">Any</option>
          <option value="regular">Regular</option>
          <option value="outstation">Outstation</option>
        </select>
      </label>
    </template>
  </FilterBar>
</template>

<script setup>
import { FileQuestionMark } from '@lucide/vue'
import InvoiceIcon from '../../invoices/components/InvoiceIcon.vue'
import { computed } from 'vue'
import FilterBar from '../../../shared/components/FilterBar.vue'
import { sortOrders } from '../dutySlipFilters'

const props = defineProps({
  forInvoice: { type: Boolean, default: false },
})

const filters = defineModel({ type: Object, required: true })
const sort = defineModel('sort', { type: String, default: '' })

// The same icons as the table's invoice column
const legend = [
  { icon: InvoiceIcon, label: 'On an invoice', class: 'cell-icon' },
  { icon: FileQuestionMark, label: 'Not on an invoice yet', class: 'cell-icon cell-icon--empty' },
]

const badges = computed(() => [
  { scope: 'car', label: 'Cars' },
  !props.forInvoice && { scope: 'company', label: 'Company' },
  { scope: 'guest', label: 'Guest' },
].filter(Boolean))
</script>
