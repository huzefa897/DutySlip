// Every create and edit asks before it saves
import { flushPromises } from '@vue/test-utils'
import { beforeEach, describe, expect, it, vi } from 'vitest'
import api from '../src/shared/api/client'
import BackupSettings from '../src/features/backups/pages/BackupSettings.vue'
import Companies from '../src/features/companies/pages/Companies.vue'
import DutySlipFormModal from '../src/features/duty-slips/components/DutySlipFormModal.vue'
import CreateDutySlip from '../src/features/duty-slips/pages/CreateDutySlip.vue'
import CreateInvoice from '../src/features/invoices/pages/CreateInvoice.vue'
import Settings from '../src/features/settings/pages/Settings.vue'
import { mountAt, slip, stubs } from './helpers'
import { mount } from '@vue/test-utils'

vi.mock('../src/shared/api/client', () => ({ default: { get: vi.fn(), post: vi.fn(), put: vi.fn(), patch: vi.fn() } }))

beforeEach(() => {
  vi.clearAllMocks()
  for (const method of ['post', 'put', 'patch']) api[method].mockResolvedValue({ data: {} })
  api.get.mockImplementation(async url => ({
    data: url === '/settings/' ? { name: 'Me', currency: 'USD', github_username: 'me', github_repo: 'r' } : [],
  }))
})

const saves = () => [...api.post.mock.calls, ...api.put.mock.calls, ...api.patch.mock.calls]

async function expectConfirmFirst(wrapper, act) {
  await act()
  await flushPromises()
  expect(saves()).toHaveLength(0)

  await wrapper.find('.confirm').trigger('click')
  await flushPromises()
  expect(saves()).toHaveLength(1)
}

const submit = wrapper => () => wrapper.find('form').trigger('submit')
const press = (wrapper, text) => wrapper.findAll('button').find(b => b.text().includes(text)).trigger('click')

describe('asks before saving', () => {
  it.each([
    ['new invoice', CreateInvoice],
    ['new duty slip', CreateDutySlip],
    ['business settings', Settings],
  ])('%s', async (_, page) => {
    const { wrapper } = await mountAt(page, '/invoices')
    // The duty slip form saves from its last screen, which needs the earlier ones
    const save = page === CreateDutySlip
      ? async () => { wrapper.vm.$.setupState.submit() }
      : submit(wrapper)

    await expectConfirmFirst(wrapper, save)
  })

  it('new company', async () => {
    const { wrapper } = await mountAt(Companies, '/invoices')
    wrapper.vm.$.setupState.openCreate()
    await flushPromises()

    await expectConfirmFirst(wrapper, submit(wrapper))
  })

  it('company car rate', async () => {
    const { wrapper } = await mountAt(Companies, '/invoices')
    wrapper.vm.$.setupState.rateForm.car = 3

    await expectConfirmFirst(wrapper, async () => { wrapper.vm.$.setupState.saveRate(2) })
  })

  it.each([
    ['on a new invoice', CreateInvoice],
    ['on a new duty slip', CreateDutySlip],
  ])('new guest %s', async (_, page) => {
    const { wrapper } = await mountAt(page, '/invoices')

    await expectConfirmFirst(wrapper, async () => { wrapper.vm.$.setupState.addGuest('Ann') })
  })

  it('edited duty slip', async () => {
    const wrapper = mount(DutySlipFormModal, {
      props: { dutySlip: slip(1) },
      global: { stubs: { ...stubs, DutySlipFormModal: false } },
    })
    await flushPromises()

    await expectConfirmFirst(wrapper, submit(wrapper))
  })

  it('backup repository', async () => {
    const { wrapper } = await mountAt(BackupSettings, '/invoices')

    await expectConfirmFirst(wrapper, () => press(wrapper, 'Save'))
  })

  it('saves nothing when cancelled', async () => {
    const { wrapper } = await mountAt(Settings, '/invoices')
    await submit(wrapper)()

    wrapper.findComponent(stubs.ConfirmDialog).vm.$emit('cancel')
    await flushPromises()

    expect(saves()).toHaveLength(0)
  })
})
