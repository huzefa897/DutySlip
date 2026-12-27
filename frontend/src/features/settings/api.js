import api from '../../shared/api/client'

export const getSettings = () => api.get('/settings/')
export const updateSettings = data => api.patch('/settings/', data)
