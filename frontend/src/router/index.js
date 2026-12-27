import { createRouter, createWebHistory } from 'vue-router'
import Home from '../features/dashboard/pages/Home.vue'
import TripList from '../features/duty-slips/pages/TripList.vue'
import CreateTrip from '../features/duty-slips/pages/CreateTrip.vue'
import DutySlipView from '../features/duty-slips/pages/DutySlipView.vue'
import InvoiceEdit from '../features/invoices/pages/InvoiceEdit.vue'
import DutySlipPrint from '../features/duty-slips/pages/DutySlipPrint.vue'
import InvoiceList from '../features/invoices/pages/InvoiceList.vue'
import InvoiceDetail from '../features/invoices/pages/InvoiceDetail.vue'
import CreateInvoice from '../features/invoices/pages/CreateInvoice.vue'
import Cars from '../features/fleet/pages/Cars.vue'
import Settings from '../features/settings/pages/Settings.vue'
import BackupSettings from '../features/backups/pages/BackupSettings.vue'
import Companies from '../features/companies/pages/Companies.vue'


const routes = [
  { path: '/',                      component: Home },
  { path: '/duty-slips',            component: TripList },
  { path: '/duty-slips/create',     component: CreateTrip },
  { path: '/duty-slips/print',      component: DutySlipPrint },
  { path: '/duty-slips/:id',        component: DutySlipView },
  { path: '/invoices',              component: InvoiceList },
  { path: '/invoices/create',       component: CreateInvoice },
  { path: '/invoices/:id/edit',      component: InvoiceEdit },
  { path: '/invoices/:id',          component: InvoiceDetail },
  { path: '/cars',                  component: Cars },
  { path: '/settings',              component: Settings },
  { path: '/settings/backup',       component: BackupSettings },
  { path: '/companies',             component: Companies },
]

export default createRouter({
  history: createWebHistory(),
  routes,
})
