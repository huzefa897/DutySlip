<template>
  <label class="entry-select">
    <input
      type="checkbox"
      class="sr-only"
      :aria-label="label"
      :checked="checked"
      :disabled="disabled"
      @change="$emit('change', $event.target.checked)"
    >
    <span
      class="slip-checkbox"
      :class="{ 'slip-checkbox--checked': checked }"
    />
  </label>
</template>

<script setup>
defineProps({
  checked: { type: Boolean, default: false },
  disabled: { type: Boolean, default: false },
  label: { type: String, required: true },
})

defineEmits(['change'])
</script>
