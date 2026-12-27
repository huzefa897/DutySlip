<template>
  <!-- Keyed so that moving to another invoice starts afresh -->
  <DutySlipTable
    :key="route.params.id"
    v-model:selected="selected"
    :source="source"
  >
    <!-- The selection bar takes this bar's place while slips are ticked -->
    <ActionBar
      v-if="!selected.length"
      docked
    >
      <router-link
        :to="`/invoices/${route.params.id}`"
        class="btn-primary"
      >
        Done
      </router-link>
    </ActionBar>

    <p
      v-if="source.invoice"
      class="section-label"
    >
      Editing invoice {{ formatSlipId(source.invoice.id, source.invoice.created_at) }} · {{ source.invoice.party_name }}
      · Total {{ currencySymbol }}{{ source.invoice.grand_total }}
    </p>
  </DutySlipTable>
</template>

<script setup>
import { ref } from 'vue'
import { useRoute } from 'vue-router'
import ActionBar from '../components/ActionBar.vue'
import DutySlipTable from '../components/DutySlipTable.vue'
import { useDutySlips } from '../composables/useDutySlips'
import { currencySymbol } from '../store/currency'
import { formatSlipId } from '../utils/formatId'

const route = useRoute()
const source = useDutySlips(String(route.params.id))
const selected = ref([])
</script>
