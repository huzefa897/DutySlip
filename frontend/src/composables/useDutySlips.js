import { reactive } from 'vue'
import api from '../api'

// Duty slips from one place: all of them, or one invoice's through its edit endpoint
export function useDutySlips(invoiceId = null) {
  const invoiceUrl = `/invoices/${invoiceId}/edit/`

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
    saveUrl: slip => (invoiceId ? `${invoiceUrl}${slip.id}/` : null),
  })

  async function loadInvoiceSlips() {
    const { data } = await api.get(invoiceUrl)
    source.invoice = data.invoice
    source.slips = data.duty_slips
    source.cars = [...new Map(data.duty_slips.map(s => [s.car, { id: s.car, name: s.car_name }])).values()]
  }

  async function loadAllSlips() {
    const [slips, cars, companies] = await Promise.all([
      api.get('/trips/'),
      api.get('/cars/'),
      api.get('/companies/'),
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
      await api.delete(invoiceId ? `${invoiceUrl}${id}/` : `/trips/${id}/`)
    } catch {
      return false
    }
    await load()
    return true
  }

  return source
}
