import { readFileSync } from 'node:fs'
import { flushPromises } from '@vue/test-utils'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import api from '../src/shared/api/client'
import InvoiceEdit from '../src/features/invoices/pages/InvoiceEdit.vue'
import InvoiceList from '../src/features/invoices/pages/InvoiceList.vue'
import DutySlipList from '../src/features/duty-slips/pages/DutySlipList.vue'
import { invoice, mountAt, slip } from './helpers'

vi.mock('../src/shared/api/client', () => ({ default: { get: vi.fn(), delete: vi.fn() } }))

const slips = [slip(1), slip(2)]

beforeEach(() => {
  vi.clearAllMocks()
  api.delete.mockResolvedValue({})
  api.get.mockImplementation(async (url) => ({
    data: {
      '/duty-slips/': slips,
      '/cars/': [{ id: 3, name: 'Camry' }],
      '/companies/': [{ id: 2, name: 'Acme' }],
      '/invoices/4/edit/': { invoice, duty_slips: slips },
    }[url],
  }))
})

const rows = wrapper => wrapper.findAll('tbody tr.entry-row')

async function deleteFirst(wrapper) {
  await wrapper.find('.row-delete').trigger('click')
  await wrapper.find('.confirm').trigger('click')
  await flushPromises()
}

describe('Duty Slips page', () => {
  it('lists every slip with its invoice and every badge', async () => {
    const { wrapper } = await mountAt(DutySlipList, '/duty-slips')

    expect(rows(wrapper)).toHaveLength(2)
    expect(wrapper.find('thead').text()).toContain('Invoice')
    expect(wrapper.findAll('.filter-badge')).toHaveLength(3)
    expect(wrapper.find('button[aria-label="Filter"]').exists()).toBe(true)
  })

  it('filters by guest name', async () => {
    const { wrapper } = await mountAt(DutySlipList, '/duty-slips')

    await wrapper.find('input[type="search"]').setValue('guest 2')

    expect(rows(wrapper)).toHaveLength(1)
  })

  it('offers bulk actions once a slip is ticked', async () => {
    const { wrapper } = await mountAt(DutySlipList, '/duty-slips')
    expect(wrapper.find('.selection-bar').exists()).toBe(false)

    await rows(wrapper)[0].find('input[type="checkbox"]').setValue(true)

    expect(wrapper.find('.selection-bar').text()).toContain('Print Slips')
  })

  it('opens the slip when its row is clicked', async () => {
    const { wrapper, router } = await mountAt(DutySlipList, '/duty-slips')

    await rows(wrapper)[0].findAll('td')[1].trigger('click')
    await flushPromises()

    expect(router.currentRoute.value.path).toBe('/duty-slips/1')
  })

  it('deletes through the dutySlips endpoint', async () => {
    const { wrapper } = await mountAt(DutySlipList, '/duty-slips')

    await deleteFirst(wrapper)

    expect(api.delete).toHaveBeenCalledWith('/duty-slips/1/')
  })
})

describe('Invoice edit page', () => {
  const open = () => mountAt(InvoiceEdit, '/invoices/4/edit')

  it('loads only from the invoice edit endpoint', async () => {
    const { wrapper } = await open()

    expect(api.get.mock.calls.map(call => call[0])).toEqual(['/invoices/4/edit/'])
    expect(rows(wrapper)).toHaveLength(2)
  })

  it('leaves out what is the same for the whole invoice', async () => {
    const { wrapper } = await open()

    expect(wrapper.find('thead').text()).not.toContain('Invoice')
    expect(wrapper.findAll('.filter-badge').map(b => b.text())).toEqual(['Cars', 'Guest'])
    await wrapper.find('button[aria-label="Filter"]').trigger('click')
    await vi.waitFor(() => expect(wrapper.find('input[type="date"]').exists()).toBe(true))
    expect(wrapper.find('select[aria-label="Invoice"]').exists()).toBe(false)
    expect(wrapper.text()).toContain('200.00')
  })

  it('swaps Done for the bulk actions while slips are ticked', async () => {
    const { wrapper } = await open()
    expect(wrapper.text()).toContain('Done')

    await rows(wrapper)[0].find('input[type="checkbox"]').setValue(true)

    expect(wrapper.text()).not.toContain('Done')
    expect(wrapper.find('.selection-bar').exists()).toBe(true)
  })

  it('edits a clicked row through the invoice endpoint', async () => {
    const { wrapper } = await open()

    await rows(wrapper)[0].findAll('td')[1].trigger('click')

    const form = wrapper.findComponent({ name: 'DutySlipFormModal' })
    expect(form.props()).toMatchObject({
      saveUrl: '/invoices/4/edit/1/', invoiceId: 4, companyId: 2, lockedDutyType: 'regular',
    })
  })

  it('deletes through the invoice endpoint', async () => {
    const { wrapper } = await open()

    await deleteFirst(wrapper)

    expect(api.delete).toHaveBeenCalledWith('/invoices/4/edit/1/')
  })

  it('says so when the slips cannot be loaded', async () => {
    api.get.mockRejectedValue(new Error('offline'))

    const { wrapper } = await open()

    expect(wrapper.text()).toContain('could not be loaded')
  })
})

describe('Invoices page', () => {
  it('drops a deleted invoice from the bulk selection', async () => {
    api.get.mockResolvedValue({ data: [invoice] })
    const { wrapper } = await mountAt(InvoiceList, '/invoices/4')

    await wrapper.find('input[type="checkbox"]').setValue(true)
    expect(wrapper.text()).toContain('1 selected')
    await wrapper.find('.row-delete').trigger('click')
    await wrapper.find('.confirm').trigger('click')
    await flushPromises()

    expect(wrapper.text()).not.toContain('1 selected')
  })
})

describe('printing', () => {
  it('leaves the notification banner off the page', () => {
    const css = readFileSync('src/style.css', 'utf8')
    const hidden = css.match(/@media print \{\s*([^{}]*)\{\s*display: none !important;/)[1]

    expect(hidden).toContain('.app-banner')
  })
})
