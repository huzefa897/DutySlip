<template>
  <div
    class="page"
    :class="{ 'page--selection-active': selectedDutySlipIds.length > 0 }"
  >
    <div class="no-print">
      <slot />

      <section class="section-card">
        <div class="filters-grid">
          <input
            v-model="filters.guest_name"
            type="text"
            placeholder="Search guest name..."
            class="input"
          >
          <select
            v-if="!forInvoice"
            v-model="filters.company"
            class="input"
          >
            <option value="">
              All Companies
            </option>
            <option
              v-for="c in companies"
              :key="c.id"
              :value="c.id"
            >
              {{ c.name }}
            </option>
          </select>
          <div class="filter-stack">
            <select
              v-model="filters.car"
              class="input"
            >
              <option value="">
                All Cars
              </option>
              <option
                v-for="c in cars"
                :key="c.id"
                :value="c.id"
              >
                {{ c.name }}
              </option>
            </select>
            <select
              v-if="!forInvoice"
              v-model="filters.duty_type"
              class="input"
            >
              <option value="">
                All Duty Types
              </option>
              <option value="regular">
                Regular
              </option>
              <option value="outstation">
                Outstation
              </option>
            </select>
          </div>
          <div class="quick-actions-row">
            <input
              v-model="filters.date_from"
              type="date"
              class="input"
            >
            <input
              v-model="filters.date_to"
              type="date"
              class="input"
            >
          </div>
        </div>

        <div class="filter-summary">
          <p class="filter-count">
            Showing {{ filteredDutySlips.length }} of {{ dutySlips.length }} duty slips
            <span v-if="selectedDutySlipIds.length">
              · {{ selectedDutySlipIds.length }} selected
            </span>
          </p>
          <div class="quick-actions-row">
            <button
              v-if="selectedDutySlipIds.length"
              class="clear-filters"
              @click="clearSelection"
            >
              Clear selection
            </button>
            <button
              v-if="isFiltered"
              class="clear-filters"
              @click="clearFilters"
            >
              Clear filters
            </button>
          </div>
        </div>
      </section>

      <SkeletonList
        v-if="source.loading"
        :height="48"
        :rows="8"
      />

      <p
        v-else-if="source.loadFailed"
        class="empty-text"
      >
        The duty slips could not be loaded.
      </p>

      <p
        v-else-if="forInvoice && !dutySlips.length"
        class="empty-text"
      >
        This invoice has no duty slips.
      </p>

      <p
        v-else-if="filteredDutySlips.length === 0"
        class="empty-text"
      >
        No duty slips match your filters.
      </p>

      <section
        v-else
        class="table-card"
      >
        <div class="table-shell">
          <table class="data-table">
            <thead>
              <tr>
                <th>
                  <label class="entry-select">
                    <input
                      type="checkbox"
                      class="sr-only"
                      aria-label="Select all duty slips on this page"
                      :checked="allVisibleSelected"
                      :disabled="paginatedDutySlips.length === 0"
                      @change="toggleVisibleDutySlips($event.target.checked)"
                    >
                    <span
                      class="slip-checkbox"
                      :class="{ 'slip-checkbox--checked': allVisibleSelected }"
                    />
                  </label>
                </th>
                <th>Date</th>
                <th>Guest</th>
                <th>Company</th>
                <th>Car</th>
                <th>KMs</th>
                <th>Extra Hrs</th>
                <th>Amount</th>
                <th v-if="!forInvoice">
                  Invoice
                </th>
                <th class="data-table__actions">
                  Actions
                </th>
              </tr>
            </thead>
            <tbody>
              <tr
                v-for="dutySlip in paginatedDutySlips"
                :key="dutySlip.id"
                class="entry-row entry-row--link"
                :class="{ 'entry-row--selected': selectedDutySlipIds.includes(dutySlip.id) }"
                @click="openSlip($event, dutySlip)"
              >
                <td>
                  <label class="entry-select">
                    <input
                      v-model="selectedDutySlipIds"
                      type="checkbox"
                      class="sr-only"
                      :value="dutySlip.id"
                    >
                    <span
                      class="slip-checkbox"
                      :class="{ 'slip-checkbox--checked': selectedDutySlipIds.includes(dutySlip.id) }"
                    />
                  </label>
                </td>
                <td class="data-table__numeric data-table__muted">
                  {{ dutySlip.date }}
                </td>
                <td>
                  <template v-if="forInvoice">
                    {{ dutySlip.guest_name }}
                  </template>
                  <router-link
                    v-else
                    :to="`/duty-slips/${dutySlip.id}`"
                  >
                    {{ dutySlip.guest_name }}
                  </router-link>
                </td>
                <td class="data-table__muted">
                  {{ dutySlip.company_name }}
                </td>
                <td class="data-table__muted">
                  {{ dutySlip.car_name }}
                </td>
                <td class="data-table__numeric data-table__muted">
                  {{ dutySlip.total_kms }}
                </td>
                <td class="data-table__numeric data-table__muted">
                  {{ dutySlip.extra_hrs }}h extra
                </td>
                <td class="data-table__numeric data-table__accent">
                  {{ currencySymbol }}{{ dutySlip.amount }}
                </td>
                <td v-if="!forInvoice">
                  <span
                    v-if="dutySlip.invoice"
                    class="status-badge status-badge--paid"
                  >
                    INV-{{ formatSlipId(dutySlip.invoice, dutySlip.invoice_created_at) }}
                  </span>
                  <span
                    v-else
                    class="status-badge status-badge--draft"
                  >unassigned</span>
                </td>
                <td class="data-table__actions">
                  <div class="data-table__actions-group data-table__actions-group--compact">
                    <RowActionMenu
                      :show-view="!forInvoice"
                      @view="router.push(`/duty-slips/${dutySlip.id}`)"
                      @edit="editDutySlip(dutySlip)"
                      @delete="deleteDutySlip(dutySlip.id)"
                    />
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <PaginationBar
          :page="currentPage"
          :total="filteredDutySlips.length"
          :page-start="pageStart"
          :page-end="pageEnd"
          @update:page="goToPage"
        />
      </section>
    </div>

    <!-- Teleported for the same reason as ActionBar: it must stay fixed to the window -->
    <Teleport to="body">
      <div
        v-if="selectedDutySlipIds.length > 0"
        class="selection-bar no-print"
      >
        <span class="selection-bar__count">
          {{ selectedDutySlipIds.length }} selected
        </span>
        <div class="selection-bar__actions">
          <button
            class="btn-secondary"
            @click="selectAll"
          >
            Select All
          </button>
          <button
            class="btn-secondary"
            @click="clearSelection"
          >
            Clear
          </button>
          <button
            class="btn-secondary"
            :disabled="downloadingExcel"
            @click="downloadDutySlipsExcel"
          >
            {{ downloadingExcel ? 'Preparing Excel...' : 'Export Excel' }}
          </button>
          <button
            class="btn-secondary"
            @click="printReport"
          >
            Print Report
          </button>
          <button
            class="btn-primary"
            @click="printSlips"
          >
            Print Slips
          </button>
        </div>
      </div>
    </Teleport>

    <div class="print-only duty-slips-print">
      <div class="print-header">
        <div>
          <h1>{{ selectedDutySlipIds.length ? 'Selected Duty Slips Report' : 'Duty Slips Report' }}</h1>
          <p>{{ printDate }}</p>
        </div>
        <div class="print-summary">
          <p>{{ dutySlipsToPrint.length }} duty slips</p>
          <p>Total: {{ currencySymbol }}{{ dutySlipsToPrintTotal }}</p>
        </div>
      </div>

      <div
        v-if="printFilterSummary"
        class="print-filters"
      >
        {{ printFilterSummary }}
      </div>

      <table class="print-table">
        <thead>
          <tr>
            <th>Date</th>
            <th>Type</th>
            <th>Guest</th>
            <th>Company</th>
            <th>Car</th>
            <th>Total KMs</th>
            <th>Extra Hrs</th>
            <th>Driver Bhatta</th>
            <th>Parking</th>
            <th>Invoice</th>
            <th>Amount</th>
          </tr>
        </thead>
        <tbody>
          <tr
            v-for="dutySlip in dutySlipsToPrint"
            :key="dutySlip.id"
          >
            <td>{{ dutySlip.date }}</td>
            <td>{{ formatDutyType(dutySlip.duty_type) }}</td>
            <td>{{ dutySlip.guest_name }}</td>
            <td>{{ dutySlip.company_name }}</td>
            <td>{{ dutySlip.car_name }}</td>
            <td>{{ dutySlip.total_kms }}</td>
            <td>{{ dutySlip.extra_hrs }}</td>
            <td>{{ currencySymbol }}{{ dutySlip.driver_bhatta }}</td>
            <td>{{ currencySymbol }}{{ dutySlip.parking }}</td>
            <td>{{ dutySlip.invoice ? formatSlipId(dutySlip.invoice, dutySlip.invoice_created_at) : 'Unassigned' }}</td>
            <td>{{ currencySymbol }}{{ dutySlip.amount }}</td>
          </tr>
        </tbody>
        <tfoot>
          <tr>
            <td
              colspan="10"
              class="print-total-label"
            >
              TOTAL
            </td>
            <td class="print-total-value">
              {{ currencySymbol }}{{ dutySlipsToPrintTotal }}
            </td>
          </tr>
        </tfoot>
      </table>
    </div>

    <div class="no-print">
      <DutySlipFormModal
        v-if="showModal"
        :duty-slip="editingDutySlip"
        v-bind="invoiceFormProps"
        @close="showModal = false; editingDutySlip = null"
        @saved="onDutySlipSaved"
      />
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
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { exportDutySlips } from '../api'
import { currencySymbol } from '../../../shared/stores/currency'
import { notify } from '../../../shared/stores/notification'
import { formatSlipId } from '../../../shared/utils/formatId'
import { buildDutySlipReport, formatDutyType } from '../dutySlipReport'
import { useConfirm } from '../../../shared/composables/useConfirm'
import { usePagination } from '../../../shared/composables/usePagination'
import ConfirmDialog from '../../../shared/components/ConfirmDialog.vue'
import PaginationBar from '../../../shared/components/PaginationBar.vue'
import RowActionMenu from '../../../shared/components/RowActionMenu.vue'
import SkeletonList from '../../../shared/components/SkeletonList.vue'
import DutySlipFormModal from './DutySlipFormModal.vue'

