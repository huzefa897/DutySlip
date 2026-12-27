import api from '../../shared/api/client'

export const listCars = () => api.get('/cars/')
export const createCar = data => api.post('/cars/', data)
export const updateCar = (id, data) => api.put(`/cars/${id}/`, data)
export const deleteCar = id => api.delete(`/cars/${id}/`)
