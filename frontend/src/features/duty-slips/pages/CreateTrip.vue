<template>
  <div class="page items-center">
    <div class="w-full max-w-4xl">
      <SkeletonList
        v-if="loading"
        :height="56"
        :rows="5"
      />

      <form
        v-else
        class="section-card form w-full"
        @submit.prevent="submit"
      >
        <div class="summary-card">
          <div class="flex items-center gap-3">
            <div
              class="status-badge"
              :class="currentStep === 1 ? 'status-badge--step' : 'status-badge--draft'"
            >
              1
            </div>
            <div class="flex-1 h-px bg-[var(--border-strong)]" />
            <div
              class="status-badge"
              :class="currentStep === 2 ? 'status-badge--step' : 'status-badge--draft'"
            >
              2
            </div>
          </div>
        </div>

        <template v-if="currentStep === 1">
          <div class="modal-form-grid">
            <div class="field">
              <label class="label">Party Name</label>
              <AutocompleteInput
                v-model="selectedPartyName"
                :suggestions="partySuggestions"
                :readonly="!form.company"
                :allow-add="!!form.company"
                :placeholder="form.company ? 'Search or add party name...' : 'Select company first...'"
                required
                @add="addParty"
              />
              <p
                v-if="form.company && partyOptions.length === 0 && !selectedPartyName"
                class="upload-hint"
              >
                No parties yet — type a name to add one.
              </p>
            </div>

            <div class="field">
              <label class="label">Company</label>
              <select
                v-model="form.company"
                required
                class="field-control"
              >
                <option
                  value=""
                  disabled
                >
                  Select company
                </option>
                <option
                  v-for="c in companies"
                  :key="c.id"
                  :value="c.id"
                >
                  {{ c.name }}
                </option>
              </select>
            </div>

            <div class="field">
              <label class="label">Date</label>
              <input
                v-model="form.date"
                type="date"
                required
                class="field-control"
              >
            </div>

            <div class="field">
              <label class="label">Duty Slip Type</label>
              <div class="toggle-group">
                <button
                  type="button"
                  class="toggle-btn"
                  :class="{ 'toggle-btn--regular': form.trip_type === 'regular' }"
                  @click="form.trip_type = 'regular'"
                >
                  Regular
                </button>
                <button
                  type="button"
                  class="toggle-btn"
                  :class="{ 'toggle-btn--outstation': form.trip_type === 'outstation' }"
                  @click="form.trip_type = 'outstation'"
                >
                  Outstation
                </button>
              </div>
            </div>

            <div class="field modal-form-grid__full">
              <label class="label">Car</label>
              <select
                v-model="form.car"
                required
                class="field-control"
              >
                <option
                  value=""
                  disabled
                >
                  Select car
                </option>
                <option
                  v-for="c in cars"
                  :key="c.id"
                  :value="c.id"
                >
                  {{ c.name }} — {{ currencySymbol }}{{ c.base_rate }} base
                </option>
              </select>

              <div
                v-if="rateOverride && form.trip_type === 'regular'"
                class="summary-card mt-2"
              >
                <div class="space-y-1 text-sm text-[var(--warning)]">
                  <p class="font-semibold text-[var(--warning)]">
                    Custom rates applied for this company
                  </p>
                  <p v-if="rateOverride.base_rate">
                    Base: {{ currencySymbol }}{{ rateOverride.base_rate }}
                  </p>
                  <p v-if="rateOverride.extra_km_rate">
                    Extra KM: {{ currencySymbol }}{{ rateOverride.extra_km_rate }}/km
                  </p>
                  <p v-if="rateOverride.extra_hr_rate">
                    Extra HR: {{ currencySymbol }}{{ rateOverride.extra_hr_rate }}/hr
                  </p>
                </div>
              </div>

              <div
                v-if="rateOverride?.outstation_rate && form.trip_type === 'outstation'"
                class="summary-card mt-2"
              >
                <div class="text-sm text-[var(--info)]">
                  <p class="font-semibold text-[var(--info)]">
                    Custom outstation rate applied
                  </p>
                  <p>{{ currencySymbol }}{{ rateOverride.outstation_rate }}/km</p>
                </div>
              </div>
            </div>
          </div>

          <div class="grid grid-cols-2 gap-4">
            <div class="field">
              <label class="label">Start KMs</label>
              <input
                v-model="form.start_kms"
                type="number"
                step="0.01"
                required
                class="field-control"
              >
            </div>
            <div class="field">
              <label class="label">End KMs</label>
              <input
                v-model="form.end_kms"
                type="number"
                step="0.01"
                required
                class="field-control"
              >
            </div>
          </div>

          <div
            v-if="form.trip_type === 'regular'"
            class="grid grid-cols-2 gap-4"
          >
            <div class="field">
              <label class="label">Start Time</label>
              <input
                v-model="form.start_time"
                type="time"
                :required="form.trip_type === 'regular'"
                class="field-control"
              >
            </div>
            <div class="field">
              <label class="label">End Time</label>
              <input
                v-model="form.end_time"
                type="time"
                :required="form.trip_type === 'regular'"
                class="field-control"
              >
            </div>
          </div>
        </template>

        <template v-else>
          <div class="modal-form-grid">
            <div class="field">
              <label class="label">Driver Bhatta ({{ currencySymbol }})</label>
              <input
                v-model="form.driver_bhatta"
                type="number"
                step="0.01"
                class="field-control"
              >
            </div>
            <div class="field">
              <label class="label">Parking ({{ currencySymbol }})</label>
              <input
                v-model="form.parking"
                type="number"
                step="0.01"
                class="field-control"
              >
            </div>
            <div class="field modal-form-grid__full">
              <label class="label">
                Assign to Invoice <span class="label-hint">(optional)</span>
              </label>
              <select
                v-model="form.invoice"
                class="field-control"
              >
                <option value="">
                  None — save as standalone
                </option>
                <option
                  v-for="s in matchingInvoices"
                  :key="s.id"
                  :value="s.id"
                >
                  {{ s.party_name }} · {{ s.company_name }}
                </option>
              </select>
              <p class="upload-hint">
                Showing {{ matchingInvoices.length }} {{ form.trip_type }} invoice(s) for assignment.
              </p>
            </div>
          </div>

          <div class="summary-grid !grid-cols-2">
            <div class="summary-card">
              <p class="summary-card__label">
                Duty Slip Type
              </p>
              <p class="summary-card__value">
                {{ form.trip_type === 'outstation' ? 'Outstation' : 'Regular' }}
              </p>
            </div>
            <div class="summary-card">
              <p class="summary-card__label">
                KMs
              </p>
              <p class="summary-card__value">
                {{ form.start_kms || '—' }} → {{ form.end_kms || '—' }}
              </p>
            </div>
          </div>

          <div class="field">
            <label class="label">Notes (optional)</label>
            <textarea
              v-model="form.notes"
              rows="4"
              class="field-control textarea"
            />
          </div>
        </template>

        <p
          v-if="error"
          class="error"
        >
          {{ error }}
        </p>

        <div class="actions">
          <button
            v-if="currentStep === 2"
            type="button"
            class="btn-secondary"
            @click="currentStep = 1"
          >
            Back
          </button>
          <button
            v-if="currentStep === 1"
            type="button"
            class="btn-primary"
            :disabled="!canGoNext"
            @click="currentStep = 2"
          >
            Next
          </button>
          <button
            v-else
            type="submit"
            :disabled="submitting"
            class="btn-primary"
          >
            {{ submitting ? 'Saving...' : 'Save Duty Slip' }}
          </button>
          <router-link
            to="/"
            class="btn-cancel px-2 py-2"
          >
            Cancel
          </router-link>
        </div>
      </form>
    </div>
  </div>
