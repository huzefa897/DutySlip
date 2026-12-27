import { flushPromises } from '@vue/test-utils'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import api from '../src/shared/api/client'
import InvoiceList from '../src/features/invoices/pages/InvoiceList.vue'
import { invoice, mountAt, slip } from './helpers'

vi.mock('../src/shared/api/client', () => ({ default: { get: vi.fn(), delete: vi.fn() } }))

const invoices = [
  { ...invoice, company_name: 'Acme', guest_name: 'Ann', status: 'draft', payment_status: 'unpaid', duty_slips: [slip(1)],
    status_log: { status: { user: '', at: '2026-04-30T10:00:00Z' }, payment: { user: 'Sam', at: '2026-05-03T10:00:00Z' } } },
  {
    ...invoice, id: 5, number: 'ST/786/005', company_name: 'Globex', guest_name: 'Bo', total: '900.00', status: 'finalised',
    payment_status: 'paid', duty_type: 'outstation', created_at: '2026-05-02T00:00:00Z', duty_slips: [],
  },
]

beforeEach(() => {
  vi.clearAllMocks()
  api.delete.mockResolvedValue({})
  api.get.mockImplementation(async url => ({ data: { '/invoices/': invoices }[url] }))
})

const open = () => mountAt(InvoiceList, '/invoices')
const rows = wrapper => wrapper.findAll('tbody tr.entry-row')

describe('invoice list', () => {
  it('looks like the duty slips list: same search box and table', async () => {
    const { wrapper } = await open()

    expect(wrapper.find('.filter-box input[type="search"]').exists()).toBe(true)
    expect(wrapper.findAll('.filter-badge').map(b => b.text())).toEqual(['Company', 'Guest', 'Number'])
    expect(wrapper.find('.data-table.data-table--stacks').exists()).toBe(true)
    expect(wrapper.findAll('.data-table thead th').map(th => th.text()))
      .toEqual(expect.arrayContaining(['Number', 'Date', 'Company', 'Duty Type', 'Duty Slips', 'Total']))
    expect(wrapper.find('tbody .status-badge').exists()).toBe(false)
    expect(api.get.mock.calls).toEqual([['/invoices/']])
  })

  it('explains the icons in a legend that opens and closes', async () => {
    const { wrapper } = await open()
    const toggle = wrapper.find('.filter-box .legend-toggle')
    expect(toggle.attributes('aria-expanded')).toBe('false')
    expect(wrapper.find('.legend').exists()).toBe(false)

    await toggle.trigger('click')
    expect(wrapper.findAll('.legend li').map(li => li.text()))
      .toEqual(['Draft', 'Finalised', 'Unpaid', 'Paid'])

    await toggle.trigger('click')
    expect(toggle.attributes('aria-expanded')).toBe('false')
  })

  it('searches the picked badge and sorts', async () => {
    const { wrapper } = await open()

    await wrapper.findAll('.filter-badge')[2].trigger('click')
    await wrapper.find('input[type="search"]').setValue('786/005')
    expect(rows(wrapper)).toHaveLength(1)
    expect(rows(wrapper)[0].text()).toContain('Globex')

    await wrapper.find('input[type="search"]').setValue('')
    await wrapper.find('select[aria-label="Sort by"]').setValue('total_high')
    expect(rows(wrapper)[0].text()).toContain('Globex')
  })

  it('filters by status and payment from the Filter button', async () => {
    const { wrapper } = await open()

    await wrapper.find('button[aria-label="Filter"]').trigger('click')
    await vi.waitFor(() => expect(wrapper.find('select[aria-label="Payment"]').exists()).toBe(true))
    await wrapper.find('select[aria-label="Payment"]').setValue('paid')

    expect(rows(wrapper)).toHaveLength(1)
    expect(wrapper.find('select[aria-label="Status"]').exists()).toBe(true)
  })

  it('shows status behind an icon, as a card with a heading', async () => {
    const { wrapper } = await open()

    await rows(wrapper)[0].find('button[aria-label="Draft, Unpaid"]').trigger('focus')

    await vi.waitFor(() => expect(wrapper.find('.status-card').exists()).toBe(true))
    const card = wrapper.find('.status-card')
    expect(card.find('h4').text()).toBe('Invoice status')
    expect(card.findAll('.status-card__row').map(r => r.text())).toEqual(['Unknown user30/04/2026Draft', 'Sam03/05/2026Unpaid'])
  })

  it('says so when the invoices cannot be loaded', async () => {
    api.get.mockRejectedValue(new Error('offline'))

    const { wrapper } = await open()
    await flushPromises()

    expect(wrapper.text()).toContain('could not be loaded')
  })
})
