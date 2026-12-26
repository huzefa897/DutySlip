<template>
  <!-- Teleported so that no page style can move the fixed bar -->
  <Teleport to="body">
    <div
      class="action-bar no-print"
      :class="{ 'action-bar--docked': docked }"
    >
      <slot />
    </div>
  </Teleport>
</template>

<script setup>
defineProps({
  // A full-width bar along the bottom, used on single-record pages
  docked: { type: Boolean, default: false },
})
</script>
