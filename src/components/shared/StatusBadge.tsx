import { Badge } from '@/components/ui/badge'
import {
  expertiseStatusLabel,
  noveltyStatusLabel,
} from '@/utils/labels'
import type { ExpertiseStatus, NoveltyStatus } from '@/types'
import { answerStatusLabel, type AnswerStatus } from '@/utils/reliability'

export function NoveltyStatusBadge({ status }: { status: NoveltyStatus }) {
  const variant =
    status === 'integre' || status === 'valide'
      ? 'success'
      : status === 'refuse'
        ? 'danger'
        : status === 'en_attente_validation'
          ? 'warn'
          : 'muted'
  return <Badge variant={variant}>{noveltyStatusLabel[status]}</Badge>
}

export function AnswerStatusBadge({ status }: { status: AnswerStatus }) {
  const variant = status === 'confirmee' ? 'success' : status === 'a_verifier' ? 'warn' : 'danger'
  return <Badge variant={variant}>{answerStatusLabel[status]}</Badge>
}

export function ExpertiseStatusBadge({ status }: { status: ExpertiseStatus }) {
  const variant =
    status === 'reponse_apportee'
      ? 'success'
      : status === 'refusee'
        ? 'danger'
        : status === 'en_attente_comite' || status === 'complements_demandes'
          ? 'warn'
          : 'default'
  return <Badge variant={variant}>{expertiseStatusLabel[status]}</Badge>
}
