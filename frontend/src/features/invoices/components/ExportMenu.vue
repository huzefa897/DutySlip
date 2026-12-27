<template>
  <DropdownMenuRoot>
    <DropdownMenuTrigger
      class="btn-secondary inline-flex items-center"
      :disabled="busy"
      :aria-label="busy ? 'Preparing download' : 'Download'"
      title="Download"
    >
      <LoaderCircle
        v-if="busy"
        :size="16"
        class="animate-spin"
        aria-hidden="true"
      />
      <Download
        v-else
        :size="16"
        aria-hidden="true"
      />
    </DropdownMenuTrigger>
    <DropdownMenuPortal>
      <DropdownMenuContent
        class="nav-menu"
        side="top"
        align="end"
        :side-offset="10"
      >
        <DropdownMenuItem
          v-for="item in items"
          :key="item.event"
          class="nav-menu__item cursor-pointer"
          :disabled="item.disabled"
          @select="$emit(item.event)"
        >
          <component
            :is="item.icon"
            :size="16"
            aria-hidden="true"
          />
          {{ item.label }}
        </DropdownMenuItem>
      </DropdownMenuContent>
    </DropdownMenuPortal>
  </DropdownMenuRoot>
</template>

<script setup>
import { Download, FileArchive, FileSpreadsheet, FileStack, FileText, LoaderCircle, Printer } from '@lucide/vue'
import {
  DropdownMenuContent, DropdownMenuItem, DropdownMenuPortal, DropdownMenuRoot, DropdownMenuTrigger,
} from 'reka-ui'
import { computed } from 'vue'

const props = defineProps({
  busy: { type: Boolean, default: false },
  hasDutySlips: { type: Boolean, default: false },
})

defineEmits(['zip', 'pdf', 'slips', 'excel', 'print'])

const items = computed(() => [
  { event: 'zip', label: 'Invoice + duty slips (ZIP)', icon: FileArchive, disabled: !props.hasDutySlips },
  { event: 'pdf', label: 'Download invoice (PDF)', icon: FileText },
  { event: 'slips', label: 'All duty slips (print or save)', icon: FileStack, disabled: !props.hasDutySlips },
  { event: 'excel', label: 'Download as Excel', icon: FileSpreadsheet },
  { event: 'print', label: 'Print invoice', icon: Printer },
])
</script>
