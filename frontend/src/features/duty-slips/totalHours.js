function minutes(time) {
  const [hours, mins = 0] = String(time).split(':').map(Number)
  return hours * 60 + mins
}

// Hours from start to end; an end before the start means the next day
export function totalHours({ start_time: start, end_time: end }) {
  if (!start || !end) return '-'
  const hours = ((minutes(end) - minutes(start) + 1440) % 1440) / 60
  return Number.isInteger(hours) ? String(hours) : hours.toFixed(2)
}
