<template>
  <Teleport to="body">
    <div
      class="modal-overlay"
      @click.self="$emit('close')"
    >
      <div class="modal-card modal-card--wide w-full">
        <div class="modal-header">
          <div>
            <h2 class="modal-title">
              {{ props.dutySlip ? 'Edit Duty Slip' : 'New Duty Slip' }}
            </h2>
            <p class="page-header__subtitle mt-1">
              Step {{ currentStep }} of 2 · {{ currentStep === 1 ? 'Basics' : 'Charges & Notes' }}
            </p>
          </div>

          <button
            class="btn-cancel text-xl leading-none"
            @click="$emit('close')"
          >
            <X :size="18" />
          </button>
        </div>

        <SkeletonList
          v-if="loading"
          :height="56"
          :rows="5"
        />

        <form
          v-else
          class="modal-body modal-body--compact form"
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
                  :readonly="!!props.guestName"
                  :allow-add="!props.guestName && !!form.company"
                  :placeholder="form.company ? 'Search or add guest name...' : 'Select company first...'"
                  required
                  @add="addGuest"
                />
              </div>

              <div class="field">
                <label class="label">Company</label>
                <select
                  v-model="form.company"
                  required
                  :disabled="!!companyId"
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
                <DateInput
                  v-model="form.date"
                  required
                  class="field-control"
                />
              </div>

              <div class="field">
                <label class="label">Duty Type</label>
                <p
                  v-if="lockedDutyType"
                  class="upload-hint mb-2"
                >
                  This invoice only accepts {{ lockedDutyType === 'outstation' ? 'outstation' : 'regular' }} duty types.
                </p>
                <div class="toggle-group">
                  <button
                    type="button"
                    class="toggle-btn"
                    :class="{ 'toggle-btn--regular': form.duty_type === 'regular' }"
                    :disabled="!!lockedDutyType"
                    @click="form.duty_type = 'regular'"
                  >
                    Regular
                  </button>
                  <button
                    type="button"
                    class="toggle-btn"
                    :class="{ 'toggle-btn--outstation': form.duty_type === 'outstation' }"
                    :disabled="!!lockedDutyType"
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
                  v-if="rateOverride"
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
              </div>
            </div>

            <div class="grid grid-cols-2 gap-3">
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
              class="grid grid-cols-2 gap-3"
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

            <div
              v-if="form.duty_type === 'outstation' && rateOverride?.outstation_rate"
              class="summary-card mt-2"
            >
              <div class="text-sm text-[var(--info)]">
                <p class="font-semibold text-[var(--info)]">
                  Custom outstation rate applied
                </p>
                <p>{{ currencySymbol }}{{ rateOverride.outstation_rate }}/km</p>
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
              @click="goToStepTwo"
            >
              Next
            </button>
            <button
              v-else
              type="submit"
              :disabled="submitting"
              class="btn-primary"
            >
              {{ submitting ? 'Saving...' : props.dutySlip ? 'Save Changes' : 'Save Duty Slip' }}
            </button>
            <button
              type="button"
              class="btn-cancel px-2 py-2"
              @click="$emit('close')"
            >
              Cancel
            </button>
          </div>
        </form>
      </div>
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
  </Teleport>
</template>

<script setup>
import DateInput from '../../../shared/components/DateInput.vue'
import ConfirmDialog from '../../../shared/components/ConfirmDialog.vue'
import { useConfirm } from '../../../shared/composables/useConfirm'
import SkeletonList from '../../../shared/components/SkeletonList.vue'
import { X } from '@lucide/vue'
import { computed, ref, onMounted, watch } from 'vue'
import { listCompanies, listCompanyRates, listGuests, createGuest } from '../../companies/api'
import { dutySlipUrl, createDutySlip, saveDutySlip } from '../api'
import { listCars } from '../../fleet/api'
import { currencySymbol } from '../../../shared/stores/currency'
import AutocompleteInput from '../../../shared/components/AutoCompleteInput.vue'

const { visible, title, message, confirmLabel, destructive, askToSave, onConfirm, onCancel } = useConfirm()

