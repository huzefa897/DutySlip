import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'
import DateInput from '../src/shared/components/DateInput.vue'
import { formatDate, parseDate } from '../src/shared/utils/date'

describe('dates', () => {
  it('are shown as DD/MM/YYYY', () => {
    expect(formatDate('2026-06-27')).toBe('27/06/2026')
    expect(formatDate('2026-06-27T23:30:00Z')).toBe('27/06/2026')
    expect(formatDate(new Date(2026, 0, 5))).toBe('05/01/2026')
    expect(formatDate(undefined)).toBe('')
  })

  it.each([
    ['27062026', '2026-06-27'],
    ['27/06/2026', '2026-06-27'],
    ['2026-06-27', '2026-06-27'],
    ['29022028', '2028-02-29'],
    ['29022027', ''],
    ['31132026', ''],
    // The year takes all four digits
    ['270626', ''],
    ['', ''],
  ])('reads %s as %s', (typed, date) => {
    expect(parseDate(typed)).toBe(date)
  })
})

describe('date field', () => {
  const open = (modelValue = '') => {
    const wrapper = mount(DateInput, {
      props: { modelValue, 'onUpdate:modelValue': value => wrapper.setProps({ modelValue: value }) },
      attrs: { name: 'date' },
    })
    return wrapper
  }
  const text = wrapper => wrapper.find('input[name="date"]')

  it('takes DDMMYYYY and tidies it on leaving', async () => {
    const wrapper = open('2026-05-09')
    expect(text(wrapper).element.value).toBe('09/05/2026')

    await text(wrapper).setValue('27062026')
    expect(wrapper.props('modelValue')).toBe('2026-06-27')
    expect(text(wrapper).element.value).toBe('27062026')

    await text(wrapper).trigger('blur')
    expect(text(wrapper).element.value).toBe('27/06/2026')
  })

  it('gives no date for one that does not exist, and says so', async () => {
    const wrapper = open('2026-05-09')
    await text(wrapper).setValue('31022026')

    expect(wrapper.props('modelValue')).toBe('')
    expect(text(wrapper).element.validationMessage).toContain('DDMMYYYY')
    await text(wrapper).trigger('blur')
    expect(text(wrapper).element.value).toBe('31022026')
  })

  it('still offers the calendar, and follows changes from outside', async () => {
    const wrapper = open()
    await wrapper.find('input[type="date"]').setValue('2026-07-01')
    expect(wrapper.props('modelValue')).toBe('2026-07-01')
    expect(text(wrapper).element.value).toBe('01/07/2026')

    await wrapper.setProps({ modelValue: '' })
    expect(text(wrapper).element.value).toBe('')
  })
})
