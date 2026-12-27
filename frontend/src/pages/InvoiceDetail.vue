<template>
  <div
    v-if="invoice"
    class="page"
  >
    <div class="page">
      <div class="page-header no-print">
        <div class="page-header__content">
          <div class="slip-meta-row">
            <select
              :value="invoice.status"
              class="field-control !w-auto px-3 py-2 text-xs"
              aria-label="Invoice status"
              @change="updateStatus($event.target.value)"
            >
              <option value="draft">
                Draft
              </option>
              <option value="finalised">
                Finalised
              </option>
            </select>
            <select
              :value="invoice.payment_status"
              class="field-control !w-auto px-3 py-2 text-xs"
              aria-label="Payment status"
              @change="updatePaymentStatus($event.target.value)"
            >
              <option value="unpaid">
                Unpaid
              </option>
              <option value="paid">
                Paid
              </option>
            </select>
          </div>
        </div>
      </div>

      <ActionBar docked>
        <!-- Delete sits apart from the other buttons so it isn't clicked by mistake -->
        <button
          class="btn-danger mr-auto"
          @click="deleteInvoice"
        >
          Delete
        </button>
        <router-link
          :to="`/invoices/${route.params.id}/edit`"
          class="btn-secondary"
        >
          Edit
        </router-link>
        <button
          v-if="invoice.payment_status !== 'paid'"
          class="btn-primary"
          @click="updatePaymentStatus('paid')"
        >
          Mark Paid
        </button>
        <button
          type="button"
          class="btn-secondary"
          @click="showModal = true"
        >
          + Add Duty Slip
        </button>
        <ExportMenu
          :busy="downloadingPdf || downloadingExcel"
          @print="printInvoice"
          @pdf="downloadInvoicePdf"
          @excel="downloadInvoiceExcel"
        />
      </ActionBar>

      <InvoiceSheet
        :invoice="invoice"
        :business="bizSettings || {}"
        :format-total-hrs="formatTotalHrs"
      />

      <InvoiceItemsList
        v-if="invoice.trips?.length"
        class="no-print"
        :trips="invoice.trips"
        :business="bizSettings || {}"
      />

      <section
        v-if="unassigned.length > 0"
        class="section-card no-print"
      >
        <div class="flex items-center justify-between mb-3">
          <h2 class="section-label">
            Unassigned Duty Slips for {{ invoice.party_name }}
          </h2>
          <button
            :disabled="selected.length === 0"
            class="btn-secondary"
            @click="bulkAssign"
          >
            Assign Selected ({{ selected.length }})
          </button>
        </div>
        <p class="upload-hint mb-3">
          Only {{ invoice.invoice_type }} duty slips are shown here so this invoice stays type-specific.
        </p>
        <div class="selection-list">
          <label
            v-for="trip in paginatedUnassigned"
            :key="trip.id"
            class="selection-item"
          >
            <input
              v-model="selected"
              type="checkbox"
              :value="trip.id"
              class="accent-[var(--ink)]"
            >
            <span class="data-table__muted">
              {{ trip.date }} · {{ trip.car_name }} · {{ currencySymbol }}{{ trip.row_total }}
            </span>
          </label>
        </div>
        <PaginationBar
          :page="currentPage"
          :total="unassigned.length"
          :page-start="pageStart"
          :page-end="pageEnd"
          @update:page="goToPage"
        />
      </section>
    </div>
  </div>

  <div
    v-else
    class="page"
  >
    <SkeletonList
      :height="96"
      :rows="4"
    />
  </div>

  <!-- Modal -->
  <TripFormModal
    v-if="showModal"
    :party-name="invoice?.party_name"
    :company-id="invoice?.company"
    :invoice-id="invoice?.id"
    :locked-trip-type="invoice?.invoice_type"
    @close="showModal = false"
    @saved="onTripSaved"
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
</template>

<script setup>
import ActionBar from '../components/ActionBar.vue'
import ExportMenu from '../components/ExportMenu.vue'
import SkeletonList from '../components/SkeletonList.vue'
import PaginationBar from '../components/PaginationBar.vue'
import { usePagination } from '../composables/usePagination'
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import api from '../api'
import TripFormModal from '../components/TripFormModal.vue'
import InvoiceItemsList from '../components/InvoiceItemsList.vue'
import InvoiceSheet from '../components/InvoiceSheet.vue'
import { useSlipPrintPage } from '../composables/useSlipPrintPage'
import { notify } from '../store/notification'
import { currencySymbol } from '../store/currency'
import { formatSlipId } from '../utils/formatId'
import { useRouter } from 'vue-router'
import { useConfirm } from '../composables/useConfirm'
import ConfirmDialog from '../components/ConfirmDialog.vue'

useSlipPrintPage()
const router = useRouter()