const props = defineProps({
    guestName: String,
    companyId: Number,
    invoiceId: Number,
    lockedDutyType: String,
    dutySlip: Object,
    // Where to save an existing slip; defaults to the duty slip endpoint
    saveUrl: String,
})

const emit = defineEmits(['close', 'saved'])

const cars = ref([])
const companies = ref([])
const submitting = ref(false)
const error = ref('')
const rateOverride = ref(null)
const currentStep = ref(1)

const form = ref({
    guest: props.dutySlip?.guest || '',
    guest_name: props.dutySlip?.guest_name || props.guestName || '',
    company: props.dutySlip?.company || props.companyId || '',
    date: props.dutySlip?.date || '',
    car: props.dutySlip?.car || '',
    start_kms: props.dutySlip?.start_kms || '',
    end_kms: props.dutySlip?.end_kms || '',
    start_time: props.dutySlip?.start_time || '',
    end_time: props.dutySlip?.end_time || '',
    driver_bhatta: props.dutySlip?.driver_bhatta || '0',
    parking: props.dutySlip?.parking || '0',
    duty_type: props.lockedDutyType || props.dutySlip?.duty_type || 'regular',
    notes: props.dutySlip?.notes || '',
})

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
    () => props.lockedDutyType,
    (lockedType) => {
        if (lockedType) {
            form.value.duty_type = lockedType
        }
    },
    { immediate: true }
)
const guestOptions = ref([])
const selectedGuestName = ref(props.dutySlip?.guest_name || props.guestName || '')
const guestSuggestions = computed(() => guestOptions.value.map(p => p.name))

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

watch(
    () => form.value.company,
    async (companyId) => {
        if (!props.guestName) {
            selectedGuestName.value = ''
            form.value.guest = ''
            form.value.guest_name = ''
        }
        guestOptions.value = []
        if (!companyId) return
        try {
            const res = await listGuests(companyId)
            guestOptions.value = res.data
            // pre-select if guest name was provided (from props)
            const initialName = props.dutySlip?.guest_name || props.guestName || ''
            if (initialName) {
                const found = res.data.find(p => p.name === initialName)
                if (found) {
                    selectedGuestName.value = found.name
                    form.value.guest = found.id
                }
            }
        } catch {
            guestOptions.value = []
        }
    },
    { immediate: true }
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
        error.value = 'Failed to add guest.'
    }
}

function goToStepTwo() {
    error.value = ''
    if (!canGoNext.value) return
    currentStep.value = 2
}

async function submit() {
    const ok = await askToSave(
        props.dutySlip ? 'Save duty slip' : 'Create duty slip',
        props.dutySlip ? 'Save the changes to this duty slip?' : 'Create this duty slip?',
    )
    if (!ok) return
    submitting.value = true
    error.value = ''
    try {
        if (props.lockedDutyType) {
            form.value.duty_type = props.lockedDutyType
        }
        let res
        if (props.dutySlip) {
            res = await saveDutySlip(props.saveUrl || dutySlipUrl(props.dutySlip.id), form.value)
        } else {
            const payload = { ...form.value }
            if (props.invoiceId) payload.invoice = props.invoiceId
            res = await createDutySlip(payload)
        }
        emit('saved', res.data)
        emit('close')
    } catch (e) {
        error.value = e.response?.data
            ? Object.values(e.response.data).flat().join(' ')
            : 'Something went wrong'
    } finally {
        submitting.value = false
    }
}

const loading = ref(true)

onMounted(async () => {
    try {
        const [carsRes, companiesRes] = await Promise.all([
            listCars(),
            listCompanies(),
        ])
        cars.value = carsRes.data
        companies.value = companiesRes.data

        if (props.dutySlip?.company && props.dutySlip?.car) {
            try {
                const res = await listCompanyRates(props.dutySlip.company)
                const match = res.data.find(r => r.car === props.dutySlip.car)
                rateOverride.value = match || null
            } catch {
                rateOverride.value = null
            }
        }
    } finally {
        loading.value = false
    }
})
</script>
