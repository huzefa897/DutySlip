/* eslint-disable vue/one-component-per-file, vue/require-prop-types */
import { flushPromises, mount } from '@vue/test-utils'
import { defineComponent, h } from 'vue'
import { createMemoryHistory, createRouter } from 'vue-router'

// Page tests must not fetch Sketchfab's viewer script
window.Sketchfab = class { init() {} }

export const slip = (id, extra = {}) => ({
  id, date: `2026-04-0${id}`, guest_name: `Guest ${id}`, guest: 1,
  company: 2, company_name: 'Acme', car: 3, car_name: 'Camry', duty_type: 'regular',
  total_kms: 10, extra_hrs: 0, amount: '100.00', driver_bhatta: '0', parking: '0',
  invoice: 4, invoice_created_at: '2026-04-30T00:00:00Z', invoice_number: 'ST/786/004', ...extra,
})

export const invoice = {
  id: 4, number: 'ST/786/004', guest_name: 'Guest 1', company: 2, duty_type: 'regular',
  total: '200.00', created_at: '2026-04-30T00:00:00Z',
}

// Stand-ins for the parts that open in popovers or call the server themselves
export const stubs = {
  teleport: true,
  // reka's portals render nothing through the teleport stub
  HoverCardPortal: defineComponent({
    setup: (_, { slots }) => () => slots.default?.(),
  }),
  DropdownMenuPortal: defineComponent({
    setup: (_, { slots }) => () => slots.default?.(),
  }),
  TooltipPortal: defineComponent({
    setup: (_, { slots }) => () => slots.default?.(),
  }),
  PopoverPortal: defineComponent({
    setup: (_, { slots }) => () => slots.default?.(),
  }),
  RowActionMenu: defineComponent({
    props: { showAssign: Boolean },
    emits: ['edit', 'delete', 'assign'],
    setup: (props, { emit }) => () => h('div', [
      h('button', { class: 'row-edit', onClick: () => emit('edit') }),
      h('button', { class: 'row-delete', onClick: () => emit('delete') }),
      props.showAssign ? h('button', { class: 'row-assign', onClick: () => emit('assign') }) : null,
    ]),
  }),
  ConfirmDialog: defineComponent({
    props: { visible: Boolean },
    emits: ['confirm', 'cancel'],
    setup: (props, { emit }) => () =>
      props.visible ? h('button', { class: 'confirm', onClick: () => emit('confirm') }) : null,
  }),
  DutySlipFormModal: defineComponent({
    name: 'DutySlipFormModal',
    props: ['dutySlip', 'guestName', 'companyId', 'invoiceId', 'lockedDutyType', 'saveUrl'],
    emits: ['close', 'saved'],
    setup: () => () => h('div', { class: 'duty-slip-form' }),
  }),
}

export async function mountAt(component, path, options = {}) {
  const page = { render: () => null }
  const router = createRouter({
    history: createMemoryHistory(),
    routes: ['/duty-slips', '/duty-slips/create/:step(guest|trip)?', '/duty-slips/print', '/duty-slips/:id', '/invoices', '/invoices/:id', '/invoices/:id/edit', '/cars', '/cars/new', '/cars/:id']
      .map(route => ({ path: route, component: page })),
  })
  router.push(path)
  await router.isReady()
  const wrapper = mount(component, { ...options, global: { plugins: [router], stubs } })
  await flushPromises()
  return { wrapper, router }
}
