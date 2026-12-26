import { describe, expect, it, vi } from 'vitest'
import api from '../src/shared/api/client'
import InvoiceDetail from '../src/features/invoices/pages/InvoiceDetail.vue'
import { invoice, mountAt, slip } from './helpers'

vi.mock('../src/shared/api/client', () => ({ default: { get: vi.fn() } }))

const full = {
  ...invoice, number: 'ST/786/004', company_name: 'Acme', status: 'draft',
  payment_status: 'unpaid', duty_slips: [slip(1)],
}
api.get.mockImplementation(async url => ({ data: { '/invoices/4/': full, '/duty-slips/': [], '/settings/': {} }[url] }))

describe('zip download', () => {
  it('fetches the invoice and its duty slips as one file', async () => {
    const fetch = vi.fn(async () => ({ ok: true, blob: async () => new Blob() }))
    vi.stubGlobal('fetch', fetch)
    window.URL.createObjectURL = vi.fn(() => 'blob:x')
    window.URL.revokeObjectURL = vi.fn()
    let saved
    vi.spyOn(HTMLAnchorElement.prototype, 'click').mockImplementation(function () { saved = this.download })
    const { wrapper } = await mountAt(InvoiceDetail, '/invoices/4')

    await wrapper.find('button[aria-label="Download"]').trigger('keydown', { key: 'Enter' })
    const item = wrapper.findAll('[role="menuitem"]').find(i => i.text().includes('(ZIP)'))
    await item.trigger('click')
    await vi.waitFor(() => expect(saved).toBe('invoice-ST-786-004.zip'))

    expect(fetch).toHaveBeenCalledWith('/api/invoices/4/zip/')
    vi.unstubAllGlobals()
  })
})
