<template>
  <div
    class="page"
    :class="{ 'page--selection-active': selectionMode }"
  >
    <section class="section-card">
      <div class="filters-grid">
        <input
          v-model="filters.guest_name"
          type="text"
          placeholder="Search guest name..."
          class="input"
        >
        <select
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
        <select
          v-model="filters.status"
          class="input"
        >
          <option value="">
            All Statuses
          </option>
          <option value="draft">
            Draft
          </option>
          <option value="finalised">
            Finalised
          </option>
        </select>
        <select
          v-model="filters.payment_status"
          class="input"
        >
          <option value="">
            All Payments
          </option>
          <option value="unpaid">
            Pending
          </option>
          <option value="paid">
            Paid
          </option>
        </select>
      </div>

      <div class="filter-summary">
        <p class="filter-count">
          Showing {{ filteredInvoices.length }} of {{ invoices.length }} invoices
        </p>
        <div class="quick-actions-row">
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
      v-if="loading"
      :height="96"
    />
    <p
      v-else-if="filteredInvoices.length === 0"
      class="empty-text"
    >
      No invoices match your filters.
    </p>

    <section
      v-else
      class="card-list"
    >
      <div
        v-for="invoice in paginatedInvoices"
        :key="invoice.id"
        class="slip-card"
        :class="{ 'slip-card--selected': isSelected(invoice.id) }"
      >
        <div
          class="slip-card__body"
          @click="router.push(`/invoices/${invoice.id}`)"
        >
          <div class="slip-left">
            <label
              class="entry-select"
              @click.stop
            >
              <input
                v-model="selectedIds"
                type="checkbox"
                class="sr-only"
                :value="invoice.id"
                :aria-label="`Select invoice ${formatSlipId(invoice.id, invoice.created_at)}`"
              >
              <span
                class="slip-checkbox"
                :class="{ 'slip-checkbox--checked': isSelected(invoice.id) }"
              />
            </label>
            <div class="slip-left__text">
              <p class="slip-id">
                INV-{{ formatSlipId(invoice.id, invoice.created_at) }}
              </p>
              <p class="slip-guest">
                {{ invoice.guest_name }}
              </p>
              <div class="slip-meta-row">
                <p class="slip-meta">
                  {{ invoice.company_name }} · {{ invoice.created_at?.slice(0, 10) }}
                </p>
                <StatusBadge :status="invoice.status" />
                <PaymentStatusBadge :status="invoice.payment_status" />
                <span
                  v-if="invoice.duty_type === 'outstation'"
                  class="outstation-badge"
                >Outstation</span>
              </div>
            </div>
          </div>
          <div class="slip-totals">
            <p class="slip-amount">
              {{ currencySymbol }}{{ invoice.total }}
            </p>
            <p class="slip-entries">
              {{ invoice.duty_slips?.length ?? 0 }} line items
            </p>
          </div>
        </div>
        <RowActionMenu
          :show-print="true"
          @edit="router.push(`/invoices/${invoice.id}`)"
          @delete="deleteInvoice(invoice)"
          @print="downloadInvoicePdf(invoice)"
        />
      </div>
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

    <PaginationBar
      :page="currentPage"
      :total="filteredInvoices.length"
      :page-start="pageStart"
      :page-end="pageEnd"
      @update:page="goToPage"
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
</template>

<script setup>
import SkeletonList from '../../../shared/components/SkeletonList.vue'
import PaginationBar from '../../../shared/components/PaginationBar.vue'
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { listCompanies } from '../../companies/api'
import { listInvoices, deleteInvoice as deleteInvoiceRequest, getInvoicePdf, getBulkInvoicePdf, getBulkInvoiceExcel } from '../api'
import { currencySymbol } from '../../../shared/stores/currency'
import { formatSlipId } from '../../../shared/utils/formatId'
import StatusBadge from '../components/StatusBadge.vue'
import PaymentStatusBadge from '../components/PaymentStatusBadge.vue'
import { usePagination } from '../../../shared/composables/usePagination'
import { useConfirm } from '../../../shared/composables/useConfirm'
import { notify } from '../../../shared/stores/notification'
import ConfirmDialog from '../../../shared/components/ConfirmDialog.vue'
import RowActionMenu from '../../../shared/components/RowActionMenu.vue'

const router = useRouter()

const { visible: confirmVisible, title: confirmTitle, message: confirmMessage,
        confirmLabel, destructive, ask, onConfirm, onCancel } = useConfirm()

async function deleteInvoice(invoice) {
  const ok = await ask({
    title: `Delete "${invoice.guest_name}"`,
    message: `This will permanently delete invoice ${formatSlipId(invoice.id, invoice.created_at)} and unassign all its duty slips. This cannot be undone.`,
    confirmLabel: 'Delete',
  })
  if (!ok) return
  try {
    await deleteInvoiceRequest(invoice.id)
    invoices.value = invoices.value.filter(s => s.id !== invoice.id)
    selectedIds.value = selectedIds.value.filter(id => id !== invoice.id)
    notify(`Invoice ${formatSlipId(invoice.id, invoice.created_at)} deleted.`)
  } catch {
    notify('Failed to delete invoice.', 'error')
  }
}

async function downloadInvoicePdf(invoice) {
  try {
    const response = await getInvoicePdf(invoice.id, { responseType: 'blob' })
    const blobUrl = window.URL.createObjectURL(response.data)
    const link = document.createElement('a')
    link.href = blobUrl
    link.download = `invoice-${formatSlipId(invoice.id, invoice.created_at)}.pdf`
    document.body.appendChild(link)
    link.click()
    link.remove()
    window.URL.revokeObjectURL(blobUrl)
  } catch {
    notify('Failed to download PDF.', 'error')
  }
}

const invoices      = ref([])
const companies     = ref([])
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

const filters = ref({ guest_name: '', company: '', status: '', payment_status: '' })

const isFiltered = computed(() => Object.values(filters.value).some(v => v !== ''))

const filteredInvoices = computed(() =>
  invoices.value.filter(s => {
    if (filters.value.guest_name &&
        !s.guest_name.toLowerCase().includes(filters.value.guest_name.toLowerCase())) return false
    if (filters.value.company && s.company !== filters.value.company) return false
    if (filters.value.status && s.status !== filters.value.status) return false
    if (filters.value.payment_status &&
        s.payment_status !== filters.value.payment_status) return false
    return true
  })
)

function clearFilters() {
  filters.value = { guest_name: '', company: '', status: '', payment_status: '' }
}

const {
  paginated: paginatedInvoices,
  currentPage,
  pageStart,
  pageEnd,
  goToPage,
} = usePagination(filteredInvoices)

async function fetchData() {
  try {
    const [invoicesRes, companiesRes] = await Promise.all([
      listInvoices(),
      listCompanies(),
    ])
    invoices.value  = invoicesRes.data
    companies.value = companiesRes.data
  } finally {
    loading.value = false
  }
}

onMounted(fetchData)
</script>
