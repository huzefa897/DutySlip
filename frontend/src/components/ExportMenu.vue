<template>
  <DropdownMenuRoot>
    <DropdownMenuTrigger
      class="btn-secondary inline-flex items-center gap-1.5"
      :disabled="busy"
    >
      {{ busy ? 'Preparing...' : 'Export' }}
      <ChevronDown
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
          class="nav-menu__item cursor-pointer"
          @select="$emit('print')"
        >
          <Printer
            :size="16"
            aria-hidden="true"
          />
          Print
        </DropdownMenuItem>
        <DropdownMenuItem
          class="nav-menu__item cursor-pointer"
          @select="$emit('pdf')"
        >
          <FileText
            :size="16"
            aria-hidden="true"
          />
          Download PDF
        </DropdownMenuItem>
        <DropdownMenuItem
          class="nav-menu__item cursor-pointer"
          @select="$emit('excel')"
        >
          <FileSpreadsheet
            :size="16"
            aria-hidden="true"
          />
          Export Excel
        </DropdownMenuItem>
      </DropdownMenuContent>
    </DropdownMenuPortal>
  </DropdownMenuRoot>
</template>

<script setup>
import { ChevronDown, FileSpreadsheet, FileText, Printer } from '@lucide/vue'
import {
  DropdownMenuContent, DropdownMenuItem, DropdownMenuPortal, DropdownMenuRoot, DropdownMenuTrigger,
} from 'reka-ui'

defineProps({ busy: { type: Boolean, default: false } })
defineEmits(['print', 'pdf', 'excel'])
</script>
