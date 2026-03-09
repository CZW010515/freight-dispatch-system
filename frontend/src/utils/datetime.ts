export function formatDateTime(value: string | number | Date | null | undefined): string {
  if (!value) return '-'

  const d =
    typeof value === 'string' || typeof value === 'number'
      ? new Date(value)
      : value instanceof Date
      ? value
      : new Date(String(value))

  if (Number.isNaN(d.getTime())) {
    return String(value)
  }

  const pad = (n: number) => n.toString().padStart(2, '0')

  const y = d.getFullYear()
  const m = pad(d.getMonth() + 1)
  const day = pad(d.getDate())
  const h = pad(d.getHours())
  const min = pad(d.getMinutes())
  const s = pad(d.getSeconds())

  return `${y}-${m}-${day} ${h}:${min}:${s}`
}

