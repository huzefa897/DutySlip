import api from '../../shared/api/client'

export const listCompanies = () => api.get('/companies/')
export const createCompany = data => api.post('/companies/', data)
export const updateCompany = (id, data) => api.put(`/companies/${id}/`, data)
export const deleteCompany = id => api.delete(`/companies/${id}/`)

export const listCompanyRates = id => api.get(`/companies/${id}/rates/`)
export const saveCompanyRate = (id, data) => api.post(`/companies/${id}/rates/`, data)
export const deleteCompanyRate = (id, carId) => api.delete(`/companies/${id}/rates/${carId}/`)

// The server still calls guests "parties"
export const listGuests = id => api.get(`/companies/${id}/parties/`)
export const createGuest = (id, data) => api.post(`/companies/${id}/parties/`, data)
export const listInvoiceGuests = id => api.get(`/companies/${id}/invoice-parties/`)
export const createInvoiceGuest = (id, data) => api.post(`/companies/${id}/invoice-parties/`, data)