const props = defineProps({
  // Where the slips come from: see useDutySlips
  source: { type: Object, required: true },
})

const selectedDutySlipIds = defineModel('selected', { type: Array, default: () => [] })

const { visible: confirmVisible, title: confirmTitle, message: confirmMessage,
  confirmLabel, destructive, ask, onConfirm, onCancel } = useConfirm()

const forInvoice = computed(() => Boolean(props.source.invoiceId))
const dutySlips = computed(() => props.source.slips)
const cars = computed(() => props.source.cars)
const companies = computed(() => props.source.companies)
const router = useRouter()

// A click anywhere on the row opens the slip, except on its own controls
function openSlip(event, dutySlip) {
  if (event.target.closest('a, button, label, input, .row-menu-trigger')) return
  if (forInvoice.value) editDutySlip(dutySlip)
  else router.push(`/duty-slips/${dutySlip.id}`)
}
const showModal = ref(false)
const editingDutySlip = ref(null)
const downloadingExcel = ref(false)

function editDutySlip(dutySlip) {
  editingDutySlip.value = dutySlip
  showModal.value = true
}

const invoiceFormProps = computed(() => {
  const { invoice, saveUrl } = props.source
  if (!invoice || !editingDutySlip.value) return {}
  return {
    guestName: invoice.guest_name,
    companyId: invoice.company,
    invoiceId: invoice.id,
    lockedDutyType: invoice.duty_type,
    saveUrl: saveUrl(editingDutySlip.value),
  }
})

