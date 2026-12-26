import { flushPromises } from '@vue/test-utils'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import api from '../src/shared/api/client'
import DutySlipList from '../src/features/duty-slips/pages/DutySlipList.vue'
import { notification } from '../src/shared/stores/notification'
import { mountAt, slip } from './helpers'

vi.mock('../src/shared/api/client', () => ({ default: { get: vi.fn(), post: vi.fn(), delete: vi.fn() } }))

const slips = [
  slip(1, { start_time: '09:00:00', end_time: '19:00:00', total_kms: 120 }),
  slip(2, { invoice: null, invoice_created_at: null }),
]
const draft = { id: 7, company: 2, duty_type: 'regular', status: 'draft', created_at: '2026-04-30T00:00:00Z' }
const invoices = [
  draft,
  { ...draft, id: 8, status: 'finalised' },
  { ...draft, id: 9, company: 5 },
  { ...draft, id: 10, duty_type: 'outstation' },
]

beforeEach(() => {
  vi.clearAllMocks()
  api.post.mockResolvedValue({})
  api.get.mockImplementation(async url => ({
    data: {
      '/duty-slips/': slips,
      '/cars/': [{ id: 3, name: 'Camry' }],
      '/companies/': [{ id: 2, name: 'Acme' }],
      '/invoices/': invoices,
    }[url],
  }))
})

const open = () => mountAt(DutySlipList, '/duty-slips')
const rows = wrapper => wrapper.findAll('tbody tr.entry-row')

describe('duty slips list', () => {
  it('boxes a search bar, a Filter button and the three badges together', async () => {
    const { wrapper } = await open()

    const box = wrapper.find('.filter-box')
    expect(box.find('input[type="search"]').exists()).toBe(true)
    expect(box.find('button[aria-label="Filter"]').exists()).toBe(true)
    expect(box.findAll('.filter-badge').map(b => b.text())).toEqual(['Cars', 'Company', 'Guest'])
    expect(box.findAll('select').map(sel => sel.attributes('aria-label'))).toEqual(['Sort by'])
    expect(wrapper.text()).not.toContain('Showing 2 of 2 duty slips')
  })

  it('sorts the rows from Sort by, next to the search bar', async () => {
    const { wrapper } = await open()
    expect(rows(wrapper)[0].text()).toContain('Guest 1')

    await wrapper.find('.filter-box__row select[aria-label="Sort by"]').setValue('newest')

    expect(rows(wrapper)[0].text()).toContain('Guest 2')
  })

  it('explains the icons in a legend that opens and closes', async () => {
    const { wrapper } = await open()
    const toggle = wrapper.find('.filter-box .legend-toggle')
    expect(toggle.attributes('aria-expanded')).toBe('false')
    expect(wrapper.find('.legend').exists()).toBe(false)

    await toggle.trigger('click')
    expect(wrapper.findAll('.legend li').map(li => li.text()))
      .toEqual(['On an invoice', 'Not on an invoice yet'])

    await toggle.trigger('click')
    expect(toggle.attributes('aria-expanded')).toBe('false')
  })

  it('searches what the picked badge names, and everything again once unpicked', async () => {
    const { wrapper } = await open()
    const [cars, , guest] = wrapper.findAll('.filter-badge')
    const search = wrapper.find('input[type="search"]')

    await cars.trigger('click')
    expect(cars.attributes('aria-pressed')).toBe('true')
    expect(search.attributes('placeholder')).toBe('Search by car')
    await search.setValue('guest 2')
    expect(rows(wrapper)).toHaveLength(0)
    await search.setValue('camry')
    expect(rows(wrapper)).toHaveLength(2)

    await guest.trigger('click')
    expect(cars.attributes('aria-pressed')).toBe('false')
    await search.setValue('guest 2')
    expect(rows(wrapper)).toHaveLength(1)

    await guest.trigger('click')
    expect(search.attributes('placeholder')).toBe('Search guest, company, car or date')
  })

  it('filters unassigned slips from the filter button', async () => {
    const { wrapper } = await open()

    await wrapper.find('button[aria-label="Filter"]').trigger('click')
    await vi.waitFor(() => expect(wrapper.find('select[aria-label="Invoice"]').exists()).toBe(true))
    await wrapper.find('select[aria-label="Invoice"]').setValue('unassigned')

    expect(rows(wrapper)).toHaveLength(1)
    expect(rows(wrapper)[0].text()).toContain('Guest 2')
  })

  it('stacks the guest under the company and shows total KMs and hours', async () => {
    const { wrapper } = await open()

    const headings = wrapper.findAll('.data-table thead th').map(th => th.text())
    expect(headings).toEqual(expect.arrayContaining(['Company', 'Total KMs', 'Total Hrs']))
    expect(headings).not.toContain('Extra Hrs')
    expect(headings).not.toContain('Guest')
    const who = rows(wrapper)[0].find('[data-label="Company"]')
    expect(who.text()).toContain('Acme')
    expect(who.text()).toContain('Guest 1')
    expect(rows(wrapper)[0].find('[data-label="Total Hrs"]').text()).toBe('10')
  })

  it('marks the invoice with an icon that opens it', async () => {
    const { wrapper } = await open()

    const link = rows(wrapper)[0].find('a[aria-label="Invoice ST/786/004"]')
    expect(link.attributes('href')).toBe('/invoices/4')
    expect(rows(wrapper)[1].find('[aria-label="Unassigned"]').exists()).toBe(true)
    expect(wrapper.find('.status-badge').exists()).toBe(false)
  })

  it('shows a hint on the unassigned icon', async () => {
    const { wrapper } = await open()
    expect(wrapper.find('[role="tooltip"]').exists()).toBe(false)

    await rows(wrapper)[1].find('[aria-label="Unassigned"]').trigger('focus')

    await vi.waitFor(() => expect(wrapper.find('[role="tooltip"]').text()).toBe('Not on an invoice yet'))
  })

  it('assigns a slip to a matching draft invoice after confirming', async () => {
    const { wrapper } = await open()

    await rows(wrapper)[1].find('.row-assign').trigger('click')
    await flushPromises()
    const choices = wrapper.findAll('select[aria-label="Choose invoice"] option').map(o => o.attributes('value'))
    expect(choices).toEqual(['', '7'])

    await wrapper.find('select[aria-label="Choose invoice"]').setValue('7')
    await wrapper.find('.assign-submit').trigger('click')
    expect(api.post).not.toHaveBeenCalled()
    await wrapper.find('.confirm').trigger('click')
    await flushPromises()

    expect(api.post).toHaveBeenCalledWith('/invoices/7/assign/', { duty_slip_ids: [2] })
  })

  it('shows why the server refused an assignment', async () => {
    api.post.mockRejectedValue({ response: { data: { error: 'On a finalised invoice.' } } })
    const { wrapper } = await open()

    await rows(wrapper)[0].find('.row-assign').trigger('click')
    await flushPromises()
    await wrapper.find('select[aria-label="Choose invoice"]').setValue('7')
    await wrapper.find('.assign-submit').trigger('click')
    await wrapper.find('.confirm').trigger('click')
    await flushPromises()

    expect(notification.message.value).toBe('On a finalised invoice.')
    expect(wrapper.find('select[aria-label="Choose invoice"]').exists()).toBe(true)
  })
})
