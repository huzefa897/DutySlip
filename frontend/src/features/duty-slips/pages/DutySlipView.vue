<template>
  <div class="page slip-page">
    <ActionBar
      v-if="trip"
      docked
    >
      <button
        type="button"
        class="btn-primary"
        @click="print"
      >
        Print
      </button>
    </ActionBar>

    <SkeletonList
      v-if="loading"
      :height="420"
      :rows="1"
    />

    <p
      v-else-if="!trip"
      class="empty-text"
    >
      This duty slip could not be loaded.
    </p>

    <DutySlipSheet
      v-else
      :trip="trip"
      :business="business"
    />
  </div>
</template>

<script setup>
import ActionBar from '../../../shared/components/ActionBar.vue'
import { onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { getDutySlip } from '../api'
import { getSettings } from '../../settings/api'
import SkeletonList from '../../../shared/components/SkeletonList.vue'
import DutySlipSheet from '../components/DutySlipSheet.vue'
import { useSlipPrintPage } from '../composables/useSlipPrintPage'

useSlipPrintPage()
const route = useRoute()
const trip = ref(null)
const business = ref({})
const loading = ref(true)

function print() {
  window.print()
}

onMounted(async () => {
  try {
    const [tripRes, settingsRes] = await Promise.all([
      getDutySlip(route.params.id),
      getSettings(),
    ])
    trip.value = tripRes.data
    business.value = settingsRes.data || {}
  } catch {
    trip.value = null
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
.slip-page {
  width: 100%;
  max-width: 48rem;
  margin: 0 auto;
}
</style>
