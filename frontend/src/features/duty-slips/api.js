import api from '../../shared/api/client'

// The server still calls duty slips "dutySlips"
export const dutySlipUrl = id => `/duty-slips/${id}/`

export const listDutySlips = () => api.get('/duty-slips/')
// Named slips come with the business details they were created with
export const getDutySlipDocuments = ids => api.get(`/duty-slips/?ids=${ids.join(',')}`)
export const getDutySlip = id => api.get(dutySlipUrl(id))
export const createDutySlip = data => api.post('/duty-slips/', data)
// Takes a URL because a slip can also be changed through its invoice
export const saveDutySlip = (url, data) => api.put(url, data)
export const deleteDutySlip = url => api.delete(url)
export const exportDutySlips = config => api.get('/duty-slips/excel/', config)

// Unfinished duty slips, newest first, a page at a time
export const listDrafts = page => api.get(`/duty-slip-drafts/?page=${page}`)
export const getDraft = id => api.get(`/duty-slip-drafts/${id}/`)
export const putDraft = (id, data) => api.put(`/duty-slip-drafts/${id}/`, { data })
export const deleteDraft = id => api.delete(`/duty-slip-drafts/${id}/`)
