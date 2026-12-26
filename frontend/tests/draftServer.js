// A stand-in for the draft endpoints
export function draftServer() {
  const stored = new Map()
  const missing = () => Promise.reject(Object.assign(new Error('missing'), { response: { status: 404 } }))
  const id = url => url.match(/^\/duty-slip-drafts\/([^/?]+)\//)?.[1]

  return {
    stored,
    add: (key, data) => stored.set(key, data),
    get(url) {
      if (url.startsWith('/duty-slip-drafts/?')) {
        const page = Number(url.split('=')[1])
        const all = [...stored].reverse().map(([key, data]) => ({ id: key, data }))
        return Promise.resolve({ data: { results: all.slice((page - 1) * 10, page * 10), next: all.length > page * 10 } })
      }
      return stored.has(id(url)) ? Promise.resolve({ data: { id: id(url), data: stored.get(id(url)) } }) : missing()
    },
    put(url, { data }) {
      stored.delete(id(url))
      stored.set(id(url), data)
      return Promise.resolve({ data: { id: id(url), data } })
    },
    delete: url => (stored.delete(id(url)) ? Promise.resolve({}) : missing()),
  }
}
