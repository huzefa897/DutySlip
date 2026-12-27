import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'
import DutySlipIcon from '../src/features/duty-slips/components/DutySlipIcon.vue'
import InvoiceItemsList from '../src/features/invoices/components/InvoiceItemsList.vue'
import BottomNav from '../src/layouts/BottomNav.vue'
import { mountAt, slip } from './helpers'

describe('duty slip icon', () => {
  it('takes a size like the other icons and stays out of screen readers', () => {
    const icon = mount(DutySlipIcon, { props: { size: 14 } })

    expect(icon.attributes('style')).toContain('width: 14px')
    expect(icon.attributes('aria-hidden')).toBe('true')
  })

  it('marks duty slips in the sidebar', async () => {
    const { wrapper } = await mountAt(BottomNav, '/duty-slips')

    const link = wrapper.findAll('.floating-nav__link').find(l => l.text() === 'Duty Slips')
    expect(link.findComponent(DutySlipIcon).exists()).toBe(true)
  })

  it('marks duty slips on an invoice', () => {
    const list = mount(InvoiceItemsList, {
      props: { dutySlips: [slip(7)], business: { currency: 'INR' } },
    })

    expect(list.find('.invoice-item__kind').findComponent(DutySlipIcon).exists()).toBe(true)
  })
})
