<template>
  <span class="date-input">
    <input
      v-bind="$attrs"
      ref="field"
      :value="text"
      type="text"
      inputmode="numeric"
      placeholder="DDMMYYYY"
      autocomplete="off"
      @input="type($event.target.value)"
      @blur="tidy"
    >
    <button
      type="button"
      class="date-input__calendar icon-btn"
      aria-label="Open calendar"
      @click="picker.showPicker?.()"
    >
      <CalendarDays
        :size="16"
        aria-hidden="true"
      />
    </button>
    <!-- Only there to show the browser's calendar -->
    <input
      ref="picker"
      class="date-input__picker"
      type="date"
      tabindex="-1"
      aria-hidden="true"
      :value="modelValue"
      @input="$emit('update:modelValue', $event.target.value)"
    >
  </span>
</template>

<script setup>
import { onMounted, ref, watch } from 'vue'
import { CalendarDays } from '@lucide/vue'
import { formatDate, parseDate } from '../utils/date'

defineOptions({ inheritAttrs: false })

// The model is the stored form, or '' while what is typed is not a date
const props = defineProps({ modelValue: { type: String, default: '' } })
const emit = defineEmits(['update:modelValue'])

const field = ref(null)
const picker = ref(null)
const text = ref(formatDate(props.modelValue))

const validate = () => {
  const wrong = text.value && !parseDate(text.value)
  field.value?.setCustomValidity(wrong ? 'Enter the date as DDMMYYYY.' : '')
}
onMounted(validate)

// Leave what is being typed alone; follow a date set from elsewhere
watch(() => props.modelValue, date => {
  if (parseDate(text.value) === date) return
  text.value = formatDate(date)
  validate()
})

function type(value) {
  text.value = value
  validate()
  emit('update:modelValue', parseDate(value))
}

function tidy() {
  const date = parseDate(text.value)
  if (date) text.value = formatDate(date)
}
</script>

<style scoped>
.date-input {
  position: relative;
  display: flex;
  align-items: center;
}

.date-input > input[type="text"] {
  width: 100%;
  padding-right: 2.75rem;
}

.date-input__calendar {
  position: absolute;
  right: 0.5rem;
}

.date-input__picker {
  position: absolute;
  right: 0;
  bottom: 0;
  width: 0;
  height: 0;
  opacity: 0;
  pointer-events: none;
}
</style>
