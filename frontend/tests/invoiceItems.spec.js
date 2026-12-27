import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'
import InvoiceItemsList from '../src/features/invoices/components/InvoiceItemsList.vue'
import { slip } from './helpers'

describe('duty slips on an invoice', () => {
  it('say on each row that they are duty slips', () => {
    const list = mount(InvoiceItemsList, {
      props: { dutySlips: [slip(7)], business: { currency: 'INR' } },
    })

    expect(list.find('.invoice-item__kind').text()).toBe('Duty Slip')
  })
})
