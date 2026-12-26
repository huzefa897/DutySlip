<template>
  <article
    class="slip-sheet"
  >
    <header class="slip-sheet__head">
      <div>
        <img
          v-if="business.logo"
          :src="business.logo"
          class="slip-sheet__logo"
          alt=""
        >
      </div>

      <div class="slip-sheet__title">
        <h2 class="slip-sheet__business">
          <span
            v-for="(word, index) in businessWords"
            :key="index"
            class="slip-sheet__word"
          >{{ word }}</span>
        </h2>
        <p class="slip-sheet__address">
          {{ business.address }}
        </p>
        <p class="slip-sheet__contact">
          {{ contact }}
        </p>
        <p class="slip-sheet__heading">
          Duty Slip
        </p>
      </div>

      <dl class="slip-sheet__meta">
        <dt>No.</dt>
        <dd>{{ dutySlip.id }}</dd>
        <dt>Date</dt>
        <dd>{{ date }}</dd>
      </dl>
    </header>

    <div
      v-for="(group, groupIndex) in groups"
      :key="groupIndex"
      class="slip-group"
    >
      <div
        v-for="(line, index) in group"
        :key="index"
        class="slip-line"
      >
        <p
          v-for="field in line"
          :key="field.label"
          class="slip-field"
        >
          <span class="slip-field__label">{{ field.label }}</span>
          <span class="slip-field__value">{{ field.value }}</span>
        </p>
      </div>
    </div>

    <footer class="slip-sheet__foot">
      <div class="slip-sheet__further">
        <div
          v-for="(line, index) in furtherLines"
          :key="index"
          class="slip-line"
        >
          <p
            v-for="label in line"
            :key="label"
            class="slip-field"
          >
            <span class="slip-field__label">{{ label }}</span>
            <span class="slip-field__value" />
          </p>
        </div>
      </div>
      <p class="slip-sheet__signature">
        Guest's Signature
      </p>
    </footer>
  </article>
</template>

<script setup>
import { formatDate } from '../../../shared/utils/date'
import { computed } from 'vue'
import { documentSymbol } from '../../../shared/stores/currency'

const props = defineProps({
  dutySlip: { type: Object, required: true },
  business: { type: Object, required: true },
})

const symbol = computed(() => documentSymbol(props.business))

const businessWords = computed(() => (props.business.name || '').split(/\s+/).filter(Boolean))
const contact = computed(() => [props.business.phone, props.business.email].filter(Boolean).join(' · '))
const date = computed(() => formatDate(props.dutySlip.date))

const time = value => value?.slice(0, 5) || ''
const amount = value => (Number(value) ? `${symbol.value}${value}` : '')
const number = value => (Number(value) ? String(Number(value)) : '')

// Follows the printed pad. A blank value is a line to fill in by hand.
// Grouped by what the fields are about: vehicle, guest, journey, charges.
const groups = computed(() => {
  const t = props.dutySlip
  return [[
    [{ label: 'Car', value: t.car_name }, { label: 'Car No' }, { label: "Driver's Name" }],
  ], [
    [{ label: 'Name of the Guest', value: t.guest_name }, { label: 'Company', value: t.company_name }],
    [{ label: 'Address' }],
    [{ label: 'Hotel' }, { label: 'Room No' }, { label: 'Tel. No' }],
  ], [
    [{ label: 'Starting Time', value: time(t.start_time) }, { label: 'Closing Time', value: time(t.end_time) }, { label: 'Waiting' }],
    [{ label: 'Starting K.M', value: String(Number(t.start_kms)) }, { label: 'Closing K.M', value: String(Number(t.end_kms)) }, { label: 'Extra Kms', value: number(t.extra_kms) }],
    [{ label: 'Total K.M', value: String(Number(t.total_kms)) }, { label: 'Extra Hrs', value: number(t.extra_hrs) }, { label: 'Driver Bhatta', value: amount(t.driver_bhatta) }],
  ], [
    [{ label: 'Parking', value: amount(t.parking) }, { label: 'Amount', value: amount(t.amount) }],
    [{ label: 'Notes', value: t.notes }],
  ]]
})

