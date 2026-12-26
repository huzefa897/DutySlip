import { flushPromises } from '@vue/test-utils'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import BottomNav from '../src/layouts/BottomNav.vue'
import { removeDraft } from '../src/features/duty-slips/draft'
import router from '../src/router/index'
import api from '../src/shared/api/client'
import { draftServer } from './draftServer'
import { mountAt } from './helpers'

vi.mock('../src/shared/api/client', () => ({ default: { get: vi.fn(), delete: vi.fn() } }))
vi.stubGlobal('matchMedia', () => ({ matches: false, addEventListener() {}, removeEventListener() {} }))

let server
beforeEach(() => {
  vi.clearAllMocks()
  server = draftServer()
  api.get.mockImplementation(url => server.get(url))
  api.delete.mockImplementation(url => server.delete(url))
})

const draft = (company, guest = '') => ({ companyName: company, form: { guest_name: guest, date: '2026-05-01' } })
const open = async () => (await mountAt(BottomNav, '/duty-slips')).wrapper
const links = wrapper => wrapper.findAll('.nav-drafts__item')
async function toggle(wrapper) {
  await wrapper.find('.nav-drafts__heading').trigger('click')
  await flushPromises()
}

describe('drafts in the sidebar', () => {
  it('fetches nothing until opened', async () => {
    server.add('a', draft('Acme', 'Ann'))
    server.add('b', draft('Other Co'))
    const wrapper = await open()

    expect(wrapper.find('.nav-drafts__heading').text()).toBe('Drafts')
    expect(api.get).not.toHaveBeenCalled()

    await toggle(wrapper)
    expect(links(wrapper).map(l => l.text())).toEqual(['Other Co2026-05-01', 'Acme - Ann2026-05-01'])
    expect(links(wrapper)[1].attributes('href')).toBe('/duty-slips/create/trip?draft=a')

    await removeDraft('b')
    await flushPromises()
    expect(links(wrapper)).toHaveLength(1)
  })

  it('says when there are none, or they cannot be fetched', async () => {
    const wrapper = await open()
    await toggle(wrapper)
    expect(wrapper.find('.nav-drafts').text()).toContain('No drafts')

    await toggle(wrapper)
    api.get.mockRejectedValue(new Error('offline'))
    await toggle(wrapper)
    expect(wrapper.find('.nav-drafts').text()).toContain('Could not load drafts')
  })

  it('fetches the next page as the list is scrolled to its end', async () => {
    for (let i = 0; i < 25; i++) server.add(`d${i}`, draft('Acme'))
    const wrapper = await open()
    await toggle(wrapper)
    expect(links(wrapper)).toHaveLength(10)

    const list = wrapper.find('.nav-drafts__list')
    const scrollTo = async top => {
      Object.defineProperties(list.element, {
        scrollHeight: { value: 500, configurable: true },
        clientHeight: { value: 200, configurable: true },
        scrollTop: { value: top, configurable: true },
      })
      await list.trigger('scroll')
      await flushPromises()
    }
    await scrollTo(100)
    expect(api.get).toHaveBeenCalledTimes(1)

    await scrollTo(300)
    expect(api.get).toHaveBeenLastCalledWith('/duty-slip-drafts/?page=2')
    expect(links(wrapper)).toHaveLength(20)
  })
})

describe('a new duty slip address', () => {
  it('is given a draft of its own, kept from step to step', async () => {
    await router.push('/duty-slips/create')
    const first = router.currentRoute.value.query.draft
    expect(first).toBeTruthy()

    await router.push('/duty-slips')
    await router.push('/duty-slips/create')
    expect(router.currentRoute.value.query.draft).not.toBe(first)
  })
})
