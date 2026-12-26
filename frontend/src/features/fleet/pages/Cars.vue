<template>
  <div class="page">
    <ActionBar>
      <button
        class="btn-primary"
        @click="openCreate"
      >
        + New Car
      </button>
    </ActionBar>

    <SkeletonList
      v-if="loading"
      :height="48"
    />

    <p
      v-else-if="cars.length === 0"
      class="empty-text"
    >
      No cars yet. Add your first one.
    </p>

    <section
      v-else
      class="table-card"
    >
      <div class="table-shell">
        <table class="data-table data-table--stacks">
          <thead>
            <tr>
              <th>
                Name
              </th>
              <th>
                Base Rate
              </th>
              <th>
                Extra KM Rate
              </th>
              <th>
                Extra Hr Rate
              </th>
              <th>
                Outstation Rate
              </th>
              <th class="data-table__actions" />
            </tr>
          </thead>
          <tbody>
            <tr
              v-for="car in paginatedCars"
              :key="car.id"
            >
              <td data-label="Name">
                {{ car.name }}
              </td>
              <td
                class="data-table__numeric data-table__accent"
                data-label="Base Rate"
              >
                {{ currencySymbol }}{{ car.base_rate }}
              </td>
              <td
                class="data-table__numeric data-table__muted"
                data-label="Extra KM Rate"
              >
                {{ currencySymbol }}{{ car.extra_km_rate }}/km
              </td>
              <td
                class="data-table__numeric data-table__muted"
                data-label="Extra Hr Rate"
              >
                {{ currencySymbol }}{{ car.extra_hr_rate }}/hr
              </td>
              <td
                class="data-table__numeric data-table__muted"
                data-label="Outstation Rate"
              >
                {{ currencySymbol }}{{ car.outstation_rate }}/km
              </td>
              <td class="data-table__actions">
                <div class="data-table__actions-group data-table__actions-group--compact">
                  <RowActionMenu
                    @edit="openEdit(car)"
                    @delete="deleteCar(car)"
                  />
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
      <PaginationBar
        :page="currentPage"
        :total="cars.length"
        :page-start="pageStart"
        :page-end="pageEnd"
        @update:page="goToPage"
      />
    </section>

    <!-- Modal -->
    <Teleport to="body">
      <div
        v-if="showModal"
        class="modal-overlay"
        @click.self="closeModal"
      >
        <div class="modal-card">
          <div class="modal-header">
            <h2 class="modal-title">
              {{ editingCar ? 'Edit Car' : 'New Car' }}
            </h2>
            <button
              class="btn-cancel text-xl leading-none"
              @click="closeModal"
            >
              <X :size="18" />
            </button>
          </div>

          <form
            class="modal-body form"
            @submit.prevent="submit"
          >
            <div class="field">
              <label class="label">Car Name</label>
              <input
                v-model="form.name"
                type="text"
                required
                placeholder="e.g. Ute, Camry, HiAce"
                class="field-control"
              >
            </div>

            <div class="field">
              <label class="label">Base Rate ({{ currencySymbol }})</label>
              <input
                v-model="form.base_rate"
                type="number"
                step="0.01"
                required
                placeholder="e.g. 100.00"
                class="field-control"
              >
            </div>

            <div class="field">
              <label class="label">Extra KM Rate ({{ currencySymbol }} per km over 80)</label>
              <input
                v-model="form.extra_km_rate"
                type="number"
                step="0.01"
                required
                placeholder="e.g. 1.20"
                class="field-control"
              >
            </div>

            <div class="field">
              <label class="label">Extra Hour Rate ({{ currencySymbol }} per hr over 8)</label>
              <input
                v-model="form.extra_hr_rate"
                type="number"
                step="0.01"
                required
                placeholder="e.g. 12.00"
                class="field-control"
              >
            </div>
            <div class="field">
              <label class="label">Outstation Rate ({{ currencySymbol }} per km)</label>
              <input
                v-model="form.outstation_rate"
                type="number"
                step="0.01"
                placeholder="e.g. 2.00"
                class="field-control"
              >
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
                :disabled="submitting"
                class="btn-primary"
              >
                {{ submitting ? 'Saving...' : editingCar ? 'Save Changes' : 'Create Car' }}
              </button>
              <button
                type="button"
                class="btn-cancel px-2 py-2"
                @click="closeModal"
              >
                Cancel
              </button>
            </div>
          </form>
        </div>
      </div>
    </Teleport>
    <ConfirmDialog
      :visible="confirmVisible"
      :title="confirmTitle"
      :message="confirmMessage"
      :confirm-label="confirmLabel"
      :destructive="destructive"
      @confirm="onConfirm"
      @cancel="onCancel"
    />
  </div>
