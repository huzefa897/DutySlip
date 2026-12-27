import { flushPromises, mount } from '@vue/test-utils'
import { afterEach, describe, expect, it } from 'vitest'
import CarModel from '../src/features/fleet/components/CarModel.vue'

const ID = '53e59ae1c5a2495bb80ef7da99e2595a'
const props = { link: `https://sketchfab.com/models/${ID}`, name: 'Innova' }
const EMBED = `https://sketchfab.com/models/${ID}/embed?autostart=1&autospin=0.2`

const connection = value => Object.defineProperty(navigator, 'connection', { value, configurable: true })

afterEach(() => delete navigator.connection)

describe('car 3D model', () => {
  it('shows the embed turning, without running outside scripts in the app', () => {
    const wrapper = mount(CarModel, { props, attachTo: document.body })

    expect(wrapper.find('iframe').attributes('src')).toBe(EMBED)
    expect(document.querySelector('script[src*="sketchfab"]')).toBeNull()
    wrapper.unmount()
  })

  it.each([
    ['a 3G connection', { effectiveType: '3g' }],
    ['data saving', { effectiveType: '4g', saveData: true }],
  ])('waits to be asked on %s', async (_, state) => {
    connection(state)
    const wrapper = mount(CarModel, { props })

    expect(wrapper.find('iframe').exists()).toBe(false)
    await wrapper.find('button').trigger('click')
    await flushPromises()

    expect(wrapper.find('iframe').attributes('src')).toBe(EMBED)
  })

  it('offers a place to add one when the car has no link', () => {
    const wrapper = mount(CarModel, { props: { link: '', name: 'Ute' } })

    expect(wrapper.text()).toContain('No 3D model yet')
    expect(wrapper.find('iframe').exists()).toBe(false)
  })
})
