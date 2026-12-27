import { byText, dateForms, inDateRange, matchesSearch, sortRows } from '../../shared/utils/listFilters'

export const emptyInvoiceFilters = () => ({
  search: '',
  scope: '',
  status: '',
  payment_status: '',
  duty_type: '',
  date_from: '',
  date_to: '',
})

export const invoiceNumber = invoice => invoice.number

const day = invoice => invoice.created_at?.slice(0, 10) || ''

const searchable = {
  company: invoice => [invoice.company_name],
  guest: invoice => [invoice.guest_name],
  number: invoice => [invoiceNumber(invoice)],
}
const everything = invoice =>
  [invoice.company_name, invoice.guest_name, invoiceNumber(invoice), ...dateForms(day(invoice))]

export function filterInvoices(invoices, filters) {
  const fields = searchable[filters.scope] || everything

  return invoices.filter(invoice =>
    matchesSearch(fields(invoice), filters.search) &&
    (!filters.status || invoice.status === filters.status) &&
    (!filters.payment_status || invoice.payment_status === filters.payment_status) &&
    (!filters.duty_type || invoice.duty_type === filters.duty_type) &&
    inDateRange(day(invoice), filters.date_from, filters.date_to))
}

export const invoiceSortOrders = {
  newest: { label: 'Newest first', compare: (a, b) => day(b).localeCompare(day(a)) },
  oldest: { label: 'Oldest first', compare: (a, b) => day(a).localeCompare(day(b)) },
  total_high: { label: 'Total, high to low', compare: (a, b) => b.total - a.total },
  total_low: { label: 'Total, low to high', compare: (a, b) => a.total - b.total },
  company: { label: 'Company A-Z', compare: byText('company_name') },
  guest: { label: 'Guest A-Z', compare: byText('guest_name') },
}

export const sortInvoices = (invoices, order) => sortRows(invoices, invoiceSortOrders, order)
