import { reactive } from 'vue'
import { describe, expect, it, vi } from 'vitest'
import DutySlipTable from '../src/features/duty-slips/components/DutySlipTable.vue'
import { mountAt, slip } from './helpers'

vi.mock('../src/shared/api/client', () => ({ default: { get: vi.fn() } }))

const source = (invoiceId = null) => reactive({
  invoiceId, invoice: null, slips: [slip(1)], cars: [], companies: [],
  loading: false, loadFailed: false,
  load: vi.fn(), remove: vi.fn(), saveUrl: () => null,
})

describe('DutySlipTable', () => {
  it('loads its source when shown', async () => {
    const given = source()

    await mountAt(DutySlipTable, '/duty-slips', { props: { source: given } })

    expect(given.load).toHaveBeenCalledOnce()
  })

  it('tells the page how many slips are ticked', async () => {
    const { wrapper } = await mountAt(DutySlipTable, '/duty-slips', { props: { source: source() } })

    await wrapper.find('tbody input[type="checkbox"]').setValue(true)

    expect(wrapper.emitted('update:selected').at(-1)).toEqual([[1]])
  })
})
