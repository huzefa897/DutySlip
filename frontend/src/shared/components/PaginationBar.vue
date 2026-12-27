<template>
  <div
    v-if="total > 0"
    class="pagination-row"
  >
    <p class="pagination-info">
      Showing {{ pageStart }}-{{ pageEnd }} of {{ total }}
    </p>

    <PaginationRoot
      v-if="total > perPage"
      :page="page"
      :total="total"
      :items-per-page="perPage"
      :sibling-count="1"
      show-edges
      @update:page="$emit('update:page', $event)"
    >
      <PaginationList
        v-slot="{ items }"
        class="page-numbers"
      >
        <PaginationPrev
          class="btn-page"
          aria-label="Previous page"
        >
          <ChevronLeft :size="14" />
        </PaginationPrev>
        <template
          v-for="(item, index) in items"
          :key="index"
        >
          <PaginationListItem
            v-if="item.type === 'page'"
            class="btn-page-number"
            :class="{ 'btn-page-number--active': item.value === page }"
            :value="item.value"
          >
            {{ item.value }}
          </PaginationListItem>
          <PaginationEllipsis
            v-else
            class="pagination-ellipsis"
          >
            <Ellipsis :size="14" />
          </PaginationEllipsis>
        </template>
        <PaginationNext
          class="btn-page"
          aria-label="Next page"
        >
          <ChevronRight :size="14" />
        </PaginationNext>
      </PaginationList>
    </PaginationRoot>
  </div>
</template>

<script setup>
import { ChevronLeft, ChevronRight, Ellipsis } from '@lucide/vue'
import {
  PaginationEllipsis,
  PaginationList,
  PaginationListItem,
  PaginationNext,
  PaginationPrev,
  PaginationRoot,
} from 'reka-ui'

defineProps({
  page: { type: Number, required: true },
  total: { type: Number, required: true },
  pageStart: { type: Number, required: true },
  pageEnd: { type: Number, required: true },
  perPage: { type: Number, default: 10 },
})

defineEmits(['update:page'])
</script>
