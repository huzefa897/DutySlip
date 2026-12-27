import { computed } from 'vue'

// Ticked rows of a list. `selected` holds ids, `shown` is every row left by the
// filters and `visible` is the page on screen.
export function useSelection(selected, shown, visible) {
  const isSelected = id => selected.value.includes(id)

  function selectAll() {
    selected.value = shown.value.map(row => row.id)
  }

  function clear() {
    selected.value = []
  }

  function toggle(id, checked) {
    selected.value = checked
      ? [...selected.value, id]
      : selected.value.filter(other => other !== id)
  }

  function toggleVisible(checked) {
    const ids = visible.value.map(row => row.id)
    selected.value = checked
      ? [...new Set([...selected.value, ...ids])]
      : selected.value.filter(id => !ids.includes(id))
  }

  const allVisibleSelected = computed(() =>
    visible.value.length > 0 && visible.value.every(row => isSelected(row.id)))

  return { selected, isSelected, selectAll, clear, toggle, toggleVisible, allVisibleSelected }
}
