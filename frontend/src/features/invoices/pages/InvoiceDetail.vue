<template>
  <div
    v-if="invoice"
    class="page"
  >
    <div class="page">
      <ActionBar docked>
        <!-- Delete and Edit sit apart, on the left -->
        <button
          type="button"
          class="btn-danger btn-danger--filled"
          @click="deleteInvoice"
        >
          Delete
        </button>
        <router-link
          :to="`/invoices/${route.params.id}/edit`"
          class="btn-secondary mr-auto"
        >
          Edit
        </router-link>

        <ExportMenu
          :busy="downloadingPdf || downloadingExcel"
          :has-duty-slips="Boolean(invoice.duty_slips?.length)"
          @zip="downloadInvoiceZip"
          @pdf="downloadInvoicePdf"
          @slips="printDutySlips"
          @excel="downloadInvoiceExcel"
          @print="printInvoice"
        />
        <span
          class="action-bar__divider"
          aria-hidden="true"
        />
        <button
          type="button"
          class="btn-secondary"
          @click="showModal = true"
        >
          + Add Duty Slip
        </button>
        <span
          class="action-bar__divider"
          aria-hidden="true"
        />
        <button
          type="button"
          class="btn-secondary"
          :disabled="saving"
          @click="changeStatus"
        >
          {{ invoice.status === 'finalised' ? 'Reopen' : 'Finalise' }}
        </button>
        <button
          type="button"
          class="btn-primary"
          :disabled="saving"
          @click="changePayment"
        >
          {{ invoice.payment_status === 'paid' ? 'Mark as Unpaid' : 'Mark as Paid' }}
        </button>
      </ActionBar>

      <InvoiceSheet
        :invoice="invoice"
        :business="invoice.business_details || bizSettings || {}"
        :format-total-hrs="totalHours"
      />

      <InvoiceItemsList
        v-if="invoice.duty_slips?.length"
        class="no-print"
        :duty-slips="invoice.duty_slips"
        :business="invoice.business_details || bizSettings || {}"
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
              {{ formatDate(dutySlip.date) }} · {{ dutySlip.car_name }} · {{ currencySymbol }}{{ dutySlip.amount }}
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
    v-else-if="loadFailed"
    class="page"
  >
    <p class="error">
      Could not load this invoice. Reload to try again.
    </p>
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
import { formatDate } from '../../../shared/utils/date'
import { totalHours } from '../../duty-slips/totalHours'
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
import { useRouter } from 'vue-router'
import { useConfirm } from '../../../shared/composables/useConfirm'
import ConfirmDialog from '../../../shared/components/ConfirmDialog.vue'

useSlipPrintPage()
const router = useRouter()

const fileName = number => number.replaceAll('/', '-')

const { visible: confirmVisible, title: confirmTitle, message: confirmMessage,
  confirmLabel, destructive, ask, onConfirm, onCancel } = useConfirm()

async function deleteInvoice() {
  const ok = await ask({
    title: `Delete "${invoice.value.guest_name}"`,
    message: `Delete invoice ${invoice.value.number}? Its duty slips become unassigned.`,
    confirmLabel: 'Delete',
  })
  if (!ok) return

  try {
    await deleteInvoiceRequest(route.params.id)
    notify('Invoice deleted.')
    router.push('/invoices')
  } catch (error) {
    notify(error.response?.data?.error || 'Failed to delete invoice.', 'error')
  }
}
const route = useRoute()
const invoice = ref(null)
const loadFailed = ref(false)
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
const saving = ref(false)

function printInvoice() {
  window.print()
}

function printDutySlips() {
  const ids = invoice.value.duty_slips.map(slip => slip.id).join(',')
  router.push({ path: '/duty-slips/print', query: { ids } })
}

// Fetches one of the invoice's files and hands it to the browser to save
async function download(kind, extension, label, busy) {
  busy.value = true
  try {
    const response = await fetch(invoiceFileUrl(invoice.value.id, kind))
    if (!response.ok) throw new Error(label)
    const blobUrl = window.URL.createObjectURL(await response.blob())
    const link = document.createElement('a')
    link.href = blobUrl
    link.download = `invoice-${fileName(invoice.value.number)}.${extension}`
    document.body.appendChild(link)
    link.click()
    link.remove()
    window.URL.revokeObjectURL(blobUrl)
  } catch {
    notify(`Failed to ${label}.`, 'error')
  } finally {
    busy.value = false
  }
}

const downloadInvoicePdf = () => download('pdf', 'pdf', 'download PDF', downloadingPdf)
const downloadInvoiceExcel = () => download('excel', 'xlsx', 'export Excel', downloadingExcel)
const downloadInvoiceZip = () => download('zip', 'zip', 'download ZIP', downloadingPdf)

// Every status change is confirmed first, and reports why if the server refuses
async function saveChange({ title, message, confirmLabel: label }, save) {
  const ok = await ask({ title, message, confirmLabel: label, destructive: false })
  if (!ok) return

  saving.value = true
  try {
    await save()
    await fetchInvoice()
    notify(`${title}: done.`)
  } catch (error) {
    notify(error.response?.data?.error || `${title} failed.`, 'error')
  } finally {
    saving.value = false
  }
}

function changeStatus() {
  const reopen = invoice.value.status === 'finalised'
  return saveChange(
    reopen
      ? { title: 'Reopen invoice', message: 'It goes back to draft, so duty slips can be changed again.', confirmLabel: 'Reopen' }
      : { title: 'Finalise invoice', message: 'Duty slips can no longer be added to or moved off it.', confirmLabel: 'Finalise' },
    () => setInvoiceStatus(route.params.id, { status: reopen ? 'draft' : 'finalised' }),
  )
}

function changePayment() {
  const unpaid = invoice.value.payment_status === 'paid'
  const label = unpaid ? 'Mark as Unpaid' : 'Mark as Paid'
  return saveChange(
    { title: label, message: `${label} for invoice ${invoice.value.number}?`, confirmLabel: label },
    () => setPaymentStatus(route.params.id, { payment_status: unpaid ? 'unpaid' : 'paid' }),
  )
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
  const ok = await ask({
    title: 'Assign duty slips',
    message: `Add ${selected.value.length} duty slip(s) to invoice ${invoice.value.number}?`,
    confirmLabel: 'Assign',
    destructive: false,
  })
  if (!ok) return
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
  try {
    await fetchInvoice()
    await fetchUnassigned()
    bizSettings.value = (await getSettings()).data
  } catch {
    loadFailed.value = true
  }
})
</script>
