import { createRouter, createWebHistory } from 'vue-router'
import Home from '../features/dashboard/pages/Home.vue'
import DutySlipList from '../features/duty-slips/pages/DutySlipList.vue'
import CreateDutySlip from '../features/duty-slips/pages/CreateDutySlip.vue'
import DutySlipView from '../features/duty-slips/pages/DutySlipView.vue'
import InvoiceEdit from '../features/invoices/pages/InvoiceEdit.vue'
import DutySlipPrint from '../features/duty-slips/pages/DutySlipPrint.vue'
import InvoiceList from '../features/invoices/pages/InvoiceList.vue'
import InvoiceDetail from '../features/invoices/pages/InvoiceDetail.vue'
import CreateInvoice from '../features/invoices/pages/CreateInvoice.vue'
import Cars from '../features/fleet/pages/Cars.vue'
import CarDetail from '../features/fleet/pages/CarDetail.vue'
import Settings from '../features/settings/pages/Settings.vue'
import BackupSettings from '../features/backups/pages/BackupSettings.vue'
import Companies from '../features/companies/pages/Companies.vue'


const routes = [
  { path: '/',                      component: Home },
  { path: '/duty-slips',            component: DutySlipList },
  { path: '/duty-slips/create',     component: CreateDutySlip },
  { path: '/duty-slips/print',      component: DutySlipPrint },
  { path: '/duty-slips/:id',        component: DutySlipView },
  { path: '/invoices',              component: InvoiceList },
  { path: '/invoices/create',       component: CreateInvoice },
  { path: '/invoices/:id/edit',      component: InvoiceEdit },
  { path: '/invoices/:id',          component: InvoiceDetail },
  { path: '/cars',                  component: Cars },
  { path: '/cars/new',              component: CarDetail },
  { path: '/cars/:id',              component: CarDetail },
  { path: '/settings',              component: Settings },
  { path: '/settings/backup',       component: BackupSettings },
  { path: '/companies',             component: Companies },
]

export default createRouter({
  history: createWebHistory(),
  routes,
})
