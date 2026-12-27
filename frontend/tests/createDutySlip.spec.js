import { enableAutoUnmount, flushPromises } from '@vue/test-utils'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import CreateDutySlip from '../src/features/duty-slips/pages/CreateDutySlip.vue'
import api from '../src/shared/api/client'
import { draftServer } from './draftServer'
import { mountAt, slip } from './helpers'

vi.mock('../src/shared/api/client', () => ({ default: { get: vi.fn(), post: vi.fn(), put: vi.fn(), delete: vi.fn() } }))

let server

beforeEach(() => {
  vi.useFakeTimers({ toFake: ['Date'] })
  vi.setSystemTime(new Date(2026, 4, 9, 1, 30))
  vi.clearAllMocks()
  server = draftServer()
  api.put.mockImplementation((...args) => server.put(...args))
  api.delete.mockImplementation(url => server.delete(url))
  api.get.mockImplementation(async url => (url.startsWith('/duty-slip-drafts/') ? server.get(url) : {
    data: {
      '/cars/': [{ id: 3, name: 'Camry', base_rate: '100.00' }, { id: 5, name: 'Ute', base_rate: '80.00' }],
      '/companies/': [{ id: 2, name: 'Acme' }, { id: 4, name: 'Other Co' }],
      '/companies/4/guests/': [],
      '/companies/4/rates/': [],
      '/invoices/': [],
      '/companies/2/guests/': [{ id: 1, name: 'Ann' }],
      '/companies/2/rates/': [],
      '/duty-slips/': [
        slip(1, { date: '2026-04-01', end_kms: '900.00' }),
        slip(2, { date: '2026-04-20', end_kms: '1250.00' }),
      ],
    }[url],
  }))
})
// A form left open would autosave into a later test
enableAutoUnmount(afterEach)
afterEach(() => vi.useRealTimers())

let router
const open = async (path = '/duty-slips/create') => {
  const mounted = await mountAt(CreateDutySlip, path)
  router = mounted.router
  return mounted.wrapper
}
const at = () => router.currentRoute.value.path
const input = (wrapper, name) => wrapper.find(`[name="${name}"]`)
async function fill(wrapper, values) {
  for (const [name, value] of Object.entries(values)) await input(wrapper, name).setValue(value)
  await flushPromises()
}
const search = wrapper => wrapper.find('.autocomplete-input')
async function pick(wrapper, text) {
  await search(wrapper).setValue(text)
  await search(wrapper).trigger('keydown.enter')
  await flushPromises()
}
const locked = wrapper => wrapper.find('fieldset').attributes('disabled') !== undefined
const submit = async wrapper => { await wrapper.find('form').trigger('submit'); await flushPromises() }

async function toTrip(wrapper, car = '5') {
  await pick(wrapper, 'ac')
  await pick(wrapper, 'an')
  await fill(wrapper, { car })
  await submit(wrapper)
}
async function back(wrapper) {
  await wrapper.find('.wizard-back').trigger('click')
  await vi.waitFor(() => expect(router.currentRoute.value.path).not.toContain('trip'))
  await flushPromises()
}

// Saving waits until the typing pauses
const saved = () => vi.waitFor(() => expect(server.stored.size).toBeGreaterThan(0))