</template>

<script setup>
import ActionBar from '../../../shared/components/ActionBar.vue'
import { X } from '@lucide/vue'
import SkeletonList from '../../../shared/components/SkeletonList.vue'
import PaginationBar from '../../../shared/components/PaginationBar.vue'
import { usePagination } from '../../../shared/composables/usePagination'
import { ref, onMounted } from 'vue'
import { listCars, createCar, updateCar, deleteCar as deleteCarRequest } from '../api'
import { currencySymbol } from '../../../shared/stores/currency'
import { notify } from '../../../shared/stores/notification'
import ConfirmDialog from '../../../shared/components/ConfirmDialog.vue'
import { useConfirm } from '../../../shared/composables/useConfirm'
import RowActionMenu from '../../../shared/components/RowActionMenu.vue'

const { visible: confirmVisible, title: confirmTitle, message: confirmMessage,
  confirmLabel, destructive, ask, askToSave, onConfirm, onCancel } = useConfirm()

const cars = ref([])

const {
  paginated: paginatedCars,
  currentPage,
  pageStart,
  pageEnd,
  goToPage,
} = usePagination(cars)
const loading = ref(true)
const showModal = ref(false)
const submitting = ref(false)
const error = ref('')
const editingCar = ref(null)

const form = ref({
  name: '',
  base_rate: '',
  extra_km_rate: '',
  extra_hr_rate: '',
  outstation_rate: '',
})

async function fetchCars() {
  try {
    const res = await listCars()
    cars.value = res.data
  } finally {
    loading.value = false
  }
}

function openCreate() {
  editingCar.value = null
  form.value = { name: '', base_rate: '', extra_km_rate: '', extra_hr_rate: '', outstation_rate: '' }
  error.value = ''
  showModal.value = true
}
function openEdit(car) {
  editingCar.value = car
  form.value = {
    name: car.name,
    base_rate: car.base_rate,
    extra_km_rate: car.extra_km_rate,
    extra_hr_rate: car.extra_hr_rate,
    outstation_rate: car.outstation_rate,
  }
  error.value = ''
  showModal.value = true
}

function closeModal() {
  showModal.value = false
  editingCar.value = null
  error.value = ''
}

async function submit() {
  const ok = await askToSave(
    editingCar.value ? 'Save car' : 'Add car',
    `${editingCar.value ? 'Save the changes to' : 'Add'} ${form.value.name || 'this car'}?`,
  )
  if (!ok) return
  submitting.value = true
  error.value = ''
  try {
    if (editingCar.value) {
      const res = await updateCar(editingCar.value.id, form.value)
      const idx = cars.value.findIndex(c => c.id === editingCar.value.id)
      cars.value[idx] = res.data
      notify('Car updated successfully.')
    } else {
      const res = await createCar(form.value)
      cars.value.push(res.data)
      notify('Car created successfully.')
    }
    closeModal()
  } catch (e) {
    const msg = e.response?.data
      ? Object.values(e.response.data).flat().join(' ')
      : 'Something went wrong'
    error.value = msg
  } finally {
    submitting.value = false
  }
}

async function deleteCar(car) {
  const ok = await ask({
    title: `Delete "${car.name}"`,
    message: `Delete the ${car.name}? Existing records keep it.`,
    confirmLabel: 'Delete',
  })
  if (!ok) return
  try {
    await deleteCarRequest(car.id)
    cars.value = cars.value.filter(c => c.id !== car.id)
    notify(`"${car.name}" deleted.`)
  } catch (e) {
    notify(e.response?.data?.error || 'Cannot delete — car is used on duty slips.', 'error')
  }
}

onMounted(fetchCars)
</script>