const filters = ref({
  guest_name: '',
  company: '',
  car: '',
  duty_type: '',
  date_from: '',
  date_to: '',
})

const isFiltered = computed(() =>
  Object.values(filters.value).some(v => v !== '')
)

const filteredDutySlips = computed(() => {
  return dutySlips.value.filter(t => {
    if (filters.value.guest_name &&
      !t.guest_name.toLowerCase().includes(filters.value.guest_name.toLowerCase()))
      return false
    if (filters.value.company && String(t.company) !== String(filters.value.company))
      return false
    if (filters.value.car && String(t.car) !== String(filters.value.car))
      return false
    if (filters.value.duty_type && String(t.duty_type) !== String(filters.value.duty_type))
      return false
    if (filters.value.date_from && t.date < filters.value.date_from)
      return false
    if (filters.value.date_to && t.date > filters.value.date_to)
      return false
    return true
  })
})

const selectedDutySlips = computed(() => {
  const selected = new Set(selectedDutySlipIds.value.map(id => String(id)))
  return dutySlips.value.filter(t => selected.has(String(t.id)))
})

const dutySlipsToPrint = computed(() =>
  selectedDutySlips.value.length ? selectedDutySlips.value : filteredDutySlips.value
)

const dutySlipsToPrintTotal = computed(() =>
  dutySlipsToPrint.value
    .reduce((sum, t) => sum + parseFloat(t.amount || 0), 0)
    .toFixed(2)
)

