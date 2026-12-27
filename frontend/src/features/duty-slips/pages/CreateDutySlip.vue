<template>
  <div class="page items-center">
    <div class="w-full max-w-4xl">
      <SkeletonList
        v-if="loading"
        :height="56"
        :rows="5"
      />

      <p
        v-else-if="loadFailed"
        class="error"
      >
        Could not load this page. Reload to try again.
      </p>

      <form
        v-else
        class="section-card form w-full"
        @submit.prevent="advance"
      >
        <!-- One thing at a time: the company, then who and what, then the trip -->
        <div
          v-if="step === 1"
          class="slip-section"
        >
          <h2 class="page-section-title">
            Company
          </h2>
          <p class="wizard-instruction">
            Type a company name and press Enter.
          </p>
          <AutocompleteInput
            v-model="companyText"
            :suggestions="companies.map(c => c.name)"
            placeholder="Search company name..."
            autofocus
            pick-first
            @select="chooseCompany"
          />
        </div>

        <template v-else>
          <div class="wizard-chosen">
            <p>{{ chosen }}</p>
            <button
              type="button"
              class="wizard-back btn-secondary"
              @click="router.back()"
            >
              Back
            </button>
          </div>
        </template>

        <template v-if="step === 2">
          <section class="slip-section">
            <h2 class="page-section-title">
              Guest
            </h2>
            <p class="wizard-instruction">
              Select the guest, or type a new name to add one.
            </p>
            <AutocompleteInput
              v-model="selectedGuestName"
              :suggestions="guestSuggestions"
              placeholder="Search guest name..."
              :autofocus="!form.guest"
              allow-add
              pick-first
              @add="addGuest"
            />
            <p
              v-if="guestOptions.length === 0 && !selectedGuestName"
              class="upload-hint"
            >
              No guests yet - type a name to add one.
            </p>
          </section>

          <fieldset
            class="slip-section wizard-locked"
            :disabled="!form.guest"
          >
            <legend class="sr-only">
              Date, duty type and car
            </legend>
            <div class="modal-form-grid">
              <div class="field">
                <label class="label">Date</label>
                <DateInput
                  v-model="form.date"
                  name="date"
                  required
                  class="field-control"
                />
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
                  name="car"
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
                    {{ c.name }} - {{ currencySymbol }}{{ c.base_rate }} base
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
          </fieldset>
        </template>

        <template v-if="step === 3">
          <section class="slip-section">
            <h2 class="page-section-title">
              The trip
            </h2>
            <div class="modal-form-grid">
              <div class="field">
                <label class="label">Start KMs</label>
                <input
                  v-model="form.start_kms"
                  name="start_kms"
                  type="number"
                  step="0.01"
                  required
                  class="field-control"
                >
                <p
                  v-if="prefilled !== '' && form.start_kms === prefilled"
                  class="upload-hint"
                >
                  From this car's last duty slip.
                </p>
              </div>

              <div class="field">
                <label class="label">End KMs</label>
                <input
                  v-model="form.end_kms"
                  name="end_kms"
                  type="number"
                  step="0.01"
                  required
                  class="field-control"
                >
              </div>

              <template v-if="form.duty_type === 'regular'">
                <div class="field">
                  <label class="label">Start Time</label>
                  <input
                    v-model="form.start_time"
                    name="start_time"
                    type="time"
                    :required="form.duty_type === 'regular'"
                    class="field-control"
                  >
                </div>
                <div class="field">
                  <label class="label">End Time</label>
                  <input
                    v-model="form.end_time"
                    name="end_time"
                    type="time"
                    :required="form.duty_type === 'regular'"
                    class="field-control"
                  >
                </div>
              </template>
            </div>
            <p
              v-if="tripSummary"
              class="trip-summary"
              :class="{ error: endsLow }"
              role="status"
            >
              {{ tripSummary }}
            </p>
          </section>

          <section class="slip-section">
            <h2 class="page-section-title">
              Extras
            </h2>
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
                    None - save as standalone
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

              <div class="field modal-form-grid__full">
                <label class="label">Notes (optional)</label>
                <textarea
                  v-model="form.notes"
                  rows="4"
                  class="field-control textarea"
                />
              </div>
            </div>
          </section>
        </template>

        <p
          v-if="error"
          class="error"
        >
          {{ error }}
        </p>

        <div class="actions">
          <button
            v-if="step === 2"
            type="submit"
            class="btn-primary"
            :disabled="stillNeeded.length > 0"
          >
            Next
          </button>
          <button
            v-if="step === 3"
            type="submit"
            :disabled="submitting || stillNeeded.length > 0 || endsLow"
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
          <template v-if="form.company || stored">
            <button
              type="button"
              class="wizard-discard btn-cancel px-2 py-2"
              @click="discard"
            >
              Discard draft
            </button>
            <span
              v-if="saveState"
              class="upload-hint"
              :class="{ error: saveState === 'failed' }"
              role="status"
            >
              {{ saveState === 'saved' ? 'Draft saved' : 'Draft not saved' }}
            </span>
          </template>
          <p
            v-if="step > 1 && stillNeeded.length"
            class="still-needed upload-hint"
          >
            Still needed: {{ stillNeeded.join(', ') }}
          </p>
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
import DateInput from '../../../shared/components/DateInput.vue'
import { formatDate } from '../../../shared/utils/date'
import ConfirmDialog from '../../../shared/components/ConfirmDialog.vue'
import { useConfirm } from '../../../shared/composables/useConfirm'
import SkeletonList from '../../../shared/components/SkeletonList.vue'
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { listCompanies, listCompanyRates, listGuests, createGuest } from '../../companies/api'
import { createDutySlip, listDutySlips } from '../api'
import { totalHours } from '../totalHours'
import { findDraft, newDraftId, removeDraft, saveDraft } from '../draft'
import { listCars } from '../../fleet/api'
import { listInvoices } from '../../invoices/api'
import { notify } from '../../../shared/stores/notification'
import { currencySymbol } from '../../../shared/stores/currency'
import AutocompleteInput from '../../../shared/components/AutoCompleteInput.vue'

