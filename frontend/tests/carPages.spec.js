import { flushPromises } from '@vue/test-utils'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import CarDetail from '../src/features/fleet/pages/CarDetail.vue'
import Cars from '../src/features/fleet/pages/Cars.vue'
import api from '../src/shared/api/client'
import { mountAt } from './helpers'

vi.mock('../src/shared/api/client', () => ({
  default: { get: vi.fn(), post: vi.fn(), put: vi.fn(), delete: vi.fn() },
}))

const car = {
  id: 3, name: 'Camry', base_rate: '100.00', extra_km_rate: '2.00',
  extra_hr_rate: '12.00', outstation_rate: '3.00',
  model_url: 'https://sketchfab.com/models/53e59ae1c5a2495bb80ef7da99e2595a',
}
const rate = {
  id: 1, company: 2, car: 3, company_name: 'Acme', base_rate: '90.00',
  extra_km_rate: null, extra_hr_rate: null, outstation_rate: null,
}
const history = [{
  id: 5, company_name: 'Acme', action: 'updated', user: '', at: '2026-05-02T00:00:00Z',
  changes: { base_rate: ['80.00', '90.00'] },
}]

beforeEach(() => {
  vi.clearAllMocks()
  api.post.mockResolvedValue({ data: car })
  api.put.mockResolvedValue({ data: car })
  api.delete.mockResolvedValue({})
  api.get.mockImplementation(async url => ({
    data: {
      '/cars/': [car],
      '/cars/3/': car,
      '/cars/3/rates/': [rate],
      '/cars/3/price-history/': history,
      '/companies/': [{ id: 2, name: 'Acme' }, { id: 4, name: 'Bolt' }],
    }[url],
  }))
})

const open = () => mountAt(CarDetail, '/cars/3')
const button = (wrapper, text) => wrapper.findAll('button').find(b => b.text() === text)
async function press(wrapper, text) {
  await button(wrapper, text).trigger('click')
  await flushPromises()
}
const confirm = async wrapper => {
  await wrapper.find('.confirm').trigger('click')
  await flushPromises()
}

describe('cars list', () => {
  it('has no floating bar, row menu or pop-up form', async () => {
    const { wrapper } = await mountAt(Cars, '/duty-slips')

    expect(wrapper.find('.action-bar').exists()).toBe(false)
    expect(wrapper.find('.row-edit').exists()).toBe(false)
    expect(wrapper.find('.modal-overlay').exists()).toBe(false)
    expect(wrapper.find('a[href="/cars/new"]').text()).toContain('New Car')
  })

  it('opens a car when its row is clicked', async () => {
    const { wrapper, router } = await mountAt(Cars, '/duty-slips')
    await wrapper.find('tbody tr').trigger('click')
    await flushPromises()

    expect(router.currentRoute.value.path).toBe('/cars/3')
  })
})

describe('car page', () => {
  it('shows the car, its company rates and past prices before any editing', async () => {
    const { wrapper } = await open()

    expect(wrapper.find('form').exists()).toBe(false)
    expect(wrapper.text()).toContain('Camry')
    expect(wrapper.text()).toContain('Acme')
    expect(wrapper.find('.price-history').text()).toContain('$80.00 → $90.00')
  })

  it('shows the model beside the car, but not on a new car', async () => {
    const { wrapper } = await open()
    const model = wrapper.find('.car-page__side iframe')
    expect(model.attributes('title')).toContain('Camry')
    expect(wrapper.find('.car-page__side a').attributes('href')).toContain('sketchfab.com/models/')

    const fresh = await mountAt(CarDetail, '/cars/new')
    expect(fresh.wrapper.find('iframe').exists()).toBe(false)
  })

  it('takes an optional 3D model link for a new car', async () => {
    const { wrapper } = await mountAt(CarDetail, '/cars/new')
    const input = wrapper.find('input[name="model_url"]')
    expect(input.attributes('required')).toBeUndefined()

    await wrapper.find('input[name="name"]').setValue('Ute')
    await input.setValue('https://sketchfab.com/models/abc')
    await wrapper.find('form').trigger('submit')
    await confirm(wrapper)

    expect(api.post).toHaveBeenCalledWith('/cars/', expect.objectContaining({ model_url: 'https://sketchfab.com/models/abc' }))
  })

  it('saves the car only once confirmed', async () => {
    const { wrapper } = await open()
    await press(wrapper, 'Edit')
    await wrapper.find('input[name="base_rate"]').setValue('150')
    await wrapper.find('form').trigger('submit')
    expect(api.put).not.toHaveBeenCalled()
    await confirm(wrapper)

    expect(api.put).toHaveBeenCalledWith('/cars/3/', expect.objectContaining({ base_rate: 150 }))
  })

  it('keeps a company rate greyed out until it is clicked', async () => {
    const { wrapper } = await open()
    await press(wrapper, 'Edit')
    const row = wrapper.find('.rate-row')
    expect(row.classes()).toContain('rate-row--locked')
    expect(row.find('input').attributes('readonly')).toBeDefined()

    await row.trigger('click')
    expect(row.classes()).not.toContain('rate-row--locked')
    await row.find('input[name="extra_km_rate"]').setValue('0')
    await press(wrapper, 'Save rate')
    await confirm(wrapper)

    expect(api.post).toHaveBeenCalledWith('/companies/2/rates/', {
      car: 3, base_rate: '90.00', extra_km_rate: 0, extra_hr_rate: null, outstation_rate: null,
    })
  })

  it('adds a row for another company', async () => {
    const { wrapper } = await open()
    await press(wrapper, 'Edit')
    await press(wrapper, '+ Add company rate')
    const row = wrapper.findAll('.rate-row')[1]
    // A company that has a rate already is not offered
    expect(row.findAll('option').map(o => o.text())).toEqual(['Choose company', 'Bolt'])

    await row.find('select').setValue('4')
    await row.find('input[name="base_rate"]').setValue('70')
    await press(wrapper, 'Save rate')
    await confirm(wrapper)

    expect(api.post).toHaveBeenCalledWith('/companies/4/rates/', expect.objectContaining({ car: 3, base_rate: 70 }))
  })

  it('deletes only once confirmed, then returns to the list', async () => {
    const { wrapper, router } = await open()
    await press(wrapper, 'Delete')
    expect(api.delete).not.toHaveBeenCalled()
    await confirm(wrapper)

    expect(api.delete).toHaveBeenCalledWith('/cars/3/')
    expect(router.currentRoute.value.path).toBe('/cars')
  })

  it('creates a new car on a page of its own', async () => {
    const { wrapper, router } = await mountAt(CarDetail, '/cars/new')
    await wrapper.find('input[name="name"]').setValue('Ute')
    await wrapper.find('form').trigger('submit')
    await confirm(wrapper)

    expect(api.post).toHaveBeenCalledWith('/cars/', expect.objectContaining({ name: 'Ute' }))
    expect(router.currentRoute.value.path).toBe('/cars/3')
  })
})
