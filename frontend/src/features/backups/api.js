import api from '../../shared/api/client'

export const backupDownloadUrl = `${import.meta.env.VITE_API_URL || '/api'}/backup/`

export const pushBackup = () => api.post('/backup/github/push/')
export const listBackups = () => api.get('/backup/github/list/')
export const restoreFromGithub = data => api.post('/backup/github/restore/', data)
export const restoreBackup = (data, config) => api.post('/restore/', data, config)
