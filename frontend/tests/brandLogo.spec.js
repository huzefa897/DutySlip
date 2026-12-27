import { describe, expect, it } from 'vitest'
import BottomNav from '../src/layouts/BottomNav.vue'
import { mountAt } from './helpers'

describe('sidebar brand', () => {
  it('shows the logo in place of the placeholder', async () => {
    const { wrapper } = await mountAt(BottomNav, '/duty-slips')

    const logo = wrapper.find('.nav-brand img')
    expect(logo.attributes('src')).toContain('brand-logo')
    expect(logo.attributes('alt')).toBeTruthy()
    expect(wrapper.text()).not.toContain('Your Logo')
  })
})
