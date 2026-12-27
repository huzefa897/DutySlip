import { describe, expect, it } from 'vitest'
import { ref } from 'vue'
import { useSelection } from '../src/shared/composables/useSelection'

const rows = ids => ids.map(id => ({ id }))

function setup() {
  const selected = ref([])
  return { selected, ...useSelection(selected, ref(rows([1, 2, 3])), ref(rows([1, 2]))) }
}

describe('useSelection', () => {
  it('ticks and unticks one row', () => {
    const list = setup()
    list.toggle(3, true)
    expect(list.isSelected(3)).toBe(true)
    list.toggle(3, false)
    expect(list.selected.value).toEqual([])
  })

  it('ticks the page without losing or repeating other rows', () => {
    const list = setup()
    list.toggle(3, true)
    list.toggle(1, true)
    list.toggleVisible(true)
    expect(list.selected.value).toEqual([3, 1, 2])
    expect(list.allVisibleSelected.value).toBe(true)
    list.toggleVisible(false)
    expect(list.selected.value).toEqual([3])
  })

  it('selects every filtered row, then clears', () => {
    const list = setup()
    list.selectAll()
    expect(list.selected.value).toEqual([1, 2, 3])
    list.clear()
    expect(list.selected.value).toEqual([])
    expect(list.allVisibleSelected.value).toBe(false)
  })
})
