<template>
  <div
    class="page"
    :class="{ 'page--selection-active': selectedDutySlipIds.length > 0 }"
  >
    <div class="no-print">
      <slot />

      <DutySlipFilters
        v-model="filters"
        v-model:sort="sort"
        :for-invoice="forInvoice"
      />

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
          <table class="data-table data-table--stacks">
            <thead>
              <tr>
                <th>
                  <SelectBox
                    label="Select all duty slips on this page"
                    :checked="allVisibleSelected"
                    :disabled="paginatedDutySlips.length === 0"
                    @change="toggleVisibleDutySlips"
                  />
                </th>
                <th>Date</th>
                <th>Company</th>
                <th>Car</th>
                <th>Total KMs</th>
                <th>Total Hrs</th>
                <th>Amount</th>
                <th v-if="!forInvoice">
                  <span class="sr-only">Invoice</span>
                </th>
                <th class="data-table__actions">
                  <span class="sr-only">Actions</span>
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
                <td class="data-table__select">
                  <SelectBox
                    :label="`Select duty slip of ${dutySlip.guest_name}, ${formatDate(dutySlip.date)}`"
                    :checked="selectedDutySlipIds.includes(dutySlip.id)"
                    @change="toggleDutySlip(dutySlip.id, $event)"
                  />
                </td>
                <td
                  class="data-table__numeric data-table__muted"
                  data-label="Date"
                >
                  {{ formatDate(dutySlip.date) }}
                </td>
                <td data-label="Company">
                  <span class="cell-title">{{ dutySlip.company_name }}</span>
                  <span
                    v-if="forInvoice"
                    class="cell-subtitle"
                  >{{ dutySlip.guest_name }}</span>
                  <router-link
                    v-else
                    :to="`/duty-slips/${dutySlip.id}`"
                    class="cell-subtitle"
                  >
                    {{ dutySlip.guest_name }}
                  </router-link>
                </td>
                <td
                  class="data-table__muted"
                  data-label="Car"
                >
                  {{ dutySlip.car_name }}
                </td>
                <td
                  class="data-table__numeric data-table__muted"
                  data-label="Total KMs"
                >
                  {{ dutySlip.total_kms }}
                </td>
                <td
                  class="data-table__numeric data-table__muted"
                  data-label="Total Hrs"
                >
                  {{ totalHours(dutySlip) }}
                </td>
                <td
                  class="data-table__numeric data-table__accent"
                  data-label="Amount"
                >
                  {{ currencySymbol }}{{ dutySlip.amount }}
                </td>
                <td
                  v-if="!forInvoice"
                  data-label="Invoice"
                >
                  <HoverHint
                    v-if="dutySlip.invoice"
                    :text="invoiceName(dutySlip)"
                  >
                    <router-link
                      :to="`/invoices/${dutySlip.invoice}`"
                      class="cell-icon"
                      :aria-label="invoiceName(dutySlip)"
                    >
                      <InvoiceIcon :other="ScrollText" />
                    </router-link>
                  </HoverHint>
                  <HoverHint
                    v-else
                    text="Not on an invoice yet"
                  >
                    <span
                      class="cell-icon cell-icon--empty"
                      role="img"
                      tabindex="0"
                      aria-label="Unassigned"
                    >
                      <FileQuestionMark :size="18" />
                    </span>
                  </HoverHint>
                </td>
                <td class="data-table__actions">
                  <div class="data-table__actions-group data-table__actions-group--compact">
                    <RowActionMenu
                      :show-assign="!forInvoice"
                      @assign="assigningDutySlip = dutySlip"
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
            <td>{{ formatDate(dutySlip.date) }}</td>
            <td>{{ formatDutyType(dutySlip.duty_type) }}</td>
            <td>{{ dutySlip.guest_name }}</td>
            <td>{{ dutySlip.company_name }}</td>
            <td>{{ dutySlip.car_name }}</td>
            <td>{{ dutySlip.total_kms }}</td>
            <td>{{ dutySlip.extra_hrs }}</td>
            <td>{{ currencySymbol }}{{ dutySlip.driver_bhatta }}</td>
            <td>{{ currencySymbol }}{{ dutySlip.parking }}</td>
            <td>{{ dutySlip.invoice ? dutySlip.invoice_number : 'Unassigned' }}</td>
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
      <AssignInvoiceModal
        v-if="assigningDutySlip"
        :duty-slip="assigningDutySlip"
        @close="assigningDutySlip = null"
        @assign="assignDutySlip"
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
import { formatDate } from '../../../shared/utils/date'
import { ref, computed, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { FileQuestionMark, ScrollText } from '@lucide/vue'
import InvoiceIcon from '../../invoices/components/InvoiceIcon.vue'
import { exportDutySlips } from '../api'
import { currencySymbol } from '../../../shared/stores/currency'
import { notify } from '../../../shared/stores/notification'
import { buildDutySlipReport, formatDutyType } from '../dutySlipReport'
import { useConfirm } from '../../../shared/composables/useConfirm'
import { usePagination } from '../../../shared/composables/usePagination'
import ConfirmDialog from '../../../shared/components/ConfirmDialog.vue'
import HoverHint from '../../../shared/components/HoverHint.vue'
import PaginationBar from '../../../shared/components/PaginationBar.vue'
import RowActionMenu from '../../../shared/components/RowActionMenu.vue'
import SelectBox from '../../../shared/components/SelectBox.vue'
import SkeletonList from '../../../shared/components/SkeletonList.vue'
import AssignInvoiceModal from './AssignInvoiceModal.vue'
import DutySlipFilters from './DutySlipFilters.vue'
import DutySlipFormModal from './DutySlipFormModal.vue'
import { emptyFilters, filterDutySlips, sortDutySlips } from '../dutySlipFilters'
import { totalHours } from '../totalHours'

const props = defineProps({
  // Where the slips come from: see useDutySlips
  source: { type: Object, required: true },
})

const selectedDutySlipIds = defineModel('selected', { type: Array, default: () => [] })

const { visible: confirmVisible, title: confirmTitle, message: confirmMessage,
  confirmLabel, destructive, ask, onConfirm, onCancel } = useConfirm()

const forInvoice = computed(() => Boolean(props.source.invoiceId))
const dutySlips = computed(() => props.source.slips)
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
const assigningDutySlip = ref(null)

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

const filters = ref(emptyFilters())

const sort = ref('')
const sortedDutySlips = computed(() => sortDutySlips(dutySlips.value, sort.value))
const filteredDutySlips = computed(() => filterDutySlips(sortedDutySlips.value, filters.value))

const selectedDutySlips = computed(() => {
  const selected = new Set(selectedDutySlipIds.value.map(id => String(id)))
  return sortedDutySlips.value.filter(t => selected.has(String(t.id)))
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

const printDate = computed(() => formatDate(new Date()))

const printFilterSummary = computed(() => {
  const parts = []
  const { search, scope, duty_type, invoice } = filters.value
  if (search) parts.push(`Search${scope ? ` by ${scope}` : ''}: ${search}`)
  if (duty_type) parts.push(`Type: ${formatDutyType(duty_type)}`)
  if (invoice) parts.push(invoice === 'assigned' ? 'Assigned' : 'Unassigned')
  if (filters.value.date_from) parts.push(`From: ${formatDate(filters.value.date_from)}`)
  if (filters.value.date_to) parts.push(`To: ${formatDate(filters.value.date_to)}`)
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
    const response = await exportDutySlips({
      responseType: 'blob',
      params: { ids: selectedDutySlipIds.value.join(',') },
    })
    const blobUrl = window.URL.createObjectURL(response.data)
    const link = document.createElement('a')
    link.href = blobUrl
    link.download = `duty-slips-export-selected-${new Date().toISOString().slice(0, 10).replaceAll('-', '')}.xlsx`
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

function toggleDutySlip(id, checked) {
  selectedDutySlipIds.value = checked
    ? [...selectedDutySlipIds.value, id]
    : selectedDutySlipIds.value.filter(selected => selected !== id)
}

function toggleVisibleDutySlips(checked) {
  const visibleIds = paginatedDutySlips.value.map(t => t.id)
  if (checked) {
    selectedDutySlipIds.value = Array.from(new Set([...selectedDutySlipIds.value, ...visibleIds]))
  } else {
    selectedDutySlipIds.value = selectedDutySlipIds.value.filter(id => !visibleIds.includes(id))
  }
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
    message: 'Delete this duty slip? It is removed from your lists and totals.',
    confirmLabel: 'Delete',
  })
  if (!ok) return
  const refused = await props.source.remove(id)
  if (refused) notify(refused, 'error')
  else notify('Duty Slip deleted.')
}

async function assignDutySlip(invoiceId) {
  const slip = assigningDutySlip.value
  const ok = await ask({
    title: 'Assign Duty Slip',
    message: `Add ${slip.guest_name}'s duty slip of ${formatDate(slip.date)} to this invoice?`,
    confirmLabel: 'Assign',
    destructive: false,
  })
  if (!ok) return

  const refusal = await props.source.assign(slip.id, invoiceId)
  if (refusal) {
    notify(refusal, 'error')
    return
  }
  assigningDutySlip.value = null
  notify('Duty Slip assigned.')
}

function invoiceName(slip) {
  return `Invoice ${slip.invoice_number}`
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
