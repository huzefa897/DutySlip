import { reactive } from 'vue'
import { dutySlipUrl, listDutySlips, deleteDutySlip } from '../api'
import { assignDutySlips, invoiceEditSlipUrl, getInvoiceEdit } from '../../invoices/api'

// Duty slips from one place: all of them, or one invoice's through its edit endpoint
export function useDutySlips(invoiceId = null) {
  const source = reactive({
    invoiceId,
    invoice: null,
    slips: [],
    loading: true,
    loadFailed: false,
    load,
    remove,
    assign,
    saveUrl: slip => (invoiceId ? invoiceEditSlipUrl(invoiceId, slip.id) : null),
  })

  async function loadInvoiceSlips() {
    const { data } = await getInvoiceEdit(invoiceId)
    source.invoice = data.invoice
    source.slips = data.duty_slips
  }

  async function loadAllSlips() {
    source.slips = (await listDutySlips()).data
  }

  async function load() {
    try {
      await (invoiceId ? loadInvoiceSlips() : loadAllSlips())
      source.loadFailed = false
    } catch {
      source.loadFailed = true
    } finally {
      source.loading = false
    }
  }

  // Resolves to whether the slip was deleted
  // Resolves to why the server refused, or null once the slip is gone
  async function remove(id) {
    try {
      await deleteDutySlip(invoiceId ? invoiceEditSlipUrl(invoiceId, id) : dutySlipUrl(id))
    } catch (error) {
      return error.response?.data?.error || 'Failed to delete duty slip.'
    }
    await load()
    return null
  }

  // Resolves to why the server refused, or null once the slip has moved
  async function assign(slipId, targetInvoiceId) {
    try {
      await assignDutySlips(targetInvoiceId, { duty_slip_ids: [slipId] })
    } catch (error) {
      return error.response?.data?.error || 'Failed to assign the duty slip.'
    }
    await load()
    return null
  }

  return source
}
