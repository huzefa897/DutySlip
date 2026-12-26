// The year comes from the invoice's creation date, so the number never changes
export function formatSlipId(id, createdAt) {
  const year = new Date(createdAt || Date.now()).getUTCFullYear()
  const padded = String(id).padStart(3, '0')
  return `786-110-${year}${padded}`
}