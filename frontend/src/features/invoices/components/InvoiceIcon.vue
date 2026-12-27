<template>
  <MaskIcon
    v-if="rupees"
    :src="artwork"
    :size="size"
  />
  <component
    :is="other"
    v-else
    :size="size"
    aria-hidden="true"
  />
</template>

<script setup>
import { computed } from 'vue'
import { FileText } from '@lucide/vue'
import artwork from '../../../assets/invoice-inr.png'
import MaskIcon from '../../../shared/components/MaskIcon.vue'
import { currencySymbol } from '../../../shared/stores/currency'

defineProps({
  size: { type: Number, default: 18 },
  // The icon for any other currency
  other: { type: [Object, Function], default: () => FileText },
})

const rupees = computed(() => currencySymbol.value === '₹')
</script>
