// Unfinished new duty slips, saved on the server until saved or discarded
import { ref } from 'vue'
import { deleteDraft, getDraft, listDrafts, putDraft } from './api'

// Newest first, as far as they have been loaded
export const drafts = ref([])
export const hasMore = ref(false)
export const loading = ref(false)
export const failed = ref(false)
let page = 0

// Ids made here that the server has never heard of
const unsaved = new Set()

export function newDraftId() {
  const id = Date.now().toString(36) + Math.random().toString(36).slice(2, 8)
  unsaved.add(id)
  return id
}

export async function loadDrafts({ restart = false } = {}) {
  if (loading.value) return
  if (restart) page = 0
  else if (page && !hasMore.value) return
  loading.value = true
  failed.value = false
  try {
    const { data } = await listDrafts(page + 1)
    // A save since the last page may have pushed one along
    const seen = new Set(page ? drafts.value.map(draft => draft.id) : [])
    drafts.value = [
      ...(page ? drafts.value : []),
      ...data.results.filter(draft => !seen.has(draft.id)),
    ]
    hasMore.value = Boolean(data.next)
    page += 1
  } catch {
    failed.value = true
  } finally {
    loading.value = false
  }
}

const notFound = error => error.response?.status === 404

// What was saved under this id, or null
export async function findDraft(id) {
  if (unsaved.has(id)) return null
  try {
    return (await getDraft(id)).data.data
  } catch (error) {
    if (notFound(error)) return null
    throw error
  }
}

// One change at a time, so an older save can't land after a newer one
let queue = Promise.resolve()
function inOrder(task) {
  const run = queue.then(task)
  queue = run.catch(() => {})
  return run
}

export const saveDraft = (id, data) => inOrder(async () => {
  const saved = (await putDraft(id, data)).data
  unsaved.delete(id)
  drafts.value = [saved, ...drafts.value.filter(draft => draft.id !== id)]
})

export const removeDraft = id => inOrder(async () => {
  if (unsaved.has(id)) return
  try {
    await deleteDraft(id)
  } catch (error) {
    if (!notFound(error)) throw error
  }
  drafts.value = drafts.value.filter(draft => draft.id !== id)
  // The pages have shifted
  if (hasMore.value) await loadDrafts({ restart: true })
})
