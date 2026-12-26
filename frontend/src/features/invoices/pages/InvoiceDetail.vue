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
        v-if="invoice.duty_slips?.length"
        class="no-print"
        :duty-slips="invoice.duty_slips"
        :business="bizSettings || {}"
      />

      <section
        v-if="unassigned.length > 0"
        class="section-card no-print"
      >
        <div class="flex items-center justify-between mb-3">
          <h2 class="section-label">
            Unassigned Duty Slips for {{ invoice.guest_name }}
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
          Only {{ invoice.duty_type }} duty slips are shown here so this invoice stays type-specific.
        </p>
        <div class="selection-list">
          <label
            v-for="dutySlip in paginatedUnassigned"
            :key="dutySlip.id"
            class="selection-item"
          >
            <input
              v-model="selected"
              type="checkbox"
              :value="dutySlip.id"
              class="accent-[var(--ink)]"
            >
            <span class="data-table__muted">
              {{ dutySlip.date }} · {{ dutySlip.car_name }} · {{ currencySymbol }}{{ dutySlip.amount }}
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
  <DutySlipFormModal
    v-if="showModal"
    :guest-name="invoice?.guest_name"
    :company-id="invoice?.company"
    :invoice-id="invoice?.id"
    :locked-duty-type="invoice?.duty_type"
    @close="showModal = false"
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
</template>

<script setup>
import ActionBar from '../../../shared/components/ActionBar.vue'
import ExportMenu from '../components/ExportMenu.vue'
import SkeletonList from '../../../shared/components/SkeletonList.vue'
import PaginationBar from '../../../shared/components/PaginationBar.vue'
import { usePagination } from '../../../shared/composables/usePagination'
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { listDutySlips } from '../../duty-slips/api'
import { invoiceFileUrl, getInvoice, deleteInvoice as deleteInvoiceRequest, setInvoiceStatus, setPaymentStatus, assignDutySlips } from '../api'
import { getSettings } from '../../settings/api'
import DutySlipFormModal from '../../duty-slips/components/DutySlipFormModal.vue'
import InvoiceItemsList from '../components/InvoiceItemsList.vue'
import InvoiceSheet from '../components/InvoiceSheet.vue'
import { useSlipPrintPage } from '../../duty-slips/composables/useSlipPrintPage'
import { notify } from '../../../shared/stores/notification'
import { currencySymbol } from '../../../shared/stores/currency'
import { formatSlipId } from '../../../shared/utils/formatId'
import { useRouter } from 'vue-router'
import { useConfirm } from '../../../shared/composables/useConfirm'
import ConfirmDialog from '../../../shared/components/ConfirmDialog.vue'

useSlipPrintPage()
const router = useRouter()

const { visible: confirmVisible, title: confirmTitle, message: confirmMessage,
  confirmLabel, destructive, ask, onConfirm, onCancel } = useConfirm()

async function deleteInvoice() {
  const ok = await ask({
    title: `Delete "${invoice.value.guest_name}"`,
    message: `This will permanently delete invoice ${formatSlipId(invoice.value.id, invoice.value.created_at)} and unassign all its duty slips. This cannot be undone.`,
    confirmLabel: 'Delete',
  })
  if (!ok) return

  try {
    await deleteInvoiceRequest(route.params.id)
    notify('Invoice deleted.')
    router.push('/invoices')
  } catch {
    notify('Failed to delete invoice.', 'error')
  }
}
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

function formatTotalHrs(dutySlip) {
  if (!dutySlip.start_time || !dutySlip.end_time) return '—'

  const [startHours, startMinutes = '0', startSeconds = '0'] = String(dutySlip.start_time).split(':')
  const [endHours, endMinutes = '0', endSeconds = '0'] = String(dutySlip.end_time).split(':')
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
    const response = await fetch(invoiceFileUrl(invoice.value.id, 'pdf'))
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
    const response = await fetch(invoiceFileUrl(invoice.value.id, 'excel'))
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
  await setInvoiceStatus(route.params.id, { status: newStatus })
  await fetchInvoice()
  notify(`Status updated to ${newStatus}.`)
}
async function updatePaymentStatus(newStatus) {
  await setPaymentStatus(route.params.id, {
    payment_status: newStatus,
  })
  await fetchInvoice()
  notify(`Payment status updated to ${newStatus}.`)
}
async function fetchInvoice() {
  const res = await getInvoice(route.params.id)
  invoice.value = res.data
}

async function fetchUnassigned() {
  const res = await listDutySlips()
  unassigned.value = res.data.filter(
    t => !t.invoice && t.company === invoice.value.company && t.guest_name === invoice.value.guest_name && t.duty_type === invoice.value.duty_type
  )
}

async function bulkAssign() {
  if (selected.value.length === 0) return
  try {
    await assignDutySlips(route.params.id, {
      duty_slip_ids: selected.value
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

async function onDutySlipSaved() {
  await fetchInvoice()
  await fetchUnassigned()
  notify('Duty Slip saved.')
}

onMounted(async () => {
  await fetchInvoice()
  await fetchUnassigned()
  const bizRes = await getSettings()
  bizSettings.value = bizRes.data
})
</script>
