import { onMounted, onUnmounted } from 'vue'

// Page setup for printing duty slips and invoices, applied only while such a page is open
const css = `
@page { size: A4 portrait; margin: 8mm; }

@media print {
  html, body, #app, .app-shell { min-height: 0 !important; margin: 0; padding: 0 !important; }
  .app-main { width: auto !important; margin: 0 !important; padding: 0 !important; }
  .app-route-view, .app-route-view * { animation: none !important; will-change: auto !important; }
  .app-route-view .page:not(.no-print) { display: block !important; max-width: none; }
}
`

export function useSlipPrintPage() {
  const style = document.createElement('style')
  style.textContent = css
  onMounted(() => document.head.appendChild(style))
  onUnmounted(() => style.remove())
}
