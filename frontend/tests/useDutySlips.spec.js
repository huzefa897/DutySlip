import { beforeEach, describe, expect, it, vi } from 'vitest'
import api from '../src/shared/api/client'
import { useDutySlips } from '../src/features/duty-slips/composables/useDutySlips'
import { invoice, slip } from './helpers'

vi.mock('../src/shared/api/client', () => ({ default: { get: vi.fn(), delete: vi.fn() } }))

beforeEach(() => {
  vi.clearAllMocks()
  api.delete.mockResolvedValue({})
})

describe('useDutySlips', () => {
  it('loads all slips with the cars and companies to filter by', async () => {
    api.get.mockImplementation(async url => ({
      data: { '/duty-slips/': [slip(1)], '/cars/': [{ id: 3 }], '/companies/': [{ id: 2 }] }[url],
    }))
    const source = useDutySlips()

    await source.load()

    expect(source.slips).toHaveLength(1)
    expect(source.cars).toHaveLength(1)
    expect(source.companies).toHaveLength(1)
    expect(source.loading).toBe(false)
    expect(source.saveUrl(slip(1))).toBeNull()
  })

  it('takes the cars for one invoice from its own slips', async () => {
    api.get.mockResolvedValue({ data: { invoice, duty_slips: [slip(1), slip(2)] } })
    const source = useDutySlips('4')

    await source.load()

    expect(api.get.mock.calls).toEqual([['/invoices/4/edit/']])
    expect(source.cars).toEqual([{ id: 3, name: 'Camry' }])
    expect(source.invoice.id).toBe(4)
    expect(source.saveUrl(slip(2))).toBe('/invoices/4/edit/2/')
  })

  it('flags a failed load', async () => {
    api.get.mockRejectedValue(new Error('offline'))
    const source = useDutySlips('4')

    await source.load()

    expect(source.loadFailed).toBe(true)
    expect(source.loading).toBe(false)
  })

  it('reports whether a slip was deleted', async () => {
    api.get.mockResolvedValue({ data: { invoice, duty_slips: [] } })
    const source = useDutySlips('4')

    expect(await source.remove(1)).toBe(true)
    api.delete.mockRejectedValue(new Error('offline'))
    expect(await source.remove(1)).toBe(false)
  })
})