const { visible, title, message, confirmLabel, destructive, ask, askToSave, onConfirm, onCancel } = useConfirm()
const router = useRouter()
const loading = ref(true)
const loadFailed = ref(false)
const route = useRoute()
// The router puts an id in the address, so each new duty slip is its own draft
const draftId = route.query.draft ?? newDraftId()
const cars = ref([])
const invoices = ref([])
const companies = ref([])
const submitting = ref(false)
const error = ref('')
const rateOverride = ref(null)
const guestOptions = ref([])
const selectedGuestName = ref('')
const guestSuggestions = computed(() => guestOptions.value.map(p => p.name))

// The date on this computer, as a date input wants it
function today() {
  const now = new Date()
  return [now.getFullYear(), now.getMonth() + 1, now.getDate()]
    .map(part => String(part).padStart(2, '0'))
    .join('-')
}

const blank = () => ({
  guest: '',
  guest_name: '',
  company: '',
  date: today(),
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

const form = ref(blank())

watch(selectedGuestName, (name) => {
  if (restoring) return
  const found = guestOptions.value.find(p => p.name === name)
  form.value.guest = found?.id || ''
  form.value.guest_name = name
})

const regular = computed(() => form.value.duty_type === 'regular')
const given = key => form.value[key] !== ''

// What the screen on show still lacks
const stillNeeded = computed(() => (step.value < 3 ? [
  !form.value.guest && 'guest',
  !form.value.date && 'date',
  !form.value.car && 'car',
] : [
  !(given('start_kms') && given('end_kms')) && 'start and end kilometres',
  regular.value && !(given('start_time') && given('end_time')) && 'start and end time',
]).filter(Boolean))

const START = '/duty-slips/create'
const screenAddress = screen => ({
  path: [START, `${START}/guest`, `${START}/trip`][screen - 1],
  query: { draft: draftId },
})
// The address says which screen; a later one needs what the earlier ones chose
const wanted = computed(() => ({ guest: 2, trip: 3 }[route.params.step] ?? 1))
const reachable = computed(() => {
  if (!form.value.company) return 1
  return form.value.guest && form.value.date && form.value.car ? 3 : 2
})
const step = computed(() => Math.min(wanted.value, reachable.value))
// Such as a later screen's address opened without the earlier choices
function correctAddress() {
  // A draft may still be on its way
  if (loading.value) return
  // Another draft's address: that one is about to take over from this page
  if (route.query.draft && route.query.draft !== draftId) return
  if (wanted.value <= reachable.value) return
  router.replace(screenAddress(reachable.value))
}
watch(wanted, correctAddress)
const companyText = ref('')
const company = computed(() => companies.value.find(c => c.id === form.value.company))

async function chooseCompany(name) {
  const found = companies.value.find(c => c.name === name)
  if (!found) return
  form.value.company = found.id
  companyText.value = found.name
  // So that going back from the next screen returns to this draft
  if (!route.query.draft) await router.replace(screenAddress(1))
  router.push(screenAddress(2))
}

// The choices made so far, shown above the current screen
const chosen = computed(() => [
  company.value?.name,
  ...(step.value === 3 ? [
    form.value.guest_name,
    formatDate(form.value.date),
    regular.value ? 'Regular' : 'Outstation',
    cars.value.find(c => c.id === form.value.car)?.name,
  ] : []),
].filter(Boolean).join(' · '))

// Enter, or the main button
function advance() {
  if (step.value === 2 && !stillNeeded.value.length) router.push(screenAddress(3))
  else if (step.value === 3) submit()
}

const endsLow = computed(() =>
  given('start_kms') && given('end_kms') && Number(form.value.end_kms) < Number(form.value.start_kms)
)

const tripSummary = computed(() => {
  if (endsLow.value) return 'The end reading is lower than the start reading.'
  const parts = []
  if (given('start_kms') && given('end_kms')) {
    parts.push(`${Number((form.value.end_kms - form.value.start_kms).toFixed(2))} km`)
  }
  if (regular.value && given('start_time') && given('end_time')) {
    parts.push(`${totalHours(form.value)} hours`)
  }
  return parts.join(', ')
})

// Start the reading where the car's latest duty slip ended. A typed one stays.
const slips = ref([])
const prefilled = ref('')

watch(() => form.value.car, carId => {
  if (restoring) return
  if (form.value.start_kms !== '' && form.value.start_kms !== prefilled.value) return
  const last = slips.value
    .filter(slip => slip.car === carId)
    .sort((a, b) => a.date.localeCompare(b.date) || a.id - b.id)
    .at(-1)
  prefilled.value = last ? Number(last.end_kms) : ''
  form.value.start_kms = prefilled.value
})

// Saved a moment after the typing stops, on each new step, and on leaving
const SAVE_DELAY = 600
const saveState = ref('')
const stored = ref(false)
let pending = null
let restoring = false

async function flushDraft() {
  if (!pending) return
  clearTimeout(pending)
  pending = null
  const data = JSON.parse(JSON.stringify({
    form: form.value,
    prefilled: prefilled.value,
    // For the sidebar
    companyName: company.value?.name,
  }))
  try {
    await saveDraft(draftId, data)
    stored.value = true
    saveState.value = 'saved'
  } catch {
    saveState.value = 'failed'
  }
}

function cancelSave() {
  clearTimeout(pending)
  pending = null
}

// There is nothing to keep until a company is chosen
watch([form, prefilled], () => {
  if (restoring || !form.value.company) return
  cancelSave()
  saveState.value = ''
  pending = setTimeout(flushDraft, SAVE_DELAY)
}, { deep: true })

watch(() => route.params.step, flushDraft)
onBeforeUnmount(flushDraft)

async function discard() {
  const agreed = await ask({
    title: 'Discard draft',
    message: 'Discard this unsaved duty slip?',
    confirmLabel: 'Discard',
  })
  if (!agreed) return
  cancelSave()
  try {
    await removeDraft(draftId)
  } catch {
    notify('Failed to discard the draft.', 'error')
    return
  }
  stored.value = false
  saveState.value = ''
  Object.assign(form.value, blank())
  selectedGuestName.value = ''
  companyText.value = ''
  prefilled.value = ''
  router.push(START)
}

const matchingInvoices = computed(() =>
  invoices.value.filter((inv) => inv.duty_type === form.value.duty_type)
)

watch(
  () => form.value.company,
  async (companyId) => {
    if (restoring) return
    selectedGuestName.value = ''
    form.value.guest = ''
    form.value.guest_name = ''
    await loadGuests(companyId)
  }
)

async function loadGuests(companyId) {
  guestOptions.value = []
  if (!companyId) return
  try {
    const res = await listGuests(companyId)
    guestOptions.value = res.data
  } catch {
    guestOptions.value = []
  }
}

// A draft may name things deleted since it was saved
async function restoreDraft(draft) {
  Object.assign(form.value, draft.form)
  prefilled.value = draft.prefilled ?? ''
  selectedGuestName.value = form.value.guest_name
  const has = (list, id) => list.some(item => String(item.id) === String(id))
  if (!has(companies.value, form.value.company)) {
    Object.assign(form.value, { company: '', guest: '', guest_name: '' })
    selectedGuestName.value = ''
    return
  }
  companyText.value = company.value.name
  if (!has(cars.value, form.value.car)) form.value.car = ''
  if (!has(matchingInvoices.value, form.value.invoice)) form.value.invoice = ''
  await loadGuests(form.value.company)
  if (form.value.guest && !has(guestOptions.value, form.value.guest)) {
    selectedGuestName.value = ''
    Object.assign(form.value, { guest: '', guest_name: '' })
  }
}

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
  },
  { immediate: true }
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
  const [carsRes, companiesRes, invoicesRes, slipsRes] = await Promise.all([
    listCars(),
    listCompanies(),
    listInvoices(),
    listDutySlips(),
  ])
  slips.value = slipsRes.data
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
    cancelSave()
    // The duty slip is saved; a draft left behind can be discarded
    await removeDraft(draftId).catch(() => {})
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

onMounted(async () => {
  try {
    const [draft] = await Promise.all([findDraft(draftId), fetchOptions()])
    if (draft) {
      stored.value = true
      saveState.value = 'saved'
      restoring = true
      await restoreDraft(draft)
      // Let the watchers see the restored values before they act again
      await nextTick()
      restoring = false
    }
    loading.value = false
    correctAddress()
  } catch {
    loadFailed.value = true
    loading.value = false
  }
})
</script>

<style scoped>
.slip-section {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.slip-section + .slip-section {
  margin-top: 1rem;
}

.wizard-instruction {
  color: var(--text-secondary);
}

.wizard-chosen {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  font-weight: 700;
}

.wizard-locked {
  margin: 1rem 0 0;
  padding: 0;
  border: 0;
  transition: opacity 0.2s;
}

.wizard-locked:disabled {
  opacity: 0.4;
}

.trip-summary {
  font-weight: 700;
}
</style>
