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
              <label class="label">Guest Name</label>
              <AutocompleteInput
                v-model="selectedGuestName"
                :suggestions="guestSuggestions"
                :readonly="!form.company"
                :allow-add="!!form.company"
                :placeholder="form.company ? 'Search or add guest name...' : 'Select company first...'"
                required
                @add="addGuest"
              />
              <p
                v-if="form.company && guestOptions.length === 0 && !selectedGuestName"
                class="upload-hint"
              >
                No guests yet — type a name to add one.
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
              <label class="label">Duty Type</label>
              <div class="toggle-group">
                <button
                  type="button"
                  class="toggle-btn"
                  :class="{ 'toggle-btn--regular': form.duty_type === 'regular' }"
                  @click="form.duty_type = 'regular'"
                >
                  Regular
                </button>
                <button
                  type="button"
                  class="toggle-btn"
                  :class="{ 'toggle-btn--outstation': form.duty_type === 'outstation' }"
                  @click="form.duty_type = 'outstation'"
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
                v-if="rateOverride && form.duty_type === 'regular'"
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
                v-if="rateOverride?.outstation_rate && form.duty_type === 'outstation'"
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
            v-if="form.duty_type === 'regular'"
            class="grid grid-cols-2 gap-4"
          >
            <div class="field">
              <label class="label">Start Time</label>
              <input
                v-model="form.start_time"
                type="time"
                :required="form.duty_type === 'regular'"
                class="field-control"
              >
            </div>
            <div class="field">
              <label class="label">End Time</label>
              <input
                v-model="form.end_time"
                type="time"
                :required="form.duty_type === 'regular'"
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
                  {{ s.guest_name }} · {{ s.company_name }}
                </option>
              </select>
              <p class="upload-hint">
                Showing {{ matchingInvoices.length }} {{ form.duty_type }} invoice(s) for assignment.
              </p>
            </div>
          </div>

          <div class="summary-grid !grid-cols-2">
            <div class="summary-card">
              <p class="summary-card__label">
                Duty Type
              </p>
              <p class="summary-card__value">
                {{ form.duty_type === 'outstation' ? 'Outstation' : 'Regular' }}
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

    <ConfirmDialog
      :visible="visible"
      :title="title"
      :message="message"
      :confirm-label="confirmLabel"
      :destructive="destructive"
      @confirm="onConfirm"
      @cancel="onCancel"
    />
  </div>
</template>

<script setup>
import ConfirmDialog from '../../../shared/components/ConfirmDialog.vue'
import { useConfirm } from '../../../shared/composables/useConfirm'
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

const { visible, title, message, confirmLabel, destructive, askToSave, onConfirm, onCancel } = useConfirm()
const router = useRouter()
const cars = ref([])
const invoices = ref([])
const companies = ref([])
const submitting = ref(false)
const error = ref('')
const rateOverride = ref(null)
const guestOptions = ref([])
const selectedGuestName = ref('')
const guestSuggestions = computed(() => guestOptions.value.map(p => p.name))
const currentStep = ref(1)

const form = ref({
  guest: '',
  guest_name: '',
  company: '',
  date: '',
  duty_type: 'regular',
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

watch(selectedGuestName, (name) => {
  const found = guestOptions.value.find(p => p.name === name)
  form.value.guest = found?.id || ''
  form.value.guest_name = name
})

const canGoNext = computed(() =>
  Boolean(
    form.value.guest &&
    form.value.company &&
    form.value.date &&
    form.value.car &&
    form.value.start_kms !== '' &&
    form.value.end_kms !== '' &&
    (form.value.duty_type === 'outstation' || (form.value.start_time && form.value.end_time))
  )
)

const matchingInvoices = computed(() =>
  invoices.value.filter((inv) => inv.duty_type === form.value.duty_type)
)

watch(
  () => form.value.company,
  async (companyId) => {
    selectedGuestName.value = ''
    form.value.guest = ''
    form.value.guest_name = ''
    guestOptions.value = []
    if (!companyId) return
    try {
      const res = await listGuests(companyId)
      guestOptions.value = res.data
    } catch {
      guestOptions.value = []
    }
  }
)

async function addGuest(name) {
  if (!await askToSave('Add guest', `Add ${name} as a guest of this company?`)) return
  try {
    const res = await createGuest(form.value.company, { name })
    guestOptions.value = [...guestOptions.value, res.data].sort((a, b) => a.name.localeCompare(b.name))
    selectedGuestName.value = res.data.name
    form.value.guest = res.data.id
    form.value.guest_name = res.data.name
  } catch {
    notify('Failed to add guest.', 'error')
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
  () => form.value.duty_type,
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
  if (!await askToSave('Create duty slip', 'Create this duty slip?')) return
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
