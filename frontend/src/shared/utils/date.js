// Dates are kept as 2026-06-27 and read and typed as 27/06/2026

// Takes a stored date, a timestamp or a Date (read in this computer's zone)
export function formatDate(value) {
  if (!value) return ''
  if (value instanceof Date) return value.toLocaleDateString('en-GB', { day: '2-digit', month: '2-digit', year: 'numeric' })
  const [year, month, day] = String(value).slice(0, 10).split('-')
  return `${day}/${month}/${year}`
}

// The stored form of 27062026, 27/06/2026 or 2026-06-27; else ''
export function parseDate(text) {
  const typed = String(text ?? '').trim()
  const stored = /^(\d{4})-(\d\d)-(\d\d)$/.exec(typed)
  const read = /^(\d\d)\/?(\d\d)\/?(\d{4})$/.exec(typed)
  if (!stored && !read) return ''
  const [year, month, day] = stored
    ? stored.slice(1)
    : [read[3], read[2], read[1]]
  // A day that doesn't exist, such as 31 February, would roll over
  const date = new Date(Date.UTC(year, month - 1, day))
  const real = date.getUTCMonth() === month - 1 && date.getUTCDate() === Number(day)
  return real ? `${year}-${month}-${day}` : ''
}
