import { formatSlipId } from '../../shared/utils/formatId'

export function formatDutyType(type) {
  return type === 'outstation' ? 'Outstation' : 'Regular'
}

function escapeHtml(value) {
  return String(value ?? '—')
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
    .replaceAll("'", '&#39;')
}

export function buildDutySlipReport({ dutySlips, total, currency, title, date, filters }) {
  const rows = dutySlips.map((dutySlip) => `
    <tr>
      <td>${escapeHtml(dutySlip.date)}</td>
      <td>${escapeHtml(formatDutyType(dutySlip.duty_type))}</td>
      <td>${escapeHtml(dutySlip.guest_name)}</td>
      <td>${escapeHtml(dutySlip.company_name)}</td>
      <td>${escapeHtml(dutySlip.car_name)}</td>
      <td>${escapeHtml(dutySlip.total_kms)}</td>
      <td>${escapeHtml(dutySlip.extra_hrs)}</td>
      <td>${escapeHtml(`${currency}${dutySlip.driver_bhatta}`)}</td>
      <td>${escapeHtml(`${currency}${dutySlip.parking}`)}</td>
      <td>${escapeHtml(dutySlip.invoice ? `INV-${formatSlipId(dutySlip.invoice, dutySlip.invoice_created_at)}` : 'Unassigned')}</td>
      <td>${escapeHtml(`${currency}${dutySlip.amount}`)}</td>
    </tr>
  `).join('')

  return `<!doctype html>
  <html>
    <head>
      <meta charset="utf-8">
      <title>${escapeHtml(title)}</title>
      <style>
        body {
          font-family: Arial, sans-serif;
          color: #111;
          margin: 0;
          padding: 32px;
          background: #fff;
        }
        .print-header {
          display: flex;
          align-items: flex-start;
          justify-content: space-between;
          border-bottom: 2px solid #111;
          padding-bottom: 14px;
          margin-bottom: 14px;
        }
        .print-header h1 {
          font-size: 24px;
          letter-spacing: 1px;
          margin: 0 0 4px;
          text-transform: uppercase;
        }
        .print-header p,
        .print-summary p,
        .print-filters {
          color: #555;
          font-size: 11px;
          margin: 0;
        }
        .print-summary { text-align: right; }
        .print-filters {
          border-bottom: 1px solid #ddd;
          margin-bottom: 14px;
          padding-bottom: 10px;
        }
        .print-table {
          border-collapse: collapse;
          font-size: 9px;
          width: 100%;
        }
        .print-table th {
          background: #111;
          color: #fff;
          font-weight: 600;
          padding: 7px 5px;
          text-align: left;
          white-space: nowrap;
        }
        .print-table td {
          border-bottom: 1px solid #ddd;
          padding: 6px 5px;
          white-space: nowrap;
        }
        .print-table tbody tr:nth-child(even) td {
          background: #f7f7f7;
        }
        .print-total-label,
        .print-total-value {
          border-top: 2px solid #111;
          font-weight: 700;
          padding-top: 9px;
        }
        .print-total-label {
          text-align: right;
        }
        @page {
          size: A4 landscape;
          margin: 14mm;
        }
      </style>
    </head>
    <body>
      <div class="print-header">
        <div>
          <h1>${escapeHtml(title)}</h1>
          <p>${escapeHtml(date)}</p>
        </div>
        <div class="print-summary">
          <p>${escapeHtml(`${dutySlips.length} duty slips`)}</p>
          <p>Total: ${escapeHtml(`${currency}${total}`)}</p>
        </div>
      </div>
      ${filters ? `<div class="print-filters">${escapeHtml(filters)}</div>` : ''}
      <table class="print-table">
        <thead>
          <tr>
            <th>Date</th>
            <th>Type</th>
            <th>Guest</th>
            <th>Company</th>
            <th>Car</th>
            <th>Total KMs</th>
            <th>Extra Hrs</th>
            <th>Driver Bhatta</th>
            <th>Parking</th>
            <th>Invoice</th>
            <th>Amount</th>
          </tr>
        </thead>
        <tbody>${rows}</tbody>
        <tfoot>
          <tr>
            <td colspan="10" class="print-total-label">TOTAL</td>
            <td class="print-total-value">${escapeHtml(`${currency}${total}`)}</td>
          </tr>
        </tfoot>
      </table>
    </body>
  </html>`
}
