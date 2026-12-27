<template>
  <MaskIcon
    :src="artwork"
    :size="size"
  />
</template>

<script setup>
import artwork from '../../../assets/duty-slip.png'
import MaskIcon from '../../../shared/components/MaskIcon.vue'

defineProps({
  size: { type: Number, default: 18 },
})
</script>
