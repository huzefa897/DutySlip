<template>
  <div
    class="page"
    :class="{ 'page--selection-active': selectionMode }"
  >
    <InvoiceFilters
      v-model="filters"
      v-model:sort="sort"
    />

    <SkeletonList
      v-if="loading"
      :height="96"
    />
    <p
      v-else-if="loadFailed"
      class="empty-text"
    >
      The invoices could not be loaded.
    </p>
    <p
      v-else-if="filteredInvoices.length === 0"
      class="empty-text"
    >
      No invoices match your filters.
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
                  label="Select all invoices on this page"
                  :checked="allVisibleSelected"
                  @change="toggleVisible"
                />
              </th>
              <th>Number</th>
              <th>Date</th>
              <th>Company</th>
              <th>Duty Type</th>
              <th>Duty Slips</th>
              <th>Total</th>
              <th>
                <span class="sr-only">Status</span>
              </th>
              <th class="data-table__actions">
                <span class="sr-only">Actions</span>
              </th>
            </tr>
          </thead>
          <tbody>
            <tr
              v-for="invoice in paginatedInvoices"
              :key="invoice.id"
              class="entry-row entry-row--link"
              :class="{ 'entry-row--selected': isSelected(invoice.id) }"
              @click="openInvoice($event, invoice)"
            >
              <td class="data-table__select">
                <SelectBox
                  :label="`Select invoice ${invoiceNumber(invoice)}`"
                  :checked="isSelected(invoice.id)"
                  @change="toggle(invoice.id, $event)"
                />
              </td>
              <td
                class="data-table__numeric"
                data-label="Number"
              >
                <router-link :to="`/invoices/${invoice.id}`">
                  {{ invoiceNumber(invoice) }}
                </router-link>
              </td>
              <td
                class="data-table__numeric data-table__muted"
                data-label="Date"
              >
                {{ formatDate(invoice.created_at) }}
              </td>
              <td data-label="Company">
                <span class="cell-title">{{ invoice.company_name }}</span>
                <span class="cell-subtitle">{{ invoice.guest_name }}</span>
              </td>
              <td
                class="data-table__muted"
                data-label="Duty Type"
              >
                {{ invoice.duty_type === 'outstation' ? 'Outstation' : 'Regular' }}
              </td>
              <td
                class="data-table__numeric data-table__muted"
                data-label="Duty Slips"
              >
                {{ invoice.duty_slips?.length ?? 0 }}
              </td>
              <td
                class="data-table__numeric data-table__accent"
                data-label="Total"
              >
                {{ currencySymbol }}{{ invoice.total }}
              </td>
              <td data-label="Status">
                <InvoiceStatusIcons :invoice="invoice" />
              </td>
              <td class="data-table__actions">
                <RowActionMenu
                  :show-print="true"
                  @edit="router.push(`/invoices/${invoice.id}`)"
                  @delete="deleteInvoice(invoice)"
                  @print="downloadInvoicePdf(invoice)"
                />
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <PaginationBar
        :page="currentPage"
        :total="filteredInvoices.length"
        :page-start="pageStart"
        :page-end="pageEnd"
        @update:page="goToPage"
      />
    </section>

    <!-- Teleported for the same reason as ActionBar: it must stay fixed to the window -->
    <Teleport to="body">
      <div
        v-if="selectionMode"
        class="selection-bar no-print"
      >
        <span class="selection-bar__count">{{ selectedIds.length }} selected</span>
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
            :disabled="exportingBulk"
            @click="bulkExportExcel"
          >
            {{ exportingBulk ? 'Exporting…' : 'Export Excel' }}
          </button>
          <button
            class="btn-primary"
            :disabled="printingBulk"
            @click="bulkPrint"
          >
            {{ printingBulk ? 'Printing…' : 'Print' }}
          </button>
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
import { formatDate } from '../../../shared/utils/date'
import SkeletonList from '../../../shared/components/SkeletonList.vue'
import PaginationBar from '../../../shared/components/PaginationBar.vue'
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { listInvoices, deleteInvoice as deleteInvoiceRequest, getInvoicePdf, getBulkInvoicePdf, getBulkInvoiceExcel } from '../api'
import { currencySymbol } from '../../../shared/stores/currency'
import InvoiceFilters from '../components/InvoiceFilters.vue'
import InvoiceStatusIcons from '../components/InvoiceStatusIcons.vue'
import SelectBox from '../../../shared/components/SelectBox.vue'
import { emptyInvoiceFilters, filterInvoices, invoiceNumber, sortInvoices } from '../invoiceFilters'
import { usePagination } from '../../../shared/composables/usePagination'
import { useConfirm } from '../../../shared/composables/useConfirm'
import { notify } from '../../../shared/stores/notification'
import ConfirmDialog from '../../../shared/components/ConfirmDialog.vue'
import RowActionMenu from '../../../shared/components/RowActionMenu.vue'

