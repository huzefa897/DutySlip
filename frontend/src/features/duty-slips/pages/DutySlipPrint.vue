<template>
  <div class="page slip-preview">
    <ActionBar
      v-if="dutySlips.length"
      docked
    >
      <p class="action-bar__note">
        {{ dutySlips.length }} slips on {{ pages.length }} A4 pages. Choose "Save as PDF" in the print window for a file.
      </p>
      <button
        type="button"
        class="btn-primary"
        @click="print"
      >
        Print / Save PDF
      </button>
    </ActionBar>

    <SkeletonList
      v-if="loading"
      :height="420"
      :rows="2"
    />

    <p
      v-else-if="!dutySlips.length"
      class="empty-text"
    >
      No duty slips to print. Select some on the Duty Slips page.
    </p>

    <section
      v-for="(pair, index) in pages"
      :key="index"
      class="slip-pair"
    >
      <DutySlipSheet
        v-for="dutySlip in pair"
        :key="dutySlip.id"
        :duty-slip="dutySlip"
        :business="dutySlip.business_details || business"
      />
    </section>
  </div>
</template>

<script setup>
import ActionBar from '../../../shared/components/ActionBar.vue'
import { computed, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { getDutySlipDocuments } from '../api'
import { getSettings } from '../../settings/api'
import DutySlipSheet from '../components/DutySlipSheet.vue'
import SkeletonList from '../../../shared/components/SkeletonList.vue'
import { useSlipPrintPage } from '../composables/useSlipPrintPage'

useSlipPrintPage()
const route = useRoute()
const dutySlips = ref([])
const business = ref({})
const loading = ref(true)

// Two slips to a page
const pages = computed(() =>
  Array.from({ length: Math.ceil(dutySlips.value.length / 2) }, (_, i) => dutySlips.value.slice(i * 2, i * 2 + 2))
)

function print() {
  window.print()
}

onMounted(async () => {
  const ids = String(route.query.ids || '').split(',').map(Number).filter(Boolean)
  try {
    const [dutySlipsRes, settingsRes] = await Promise.all([
      ids.length ? getDutySlipDocuments(ids) : { data: [] },
      getSettings(),
    ])
    const byId = new Map(dutySlipsRes.data.map(t => [t.id, t]))
    dutySlips.value = ids.map(id => byId.get(id)).filter(Boolean)
    business.value = settingsRes.data || {}
  } catch {
    dutySlips.value = []
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
.slip-preview {
  width: 100%;
  max-width: 48rem;
  margin: 0 auto;
}

.slip-pair {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

@media print {
  .slip-preview {
    max-width: none;
  }

  .slip-pair {
    gap: 6mm;
    break-after: page;
  }

  .slip-pair:last-child {
    break-after: auto;
  }
}
</style>
