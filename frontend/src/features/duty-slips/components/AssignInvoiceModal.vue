<template>
  <Teleport to="body">
    <div
      class="modal-overlay"
      @click.self="$emit('close')"
    >
      <div class="modal-card modal-card--sm">
        <div class="modal-header">
          <h3 class="modal-title">
            Assign to invoice
          </h3>
        </div>

        <div class="modal-body">
          <SkeletonList
            v-if="loading"
            :height="44"
            :rows="1"
          />
          <p
            v-else-if="loadFailed"
            class="page-header__subtitle"
          >
            The invoices could not be loaded.
          </p>
          <p
            v-else-if="!choices.length"
            class="page-header__subtitle"
          >
            No draft {{ dutySlip.duty_type }} invoice for {{ dutySlip.company_name }}.
          </p>
          <select
            v-else
            v-model="chosen"
            class="input"
            aria-label="Choose invoice"
          >
            <option value="">
              Choose an invoice
            </option>
            <option
              v-for="invoice in choices"
              :key="invoice.id"
              :value="String(invoice.id)"
            >
              {{ invoice.number }}
            </option>
          </select>
        </div>

        <div class="modal-footer">
          <button
            type="button"
            class="btn-cancel px-2 py-2"
            @click="$emit('close')"
          >
            Cancel
          </button>
          <button
            type="button"
            class="btn-primary assign-submit"
            :disabled="!chosen"
            @click="$emit('assign', Number(chosen))"
          >
            Assign
          </button>
        </div>
      </div>
    </div>
  </Teleport>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import SkeletonList from '../../../shared/components/SkeletonList.vue'
import { listInvoices } from '../../invoices/api'

const props = defineProps({
  dutySlip: { type: Object, required: true },
})

defineEmits(['close', 'assign'])

const invoices = ref([])
const chosen = ref('')
const loading = ref(true)
const loadFailed = ref(false)

// Only the invoices the server would accept this slip on
const choices = computed(() => invoices.value.filter(invoice =>
  invoice.status === 'draft' &&
  invoice.company === props.dutySlip.company &&
  invoice.duty_type === props.dutySlip.duty_type &&
  invoice.id !== props.dutySlip.invoice))

onMounted(async () => {
  try {
    invoices.value = (await listInvoices()).data
  } catch {
    loadFailed.value = true
  } finally {
    loading.value = false
  }
})
</script>
