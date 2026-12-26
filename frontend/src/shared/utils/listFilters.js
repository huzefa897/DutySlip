// Parts shared by the searchable lists
import { formatDate } from './date'

export const matchesSearch = (values, search) =>
  !search.trim() || values.join('\n').toLowerCase().includes(search.trim().toLowerCase())

// Stored as 2026-04-01, read as 01/04/2026; a search may use any of these
export const dateForms = (date = '') => {
  const shown = formatDate(date)
  return [date, shown, shown.replaceAll('/', '')]
}

export const inDateRange = (date, from, to) => (!from || date >= from) && (!to || date <= to)

export const byText = field => (a, b) => String(a[field]).localeCompare(String(b[field]))

// '' keeps the order the rows were loaded in
export const sortRows = (rows, orders, order) =>
  order ? [...rows].sort(orders[order].compare) : rows