const { visible: confirmVisible, title: confirmTitle, message: confirmMessage,
  confirmLabel, destructive, ask, onConfirm, onCancel } = useConfirm()

async function deleteInvoice() {
  const ok = await ask({
    title: `Delete "${invoice.value.party_name}"`,
    message: `This will permanently delete invoice ${formatSlipId(invoice.value.id, invoice.value.created_at)} and unassign all its trips. This cannot be undone.`,
    confirmLabel: 'Delete',
  })
  if (!ok) return

  try {
    await api.delete(`/invoices/${route.params.id}/`)
    notify('Invoice deleted.')
    router.push('/invoices')
  } catch {
    notify('Failed to delete invoice.', 'error')
  }
}
const apiUrl = import.meta.env.VITE_API_URL || '/api'
const route = useRoute()
const invoice = ref(null)
const unassigned = ref([])

const {
  paginated: paginatedUnassigned,
  currentPage,
  pageStart,
  pageEnd,
  goToPage,
} = usePagination(unassigned)
const selected = ref([])
const showModal = ref(false)
const bizSettings = ref(null)
const downloadingPdf = ref(false)
const downloadingExcel = ref(false)

function formatTotalHrs(trip) {
  if (!trip.start_time || !trip.end_time) return '—'

  const [startHours, startMinutes = '0', startSeconds = '0'] = String(trip.start_time).split(':')
  const [endHours, endMinutes = '0', endSeconds = '0'] = String(trip.end_time).split(':')
  const start = new Date(0, 0, 0, Number(startHours), Number(startMinutes), Number(startSeconds))
  const end = new Date(0, 0, 0, Number(endHours), Number(endMinutes), Number(endSeconds))
  if (end < start) end.setDate(end.getDate() + 1)
  const totalHours = (end - start) / 36e5
  return Number.isInteger(totalHours) ? String(totalHours) : totalHours.toFixed(2)
}

function printInvoice() {
  window.print()
}

async function downloadInvoicePdf() {
  downloadingPdf.value = true
  try {
    const response = await fetch(`${apiUrl}/invoices/${invoice.value.id}/pdf/`)
    if (!response.ok) throw new Error('Failed to download PDF')
    const blob = await response.blob()
    const blobUrl = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = blobUrl
    link.download = `invoice-${formatSlipId(invoice.value.id, invoice.value.created_at)}.pdf`
    document.body.appendChild(link)
    link.click()
    link.remove()
    window.URL.revokeObjectURL(blobUrl)
  } catch {
    notify('Failed to download PDF.', 'error')
  } finally {
    downloadingPdf.value = false
  }
}
async function downloadInvoiceExcel() {
  downloadingExcel.value = true
  try {
    const response = await fetch(`${apiUrl}/invoices/${invoice.value.id}/excel/`)
    if (!response.ok) throw new Error('Failed to export Excel')
    const blob = await response.blob()
    const blobUrl = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = blobUrl
    link.download = `invoice-${formatSlipId(invoice.value.id, invoice.value.created_at)}.xlsx`
    document.body.appendChild(link)
    link.click()
    link.remove()
    window.URL.revokeObjectURL(blobUrl)
  } catch {
    notify('Failed to export Excel.', 'error')
  } finally {
    downloadingExcel.value = false
  }
}
async function updateStatus(newStatus) {
  await api.patch(`/invoices/${route.params.id}/status/`, { status: newStatus })
  await fetchInvoice()
  notify(`Status updated to ${newStatus}.`)
}
async function updatePaymentStatus(newStatus) {
  await api.patch(`/invoices/${route.params.id}/payment-status/`, {
    payment_status: newStatus,
  })
  await fetchInvoice()
  notify(`Payment status updated to ${newStatus}.`)
}
async function fetchInvoice() {
  const res = await api.get(`/invoices/${route.params.id}/`)
  invoice.value = res.data
}

async function fetchUnassigned() {
  const res = await api.get('/trips/')
  unassigned.value = res.data.filter(
    t => !t.invoice && t.company === invoice.value.company && t.party_name === invoice.value.party_name && t.trip_type === invoice.value.invoice_type
  )
}

async function bulkAssign() {
  if (selected.value.length === 0) return
  try {
    await api.post(`/invoices/${route.params.id}/assign/`, {
      trip_ids: selected.value
    })
  } catch (e) {
    notify(e.response?.data?.error || 'Failed to assign duty slips.', 'error')
    return
  }
  selected.value = []
  await fetchInvoice()
  await fetchUnassigned()
  notify('Duty Slips assigned.')
}

async function onTripSaved() {
  await fetchInvoice()
  await fetchUnassigned()
  notify('Duty Slip saved.')
}

onMounted(async () => {
  await fetchInvoice()
  await fetchUnassigned()
  const bizRes = await api.get('/settings/')
  bizSettings.value = bizRes.data
})
</script>