</template>

<script setup>
import SkeletonList from '../../../shared/components/SkeletonList.vue'
import { computed, ref, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { listCompanies, listCompanyRates, listGuests, createGuest } from '../../companies/api'
import { createDutySlip } from '../api'
import { listCars } from '../../fleet/api'
import { listInvoices } from '../../invoices/api'
import { notify } from '../../../shared/stores/notification'
import { currencySymbol } from '../../../shared/stores/currency'
import AutocompleteInput from '../../../shared/components/AutoCompleteInput.vue'
const router = useRouter()
const cars = ref([])
const invoices = ref([])
const companies = ref([])
const submitting = ref(false)
const error = ref('')
const rateOverride = ref(null)
const partyOptions = ref([])
const selectedPartyName = ref('')
const partySuggestions = computed(() => partyOptions.value.map(p => p.name))
const currentStep = ref(1)

const form = ref({
  party: '',
  party_name: '',
  company: '',
  date: '',
  trip_type: 'regular',
  car: '',
  start_kms: '',
  end_kms: '',
  start_time: '',
  end_time: '',
  driver_bhatta: '0',
  parking: '0',
  invoice: '',
  notes: '',
})

watch(selectedPartyName, (name) => {
  const found = partyOptions.value.find(p => p.name === name)
  form.value.party = found?.id || ''
  form.value.party_name = name
})

const canGoNext = computed(() =>
  Boolean(
    form.value.party &&
    form.value.company &&
    form.value.date &&
    form.value.car &&
    form.value.start_kms !== '' &&
    form.value.end_kms !== '' &&
    (form.value.trip_type === 'outstation' || (form.value.start_time && form.value.end_time))
  )
)

const matchingInvoices = computed(() =>
  invoices.value.filter((inv) => inv.invoice_type === form.value.trip_type)
)

watch(
  () => form.value.company,
  async (companyId) => {
    selectedPartyName.value = ''
    form.value.party = ''
    form.value.party_name = ''
    partyOptions.value = []
    if (!companyId) return
    try {
      const res = await listGuests(companyId)
      partyOptions.value = res.data
    } catch {
      partyOptions.value = []
    }
  }
)

async function addParty(name) {
  try {
    const res = await createGuest(form.value.company, { name })
    partyOptions.value = [...partyOptions.value, res.data].sort((a, b) => a.name.localeCompare(b.name))
    selectedPartyName.value = res.data.name
    form.value.party = res.data.id
    form.value.party_name = res.data.name
  } catch {
    notify('Failed to add party.', 'error')
  }
}
watch(
  () => [form.value.company, form.value.car],
  async ([companyId, carId]) => {
    rateOverride.value = null
    if (!companyId || !carId) return
    try {
      const res = await listCompanyRates(companyId)
      const match = res.data.find(r => r.car === carId)
      rateOverride.value = match || null
    } catch {
      rateOverride.value = null
    }
  }
)

watch(
  () => form.value.trip_type,
  () => {
    if (
      form.value.invoice &&
      !matchingInvoices.value.some((inv) => String(inv.id) === String(form.value.invoice))
    ) {
      form.value.invoice = ''
    }
  }
)

async function fetchOptions() {
  const [carsRes, companiesRes, invoicesRes] = await Promise.all([
    listCars(),
    listCompanies(),
    listInvoices(),
  ])
  cars.value = carsRes.data
  companies.value = companiesRes.data
  invoices.value = invoicesRes.data
}

async function submit() {
  submitting.value = true
  error.value = ''
  try {
    await createDutySlip(form.value)
    router.push('/')
    notify('Duty Slip created successfully.')
  } catch (e) {
    error.value = e.response?.data
      ? Object.values(e.response.data).flat().join(' ')
      : 'Something went wrong'
    notify('Failed to create duty slip.', 'error')
  } finally {
    submitting.value = false
  }
}

const loading = ref(true)

onMounted(async () => {
  try {
    await fetchOptions()
  } finally {
    loading.value = false
  }
})
</script>
