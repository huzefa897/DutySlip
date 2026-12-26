<template>
  <AccordionRoot
    type="multiple"
    class="invoice-items"
  >
    <AccordionItem
      v-for="dutySlip in dutySlips"
      :key="dutySlip.id"
      :value="String(dutySlip.id)"
      class="invoice-item"
    >
      <AccordionHeader as="h3">
        <AccordionTrigger
          class="invoice-item__trigger"
          @click="revealWhenOpen"
        >
          <span class="invoice-item__kind">
            <DutySlipIcon :size="16" />
            Duty Slip
          </span>
          <span class="invoice-item__name">{{ dutySlip.guest_name }} - {{ dutySlip.car_name }}</span>
          <span class="invoice-item__meta">
            {{ formatDate(dutySlip.date) }} · {{ symbol }}{{ dutySlip.amount }}
          </span>
          <ChevronDown
            :size="18"
            class="invoice-item__chevron"
            aria-hidden="true"
          />
        </AccordionTrigger>
      </AccordionHeader>
      <AccordionContent class="invoice-item__panel">
        <!-- Padding goes inside: the closed panel stays in the page and must be empty -->
        <div class="invoice-item__content">
          <DutySlipSheet
            :duty-slip="dutySlip"
            :business="business"
          />
        </div>
      </AccordionContent>
    </AccordionItem>
  </AccordionRoot>
</template>

<script setup>
import { formatDate } from '../../../shared/utils/date'
import { computed } from 'vue'
import { ChevronDown } from '@lucide/vue'
import { AccordionContent, AccordionHeader, AccordionItem, AccordionRoot, AccordionTrigger } from 'reka-ui'
import { documentSymbol } from '../../../shared/stores/currency'
import DutySlipIcon from '../../duty-slips/components/DutySlipIcon.vue'
import DutySlipSheet from '../../duty-slips/components/DutySlipSheet.vue'

const props = defineProps({
  dutySlips: { type: Array, default: () => [] },
  business: { type: Object, required: true },
})

const symbol = computed(() => documentSymbol(props.business))

// Once the fold has finished opening, bring all of it into view
function revealWhenOpen(event) {
  const trigger = event.currentTarget
  setTimeout(() => {
    if (trigger.dataset.state !== 'open') return
    trigger.closest('.invoice-item')?.scrollIntoView({ behavior: 'smooth', block: 'nearest' })
  }, 280)
}
</script>

<style scoped>
/* One separate card per duty slip, as wide as the slip itself, so that opening
   one reads as the slip unfolding. The slip scales with its width, so this is
   about paper size. */
.invoice-items {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
  width: 100%;
  max-width: 40rem;
  margin: 0 auto;
}

.invoice-item {
  overflow: hidden;
  border-radius: var(--radius-field);
  background: #fff;
  box-shadow: 0 6px 18px rgba(0, 0, 0, 0.07);
  /* Keeps a scrolled-to card clear of the top edge and the bottom bar */
  scroll-margin: 1rem 0 5.5rem;
}

/* The fold slides open and shut; reka measures the height for these */
.invoice-item :deep(.invoice-item__panel) {
  overflow: hidden;
}

.invoice-item :deep(.invoice-item__panel[data-state="open"]) {
  animation: fold-open 260ms ease;
}

.invoice-item :deep(.invoice-item__panel[data-state="closed"]) {
  animation: fold-close 220ms ease;
}

@keyframes fold-open {
  from { height: 0; }
  to { height: var(--reka-accordion-content-height); }
}

@keyframes fold-close {
  from { height: var(--reka-accordion-content-height); }
  to { height: 0; }
}

.invoice-item__trigger {
  display: flex;
  width: 100%;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.75rem;
  padding: 0.85rem 1.5rem;
  cursor: pointer;
  text-align: left;
}

/* Says what the row is, with the icon the sidebar uses for duty slips */
.invoice-item__kind {
  display: inline-flex;
  align-items: center;
  gap: 0.3rem;
  padding: 0.15rem 0.6rem;
  border-radius: 999px;
  background: #f1f6fb;
  color: #1d5c99;
  font-size: 0.75rem;
  font-weight: 600;
  white-space: nowrap;
}

.invoice-item__name {
  flex: 1;
  min-width: 8rem;
  color: #111;
  font-weight: 600;
}

.invoice-item__meta {
  color: #1d5c99;
  font-size: 0.8rem;
  white-space: nowrap;
}

.invoice-item__chevron {
  transition: transform 260ms ease;
}

.invoice-item__trigger[data-state="open"] .invoice-item__chevron {
  transform: rotate(180deg);
}

/* The card is the paper, so the slip brings no edge of its own */
.invoice-item__content > :deep(.slip-sheet) {
  border-radius: 0;
  box-shadow: none;
}

@media (prefers-reduced-motion: reduce) {
  .invoice-item :deep(.invoice-item__panel),
  .invoice-item__chevron {
    animation: none !important;
    transition: none;
  }
}
</style>
