// Offline, saving data, or too slow to fetch large extras unasked. Browsers
// without this information are treated as fast.
export function isSlowConnection() {
  const connection = navigator.connection
  return navigator.onLine === false
    || !!connection?.saveData
    || ['slow-2g', '2g', '3g'].includes(connection?.effectiveType)
}
