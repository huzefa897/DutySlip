<template>
  <div class="page dashboard">
    <SkeletonList
      v-if="loading"
      :height="112"
      :rows="4"
      grid
    />

    <div
      v-else
      class="stats-grid"
    >
      <div class="stat-card">
        <p class="stat-label">
          Revenue This Month
        </p>
        <p class="stat-value stat-value--accent">
          {{ currencySymbol }}{{ stats.monthRevenue }}
        </p>
        <p class="stat-meta">
          {{ stats.monthSlips }} invoices created this month
        </p>
      </div>
      <div class="stat-card">
        <p class="stat-label">
          Paid Invoices
        </p>
        <p class="stat-value">
          {{ stats.paidSlips }}
        </p>
        <p class="stat-meta">
          Fully settled invoices
        </p>
      </div>
      <div class="stat-card">
        <p class="stat-label">
          Pending Invoices
        </p>
        <p class="stat-value">
          {{ stats.pendingSlips }}
        </p>
        <p class="stat-meta">
          Awaiting payment
        </p>
      </div>
      <div class="stat-card">
        <p class="stat-label">
          Draft Invoices
        </p>
        <p class="stat-value">
          {{ stats.draftSlips }}
        </p>
        <p class="stat-meta">
          Not yet finalised
        </p>
      </div>
    </div>

    <div class="two-col">
      <section class="section-card">
        <div class="list-header">
          <h2 class="section-label">
            Recent Invoices
          </h2>
          <router-link
            to="/invoices"
            class="view-all"
          >
            View all <ArrowRight
              :size="14"
              class="inline-icon"
            />
          </router-link>
        </div>

        <SkeletonList
          v-if="loading"
          :height="64"
          :rows="3"
        />
        <p
          v-else-if="recentSlips.length === 0"
          class="empty-text"
        >
          No invoices yet.
        </p>

        <div
          v-scroll-hint
          class="card-list"
        >
          <router-link
            v-for="slip in recentSlips"
            :key="slip.id"
            :to="`/invoices/${slip.id}`"
            class="list-card"
          >
            <div>
              <p class="card-id">
                INV-{{ formatSlipId(slip.id, slip.created_at) }}
              </p>
              <p class="card-name">
                {{ slip.guest_name }}
              </p>
              <p class="card-meta">
                {{ slip.company_name }} · {{ slip.created_at?.slice(0, 10) }}
              </p>
            </div>
            <div class="card-right">
              <p class="card-amount">
                {{ currencySymbol }}{{ slip.total }}
              </p>
              <PaymentStatusBadge :status="slip.payment_status" />
            </div>
          </router-link>
        </div>
      </section>

      <section class="section-card">
        <div class="list-header">
          <h2 class="section-label">
            Recent Duty Slips
          </h2>
          <router-link
            to="/duty-slips"
            class="view-all"
          >
            View all <ArrowRight
              :size="14"
              class="inline-icon"
            />
          </router-link>
        </div>

        <SkeletonList
          v-if="loading"
          :height="64"
          :rows="3"
        />
        <p
          v-else-if="recentDutySlips.length === 0"
          class="empty-text"
        >
          No duty slips yet.
        </p>

        <div
          v-scroll-hint
          class="card-list"
        >
          <router-link
            v-for="dutySlip in recentDutySlips"
            :key="dutySlip.id"
            :to="`/duty-slips/${dutySlip.id}`"
            class="list-card"
          >
            <div>
              <p class="card-name">
                {{ dutySlip.guest_name }}
              </p>
              <p class="card-meta">
                {{ dutySlip.date }} · {{ dutySlip.car_name }}
              </p>
            </div>
            <div class="card-right">
              <p class="card-amount">
                {{ currencySymbol }}{{ dutySlip.amount }}
              </p>
              <p class="card-status">
                <span
                  v-if="dutySlip.invoice"
                  class="status--assigned"
                >assigned</span>
                <span
                  v-else
                  class="status--unassigned"
                >unassigned</span>
              </p>
            </div>
          </router-link>
        </div>
      </section>
    </div>
  </div>
</template>

<script setup>
import { ArrowRight } from '@lucide/vue'
import SkeletonList from '../../../shared/components/SkeletonList.vue'
import { ref, computed, onMounted } from 'vue'
import vScrollHint from '../scrollHint'
import { listDutySlips } from '../../duty-slips/api'
import { listInvoices } from '../../invoices/api'
import { getSettings } from '../../settings/api'
import { currencySymbol } from '../../../shared/stores/currency'
import { formatSlipId } from '../../../shared/utils/formatId'
import PaymentStatusBadge from '../../invoices/components/PaymentStatusBadge.vue'

const allSlips  = ref([])
const allDutySlips  = ref([])
const bizName   = ref('')
const loading   = ref(true)


const recentSlips  = computed(() => allSlips.value.slice(0, 5))
const recentDutySlips  = computed(() => allDutySlips.value.slice(0, 5))

const stats = computed(() => {
  const now = new Date()
  const currentMonthSlips = allSlips.value.filter((slip) => {
    if (!slip.created_at) return false
    const created = new Date(slip.created_at)
    return created.getMonth() === now.getMonth() && created.getFullYear() === now.getFullYear()
  })

  const monthRevenue = currentMonthSlips
    .reduce((sum, s) => sum + parseFloat(s.total || 0), 0)
    .toFixed(2)

  return {
    monthRevenue,
    monthSlips: currentMonthSlips.length,
    paidSlips: allSlips.value.filter((slip) => slip.payment_status === 'paid').length,
    pendingSlips: allSlips.value.filter((slip) => slip.payment_status === 'unpaid').length,
    draftSlips: allSlips.value.filter((slip) => slip.status === 'draft').length,
  }
})

onMounted(async () => {
  try {
    const [slipsRes, dutySlipsRes, settingsRes] = await Promise.all([
      listInvoices(),
      listDutySlips(),
      getSettings(),
    ])
    allSlips.value  = slipsRes.data
    allDutySlips.value  = dutySlipsRes.data
    bizName.value   = settingsRes.data?.name || ''
  } finally {
    loading.value = false
  }
})
</script>
