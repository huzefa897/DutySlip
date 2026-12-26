import { beforeEach, describe, expect, it, vi } from 'vitest'
import api from '../src/shared/api/client'
import DutySlipPrint from '../src/features/duty-slips/pages/DutySlipPrint.vue'
import DutySlipView from '../src/features/duty-slips/pages/DutySlipView.vue'
import InvoiceDetail from '../src/features/invoices/pages/InvoiceDetail.vue'
import { invoice, mountAt, slip } from './helpers'

vi.mock('../src/shared/api/client', () => ({ default: { get: vi.fn() } }))

const then = { name: 'Old Biz', address: 'Old Street', currency: 'INR' }
const now = { name: 'New Biz', address: 'New Street', currency: 'USD' }
const stored = slip(1, { business_details: then })

beforeEach(() => {
  api.get.mockImplementation(async url => ({
    data: {
      '/settings/': now,
      '/duty-slips/1/': stored,
      '/duty-slips/?ids=1': [stored],
      '/duty-slips/': [],
      '/invoices/4/': {
        ...invoice, company_name: 'Acme', status: 'draft', payment_status: 'unpaid',
        business_details: then, duty_slips: [slip(1)],
      },
    }[url],
  }))
})

const shows = text => {
  expect(text).toContain('Old Street')
  expect(text).not.toContain('New Street')
  expect(text).toContain('₹100.00')
}

describe('documents show the details they were created with', () => {
  it('duty slip', async () => {
    const { wrapper } = await mountAt(DutySlipView, '/duty-slips/1')

    shows(wrapper.text())
  })

  it('printed duty slips', async () => {
    const { wrapper } = await mountAt(DutySlipPrint, '/duty-slips/print?ids=1')

    shows(wrapper.text())
  })

  it('invoice', async () => {
    const { wrapper } = await mountAt(InvoiceDetail, '/invoices/4')

    shows(wrapper.find('.invoice-sheet').text())
  })
})
