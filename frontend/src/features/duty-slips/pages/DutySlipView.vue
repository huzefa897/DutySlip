<template>
  <div class="page slip-page">
    <ActionBar
      v-if="dutySlip"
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
      v-else-if="!dutySlip"
      class="empty-text"
    >
      This duty slip could not be loaded.
    </p>

    <DutySlipSheet
      v-else
      :duty-slip="dutySlip"
      :business="dutySlip.business_details || business"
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
const dutySlip = ref(null)
const business = ref({})
const loading = ref(true)

function print() {
  window.print()
}

onMounted(async () => {
  try {
    const [dutySlipRes, settingsRes] = await Promise.all([
      getDutySlip(route.params.id),
      getSettings(),
    ])
    dutySlip.value = dutySlipRes.data
    business.value = settingsRes.data || {}
  } catch {
    dutySlip.value = null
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
