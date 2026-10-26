import type { AiAnswer, ReliabilityCategory } from '@/types'

export type AnswerStatus = 'confirmee' | 'a_verifier' | 'escalade'

/** Normalise un score 0–1. Les anciennes valeurs 0–100 sont converties. */
export function normalizeReliability(score: number): number {
  if (!Number.isFinite(score)) return 0
  const value = score > 1 ? score / 100 : score
  return Math.min(1, Math.max(0, value))
}

export function formatReliability(score: number): string {
  return normalizeReliability(score).toFixed(2).replace('.', ',')
}

export function reliabilityPercent(score: number): number {
  return Math.round(normalizeReliability(score) * 100)
}

/**
 * Seuils de démonstration :
 * ≥ 0,80 + sources → confirmée
 * 0,50–0,79 + sources → à vérifier
 * < 0,50, sans source ou référence insuffisante → escalade
 * Un score élevé sans source n’est jamais traité comme une vérité juridique.
 */
export function deriveAnswerStatus(score: number, sourceCount: number): AnswerStatus {
  const value = normalizeReliability(score)
  if (sourceCount < 1) return 'escalade'
  if (value >= 0.8) return 'confirmee'
  if (value >= 0.5) return 'a_verifier'
  return 'escalade'
}

export function statusFromAnswer(answer: Pick<AiAnswer, 'reliabilityScore' | 'sources'>): AnswerStatus {
  return deriveAnswerStatus(answer.reliabilityScore, answer.sources.length)
}

export function categoryFromStatus(status: AnswerStatus): ReliabilityCategory {
  if (status === 'confirmee') return 1
  if (status === 'a_verifier') return 2
  return 3
}

export const answerStatusLabel: Record<AnswerStatus, string> = {
  confirmee: 'Confirmée (démo)',
  a_verifier: 'À vérifier',
  escalade: 'À transmettre à un expert',
}

export function finalizeAiAnswer(partial: Omit<AiAnswer, 'category' | 'isDemo'> & { category?: ReliabilityCategory }): AiAnswer {
  const reliabilityScore = normalizeReliability(partial.reliabilityScore)
  const status = deriveAnswerStatus(reliabilityScore, partial.sources.length)
  return {
    ...partial,
    reliabilityScore,
    category: categoryFromStatus(status),
    isDemo: true,
  }
}
