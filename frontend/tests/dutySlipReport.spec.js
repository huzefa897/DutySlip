import { describe, expect, it } from 'vitest'
import { buildDutySlipReport } from '../src/features/duty-slips/dutySlipReport'
import { slip } from './helpers'

describe('duty slip report', () => {
  const html = buildDutySlipReport({
    dutySlips: [slip(1, { guest_name: '<b>Ann</b>' })],
    total: '100.00', currency: '$', title: 'Duty Slips Report', date: 'today', filters: '',
  })

  it('escapes what users typed', () => {
    expect(html).toContain('&lt;b&gt;Ann&lt;/b&gt;')
    expect(html).not.toContain('<b>Ann</b>')
  })

  it('shows the title and total', () => {
    expect(html).toContain('<title>Duty Slips Report</title>')
    expect(html).toContain('$100.00')
  })
})
