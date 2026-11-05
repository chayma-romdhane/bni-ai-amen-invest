import type { ReliabilityCategory } from '@/types'
import { cn } from '@/utils/cn'
import { reliabilityPercent } from '@/utils/reliability'

export const reliabilityCopy: Record<ReliabilityCategory, { label: string; hint: string }> = {
  1: { label: 'Réponse confirmée', hint: 'Sources présentes, score ≥ 80 %' },
  2: { label: 'Validation nécessaire', hint: 'À faire confirmer par un expert' },
  3: { label: 'À soumettre à un expert', hint: 'Score insuffisant ou sources manquantes' },
}

const tone: Record<ReliabilityCategory, { text: string; bar: string }> = {
  1: { text: 'text-amen-green', bar: 'bg-amen-green' },
  2: { text: 'text-amen-warn', bar: 'bg-amen-warn' },
  3: { text: 'text-amen-danger', bar: 'bg-amen-danger' },
}

/**
 * Lecture de fiabilité pour l’assistant, l’historique et le dashboard.
 * Barre courte + libellé — pas une jauge de chargement.
 */
export function ReliabilityMark({
  category,
  score,
  compact = true,
}: {
  category: ReliabilityCategory
  score: number
  compact?: boolean
}) {
  const pct = reliabilityPercent(score)
  const copy = reliabilityCopy[category]
  const colors = tone[category]
  return (
    <span className="inline-flex min-w-0 items-center gap-2">
      <span className="relative h-1 w-7 shrink-0 overflow-hidden rounded-full bg-amen-border" aria-hidden="true">
        <span className={cn('absolute inset-y-0 left-0 rounded-full', colors.bar)} style={{ width: `${pct}%` }} />
      </span>
      <span className={cn('whitespace-nowrap text-caption font-medium', colors.text)}>
        {copy.label}
        {compact ? ` · ${pct} %` : null}
      </span>
      {!compact && <span className="sr-only">{copy.hint}</span>}
    </span>
  )
}
