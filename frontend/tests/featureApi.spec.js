import { beforeEach, describe, expect, it, vi } from 'vitest'
import client from '../src/shared/api/client'
import * as backups from '../src/features/backups/api'
import * as companies from '../src/features/companies/api'
import * as dutySlips from '../src/features/duty-slips/api'
import * as fleet from '../src/features/fleet/api'
import * as invoices from '../src/features/invoices/api'
import * as settings from '../src/features/settings/api'

vi.mock('../src/shared/api/client', () => ({
  default: { get: vi.fn(), post: vi.fn(), put: vi.fn(), patch: vi.fn(), delete: vi.fn() },
}))

const data = { a: 1 }
const config = { responseType: 'blob' }

// [call, method, exact arguments]
const CALLS = [
  [() => companies.listCompanies(), 'get', ['/companies/']],
  [() => companies.createCompany(data), 'post', ['/companies/', data]],
  [() => companies.updateCompany(2, data), 'put', ['/companies/2/', data]],
  [() => companies.deleteCompany(2), 'delete', ['/companies/2/']],
  [() => companies.listCompanyRates(2), 'get', ['/companies/2/rates/']],
  [() => companies.saveCompanyRate(2, data), 'post', ['/companies/2/rates/', data]],
  [() => companies.deleteCompanyRate(2, 3), 'delete', ['/companies/2/rates/3/']],
  [() => companies.listGuests(2), 'get', ['/companies/2/guests/']],
  [() => companies.createGuest(2, data), 'post', ['/companies/2/guests/', data]],
  [() => companies.listInvoiceGuests(2), 'get', ['/companies/2/invoice-guests/']],
  [() => companies.createInvoiceGuest(2, data), 'post', ['/companies/2/invoice-guests/', data]],
  [() => fleet.listCars(), 'get', ['/cars/']],
  [() => fleet.getCar(3), 'get', ['/cars/3/']],
  [() => fleet.listCarRates(3), 'get', ['/cars/3/rates/']],
  [() => fleet.listPriceHistory(3), 'get', ['/cars/3/price-history/']],
  [() => fleet.createCar(data), 'post', ['/cars/', data]],
  [() => fleet.updateCar(3, data), 'put', ['/cars/3/', data]],
  [() => fleet.deleteCar(3), 'delete', ['/cars/3/']],
  [() => dutySlips.listDutySlips(), 'get', ['/duty-slips/']],
  [() => dutySlips.getDutySlip(5), 'get', ['/duty-slips/5/']],
  [() => dutySlips.createDutySlip(data), 'post', ['/duty-slips/', data]],
  [() => dutySlips.saveDutySlip(dutySlips.dutySlipUrl(5), data), 'put', ['/duty-slips/5/', data]],
  [() => dutySlips.deleteDutySlip(dutySlips.dutySlipUrl(5)), 'delete', ['/duty-slips/5/']],
  [() => dutySlips.exportDutySlips(config), 'get', ['/duty-slips/excel/', config]],
  [() => invoices.listInvoices(), 'get', ['/invoices/']],
  [() => invoices.getInvoice(4), 'get', ['/invoices/4/']],
  [() => invoices.createInvoice(data), 'post', ['/invoices/', data]],
  [() => invoices.deleteInvoice(4), 'delete', ['/invoices/4/']],
  [() => invoices.getInvoiceEdit(4), 'get', ['/invoices/4/edit/']],
  [() => invoices.setInvoiceStatus(4, data), 'patch', ['/invoices/4/status/', data]],
  [() => invoices.setPaymentStatus(4, data), 'patch', ['/invoices/4/payment-status/', data]],
  [() => invoices.assignDutySlips(4, data), 'post', ['/invoices/4/assign/', data]],
  [() => invoices.getInvoicePdf(4, config), 'get', ['/invoices/4/pdf/', config]],
  [() => invoices.getBulkInvoicePdf(data, config), 'post', ['/invoices/bulk-pdf/', data, config]],
  [() => invoices.getBulkInvoiceExcel(data, config), 'post', ['/invoices/bulk-excel/', data, config]],
  [() => settings.getSettings(), 'get', ['/settings/']],
  [() => settings.updateSettings(data), 'patch', ['/settings/', data]],
  [() => backups.pushBackup(), 'post', ['/backup/github/push/']],
  [() => backups.listBackups(), 'get', ['/backup/github/list/']],
  [() => backups.restoreFromGithub(data), 'post', ['/backup/github/restore/', data]],
  [() => backups.restoreBackup(data, config), 'post', ['/restore/', data, config]],
]

describe('feature API functions', () => {
  beforeEach(() => vi.clearAllMocks())

  it.each(CALLS)('%s', (call, method, args) => {
    call()
    expect(client[method].mock.calls).toEqual([args])
  })

  it('builds the links the browser opens itself', () => {
    expect(backups.backupDownloadUrl).toBe('/api/backup/')
    expect(invoices.invoiceFileUrl(4, 'pdf')).toBe('/api/invoices/4/pdf/')
    expect(invoices.invoiceEditSlipUrl(4, 5)).toBe('/invoices/4/edit/5/')
  })
})
