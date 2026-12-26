// jsdom can't lay a page out. These check that each table carries what its
// narrow-screen card layout needs: a label on every value.
import { beforeEach, describe, expect, it, vi } from 'vitest'
import api from '../src/shared/api/client'
import Cars from '../src/features/fleet/pages/Cars.vue'
import InvoiceDetail from '../src/features/invoices/pages/InvoiceDetail.vue'
import { invoice, mountAt, slip } from './helpers'

vi.mock('../src/shared/api/client', () => ({ default: { get: vi.fn() } }))

beforeEach(() => {
  api.get.mockImplementation(async url => ({
    data: {
      '/cars/': [{ id: 3, name: 'Camry', base_rate: '1', extra_km_rate: '1', extra_hr_rate: '1', outstation_rate: '1' }],
      '/invoices/4/': { ...invoice, company_name: 'Acme', status: 'draft', payment_status: 'unpaid', duty_slips: [slip(1)] },
      '/duty-slips/': [],
      '/settings/': {},
    }[url],
  }))
})

const labels = cells => cells.map(cell => cell.attributes('data-label'))

describe('small screens', () => {
  it('turns the cars table into labelled cards', async () => {
    const { wrapper } = await mountAt(Cars, '/cars')

    expect(wrapper.find('table.data-table').classes()).toContain('data-table--stacks')
    expect(labels(wrapper.findAll('tbody td:not(.data-table__actions)')))
      .toEqual(['Name', 'Base Rate', 'Extra KM Rate', 'Extra Hr Rate', 'Outstation Rate'])
  })

  it('labels every value on the invoice document', async () => {
    const { wrapper } = await mountAt(InvoiceDetail, '/invoices/4')
    const sheet = wrapper.find('.invoice-sheet__table')

    expect(labels(sheet.findAll('tbody td')))
      .toEqual(sheet.findAll('thead th').map(th => th.text()))
    expect(sheet.find('tfoot td[data-label="Total"]').exists()).toBe(true)
  })
})
