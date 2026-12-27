// The address downloads are built on. A trailing slash in the setting would
// give "api//invoices", which the server does not match.
export const downloadBase = (import.meta.env.VITE_API_URL || '/api').replace(/\/+$/, '')
