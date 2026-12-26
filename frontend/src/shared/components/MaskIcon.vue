<template>
  <span
    class="mask-icon"
    :style="{ width: `${size}px`, height: `${size}px`, maskImage: `url('${src}')` }"
    aria-hidden="true"
  />
</template>

<script setup>
defineProps({
  src: { type: String, required: true },
  size: { type: Number, default: 18 },
})
</script>

<style scoped>
/* The artwork is a mask, so it takes the text color like the other icons */
.mask-icon {
  display: inline-block;
  flex: 0 0 auto;
  background-color: currentColor;
  mask-position: center;
  mask-size: contain;
  mask-repeat: no-repeat;
}
</style>
