import { describe, expect, it } from 'vitest'
import { emptyFilters, filterDutySlips, sortDutySlips } from '../src/features/duty-slips/dutySlipFilters'
import { totalHours } from '../src/features/duty-slips/totalHours'
import { slip } from './helpers'

const slips = [
  slip(1, { guest_name: 'Ann Lee', company_name: 'Acme', car_name: 'Camry', invoice: 4 }),
  slip(2, {
    guest_name: 'Bo', company_name: 'Globex', company: 9, car_name: 'Ute', car: 8,
    invoice: null, duty_type: 'outstation',
  }),
]
const ids = changes => filterDutySlips(slips, { ...emptyFilters(), ...changes }).map(s => s.id)

describe('duty slip filters', () => {
  it('keeps everything when nothing is set', () => {
    expect(ids({})).toEqual([1, 2])
  })

  it.each([['ann', 1], ['globex', 2], ['ute', 2], ['01/04/2026', 1], ['01042026', 1], ['2026-04-02', 2]])(
    'searches everything when no badge is picked: %s', (search, id) => {
      expect(ids({ search })).toEqual([id])
    })

  it.each([['car', 'ute', 'globex'], ['company', 'globex', 'ute'], ['guest', 'bo', 'globex']])(
    'searches only the picked badge: %s', (scope, match, other) => {
      expect(ids({ scope, search: match })).toEqual([2])
      expect(ids({ scope, search: other })).toEqual([])
    })

  it('filters by whether a slip is on an invoice', () => {
    expect(ids({ invoice: 'assigned' })).toEqual([1])
    expect(ids({ invoice: 'unassigned' })).toEqual([2])
  })

  it('filters by duty type and date range', () => {
    expect(ids({ duty_type: 'outstation' })).toEqual([2])
    expect(ids({ date_from: '2026-04-02' })).toEqual([2])
    expect(ids({ date_to: '2026-04-01' })).toEqual([1])
  })
})

describe('duty slip sorting', () => {
  const list = [
    slip(1, { amount: '900.00', company_name: 'Zen', guest_name: 'Bo' }),
    slip(2, { amount: '1000.00', company_name: 'Acme', guest_name: 'Cy' }),
    slip(3, { amount: '50.00', company_name: 'Mid', guest_name: 'Al' }),
  ]

  it.each([
    ['', [1, 2, 3]],
    ['newest', [3, 2, 1]],
    ['oldest', [1, 2, 3]],
    ['amount_high', [2, 1, 3]],
    ['amount_low', [3, 1, 2]],
    ['company', [2, 3, 1]],
    ['guest', [3, 1, 2]],
  ])('orders by "%s"', (order, expected) => {
    expect(sortDutySlips(list, order).map(s => s.id)).toEqual(expected)
    expect(list.map(s => s.id)).toEqual([1, 2, 3])
  })
})

describe('total hours', () => {
  it('counts from start to end, across midnight too', () => {
    expect(totalHours({ start_time: '09:00:00', end_time: '17:30:00' })).toBe('8.50')
    expect(totalHours({ start_time: '22:00', end_time: '02:00' })).toBe('4')
  })

  it('shows a dash when a time is missing', () => {
    expect(totalHours({ start_time: null, end_time: null })).toBe('-')
  })
})
