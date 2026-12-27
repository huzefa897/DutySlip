import { describe, expect, it, vi } from 'vitest'
import { mount } from '@vue/test-utils'
import InvoiceSheet from '../src/features/invoices/components/InvoiceSheet.vue'
import DutySlipSheet from '../src/features/duty-slips/components/DutySlipSheet.vue'
import { buildDutySlipReport } from '../src/features/duty-slips/dutySlipReport'
import { invoice, slip } from './helpers'

vi.mock('../src/shared/api/client', () => ({ default: {} }))

const sheet = () => mount(InvoiceSheet, {
  props: {
    invoice: { ...invoice, company_name: 'Acme', guest_name: 'Ann', duty_slips: [slip(1)] },
    business: {},
    formatTotalHrs: () => '8.00',
  },
  global: { stubs: { RouterLink: true } },
})

describe('invoice sheet wording', () => {
  it('bills the company and names the guest separately', () => {
    const fields = sheet().findAll('.invoice-sheet__field').map(f => f.text())

    expect(fields).toContain('Billed ToAcme')
    expect(fields).toContain('GuestAnn')
  })

  it('uses the glossary column names', () => {
    const headings = sheet().findAll('th').map(th => th.text())

    expect(headings).toEqual(expect.arrayContaining(['Duty Type', 'Car', 'Driver Bhatta']))
    expect(sheet().find('tfoot').text()).not.toContain('Grand')
  })
})

describe('duty slip report wording', () => {
  it('uses the glossary column names', () => {
    const html = buildDutySlipReport({
      dutySlips: [slip(1)], total: '100.00', currency: '$', title: 'T', date: 'd', filters: '',
    })

    for (const name of ['Guest', 'Driver Bhatta', 'Amount']) expect(html).toContain(`<th>${name}</th>`)
    expect(html).not.toContain('GRAND')
  })
})

describe('duty slip sheet wording', () => {
  it('calls the charge Amount', () => {
    const text = mount(DutySlipSheet, { props: { dutySlip: slip(1), business: {} } }).text()

    expect(text).toContain('Amount')
    expect(text).not.toContain('Total Amount')
  })
})
