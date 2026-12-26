// Parts shared by the searchable lists

export const matchesSearch = (values, search) =>
  !search.trim() || values.join('\n').toLowerCase().includes(search.trim().toLowerCase())

// Dates are stored as 2026-04-01 and read as 01/04/2026; either can be searched
export const dateForms = (date = '') => [date, date.split('-').reverse().join('/')]

export const inDateRange = (date, from, to) => (!from || date >= from) && (!to || date <= to)

export const byText = field => (a, b) => String(a[field]).localeCompare(String(b[field]))

// '' keeps the order the rows were loaded in
export const sortRows = (rows, orders, order) =>
  order ? [...rows].sort(orders[order].compare) : rows
