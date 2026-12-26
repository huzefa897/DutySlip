<template>
  <article class="invoice-sheet">
    <header class="invoice-sheet__head">
      <div class="invoice-sheet__contact">
        <img
          v-if="business.logo"
          :src="business.logo"
          class="invoice-sheet__logo"
          alt=""
        >
        <p class="invoice-sheet__address">
          {{ business.address }}
        </p>
        <p v-if="business.phone">
          {{ business.phone }}
        </p>
        <p v-if="business.email">
          @ : {{ business.email }}
        </p>
        <p v-if="business.abn">
          ABN: {{ business.abn }}
        </p>
      </div>

      <div class="invoice-sheet__title">
        <h2 class="invoice-sheet__business">
          <span
            v-for="(word, index) in businessWords"
            :key="index"
            class="invoice-sheet__word"
          >{{ word }}</span>
        </h2>
        <p class="invoice-sheet__heading">
          Invoice
        </p>
      </div>

      <dl class="invoice-sheet__meta">
        <dt>No.</dt>
        <dd>{{ formatSlipId(invoice.id, invoice.created_at) }}</dd>
        <dt>Date</dt>
        <dd>{{ formatDate(invoice.created_at) }}</dd>
      </dl>
    </header>

    <div class="invoice-sheet__party">
      <p class="invoice-sheet__field">
        <span>Billed To</span>
        <strong>{{ invoice.party_name }}</strong>
      </p>
      <p class="invoice-sheet__field">
        <span>Company</span>
        <strong>{{ invoice.company_name }}</strong>
      </p>
    </div>

    <div class="invoice-sheet__scroll">
      <table class="invoice-sheet__table">
        <thead>
          <tr>
            <th>Date</th>
            <th>Trip Type</th>
            <th>Vehicle</th>
            <th>Total Hrs</th>
            <th>Extra Hrs</th>
            <th>Total KMs</th>
            <th>Extra KMs</th>
            <th>Bhatta</th>
            <th>Parking</th>
            <th>Amount</th>
          </tr>
        </thead>
        <tbody>
          <tr
            v-for="trip in invoice.trips"
            :key="trip.id"
          >
            <td>
              <router-link :to="`/duty-slips/${trip.id}`">
                {{ formatDate(trip.date) }}
              </router-link>
            </td>
            <td>{{ trip.trip_type === 'outstation' ? 'Outstation' : 'Regular' }}</td>
            <td>{{ trip.car_name }}</td>
            <td>{{ formatTotalHrs(trip) }}</td>
            <td>{{ trip.extra_hrs }}</td>
            <td>{{ trip.total_kms }}</td>
            <td>{{ trip.extra_kms }}</td>
            <td>{{ currencySymbol }}{{ trip.driver_bhatta }}</td>
            <td>{{ currencySymbol }}{{ trip.parking }}</td>
            <td>{{ currencySymbol }}{{ trip.row_total }}</td>
          </tr>
          <tr v-if="!invoice.trips?.length">
            <td colspan="10">
              No duty slips yet.
            </td>
          </tr>
        </tbody>
        <tfoot>
          <tr>
            <td colspan="9">
              Grand Total
            </td>
            <td>{{ currencySymbol }}{{ invoice.grand_total }}</td>
          </tr>
        </tfoot>
      </table>
    </div>

    <p class="invoice-sheet__thanks">
      Thank you for your business.
    </p>
  </article>
</template>

<script setup>
import { computed } from 'vue'
import { currencySymbol } from '../../../shared/stores/currency'
import { formatSlipId } from '../../../shared/utils/formatId'

const props = defineProps({
  invoice: { type: Object, required: true },
  business: { type: Object, required: true },
  formatTotalHrs: { type: Function, required: true },
})

const businessWords = computed(() => (props.business.name || '').split(/\s+/).filter(Boolean))
const formatDate = value => (value ? value.slice(0, 10).split('-').reverse().join('/') : '')
</script>

<style scoped>
/* A paper document, matching the duty slip: ink on white in every theme */
.invoice-sheet {
  width: 100%;
  max-width: 60rem;
  margin: 0 auto;
  padding: 1.5rem;
  border-radius: var(--radius-card);
  background: #fff;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.08);
  color: #1d5c99;
}

.invoice-sheet__head {
  display: grid;
  grid-template-columns: 1fr auto 1fr;
  gap: 1rem;
}

.invoice-sheet__contact {
  font-size: 0.75rem;
  line-height: 1.4;
}

.invoice-sheet__logo {
  max-height: 3rem;
  max-width: 7rem;
  margin-bottom: 0.35rem;
}

.invoice-sheet__address {
  white-space: pre-line;
}

.invoice-sheet__title {
  text-align: center;
}

.invoice-sheet__business {
  font-family: Georgia, "Times New Roman", serif;
  font-size: 1.75rem;
  font-weight: 700;
  letter-spacing: 0.12em;
  text-transform: uppercase;
}

.invoice-sheet__word {
  margin: 0 0.3em;
}

.invoice-sheet__word::first-letter {
  color: #9b2c2c;
  font-size: 1.3em;
}

.invoice-sheet__heading {
  margin-top: 0.75rem;
  color: #9b2c2c;
  font-size: 1.05rem;
  font-weight: 800;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.invoice-sheet__meta {
  display: grid;
  grid-template-columns: auto auto;
  align-content: start;
  justify-self: end;
  gap: 0.3rem 0.75rem;
  margin: 0;
  font-size: 0.85rem;
}

.invoice-sheet__meta dd {
  margin: 0;
  color: #111;
  font-weight: 700;
}

.invoice-sheet__party {
  margin: 1.25rem 0;
}

.invoice-sheet__field {
  display: flex;
  gap: 0.5rem;
  margin-top: 0.6rem;
  font-size: 0.9rem;
}

.invoice-sheet__field span {
  white-space: nowrap;
}

.invoice-sheet__field strong {
  flex: 1;
  border-bottom: 1px dotted currentColor;
  color: #111;
}

.invoice-sheet__scroll {
  overflow-x: auto;
}

.invoice-sheet__table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.75rem;
}

.invoice-sheet__table th,
.invoice-sheet__table td {
  padding: 0.45rem 0.4rem;
  border: 1px solid #b7cbe0;
  text-align: left;
}

.invoice-sheet__table td {
  color: #111;
}

.invoice-sheet__table a {
  text-decoration: underline;
}

.invoice-sheet__table tfoot td {
  font-weight: 800;
}

.invoice-sheet__table tfoot td:first-child {
  color: #9b2c2c;
  text-align: right;
  text-transform: uppercase;
}

.invoice-sheet__thanks {
  margin-top: 1.5rem;
  text-align: center;
  font-size: 0.8rem;
}

@media screen and (max-width: 767px) {
  .invoice-sheet__head {
    grid-template-columns: 1fr;
  }

  .invoice-sheet__meta {
    justify-self: start;
  }
}

@media print {
  .invoice-sheet {
    max-width: none;
    border-radius: 0;
    box-shadow: none;
    print-color-adjust: exact;
  }

  .invoice-sheet__scroll {
    overflow: visible;
  }

  .invoice-sheet__table tr {
    break-inside: avoid;
  }

  /* Otherwise the grand total repeats at the foot of every page */
  .invoice-sheet__table tfoot {
    display: table-row-group;
  }

  .invoice-sheet__table a {
    text-decoration: none;
  }
}
</style>
