import { ref, computed } from 'vue'

const currency = ref('USD')

const symbolFor = code => (code === 'INR' ? '₹' : '$')

export const currencySymbol = computed(() => symbolFor(currency.value))

// A document keeps the currency it was created in
export const documentSymbol = business =>
  business?.currency ? symbolFor(business.currency) : currencySymbol.value

export function setCurrency(val) {
  currency.value = val
}
