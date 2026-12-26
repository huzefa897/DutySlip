<template>
  <DutySlipTable :source="source" />
</template>

<script setup>
import DutySlipTable from '../components/DutySlipTable.vue'
import { useDutySlips } from '../composables/useDutySlips'

const source = useDutySlips()
</script>
