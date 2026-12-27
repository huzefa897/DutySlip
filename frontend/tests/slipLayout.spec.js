import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'
import DutySlipSheet from '../src/features/duty-slips/components/DutySlipSheet.vue'
import { slip } from './helpers'

const business = {
  name: 'Sample Travels', address: '12 Long Street', phone: '0400 000 000',
  email: 'a@b.co', logo: 'data:image/png;base64,x', currency: 'INR',
}

const sheetFor = () => mount(DutySlipSheet, { props: { dutySlip: slip(1), business } })

describe('duty slip fields', () => {
  it('are set apart by what they are about', () => {
    const groups = sheetFor().findAll('.slip-group').map(g => g.findAll('.slip-field__label')[0].text())
    expect(groups).toEqual(['Car', 'Name of the Guest', 'Starting Time', 'Parking'])
  })
})

describe('duty slip letterhead', () => {
  it('has the logo on its own and the contact details under the name', () => {
    const sheet = mount(DutySlipSheet, { props: { dutySlip: slip(1), business } })

    const title = sheet.find('.slip-sheet__title')
    expect(title.text()).toContain('12 Long Street')
    expect(title.text()).toContain('0400 000 000 · a@b.co')
    expect(title.find('img').exists()).toBe(false)
    expect(sheet.find('.slip-sheet__head > div:first-child img').exists()).toBe(true)
  })
})