const fileName = number => number.replaceAll('/', '-')

const router = useRouter()

const { visible: confirmVisible, title: confirmTitle, message: confirmMessage,
        confirmLabel, destructive, ask, onConfirm, onCancel } = useConfirm()

async function deleteInvoice(invoice) {
  const ok = await ask({
    title: `Delete "${invoice.guest_name}"`,
    message: `Delete invoice ${invoice.number}? Its duty slips become unassigned.`,
    confirmLabel: 'Delete',
  })
  if (!ok) return
  try {
    await deleteInvoiceRequest(invoice.id)
    invoices.value = invoices.value.filter(s => s.id !== invoice.id)
    selectedIds.value = selectedIds.value.filter(id => id !== invoice.id)
    notify(`Invoice ${invoice.number} deleted.`)
  } catch (error) {
    notify(error.response?.data?.error || 'Failed to delete invoice.', 'error')
  }
}

async function downloadInvoicePdf(invoice) {
  try {
    const response = await getInvoicePdf(invoice.id, { responseType: 'blob' })
    const blobUrl = window.URL.createObjectURL(response.data)
    const link = document.createElement('a')
    link.href = blobUrl
    link.download = `invoice-${fileName(invoice.number)}.pdf`
    document.body.appendChild(link)
    link.click()
    link.remove()
    window.URL.revokeObjectURL(blobUrl)
  } catch {
    notify('Failed to download PDF.', 'error')
  }
}

const invoices      = ref([])
const loadFailed    = ref(false)
const loading       = ref(true)
const selectedIds    = ref([])
const exportingBulk  = ref(false)
const printingBulk   = ref(false)

// The bulk action bar shows only while something is ticked
const selectionMode = computed(() => selectedIds.value.length > 0)

function isSelected(id) { return selectedIds.value.includes(id) }

function selectAll() {
  selectedIds.value = filteredInvoices.value.map(s => s.id)
}

function clearSelection() { selectedIds.value = [] }

function toggle(id, checked) {
  selectedIds.value = checked
    ? [...selectedIds.value, id]
    : selectedIds.value.filter(selected => selected !== id)
}

function toggleVisible(checked) {
  const visible = paginatedInvoices.value.map(invoice => invoice.id)
  selectedIds.value = checked
    ? [...new Set([...selectedIds.value, ...visible])]
    : selectedIds.value.filter(id => !visible.includes(id))
}

const allVisibleSelected = computed(() =>
  paginatedInvoices.value.length > 0 &&
  paginatedInvoices.value.every(invoice => isSelected(invoice.id)))

// A click anywhere on the row opens the invoice, except on its own controls
function openInvoice(event, invoice) {
  if (event.target.closest('a, button, label, input, .row-menu-trigger')) return
  router.push(`/invoices/${invoice.id}`)
}

async function bulkPrint() {
  if (selectedIds.value.length === 0) return
  printingBulk.value = true
  try {
    const response = await getBulkInvoicePdf({ ids: selectedIds.value },
      { responseType: 'blob' },
    )
    const blobUrl = window.URL.createObjectURL(response.data)
    const w = window.open(blobUrl, '_blank')
    if (!w) {
      notify('Allow pop-ups to open the combined PDF.', 'error')
      window.URL.revokeObjectURL(blobUrl)
      return
    }
    setTimeout(() => window.URL.revokeObjectURL(blobUrl), 60_000)
  } catch {
    notify('Failed to generate combined PDF.', 'error')
  } finally {
    printingBulk.value = false
  }
}

async function bulkExportExcel() {
  if (selectedIds.value.length === 0) return
  exportingBulk.value = true
  try {
    const response = await getBulkInvoiceExcel({ ids: selectedIds.value },
      { responseType: 'blob' },
    )
    const blobUrl = window.URL.createObjectURL(response.data)
    const link = document.createElement('a')
    link.href = blobUrl
    const today = new Date().toISOString().slice(0, 10).replace(/-/g, '')
    link.download = `invoices-export-${today}.xlsx`
    document.body.appendChild(link)
    link.click()
    link.remove()
    window.URL.revokeObjectURL(blobUrl)
  } catch {
    notify('Failed to export Excel.', 'error')
  } finally {
    exportingBulk.value = false
  }
}

const filters = ref(emptyInvoiceFilters())
const sort = ref('')
const filteredInvoices = computed(() =>
  filterInvoices(sortInvoices(invoices.value, sort.value), filters.value))

const {
  paginated: paginatedInvoices,
  currentPage,
  pageStart,
  pageEnd,
  goToPage,
} = usePagination(filteredInvoices)

async function fetchData() {
  try {
    invoices.value = (await listInvoices()).data
  } catch {
    loadFailed.value = true
  } finally {
    loading.value = false
  }
}

onMounted(fetchData)
</script>
