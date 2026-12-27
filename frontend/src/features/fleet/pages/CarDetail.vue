<template>
  <div class="page car-page">
    <SkeletonList
      v-if="loading"
      :height="48"
    />

    <p
      v-else-if="failed"
      class="empty-text"
    >
      This car could not be loaded.
    </p>

    <template v-else>
      <div
        class="car-page__columns"
        :class="{ 'car-page__columns--model': !isNew }"
      >
        <div class="car-page__main">
          <section class="summary-card">
            <h1 class="page-section-title">
              {{ isNew ? 'New car' : car.name }}
            </h1>

            <form
              v-if="editing"
              id="car-form"
              class="car-page__fields"
              @submit.prevent="submit"
            >
              <label class="field">
                <span class="label">Car Name</span>
                <input
                  v-model="form.name"
                  name="name"
                  type="text"
                  required
                  class="field-control"
                >
              </label>
              <label
                v-for="field in rateFields"
                :key="field.key"
                class="field"
              >
                <span class="label">{{ field.label }} ({{ currencySymbol }}{{ field.unit }})</span>
                <input
                  v-model="form[field.key]"
                  :name="field.key"
                  type="number"
                  step="0.01"
                  min="0"
                  :required="field.key !== 'outstation_rate'"
                  class="field-control"
                >
              </label>
              <label class="field car-page__wide">
                <span class="label">3D model link (optional)</span>
                <input
                  v-model="form.model_url"
                  name="model_url"
                  type="text"
                  placeholder="Paste a sketchfab.com model link"
                  class="field-control"
                >
              </label>
            </form>

            <dl
              v-else
              class="car-page__fields"
            >
              <div
                v-for="field in rateFields"
                :key="field.key"
              >
                <dt class="label">
                  {{ field.label }}
                </dt>
                <dd>{{ currencySymbol }}{{ car[field.key] }}{{ field.unit }}</dd>
              </div>
            </dl>

            <p
              v-if="error"
              class="error"
            >
              {{ error }}
            </p>
          </section>

          <template v-if="!isNew">
            <CompanyRateRows
              v-if="editing"
              :car-id="car.id"
              :rates="rates"
              :companies="companies"
              @changed="refreshRates"
            />
            <section
              v-else
              class="summary-card"
            >
              <h2 class="page-section-title">
                Company rates
              </h2>
              <p
                v-if="!rates.length"
                class="empty-text"
              >
                Every company pays the car's own prices.
              </p>
              <p
                v-for="rate in rates"
                :key="rate.id"
                class="car-page__rate"
              >
                <strong>{{ rate.company_name }}</strong>
                <span
                  v-for="field in rateFields"
                  :key="field.key"
                >
                  {{ field.label }}:
                  {{ rate[field.key] === null ? 'car price' : `${currencySymbol}${rate[field.key]}` }}
                </span>
              </p>
            </section>

            <PriceHistory :entries="history" />
          </template>
        </div>

        <aside
          v-if="!isNew"
          class="car-page__side"
        >
          <CarModel
            :key="car.model_url"
            :link="car.model_url"
            :name="car.name"
          />
        </aside>
      </div>

      <ActionBar docked>
        <template v-if="editing">
          <button
            type="button"
            class="btn-cancel"
            @click="cancel"
          >
            {{ isNew ? 'Cancel' : 'Done' }}
          </button>
          <button
            type="submit"
            form="car-form"
            class="btn-primary"
            :disabled="submitting"
          >
            {{ isNew ? 'Create Car' : 'Save car' }}
          </button>
        </template>
        <template v-else>
          <button
            type="button"
            class="btn-danger btn-danger--filled mr-auto"
            @click="remove"
          >
            Delete
          </button>
          <button
            type="button"
            class="btn-primary"
            @click="edit"
          >
            Edit
          </button>
        </template>
      </ActionBar>
    </template>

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
import { onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import ActionBar from '../../../shared/components/ActionBar.vue'
import ConfirmDialog from '../../../shared/components/ConfirmDialog.vue'
import SkeletonList from '../../../shared/components/SkeletonList.vue'
import { useConfirm } from '../../../shared/composables/useConfirm'
import { currencySymbol } from '../../../shared/stores/currency'
import { notify } from '../../../shared/stores/notification'
import { listCompanies } from '../../companies/api'
import { createCar, deleteCar, getCar, listCarRates, listPriceHistory, updateCar } from '../api'
import CarModel from '../components/CarModel.vue'
import CompanyRateRows from '../components/CompanyRateRows.vue'
import PriceHistory from '../components/PriceHistory.vue'
import { rateFields } from '../rateFields'

const route = useRoute()
const router = useRouter()
const { visible, title, message, confirmLabel, destructive, ask, askToSave, onConfirm, onCancel } = useConfirm()

// /cars/new is the same page with nothing to load
const isNew = route.path === '/cars/new'
const id = isNew ? null : Number(route.path.split('/')[2])

const car = ref({ name: '' })
const rates = ref([])
const history = ref([])
const companies = ref([])
const form = ref({ name: '', model_url: '', ...Object.fromEntries(rateFields.map(f => [f.key, ''])) })
const editing = ref(isNew)
const loading = ref(true)
const failed = ref(false)
const submitting = ref(false)
const error = ref('')

async function refreshRates() {
  const [rateRes, historyRes] = await Promise.all([listCarRates(id), listPriceHistory(id)])
  rates.value = rateRes.data
  history.value = historyRes.data
}

async function load() {
  try {
    const [companyRes, carRes] = await Promise.all([
      listCompanies(),
      isNew ? null : getCar(id),
      isNew ? null : refreshRates(),
    ])
    companies.value = companyRes.data
    if (carRes) car.value = carRes.data
  } catch {
    failed.value = true
  } finally {
    loading.value = false
  }
}

function edit() {
  form.value = Object.fromEntries(['name', 'model_url', ...rateFields.map(f => f.key)].map(k => [k, car.value[k]]))
  error.value = ''
  editing.value = true
}

function cancel() {
  if (isNew) return router.push('/cars')
  error.value = ''
  editing.value = false
}

async function submit() {
  const ok = await askToSave(
    isNew ? 'Add car' : 'Save car',
    `${isNew ? 'Add' : 'Save the changes to'} ${form.value.name}?`,
  )
  if (!ok) return
  submitting.value = true
  error.value = ''
  try {
    const res = isNew ? await createCar(form.value) : await updateCar(id, form.value)
    notify(isNew ? 'Car created successfully.' : 'Car updated successfully.')
    if (isNew) return router.replace(`/cars/${res.data.id}`)
    car.value = res.data
    await refreshRates()
  } catch (e) {
    error.value = e.response?.data
      ? Object.values(e.response.data).flat().join(' ')
      : 'Something went wrong'
  } finally {
    submitting.value = false
  }
}

async function remove() {
  const ok = await ask({
    title: `Delete "${car.value.name}"`,
    message: `Delete the ${car.value.name}? Existing records keep it.`,
    confirmLabel: 'Delete',
  })
  if (!ok) return
  try {
    await deleteCar(id)
    notify(`"${car.value.name}" deleted.`)
    router.push('/cars')
  } catch (e) {
    notify(e.response?.data?.error || 'Failed to delete the car.', 'error')
  }
}

onMounted(load)
</script>

<style scoped>
.car-page {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.car-page__columns {
  display: grid;
  gap: 1rem;
}

.car-page__main {
  display: flex;
  min-width: 0;
  flex-direction: column;
  gap: 1rem;
}

/* The model uses the spare width, and stays in view while the rest scrolls */
@media (min-width: 1100px) {
  .car-page__columns--model {
    grid-template-columns: minmax(0, 3fr) minmax(0, 2fr);
    align-items: start;
  }

  .car-page__side {
    position: sticky;
    top: 1rem;
  }
}

.car-page__fields {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(10rem, 1fr));
  gap: 1rem;
  margin-top: 0.75rem;
}

.car-page__wide {
  grid-column: 1 / -1;
}

.car-page__rate {
  display: flex;
  flex-wrap: wrap;
  gap: 0.25rem 1rem;
  padding: 0.5rem 0;
  font-size: 0.875rem;
}
</style>
