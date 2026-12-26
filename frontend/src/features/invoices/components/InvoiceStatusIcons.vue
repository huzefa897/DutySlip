<template>
  <HoverCardRoot
    :open-delay="150"
    :close-delay="100"
  >
    <HoverCardTrigger as-child>
      <button
        type="button"
        class="status-icons"
        :aria-label="`${status.label}, ${payment.label}`"
      >
        <component
          :is="status.icon"
          :size="18"
          class="status-icons__item"
        />
        <component
          :is="payment.icon"
          :size="18"
          class="status-icons__item"
          :class="{ 'status-icons__item--paid': invoice.payment_status === 'paid' }"
        />
      </button>
    </HoverCardTrigger>
    <HoverCardPortal>
      <HoverCardContent
        class="status-card"
        :side-offset="6"
      >
        <h4>Invoice status</h4>
        <div
          v-for="row in rows"
          :key="row.label"
          class="status-card__row"
        >
          <span class="status-card__name">{{ row.user }}</span>
          <span class="status-card__date">{{ row.date }}</span>
          <component
            :is="row.badge"
            :status="row.value"
          />
        </div>
      </HoverCardContent>
    </HoverCardPortal>
  </HoverCardRoot>
</template>

<script setup>
import { formatDate } from '../../../shared/utils/date'
import { CircleCheck, Clock, FileCheck, FilePen } from '@lucide/vue'
import { HoverCardContent, HoverCardPortal, HoverCardRoot, HoverCardTrigger } from 'reka-ui'
import { computed } from 'vue'
import PaymentStatusBadge from './PaymentStatusBadge.vue'
import StatusBadge from './StatusBadge.vue'

const props = defineProps({
  invoice: { type: Object, required: true },
})

const status = computed(() => ({
  value: props.invoice.status,
  badge: StatusBadge,
  ...(props.invoice.status === 'finalised'
    ? { label: 'Finalised', icon: FileCheck }
    : { label: 'Draft', icon: FilePen }),
}))

const payment = computed(() => ({
  value: props.invoice.payment_status,
  badge: PaymentStatusBadge,
  ...(props.invoice.payment_status === 'paid'
    ? { label: 'Paid', icon: CircleCheck }
    : { label: 'Unpaid', icon: Clock }),
}))

// From the audit log. Nobody can be named until there is a login, and
// invoices older than the log have no date
const rows = computed(() => [['status', status.value], ['payment', payment.value]].map(([kind, row]) => {
  const change = props.invoice.status_log?.[kind]
  return {
    ...row,
    user: change?.user || 'Unknown user',
    date: change ? formatDate(new Date(change.at)) : '-',
  }
}))
</script>
