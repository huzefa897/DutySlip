import { flushPromises } from '@vue/test-utils'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import Companies from '../src/features/companies/pages/Companies.vue'
import api from '../src/shared/api/client'
import { mountAt } from './helpers'

vi.mock('../src/shared/api/client', () => ({ default: { get: vi.fn(), post: vi.fn() } }))

beforeEach(() => {
  vi.clearAllMocks()
  api.post.mockResolvedValue({})
  api.get.mockImplementation(async url => ({
    data: {
      '/companies/': [{ id: 2, name: 'Acme', abn: '1' }],
      '/cars/': [{ id: 3, name: 'Camry' }],
      '/companies/2/rates/': [],
    }[url],
  }))
})

async function saveRates(typed) {
  const { wrapper } = await mountAt(Companies, '/duty-slips')
  await wrapper.findAll('button').find(b => b.text() === 'Car Rates').trigger('click')
  await flushPromises()
  await wrapper.find('option[value="3"]').setValue()
  const inputs = wrapper.find('.summary-card').findAll('input')
  for (const [index, value] of typed.entries()) await inputs[index].setValue(value)
  await wrapper.findAll('button').find(b => b.text() === 'Save Override').trigger('click')
  await wrapper.find('.confirm').trigger('click')
  await flushPromises()
  return api.post.mock.calls[0][1]
}

describe('saving a company rate', () => {
  it('keeps a typed 0 as a rate', async () => {
    expect(await saveRates(['0', '0', '0', '0'])).toMatchObject({
      base_rate: 0, extra_km_rate: 0, extra_hr_rate: 0, outstation_rate: 0,
    })
  })

  it('sends empty fields as no company rate', async () => {
    const sent = await saveRates(['120', '5'])
    expect(sent).toMatchObject({
      base_rate: 120, extra_km_rate: 5, extra_hr_rate: null, outstation_rate: null,
    })
  })

  it('treats a cleared field as empty', async () => {
    expect(await saveRates(['']))
      .toMatchObject({ base_rate: null })
  })
})
