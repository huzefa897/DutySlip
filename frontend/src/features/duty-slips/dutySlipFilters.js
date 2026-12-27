import { byText, dateForms, inDateRange, matchesSearch, sortRows } from '../../shared/utils/listFilters'

export const emptyFilters = () => ({
  search: '',
  // Which badge is picked: '' searches everything
  scope: '',
  duty_type: '',
  invoice: '',
  date_from: '',
  date_to: '',
})

// What the search looks at for each badge
const searchable = {
  car: slip => [slip.car_name],
  company: slip => [slip.company_name],
  guest: slip => [slip.guest_name],
}
const everything = slip => [slip.guest_name, slip.company_name, slip.car_name, ...dateForms(slip.date)]

export function filterDutySlips(dutySlips, filters) {
  const fields = searchable[filters.scope] || everything

  return dutySlips.filter(slip =>
    matchesSearch(fields(slip), filters.search) &&
    (!filters.duty_type || slip.duty_type === filters.duty_type) &&
    (!filters.invoice || Boolean(slip.invoice) === (filters.invoice === 'assigned')) &&
    inDateRange(slip.date, filters.date_from, filters.date_to))
}

export const sortOrders = {
  newest: { label: 'Newest first', compare: (a, b) => b.date.localeCompare(a.date) },
  oldest: { label: 'Oldest first', compare: (a, b) => a.date.localeCompare(b.date) },
  amount_high: { label: 'Amount, high to low', compare: (a, b) => b.amount - a.amount },
  amount_low: { label: 'Amount, low to high', compare: (a, b) => a.amount - b.amount },
  company: { label: 'Company A-Z', compare: byText('company_name') },
  guest: { label: 'Guest A-Z', compare: byText('guest_name') },
}

export const sortDutySlips = (dutySlips, order) => sortRows(dutySlips, sortOrders, order)
