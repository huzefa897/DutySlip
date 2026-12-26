import api from '../../shared/api/client'

// The server still calls duty slips "trips"
export const dutySlipUrl = id => `/trips/${id}/`

export const listDutySlips = () => api.get('/trips/')
export const getDutySlip = id => api.get(dutySlipUrl(id))
export const createDutySlip = data => api.post('/trips/', data)
// Takes a URL because a slip can also be changed through its invoice
export const saveDutySlip = (url, data) => api.put(url, data)
export const deleteDutySlip = url => api.delete(url)
export const exportDutySlips = config => api.get('/trips/excel/', config)
