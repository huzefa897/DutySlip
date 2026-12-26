// Adds `has-more` to a scrolling element while there is content below the fold
function update(el) {
  el.classList.toggle('has-more', el.scrollHeight - el.scrollTop - el.clientHeight > 2)
}

export default {
  mounted(el) {
    const onChange = () => update(el)
    const observer = new ResizeObserver(onChange)
    observer.observe(el)
    el.addEventListener('scroll', onChange, { passive: true })
    el.cleanupScrollHint = () => {
      observer.disconnect()
      el.removeEventListener('scroll', onChange)
    }
    update(el)
  },
  updated: update,
  unmounted(el) {
    el.cleanupScrollHint?.()
  },
}
