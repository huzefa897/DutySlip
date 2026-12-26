import { describe, expect, it } from 'vitest'
import router from '../src/router/index'

describe('routes', () => {
  it('keeps every path, each with a page', () => {
    const routes = router.options.routes
    expect(routes.map(route => route.path)).toEqual([
      '/', '/duty-slips', '/duty-slips/create/:step(guest|trip)?', '/duty-slips/print', '/duty-slips/:id',
      '/invoices', '/invoices/create', '/invoices/:id/edit', '/invoices/:id',
      '/cars', '/cars/new', '/cars/:id', '/settings', '/settings/backup', '/companies',
    ])
    expect(routes.every(route => route.component)).toBe(true)
  })
})
