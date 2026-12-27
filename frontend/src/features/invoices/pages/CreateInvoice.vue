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
        <!-- Company Name -->
        <div class="field">
          <label class="label">Company Name</label>
          <AutocompleteInput
            v-model="selectedCompanyName"
            :suggestions="companySuggestions"
            placeholder="Search company name..."
            required
          />
        </div>

        <!-- Guest Name -->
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
            No guests yet — type a name and click "+ Add" to create one.
          </p>
        </div>

        <!-- Duty Type -->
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

        <p
          v-if="error"
          class="error"
        >
          {{ error }}
        </p>

        <div class="actions">
          <button
            type="submit"
            :disabled="submitting || !form.company || !form.guest"
            class="btn-primary"
          >
            {{ submitting ? 'Creating...' : 'Create Invoice' }}
          </button>
          <router-link
            to="/invoices"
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
import { ref, computed, watch, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { listCompanies, listInvoiceGuests, createInvoiceGuest } from '../../companies/api'
import { createInvoice } from '../api'
import { notify } from '../../../shared/stores/notification'
import AutocompleteInput from '../../../shared/components/AutoCompleteInput.vue'

const { visible, title, message, confirmLabel, destructive, askToSave, onConfirm, onCancel } = useConfirm()

const router = useRouter()

const companies = ref([])
const guestOptions = ref([])
const selectedCompanyName = ref('')
const selectedGuestName = ref('')
const submitting = ref(false)
const error = ref('')

const form = ref({
  company: '',
  guest: '',
  duty_type: 'regular',
})

const companySuggestions = computed(() => companies.value.map(c => c.name))
const guestSuggestions = computed(() => guestOptions.value.map(p => p.name))

watch(selectedCompanyName, (name) => {
  const found = companies.value.find(c => c.name === name)
  form.value.company = found?.id || ''
  selectedGuestName.value = ''
  form.value.guest = ''
  guestOptions.value = []
  if (found) fetchGuests(found.id)
})

watch(selectedGuestName, (name) => {
  const found = guestOptions.value.find(p => p.name === name)
  form.value.guest = found?.id || ''
})

async function fetchGuests(companyId) {
  try {
    const res = await listInvoiceGuests(companyId)
    guestOptions.value = res.data
  } catch {
    guestOptions.value = []
  }
}

async function addGuest(name) {
  if (!await askToSave('Add guest', `Add ${name} as a guest of this company?`)) return
  try {
    const res = await createInvoiceGuest(form.value.company, { name })
    guestOptions.value = [...guestOptions.value, res.data].sort((a, b) => a.name.localeCompare(b.name))
    selectedGuestName.value = res.data.name
    form.value.guest = res.data.id
  } catch {
    notify('Failed to add guest.', 'error')
  }
}

async function submit() {
  if (!await askToSave('Create invoice', 'Create this invoice?')) return
  submitting.value = true
  error.value = ''
  try {
    const res = await createInvoice({
      company: form.value.company,
      guest: form.value.guest,
      duty_type: form.value.duty_type,
    })
    router.push(`/invoices/${res.data.id}`)
    notify('Invoice created.')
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
    const res = await listCompanies()
    companies.value = res.data
  } finally {
    loading.value = false
  }
})
</script>
