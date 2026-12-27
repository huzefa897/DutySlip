import api from '../../shared/api/client'
import { downloadBase } from '../../shared/api/downloadBase'

export const invoiceFileUrl = (id, kind) => `${downloadBase}/invoices/${id}/${kind}/`
export const invoiceEditUrl = id => `/invoices/${id}/edit/`
export const invoiceEditSlipUrl = (id, slipId) => `${invoiceEditUrl(id)}${slipId}/`

export const listInvoices = () => api.get('/invoices/')
export const getInvoice = id => api.get(`/invoices/${id}/`)
export const createInvoice = data => api.post('/invoices/', data)
export const deleteInvoice = id => api.delete(`/invoices/${id}/`)
export const getInvoiceEdit = id => api.get(invoiceEditUrl(id))
export const setInvoiceStatus = (id, data) => api.patch(`/invoices/${id}/status/`, data)
export const setPaymentStatus = (id, data) => api.patch(`/invoices/${id}/payment-status/`, data)
export const assignDutySlips = (id, data) => api.post(`/invoices/${id}/assign/`, data)
export const getInvoicePdf = (id, config) => api.get(`/invoices/${id}/pdf/`, config)
export const getBulkInvoicePdf = (data, config) => api.post('/invoices/bulk-pdf/', data, config)
export const getBulkInvoiceExcel = (data, config) => api.post('/invoices/bulk-excel/', data, config)
