<template>
  <div class="page">
    <div class="cars-head">
      <router-link
        to="/cars/new"
        class="btn-primary"
      >
        + New Car
      </router-link>
    </div>

    <SkeletonList
      v-if="loading"
      :height="48"
    />

    <p
      v-else-if="cars.length === 0"
      class="empty-text"
    >
      No cars yet. Add your first one.
    </p>

    <section
      v-else
      class="table-card"
    >
      <div class="table-shell">
        <table class="data-table data-table--stacks">
          <thead>
            <tr>
              <th>
                Name
              </th>
              <th>
                Base Rate
              </th>
              <th>
                Extra KM Rate
              </th>
              <th>
                Extra Hr Rate
              </th>
              <th>
                Outstation Rate
              </th>
            </tr>
          </thead>
          <tbody>
            <tr
              v-for="car in paginatedCars"
              :key="car.id"
              class="cars-row"
              @click="router.push(`/cars/${car.id}`)"
            >
              <td data-label="Name">
                <router-link
                  :to="`/cars/${car.id}`"
                  @click.stop
                >
                  {{ car.name }}
                </router-link>
              </td>
              <td
                class="data-table__numeric data-table__accent"
                data-label="Base Rate"
              >
                {{ currencySymbol }}{{ car.base_rate }}
              </td>
              <td
                class="data-table__numeric data-table__muted"
                data-label="Extra KM Rate"
              >
                {{ currencySymbol }}{{ car.extra_km_rate }}/km
              </td>
              <td
                class="data-table__numeric data-table__muted"
                data-label="Extra Hr Rate"
              >
                {{ currencySymbol }}{{ car.extra_hr_rate }}/hr
              </td>
              <td
                class="data-table__numeric data-table__muted"
                data-label="Outstation Rate"
              >
                {{ currencySymbol }}{{ car.outstation_rate }}/km
              </td>
            </tr>
          </tbody>
        </table>
      </div>
      <PaginationBar
        :page="currentPage"
        :total="cars.length"
        :page-start="pageStart"
        :page-end="pageEnd"
        @update:page="goToPage"
      />
    </section>
  </div>
</template>

<script setup>
import SkeletonList from '../../../shared/components/SkeletonList.vue'
import PaginationBar from '../../../shared/components/PaginationBar.vue'
import { usePagination } from '../../../shared/composables/usePagination'
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { listCars } from '../api'
import { currencySymbol } from '../../../shared/stores/currency'

const router = useRouter()
const cars = ref([])
const loading = ref(true)

const {
  paginated: paginatedCars,
  currentPage,
  pageStart,
  pageEnd,
  goToPage,
} = usePagination(cars)

async function fetchCars() {
  try {
    const res = await listCars()
    cars.value = res.data
  } finally {
    loading.value = false
  }
}

onMounted(fetchCars)
</script>

<style scoped>
.cars-head {
  display: flex;
  justify-content: flex-end;
  margin-bottom: 0.75rem;
}

.cars-row {
  cursor: pointer;
}
</style>
