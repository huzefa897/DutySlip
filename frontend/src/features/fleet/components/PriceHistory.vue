<template>
  <section class="summary-card price-history">
    <h2 class="page-section-title">
      Price history
    </h2>
    <p
      v-if="!entries.length"
      class="empty-text"
    >
      No price changes recorded yet.
    </p>
    <ol v-else>
      <li
        v-for="entry in entries"
        :key="entry.id"
      >
        <p class="price-history__what">
          {{ entry.company_name ? `${entry.company_name} rate` : 'Car price' }} {{ entry.action }}
          <span class="price-history__when">
            {{ formatDate(new Date(entry.at)) }} · {{ entry.user || 'Unknown user' }}
          </span>
        </p>
        <p
          v-for="(change, field) in entry.changes"
          :key="field"
        >
          {{ label(field) }}: {{ money(change[0]) }} → {{ money(change[1]) }}
        </p>
      </li>
    </ol>
  </section>
</template>

<script setup>
import { formatDate } from '../../../shared/utils/date'
import { currencySymbol } from '../../../shared/stores/currency'
import { rateFields } from '../rateFields'

defineProps({
  entries: { type: Array, required: true },
})

const label = key => rateFields.find(field => field.key === key)?.label || key
const money = value => (value === null ? 'none' : `${currencySymbol.value}${value}`)
</script>

<style scoped>
.price-history li {
  padding: 0.6rem 0;
  border-bottom: 1px solid var(--border-strong);
  font-size: 0.875rem;
}

.price-history li:last-child {
  border-bottom: 0;
}

.price-history__what {
  font-weight: 700;
}

.price-history__when {
  margin-left: 0.5rem;
  font-weight: 400;
  opacity: 0.7;
}
</style>
