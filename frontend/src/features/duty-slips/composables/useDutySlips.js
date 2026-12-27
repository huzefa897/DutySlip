import { reactive } from 'vue'
import { listCompanies } from '../../companies/api'
import { dutySlipUrl, listDutySlips, deleteDutySlip } from '../api'
import { listCars } from '../../fleet/api'
import { invoiceEditSlipUrl, getInvoiceEdit } from '../../invoices/api'

// Duty slips from one place: all of them, or one invoice's through its edit endpoint
export function useDutySlips(invoiceId = null) {
  const source = reactive({
    invoiceId,
    invoice: null,
    slips: [],
    cars: [],
    companies: [],
    loading: true,
    loadFailed: false,
    load,
    remove,
    saveUrl: slip => (invoiceId ? invoiceEditSlipUrl(invoiceId, slip.id) : null),
  })

  async function loadInvoiceSlips() {
    const { data } = await getInvoiceEdit(invoiceId)
    source.invoice = data.invoice
    source.slips = data.duty_slips
    source.cars = [...new Map(data.duty_slips.map(s => [s.car, { id: s.car, name: s.car_name }])).values()]
  }

  async function loadAllSlips() {
    const [slips, cars, companies] = await Promise.all([
      listDutySlips(),
      listCars(),
      listCompanies(),
    ])
    source.slips = slips.data
    source.cars = cars.data
    source.companies = companies.data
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
  async function remove(id) {
    try {
      await deleteDutySlip(invoiceId ? invoiceEditSlipUrl(invoiceId, id) : dutySlipUrl(id))
    } catch {
      return false
    }
    await load()
    return true
  }

  return source
}
