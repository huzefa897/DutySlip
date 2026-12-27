// The address downloads are built on. Only a path on this site or an http(s)
// address may reach a link: never javascript:, data: or a "//other.host" one.
const SAFE = /^(https?:\/\/|\/(?![/\\]))/i
const setting = import.meta.env.VITE_API_URL || '/api'

// A trailing slash would give "api//invoices", which the server does not match
export const downloadBase = (SAFE.test(setting) ? setting : '/api').replace(/\/+$/, '')
