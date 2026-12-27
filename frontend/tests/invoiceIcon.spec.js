import { mount } from '@vue/test-utils'
import { afterEach, describe, expect, it } from 'vitest'
import InvoiceIcon from '../src/features/invoices/components/InvoiceIcon.vue'
import BottomNav from '../src/layouts/BottomNav.vue'
import MaskIcon from '../src/shared/components/MaskIcon.vue'
import { setCurrency } from '../src/shared/stores/currency'
import { mountAt } from './helpers'

afterEach(() => setCurrency('USD'))

describe('invoice icon', () => {
  it('has the rupee artwork only when the currency is Indian', async () => {
    const icon = mount(InvoiceIcon)
    expect(icon.findComponent(MaskIcon).exists()).toBe(false)

    setCurrency('INR')
    await icon.vm.$nextTick()
    expect(icon.findComponent(MaskIcon).props('src')).toContain('invoice-inr')
  })

  it('marks invoices in the sidebar', async () => {
    const { wrapper } = await mountAt(BottomNav, '/invoices')

    const link = wrapper.findAll('.floating-nav__link').find(l => l.text() === 'Invoices')
    expect(link.findComponent(InvoiceIcon).exists()).toBe(true)
  })
})