describe('new duty slip', () => {
  it('first asks only for the company', async () => {
    const wrapper = await open()

    expect(wrapper.findAll('input, select, textarea')).toHaveLength(1)
    expect(search(wrapper).attributes('placeholder')).toContain('company')

    await search(wrapper).setValue('a')
    expect(wrapper.find('.autocomplete-menu').text()).toBe('Acme')
  })

  it('moves to the guest once a company is picked, keeping the rest locked', async () => {
    const wrapper = await open()
    await pick(wrapper, 'ac')

    expect(wrapper.find('.wizard-chosen').text()).toContain('Acme')
    expect(wrapper.find('.wizard-instruction').text()).toContain('Select the guest')
    expect(locked(wrapper)).toBe(true)

    await pick(wrapper, 'an')
    expect(locked(wrapper)).toBe(false)
    expect(input(wrapper, 'date').element.value).toBe('09/05/2026')
  })

  it('goes on to the trip only with a car, and back again', async () => {
    const wrapper = await open()
    await pick(wrapper, 'ac')
    await pick(wrapper, 'an')
    await submit(wrapper)
    expect(input(wrapper, 'start_kms').exists()).toBe(false)

    await fill(wrapper, { car: '5' })
    await submit(wrapper)
    expect(input(wrapper, 'start_kms').exists()).toBe(true)
    expect(wrapper.findAll('.slip-section > h2').map(h => h.text())).toEqual(['The trip', 'Extras'])
    expect(wrapper.find('.wizard-chosen').text()).toContain('Ann')
    expect(wrapper.find('.wizard-chosen').text()).toContain('Ute')
    expect(api.post).not.toHaveBeenCalled()

    await back(wrapper)
    expect(at()).toBe('/duty-slips/create/guest')
    expect(search(wrapper).element.value).toBe('Ann')
    expect(input(wrapper, 'car').element.value).toBe('5')
  })

  it('changing the company starts the guest again', async () => {
    const wrapper = await open()
    await pick(wrapper, 'ac')
    await pick(wrapper, 'an')
    await wrapper.find('.wizard-back').trigger('click')
    await flushPromises()
    expect(at()).toBe('/duty-slips/create')
    expect(search(wrapper).element.value).toBe('Acme')

    await pick(wrapper, 'other')
    expect(search(wrapper).element.value).toBe('')
    expect(locked(wrapper)).toBe(true)
  })

  it("starts the kilometres from the car's last slip, and keeps a typed reading", async () => {
    const wrapper = await open()
    await toTrip(wrapper, '3')
    expect(input(wrapper, 'start_kms').element.value).toBe('1250')

    const changeCar = async car => {
      await back(wrapper)
      await fill(wrapper, { car })
      await submit(wrapper)
    }
    // Another car without slips clears the filled-in reading
    await changeCar('5')
    expect(input(wrapper, 'start_kms').element.value).toBe('')

    await fill(wrapper, { start_kms: '40' })
    await changeCar('3')
    expect(input(wrapper, 'start_kms').element.value).toBe('40')
  })

  it('adds up the trip as it is typed, and flags a lower end reading', async () => {
    const wrapper = await open()
    await toTrip(wrapper)
    await fill(wrapper, { start_kms: '100', end_kms: '220', start_time: '08:00', end_time: '18:00' })
    expect(wrapper.find('.trip-summary').text()).toBe('120 km, 10 hours')

    await fill(wrapper, { end_kms: '90' })
    expect(wrapper.find('.trip-summary').text()).toContain('lower than the start')
    expect(wrapper.find('button[type="submit"]').attributes('disabled')).toBeDefined()
  })

  it('says what is still needed on each screen', async () => {
    const wrapper = await open()
    const missing = () => wrapper.find('.still-needed')

    await pick(wrapper, 'ac')
    expect(missing().text()).toBe('Still needed: guest, car')

    await pick(wrapper, 'an')
    await fill(wrapper, { car: '5' })
    await submit(wrapper)
    expect(missing().text()).toBe('Still needed: start and end kilometres, start and end time')

    await fill(wrapper, { start_kms: '1', end_kms: '2', start_time: '08:00', end_time: '09:00' })
    expect(missing().exists()).toBe(false)
    expect(wrapper.find('button[type="submit"]').attributes('disabled')).toBeUndefined()
  })

  it('gives each screen its own address', async () => {
    const wrapper = await open()
    expect(at()).toBe('/duty-slips/create')

    await pick(wrapper, 'ac')
    expect(at()).toBe('/duty-slips/create/guest')

    await pick(wrapper, 'an')
    await fill(wrapper, { car: '5' })
    await submit(wrapper)
    expect(at()).toBe('/duty-slips/create/trip')

    // The browser's own back button
    router.back()
    await vi.waitFor(() => expect(at()).toBe('/duty-slips/create/guest'))
    await flushPromises()
    expect(search(wrapper).element.value).toBe('Ann')
  })

  it.each(['guest', 'trip'])('starts over when the %s address is opened on its own', async step => {
    const wrapper = await open(`/duty-slips/create/${step}`)

    expect(at()).toBe('/duty-slips/create')
    expect(search(wrapper).attributes('placeholder')).toContain('company')
  })

  const draftId = () => router.currentRoute.value.query.draft

  it('saves a draft at each step, so a reload carries on', async () => {
    const first = await open()
    await pick(first, 'ac')
    await saved()
    await pick(first, 'an')
    await fill(first, { car: '3' })
    await submit(first)
    await fill(first, { end_kms: '1300' })
    const id = draftId()
    // Leaving saves whatever is still waiting
    first.unmount()
    await flushPromises()
    expect(server.stored.get(id).form.end_kms).toBe(1300)

    const wrapper = await open(`/duty-slips/create/trip?draft=${id}`)

    expect(at()).toBe('/duty-slips/create/trip')
    expect(wrapper.find('.wizard-chosen').text()).toContain('Ann')
    expect(input(wrapper, 'start_kms').element.value).toBe('1250')
    expect(input(wrapper, 'end_kms').element.value).toBe('1300')
    expect(wrapper.text()).toContain('Draft saved')
  })

  it('keeps each new duty slip as its own draft', async () => {
    const first = await open()
    await pick(first, 'ac')
    first.unmount()
    await flushPromises()

    const second = await open()
    expect(search(second).element.value).toBe('')
    await pick(second, 'other')
    await flushPromises()

    expect([...server.stored.values()].map(d => d.companyName)).toEqual(['Acme', 'Other Co'])
  })

  it('says when a draft could not be saved', async () => {
    api.put.mockRejectedValue(new Error('offline'))
    const wrapper = await open()
    await pick(wrapper, 'ac')

    await vi.waitFor(() => expect(wrapper.text()).toContain('Draft not saved'))
  })

  it('does not write over a draft that could not be read', async () => {
    api.get.mockRejectedValue(new Error('offline'))
    const wrapper = await open('/duty-slips/create?draft=old')

    expect(wrapper.text()).toContain('Could not load')
    expect(wrapper.find('form').exists()).toBe(false)
  })

  it('drops anything in a draft that no longer exists', async () => {
    server.add('old', {
      form: { company: 2, guest: 99, guest_name: 'Gone', car: 77, date: '2026-05-01' },
    })
    const wrapper = await open('/duty-slips/create/trip?draft=old')

    expect(at()).toBe('/duty-slips/create/guest')
    expect(search(wrapper).element.value).toBe('')
    expect(input(wrapper, 'car').element.value).toBe('')
  })

  it('discards the draft only once confirmed', async () => {
    const wrapper = await open()
    await pick(wrapper, 'ac')
    await saved()
    await wrapper.find('.wizard-discard').trigger('click')
    expect(api.delete).not.toHaveBeenCalled()

    await wrapper.find('.confirm').trigger('click')
    await flushPromises()

    expect(server.stored.size).toBe(0)
    expect(at()).toBe('/duty-slips/create')
    expect(search(wrapper).element.value).toBe('')
  })

  it('removes the draft once the duty slip is saved', async () => {
    api.post.mockResolvedValue({ data: {} })
    const wrapper = await open()
    await toTrip(wrapper)
    await fill(wrapper, { start_kms: '1', end_kms: '2', start_time: '08:00', end_time: '09:00' })
    await saved()
    await submit(wrapper)
    await wrapper.find('.confirm').trigger('click')
    await flushPromises()

    expect(api.post).toHaveBeenCalled()
    expect(server.stored.size).toBe(0)
  })
})
