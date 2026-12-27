// Every page opens without errors and asks the server for what it needs
import { flushPromises, mount } from '@vue/test-utils'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { createMemoryHistory, createRouter } from 'vue-router'
import App from '../src/App.vue'
import client from '../src/shared/api/client'
import router from '../src/router'
import { invoice, slip } from './helpers'

vi.mock('../src/shared/api/client', () => ({
  default: { get: vi.fn(), post: vi.fn(), put: vi.fn(), patch: vi.fn(), delete: vi.fn() },
}))

const full = { ...invoice, company_name: 'Acme', status: 'draft', payment_status: 'unpaid', duty_slips: [slip(1)] }
const DATA = {
  '/duty-slips/': [slip(1)],
  '/duty-slips/1/': slip(1),
  '/cars/': [{ id: 3, name: 'Camry', base_rate: '1', extra_km_rate: '1', extra_hr_rate: '1', outstation_rate: '1' }],
  '/companies/': [{ id: 2, name: 'Acme', abn: '1' }],
  '/invoices/': [full],
  '/invoices/4/': full,
  '/invoices/4/edit/': { invoice, duty_slips: [slip(1)] },
  '/settings/': { name: 'Biz', currency: 'USD', github_repo: '', github_username: '' },
}

// path in the app, then the requests it makes
const PAGES = {
  '/': ['/invoices/', '/settings/', '/duty-slips/'],
  '/duty-slips': ['/settings/', '/duty-slips/'],
  '/duty-slips/create': ['/cars/', '/companies/', '/duty-slips/', '/invoices/', '/settings/'],
  '/duty-slips/print': ['/settings/'],
  '/duty-slips/1': ['/settings/', '/duty-slips/1/'],
  '/invoices': ['/invoices/', '/settings/'],
  '/invoices/create': ['/companies/', '/settings/'],
  '/invoices/4/edit': ['/invoices/4/edit/', '/settings/'],
  '/invoices/4': ['/invoices/4/', '/settings/', '/duty-slips/'],
  '/cars': ['/cars/', '/settings/'],
  '/cars/new': ['/companies/', '/settings/'],
  '/cars/3': ['/cars/3/', '/cars/3/price-history/', '/cars/3/rates/', '/companies/', '/settings/'],
  '/settings': ['/settings/'],
  '/settings/backup': ['/settings/'],
  '/companies': ['/cars/', '/companies/', '/settings/'],
}

let wrapper
afterEach(() => wrapper?.unmount())

describe('every page loads', () => {
  it.each(Object.entries(PAGES))('%s', async (path, expected) => {
    vi.clearAllMocks()
    client.get.mockImplementation(async url => {
      if (!(url in DATA)) throw new Error(`no data for ${url}`)
      return { data: structuredClone(DATA[url]) }
    })
    const problems = []
    const memory = createRouter({ history: createMemoryHistory(), routes: router.options.routes })
    memory.push(path)
    await memory.isReady()
    wrapper = mount(App, {
      global: {
        plugins: [memory],
        config: {
          errorHandler: error => problems.push(String(error)),
          warnHandler: message => problems.push(message),
        },
      },
    })
    await flushPromises()

    expect(problems).toEqual([])
    expect([...new Set(client.get.mock.calls.map(([url]) => url))].sort()).toEqual([...expected].sort())
  })
})
