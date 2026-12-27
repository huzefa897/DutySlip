import { flushPromises } from '@vue/test-utils'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import api from '../src/shared/api/client'
import { notification } from '../src/shared/stores/notification'
import ExportMenu from '../src/features/invoices/components/ExportMenu.vue'
import InvoiceDetail from '../src/features/invoices/pages/InvoiceDetail.vue'
import { invoice, mountAt, slip } from './helpers'

vi.mock('../src/shared/api/client', () => ({ default: { get: vi.fn(), post: vi.fn(), patch: vi.fn(), delete: vi.fn() } }))

let current

beforeEach(() => {
  vi.clearAllMocks()
  current = { ...invoice, company_name: 'Acme', status: 'draft', payment_status: 'unpaid', duty_slips: [slip(1)] }
  api.patch.mockResolvedValue({})
  api.get.mockImplementation(async url => ({
    data: { '/invoices/4/': current, '/duty-slips/': [], '/settings/': {} }[url],
  }))
})

const open = () => mountAt(InvoiceDetail, '/invoices/4')
const button = (wrapper, text) => wrapper.findAll('.action-bar button, .action-bar a').find(b => b.text() === text)

describe('invoice page bottom bar', () => {
  it('has Delete and Edit on the left, then download, add and status groups', async () => {
    const { wrapper } = await open()

    const bar = wrapper.find('.action-bar')
    expect(bar.findAll('button, a').map(b => b.text() || b.attributes('aria-label')))
      .toEqual(['Delete', 'Edit', 'Download', '+ Add Duty Slip', 'Finalise', 'Mark as Paid'])
    expect(bar.findAll('.action-bar__divider')).toHaveLength(2)
    expect(wrapper.find('select[aria-label="Invoice status"]').exists()).toBe(false)
  })

  it('leaves status to the buttons, with nothing above the document', async () => {
    const { wrapper } = await open()

    expect(wrapper.find('.status-icons').exists()).toBe(false)
  })

  it('says why the server refused a delete', async () => {
    api.delete.mockRejectedValue({ response: { data: { error: 'This invoice is finalised.' } } })
    const { wrapper } = await open()

    await button(wrapper, 'Delete').trigger('click')
    await wrapper.find('.confirm').trigger('click')
    await flushPromises()

    expect(notification.message.value).toBe('This invoice is finalised.')
  })

  it.each([
    ['Finalise', '/invoices/4/status/', { status: 'finalised' }],
    ['Mark as Paid', '/invoices/4/payment-status/', { payment_status: 'paid' }],
  ])('%s asks before saving', async (label, url, body) => {
    const { wrapper } = await open()

    await button(wrapper, label).trigger('click')
    expect(api.patch).not.toHaveBeenCalled()
    await wrapper.find('.confirm').trigger('click')
    await flushPromises()

    expect(api.patch).toHaveBeenCalledWith(url, body)
  })

  it('offers the way back once finalised and paid', async () => {
    current = { ...current, status: 'finalised', payment_status: 'paid' }
    const { wrapper } = await open()

    expect(button(wrapper, 'Reopen')).toBeTruthy()
    expect(button(wrapper, 'Mark as Unpaid')).toBeTruthy()
  })
})

describe('invoice page', () => {
  it('asks before assigning the selected duty slips', async () => {
    const free = slip(2, { invoice: null, guest_name: 'Guest 1' })
    api.post.mockResolvedValue({})
    api.get.mockImplementation(async url => ({
      data: { '/invoices/4/': current, '/duty-slips/': [free], '/settings/': {} }[url],
    }))
    const { wrapper } = await open()

    await wrapper.find('.selection-item input').setValue(true)
    await wrapper.findAll('button').find(b => b.text() === 'Assign Selected (1)').trigger('click')
    expect(api.post).not.toHaveBeenCalled()
    await wrapper.find('.confirm').trigger('click')
    await flushPromises()

    expect(api.post).toHaveBeenCalledWith('/invoices/4/assign/', { duty_slip_ids: [2] })
  })

  it('says so when the invoice cannot be loaded', async () => {
    api.get.mockRejectedValue(new Error('gone'))
    const { wrapper } = await open()

    expect(wrapper.text()).toContain('Could not load this invoice')
  })
})

describe('download menu', () => {
  it('offers the invoice, its duty slips, Excel and print', async () => {
    const { wrapper } = await mountAt(ExportMenu, '/invoices/4', { props: { hasDutySlips: true } })

    await wrapper.find('button[aria-label="Download"]').trigger('keydown', { key: 'Enter' })
    await vi.waitFor(() => expect(wrapper.findAll('[role="menuitem"]')).toHaveLength(5))
    const items = wrapper.findAll('[role="menuitem"]')
    expect(items.map(i => i.text()))
      .toEqual(['Invoice + duty slips (ZIP)', 'Download invoice (PDF)', 'All duty slips (print or save)', 'Download as Excel', 'Print invoice'])

    await items[2].trigger('click')
    expect(wrapper.emitted('slips')).toHaveLength(1)
  })
})
