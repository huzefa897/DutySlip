import { flushPromises, mount } from '@vue/test-utils'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import CarModel from '../src/features/fleet/components/CarModel.vue'

const ID = '53e59ae1c5a2495bb80ef7da99e2595a'
const props = { link: `https://sketchfab.com/models/${ID}`, name: 'Innova' }

let init
let api
let listener

const connection = value => Object.defineProperty(navigator, 'connection', { value, configurable: true })

beforeEach(() => {
  delete window.Sketchfab
  api = {
    start: vi.fn(),
    addEventListener: vi.fn((name, run) => { listener = { name, run } }),
    getCameraLookAt: done => done(null, { position: [10, 0, 4], target: [0, 0, 2] }),
    setCameraLookAt: vi.fn(),
  }
  init = vi.fn((uid, options) => options.success(api))
})

afterEach(() => {
  delete window.Sketchfab
  delete navigator.connection
  document.querySelectorAll('script[src*="sketchfab-viewer"]').forEach(script => script.remove())
})

const viewer = () => { window.Sketchfab = vi.fn(function () { this.init = init }) }

describe('car 3D model', () => {
  it('starts turning, with the camera pulled back', async () => {
    viewer()
    mount(CarModel, { props })
    await flushPromises()

    expect(init).toHaveBeenCalledWith(ID, expect.objectContaining({ autostart: 1, autospin: 0.2 }))
    expect(listener.name).toBe('viewerready')
    listener.run()
    // Scaled about the point it looks at
    expect(api.setCameraLookAt).toHaveBeenCalledWith([10, 0, 4], [0, 0, 2], 0)
  })

  it.each([
    ['a 3G connection', { effectiveType: '3g' }],
    ['data saving', { effectiveType: '4g', saveData: true }],
  ])('waits to be asked on %s', async (_, state) => {
    viewer()
    connection(state)
    const wrapper = mount(CarModel, { props })

    expect(init).not.toHaveBeenCalled()
    expect(wrapper.find('iframe').exists()).toBe(false)
    await wrapper.find('button').trigger('click')
    await flushPromises()

    expect(init).toHaveBeenCalledOnce()
    expect(wrapper.find('iframe').exists()).toBe(true)
  })

  it('offers a place to add one when the car has no link', () => {
    viewer()
    const wrapper = mount(CarModel, { props: { link: '', name: 'Ute' } })

    expect(wrapper.text()).toContain('No 3D model yet')
    expect(wrapper.find('iframe').exists()).toBe(false)
    expect(init).not.toHaveBeenCalled()
  })

  it('shows the plain embed if the viewer script cannot load', async () => {
    // The test browser refuses to load outside scripts, as if offline
    vi.spyOn(console, 'error').mockImplementation(() => {})
    const wrapper = mount(CarModel, { props, attachTo: document.body })

    await vi.waitFor(() => expect(wrapper.find('iframe').attributes('src'))
      .toBe(`https://sketchfab.com/models/${ID}/embed?autostart=1&autospin=0.2`))
    wrapper.unmount()
  })
})
