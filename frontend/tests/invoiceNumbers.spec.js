import { flushPromises } from '@vue/test-utils'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import api from '../src/shared/api/client'
import InvoiceList from '../src/features/invoices/pages/InvoiceList.vue'
import Settings from '../src/features/settings/pages/Settings.vue'
import { invoice, mountAt } from './helpers'

vi.mock('../src/shared/api/client', () => ({ default: { get: vi.fn(), patch: vi.fn() } }))

beforeEach(() => {
  api.patch.mockResolvedValue({ data: {} })
  api.get.mockImplementation(async url => ({
    data: {
      '/invoices/': [{ ...invoice, number: 'AB/012', company_name: 'Acme', duty_slips: [] }],
      '/settings/': { name: 'Me', invoice_prefix: 'ST/786/', currency: 'USD' },
    }[url],
  }))
})

describe('invoice numbers', () => {
  it('are shown as the server stored them', async () => {
    const { wrapper } = await mountAt(InvoiceList, '/invoices')

    expect(wrapper.find('tbody td[data-label="Number"]').text()).toBe('AB/012')
  })

  it('have a prefix that can be changed in Settings', async () => {
    const { wrapper } = await mountAt(Settings, '/invoices')
    const field = wrapper.find('input[name="invoice_prefix"]')
    expect(field.element.value).toBe('ST/786/')

    await field.setValue('AB/')
    await wrapper.find('form').trigger('submit')
    await wrapper.find('.confirm').trigger('click')
    await flushPromises()

    expect(api.patch.mock.calls[0][1].get('invoice_prefix')).toBe('AB/')
  })
})