const allVisibleSelected = computed(() =>
  paginatedDutySlips.value.length > 0 &&
  paginatedDutySlips.value.every(t => selectedDutySlipIds.value.includes(t.id))
)

const printDate = computed(() =>
  new Date().toLocaleDateString('en-AU', {
    day: '2-digit',
    month: 'long',
    year: 'numeric',
  })
)

const printFilterSummary = computed(() => {
  const parts = []
  if (filters.value.guest_name) parts.push(`Guest: ${filters.value.guest_name}`)
  if (filters.value.company) {
    const company = companies.value.find(c => String(c.id) === String(filters.value.company))
    parts.push(`Company: ${company?.name || filters.value.company}`)
  }
  if (filters.value.car) {
    const car = cars.value.find(c => String(c.id) === String(filters.value.car))
    parts.push(`Car: ${car?.name || filters.value.car}`)
  }
  if (filters.value.duty_type) parts.push(`Type: ${formatDutyType(filters.value.duty_type)}`)
  if (filters.value.date_from) parts.push(`From: ${filters.value.date_from}`)
  if (filters.value.date_to) parts.push(`To: ${filters.value.date_to}`)
  return parts.join(' | ')
})

function printSlips() {
  const ids = dutySlipsToPrint.value.map(t => t.id).join(',')
  router.push({ path: '/duty-slips/print', query: { ids } })
}

function printReport() {
  const printWindow = window.open('', '_blank', 'width=1200,height=900')
  if (!printWindow) {
    notify('Popup blocked. Allow popups to print the duty slips report.', 'error')
    return
  }

  printWindow.document.open()
  printWindow.document.write(buildDutySlipReport({
    dutySlips: dutySlipsToPrint.value,
    total: dutySlipsToPrintTotal.value,
    currency: currencySymbol.value,
    title: selectedDutySlipIds.value.length ? 'Selected Duty Slips Report' : 'Duty Slips Report',
    date: printDate.value,
    filters: printFilterSummary.value,
  }))
  printWindow.document.close()
  printWindow.focus()
  printWindow.onload = () => {
    printWindow.print()
  }
}