const furtherLines = [['Further Requirement Date'], ['Time', 'Place'], ['Car Booked by']]
</script>

<style scoped>
/* A paper form: fixed ink-on-white colors in every theme, so it prints as shown.
   A landscape rectangle, so that two fit on an A4 page. */
.slip-sheet {
  display: flex;
  flex-direction: column;
  aspect-ratio: 194 / 136;
  padding: 1.25rem 1.5rem;
  border-radius: var(--radius-card);
  background: #fff;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.08);
  color: #1d5c99;
  print-color-adjust: exact;
}

.slip-sheet__head {
  display: grid;
  grid-template-columns: 1fr auto 1fr;
  gap: 1rem;
}

.slip-sheet__address,
.slip-sheet__contact {
  font-size: 0.7rem;
  line-height: 1.35;
}

.slip-sheet__logo {
  max-height: 6rem;
  max-width: 100%;
}

.slip-sheet__address {
  white-space: pre-line;
}

.slip-sheet__title {
  text-align: center;
}

.slip-sheet__business {
  font-family: Georgia, "Times New Roman", serif;
  font-size: 1.5rem;
  font-weight: 700;
  letter-spacing: 0.12em;
  text-transform: uppercase;
}

.slip-sheet__word {
  margin: 0 0.3em;
}

.slip-sheet__word::first-letter {
  color: #9b2c2c;
  font-size: 1.3em;
}

.slip-sheet__heading {
  margin-top: 0.5rem;
  color: #9b2c2c;
  font-size: 0.95rem;
  font-weight: 800;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.slip-sheet__meta {
  display: grid;
  grid-template-columns: auto auto;
  align-content: start;
  justify-self: end;
  gap: 0.25rem 0.6rem;
  margin: 0;
  font-size: 0.8rem;
}

.slip-sheet__meta dd {
  margin: 0;
  color: #111;
  font-weight: 700;
}

/* Space alone sets the groups apart, as on a paper form */
.slip-group {
  margin-top: 0.75rem;
}

.slip-line {
  display: flex;
  gap: 0 0.75rem;
}

.slip-field {
  display: flex;
  flex: 1 1 0;
  min-width: 0;
  align-items: baseline;
  gap: 0.15rem;
  margin-top: 0.4rem;
  font-size: 0.75rem;
}

.slip-field__label {
  white-space: nowrap;
}

.slip-field__value {
  flex: 1;
  min-width: 0;
  min-height: 1.1rem;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
  border-bottom: 1px dotted #1d5c99;
  color: #2b2b2b;
  font-weight: 500;
  padding-left: 0.75rem;
}

/* An empty line keeps its place on the baseline */
.slip-field__value:empty::before {
  content: "\00a0";
}

.slip-sheet__foot {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 2rem;
  margin-top: auto;
}

.slip-sheet__further {
  flex: 0 1 60%;
}

.slip-sheet__signature {
  min-width: 10rem;
  padding-top: 0.3rem;
  border-top: 1px solid currentColor;
  text-align: center;
  font-size: 0.75rem;
}

@media screen and (max-width: 767px) {
  .slip-sheet {
    aspect-ratio: auto;
    padding: 1rem;
  }

  .slip-sheet__head {
    grid-template-columns: 1fr;
  }

  .slip-sheet__meta {
    justify-self: start;
  }

  .slip-line {
    flex-wrap: wrap;
  }

  .slip-field {
    flex-basis: 10rem;
  }

  .slip-field__value {
    white-space: normal;
    overflow-wrap: anywhere;
  }

  .slip-sheet__foot {
    flex-direction: column;
    align-items: stretch;
    margin-top: 1rem;
  }
}

@media print {
  /* Exact size: two of these plus a gap fill one A4 page */
  .slip-sheet {
    width: 194mm;
    /* Printed slips keep a square edge to cut along */
    border: 1px solid #1d5c99;
    border-radius: 0;
    box-shadow: none;
    height: 136mm;
    aspect-ratio: auto;
    overflow: hidden;
    break-inside: avoid;
  }

  /* The blocks must still fit the fixed height */
  .slip-group {
    margin-top: 0.6rem;
  }

  .slip-group .slip-field {
    margin-top: 0.3rem;
  }
}
</style>
