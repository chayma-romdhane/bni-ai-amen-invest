import { format, parseISO } from 'date-fns'
import { fr } from 'date-fns/locale'

export function formatDate(value?: string | null, pattern = 'dd MMM yyyy') {
  if (!value) return '—'
  try {
    return format(parseISO(value.length === 10 ? `${value}T00:00:00` : value), pattern, { locale: fr })
  } catch {
    return value
  }
}

export function formatDateTime(value?: string | null) {
  return formatDate(value, "dd MMM yyyy 'à' HH:mm")
}

export function formatNumber(value: number, digits = 0) {
  return new Intl.NumberFormat('fr-TN', {
    minimumFractionDigits: digits,
    maximumFractionDigits: digits,
  }).format(value)
}

export function formatCurrency(value: number) {
  return `${formatNumber(value, 0)} TND`
}

export function uid(prefix: string) {
  return `${prefix}-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 7)}`
}