async function downloadDutySlipsExcel() {
  downloadingExcel.value = true
  try {
    const params = {}
    if (selectedDutySlipIds.value.length > 0) {
      params.ids = selectedDutySlipIds.value.join(',')
    } else {
      if (filters.value.guest_name) params.guest_name = filters.value.guest_name
      if (filters.value.company) params.company = filters.value.company
      if (filters.value.car) params.car = filters.value.car
      if (filters.value.duty_type) params.duty_type = filters.value.duty_type
      if (filters.value.date_from) params.date_from = filters.value.date_from
      if (filters.value.date_to) params.date_to = filters.value.date_to
    }

    const response = await exportDutySlips({
      responseType: 'blob',
      params,
    })
    const blobUrl = window.URL.createObjectURL(response.data)
    const link = document.createElement('a')
    link.href = blobUrl
    const suffix = selectedDutySlipIds.value.length > 0 ? 'selected' : 'filtered'
    link.download = `duty-slips-export-${suffix}-${new Date().toISOString().slice(0, 10).replaceAll('-', '')}.xlsx`
    document.body.appendChild(link)
    link.click()
    link.remove()
    window.URL.revokeObjectURL(blobUrl)
    notify('Duty Slips Excel exported.')
  } catch {
    notify('Failed to export Duty Slips Excel.', 'error')
  } finally {
    downloadingExcel.value = false
  }
}

function selectAll() {
  selectedDutySlipIds.value = filteredDutySlips.value.map(t => t.id)
}

function clearSelection() {
  selectedDutySlipIds.value = []
}

function toggleVisibleDutySlips(checked) {
  const visibleIds = paginatedDutySlips.value.map(t => t.id)
  if (checked) {
    selectedDutySlipIds.value = Array.from(new Set([...selectedDutySlipIds.value, ...visibleIds]))
  } else {
    selectedDutySlipIds.value = selectedDutySlipIds.value.filter(id => !visibleIds.includes(id))
  }
}

function clearFilters() {
  filters.value = { guest_name: '', company: '', car: '', duty_type: '', date_from: '', date_to: '' }
}
const {
  paginated: paginatedDutySlips,
  currentPage,
  pageStart,
  pageEnd,
  goToPage,
} = usePagination(filteredDutySlips)

// Slips that are gone cannot stay ticked
watch(dutySlips, (list) => {
  const remaining = selectedDutySlipIds.value.filter(id => list.some(t => t.id === id))
  if (remaining.length !== selectedDutySlipIds.value.length) selectedDutySlipIds.value = remaining
})

async function deleteDutySlip(id) {
  const ok = await ask({
    title: 'Delete Duty Slip',
    message: 'Are you sure you want to delete this duty slip? This cannot be undone.',
    confirmLabel: 'Delete',
  })
  if (!ok) return
  if (await props.source.remove(id)) notify('Duty Slip deleted.')
  else notify('Failed to delete duty slip.', 'error')
}

async function onDutySlipSaved() {
  await props.source.load()
  notify('Duty Slip updated successfully.')
}

onMounted(() => props.source.load())
</script>

<style scoped>
.print-only {
  display: none;
}

.duty-slips-print {
  color: #111;
  font-family: Arial, sans-serif;
}

.filter-stack {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
  width: 100%;
}

.filter-stack .input {
  width: 100%;
  min-width: 0;
  height: 48px;
}

.quick-actions-row .input {
  height: 48px;
}

.print-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  border-bottom: 2px solid #111;
  padding-bottom: 14px;
  margin-bottom: 14px;
}

.print-header h1 {
  font-size: 24px;
  letter-spacing: 1px;
  margin: 0 0 4px;
  text-transform: uppercase;
}

.print-header p,
.print-summary p,
.print-filters {
  color: #555;
  font-size: 11px;
  margin: 0;
}

.print-summary {
  text-align: right;
}

.print-filters {
  border-bottom: 1px solid #ddd;
  margin-bottom: 14px;
  padding-bottom: 10px;
}

.print-table {
  border-collapse: collapse;
  font-size: 9px;
  width: 100%;
}

.print-table th {
  background: #111;
  color: #fff;
  font-weight: 600;
  padding: 7px 5px;
  text-align: left;
  white-space: nowrap;
}

.print-table td {
  border-bottom: 1px solid #ddd;
  padding: 6px 5px;
  white-space: nowrap;
}

.print-table tbody tr:nth-child(even) td {
  background: #f7f7f7;
}

.print-total-label,
.print-total-value {
  border-top: 2px solid #111;
  font-weight: 700;
  padding-top: 9px;
}

.print-total-label {
  text-align: right;
}

@media print {
  @page {
    size: A4 landscape;
    margin: 14mm;
  }
}
</style>
