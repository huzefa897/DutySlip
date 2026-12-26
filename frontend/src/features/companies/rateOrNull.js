// An empty field means no company rate; a typed 0 is a rate
export const rateOrNull = value => (value === '' ? null : value)
