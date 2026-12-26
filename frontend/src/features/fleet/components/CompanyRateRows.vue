<template>
  <section class="summary-card company-rates">
    <h2 class="page-section-title">
      Company rates
    </h2>
    <p class="empty-text">
      A blank price uses the car's own. Click a rate to change it.
    </p>

    <div
      v-for="row in rows"
      :key="row.key"
      class="rate-row"
      :class="{ 'rate-row--locked': !row.editing }"
      @click="row.editing = true"
    >
      <label class="field">
        <span class="label">Company</span>
        <select
          v-if="row.isNew"
          v-model="row.company"
          class="field-control"
        >
          <option value="">Choose company</option>
          <option
            v-for="company in free"
            :key="company.id"
            :value="company.id"
          >{{ company.name }}</option>
        </select>
        <input
          v-else
          :value="row.company_name"
          class="field-control"
          readonly
          @focus="row.editing = true"
        >
      </label>
      <label
        v-for="field in rateFields"
        :key="field.key"
        class="field"
      >
        <span class="label">{{ field.label }}</span>
        <input
          v-model="row[field.key]"
          :name="field.key"
          type="number"
          step="0.01"
          min="0"
          class="field-control"
          :readonly="!row.editing"
          @focus="row.editing = true"
        >
      </label>
      <div
        v-if="row.editing"
        class="rate-row__actions"
      >
        <button
          type="button"
          class="btn-primary"
          :disabled="!row.company"
          @click.stop="save(row)"
        >
          Save rate
        </button>
        <button
          type="button"
          class="btn-cancel"
          @click.stop="remove(row)"
        >
          Remove
        </button>
      </div>
    </div>

    <button
      type="button"
      class="btn-secondary"
      @click="addRow"
    >
      + Add company rate
    </button>

    <ConfirmDialog
      :visible="visible"
      :title="title"
      :message="message"
      :confirm-label="confirmLabel"
      :destructive="destructive"
      @confirm="onConfirm"
      @cancel="onCancel"
    />
  </section>
</template>

<script setup>
import { computed, ref, watch } from 'vue'
import ConfirmDialog from '../../../shared/components/ConfirmDialog.vue'
import { useConfirm } from '../../../shared/composables/useConfirm'
import { notify } from '../../../shared/stores/notification'
import { deleteCompanyRate, saveCompanyRate } from '../../companies/api'
import { rateOrNull } from '../../companies/rateOrNull'
import { rateFields } from '../rateFields'

const props = defineProps({
  carId: { type: Number, required: true },
  rates: { type: Array, required: true },
  companies: { type: Array, required: true },
})
const emit = defineEmits(['changed'])

const { visible, title, message, confirmLabel, destructive, ask, askToSave, onConfirm, onCancel } = useConfirm()

const rows = ref([])
let added = 0

// Rows still being typed in stay as they are while the others are refreshed
watch(() => props.rates, rates => {
  const open = new Map(rows.value.filter(row => row.editing).map(row => [row.key, row]))
  rows.value = [
    ...rates.map(rate => {
      const key = `rate-${rate.id}`
      return open.get(key) || { ...rate, key, editing: false }
    }),
    ...rows.value.filter(row => row.isNew),
  ]
}, { immediate: true })

const free = computed(() => props.companies.filter(c => !props.rates.some(r => r.company === c.id)))

function addRow() {
  added += 1
  const empty = Object.fromEntries(rateFields.map(f => [f.key, '']))
  rows.value.push({ ...empty, key: `new-${added}`, company: '', isNew: true, editing: true })
}

const drop = row => { rows.value = rows.value.filter(other => other.key !== row.key) }

async function save(row) {
  if (!await askToSave('Save car rate', 'Save this company rate? New duty slips will use it.')) return
  try {
    await saveCompanyRate(row.company, {
      car: props.carId,
      ...Object.fromEntries(rateFields.map(f => [f.key, rateOrNull(row[f.key])])),
    })
    if (row.isNew) drop(row)
    row.editing = false
    notify('Company rate saved.')
    emit('changed')
  } catch {
    notify('Failed to save the rate.', 'error')
  }
}

async function remove(row) {
  if (row.isNew) return drop(row)
  const ok = await ask({
    title: 'Remove company rate',
    message: `Remove ${row.company_name}'s rate? New duty slips will use the car's own prices.`,
    confirmLabel: 'Remove',
  })
  if (!ok) return
  try {
    await deleteCompanyRate(row.company, props.carId)
    notify('Company rate removed.')
    emit('changed')
  } catch {
    notify('Failed to remove the rate.', 'error')
  }
}
</script>

<style scoped>
.company-rates {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 0.75rem;
}

.rate-row {
  display: grid;
  width: 100%;
  grid-template-columns: repeat(auto-fit, minmax(9rem, 1fr));
  gap: 0.75rem;
  align-items: end;
}

/* Greyed out until it is clicked */
.rate-row--locked {
  cursor: pointer;
}

.rate-row--locked .field-control {
  cursor: pointer;
  opacity: 0.5;
}

.rate-row__actions {
  display: flex;
  gap: 0.5rem;
}
</style>
