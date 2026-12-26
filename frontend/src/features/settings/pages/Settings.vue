<template>
  <div class="page">
    <ActionBar>
      <router-link
        to="/settings/backup"
        class="btn-secondary"
      >
        Backup Settings
      </router-link>
    </ActionBar>

    <SkeletonList
      v-if="loading"
      :height="56"
    />

    <section
      v-else
      class="section-card settings-form"
    >
      <form
        class="form"
        @submit.prevent="submit"
      >
        <!-- Logo -->
        <div class="field">
          <label class="label">Logo</label>
          <div class="logo-row">
            <img
              v-if="logoPreview || currentLogo"
              :src="logoPreview || currentLogo"
              class="logo-img"
              alt="Logo"
            >
            <div
              v-else
              class="logo-placeholder"
            >
              <span class="logo-placeholder-text">No logo</span>
            </div>
            <div>
              <input
                ref="fileInput"
                type="file"
                accept="image/*"
                class="hidden-input"
                @change="onLogoChange"
              >
              <button
                type="button"
                class="upload-btn"
                @click="$refs.fileInput.click()"
              >
                Upload Logo
              </button>
              <p class="upload-hint">
                PNG, JPG recommended
              </p>
            </div>
          </div>
        </div>

        <!-- Business Name -->
        <div class="field">
          <label class="label">Business Name</label>
          <input
            v-model="form.name"
            type="text"
            required
            class="input"
          >
        </div>

        <!-- ABN -->
        <div class="field">
          <label class="label">ABN</label>
          <input
            v-model="form.abn"
            type="text"
            required
            class="input"
          >
        </div>

        <!-- Address -->
        <div class="field">
          <label class="label">Address</label>
          <textarea
            v-model="form.address"
            rows="2"
            required
            class="input textarea"
          />
        </div>

        <!-- Phone -->
        <div class="field">
          <label class="label">Phone</label>
          <input
            v-model="form.phone"
            type="text"
            required
            class="input"
          >
        </div>

        <!-- Email -->
        <div class="field">
          <label class="label">Email</label>
          <input
            v-model="form.email"
            type="email"
            required
            class="input"
          >
        </div>

        <!-- Currency -->
        <div class="field">
          <label class="label">Currency</label>
          <select
            v-model="form.currency"
            class="input"
          >
            <option value="USD">
              Dollar
            </option>
            <option value="INR">
              Rupee (₹)
            </option>
          </select>
        </div>

        <div class="field">
          <label class="label">Invoice Number Prefix</label>
          <input
            v-model="form.invoice_prefix"
            name="invoice_prefix"
            type="text"
            maxlength="20"
            class="input"
          >
          <p class="upload-hint">
            New invoices are numbered {{ form.invoice_prefix }}001 onwards, carrying on from the last one.
            Issued invoices keep their numbers.
          </p>
        </div>

        <div class="actions">
          <button
            type="submit"
            :disabled="submitting"
            class="btn-primary"
          >
            {{ submitting ? 'Saving...' : 'Save Settings' }}
          </button>
        </div>
      </form>
    </section>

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
import ActionBar from '../../../shared/components/ActionBar.vue'
import SkeletonList from '../../../shared/components/SkeletonList.vue'
import { ref, onMounted } from 'vue'
import { getSettings, updateSettings } from '../api'
import { notify } from '../../../shared/stores/notification'
import { setCurrency } from '../../../shared/stores/currency'

const { visible, title, message, confirmLabel, destructive, askToSave, onConfirm, onCancel } = useConfirm()

const loading     = ref(true)
const submitting  = ref(false)
const currentLogo = ref('')
const logoPreview = ref('')
const logoFile    = ref(null)
const fileInput   = ref(null)

const form = ref({
  name:     '',
  abn:      '',
  address:  '',
  phone:    '',
  email:    '',
  currency: 'USD',
  invoice_prefix: '',
})

function onLogoChange(e) {
  const file = e.target.files[0]
  if (!file) return
  logoFile.value    = file
  logoPreview.value = URL.createObjectURL(file)
}

async function submit() {
  if (!await askToSave('Save settings', 'Save your business settings? Existing records keep the old details.')) return
  submitting.value = true
  try {
    const payload = new FormData()
    payload.append('name',     form.value.name)
    payload.append('abn',      form.value.abn)
    payload.append('address',  form.value.address)
    payload.append('phone',    form.value.phone)
    payload.append('email',    form.value.email)
    payload.append('currency', form.value.currency)
    payload.append('invoice_prefix', form.value.invoice_prefix)
    if (logoFile.value) payload.append('logo', logoFile.value)

    const res = await updateSettings(payload)
    currentLogo.value = res.data.logo || ''
    logoFile.value    = null
    logoPreview.value = ''
    setCurrency(res.data.currency)
    notify('Settings saved successfully.')
  } catch (e) {
    notify(
      e.response?.data
        ? Object.values(e.response.data).flat().join(' ')
        : 'Failed to save settings.',
      'error'
    )
  } finally {
    submitting.value = false
  }
}

onMounted(async () => {
  try {
    const res = await getSettings()
    form.value = {
      name:     res.data.name     || '',
      abn:      res.data.abn      || '',
      address:  res.data.address  || '',
      phone:    res.data.phone    || '',
      email:    res.data.email    || '',
      currency: res.data.currency || 'USD',
      invoice_prefix: res.data.invoice_prefix ?? '',
    }
    currentLogo.value = res.data.logo || ''
  } finally {
    loading.value = false
  }
})
</script>
