import { motion } from 'framer-motion'
import { BookOpen, Plus, Send } from 'lucide-react'
import { useState } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { toast } from 'sonner'
import { PageHeader } from '@/components/shared/PageHeader'
import { AnswerStatusBadge } from '@/components/shared/StatusBadge'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Label } from '@/components/ui/label'
import { Modal } from '@/components/ui/modal'
import { Progress } from '@/components/ui/progress'
import { Select } from '@/components/ui/select'
import { Textarea } from '@/components/ui/textarea'
import { useActiveExperts, useAppStore } from '@/hooks/useAppStore'
import type { AiAnswer, SourceRef } from '@/types'
import { cn } from '@/utils/cn'
import { formatDate } from '@/utils/format'
import {
  formatReliability,
  reliabilityPercent,
  statusFromAnswer,
} from '@/utils/reliability'

const EXAMPLES = [
  'Quels textes encadrent la fiscalité des plus-values de cession de titres cotés ?',
  'Quelles sont les obligations réglementaires applicables aux intermédiaires en Bourse ?',
  'Quelle est la procédure interne applicable en cas de suspicion LAB/FT ?',
  'Existe-t-il une consultation validée sur ce sujet ?',
  'ما هي واجبات الوسطاء في البورصة؟',
]

export function AssistantPage() {
  const { state, currentUser, askAssistant, createExpertiseRequest } = useAppStore()
  const [params] = useSearchParams()
  const navigate = useNavigate()
  const convId = params.get('conv')
  const conversations = state.conversations.filter((c) => c.userId === currentUser?.id)
  const active = conversations.find((c) => c.id === convId) ?? null
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [source, setSource] = useState<SourceRef | null>(null)
  const [escalade, setEscalade] = useState<{ question: string; answer?: AiAnswer } | null>(null)
  const [motif, setMotif] = useState('Validation humaine recommandée')
  const [domain, setDomain] = useState<'juridique' | 'fiscal'>('juridique')
  const [expertId, setExpertId] = useState('')
  const [comment, setComment] = useState('')
  const experts = useActiveExperts(domain === 'fiscal' ? 'fiscale' : 'juridique')

  async function send(q?: string) {
    const question = (q ?? input).trim()
    if (!question) return
    setLoading(true)
    setInput('')
    try {
      const id = await askAssistant(active?.id ?? null, question)
      navigate(`/collaborateur/assistant?conv=${id}`)
    } finally {
      setLoading(false)
    }
  }

  function openEscalade(question: string, answer?: AiAnswer) {
    setEscalade({ question, answer })
    setMotif(
      answer?.category === 3
        ? 'Score de fiabilité insuffisant / sources non exploitables'
        : 'Validation humaine recommandée',
    )
    setDomain(question.toLowerCase().includes('fisc') || question.toLowerCase().includes('cea') ? 'fiscal' : 'juridique')
    setExpertId('')
    setComment('')
  }

  function submitEscalade() {
    if (!escalade || !expertId) {
      toast.error('Sélectionnez un expert actif')
      return
    }
    const id = createExpertiseRequest({
      question: escalade.question,
      aiAnswer: escalade.answer,
      motif,
      domain,
      expertId,
      comment,
    })
    toast.success(`Demande ${id} créée — en attente du comité`)
    setEscalade(null)
    navigate('/collaborateur/expertise')
  }

  return (
    <div className="flex h-[calc(100vh-7.5rem)] min-h-[560px] flex-col gap-4 lg:flex-row">
      <aside className="flex w-full shrink-0 flex-col rounded-lg border border-amen-border bg-white lg:w-72">
        <div className="flex items-center justify-between border-b border-amen-border p-3">
          <p className="text-sm font-semibold text-amen-navy">Conversations</p>
          <Button size="sm" variant="outline" onClick={() => navigate('/collaborateur/assistant')}>
            <Plus className="h-3.5 w-3.5" /> Nouvelle
          </Button>
        </div>
        <div className="flex-1 overflow-y-auto p-2">
          {conversations.map((c) => (
            <button
              key={c.id}
              onClick={() => navigate(`/collaborateur/assistant?conv=${c.id}`)}
              className={cn(
                'mb-1 w-full rounded-md px-3 py-2 text-left text-sm hover:bg-slate-50',
                active?.id === c.id && 'bg-amen-navy/5',
              )}
            >
              <p className="line-clamp-2 font-medium text-amen-navy">{c.title}</p>
              <p className="text-[11px] text-amen-muted">{formatDate(c.updatedAt)}</p>
            </button>
          ))}
        </div>
      </aside>

      <div className="flex min-w-0 flex-1 flex-col rounded-lg border border-amen-border bg-white">
        <div className="border-b border-amen-border p-4">
          <PageHeader
            title="Assistant réglementaire BNI-AI"
            description="Assistant documentaire de démonstration — droit, fiscalité, réglementation financière et procédures internes. Corpus mis à jour le 15/10/2026. Français et arabe pris en charge."
          />
        </div>

        <div className="flex-1 space-y-4 overflow-y-auto p-4">
          {!active && (
            <div className="rounded-lg bg-amen-bg p-5">
              <div className="flex items-center gap-2 text-amen-navy">
                <BookOpen className="h-4 w-4 text-amen-green" />
                <p className="font-medium">Comment puis-je vous aider ?</p>
              </div>
              <p className="mt-2 text-sm text-amen-muted">
                Posez une question ou choisissez un exemple. Les réponses et scores de fiabilité sont simulés.
              </p>
              <div className="mt-4 flex flex-wrap gap-2">
                {EXAMPLES.map((ex) => (
                  <button
                    key={ex}
                    className="rounded-md border border-amen-border bg-white px-3 py-2 text-left text-xs text-amen-navy hover:border-amen-green"
                    onClick={() => send(ex)}
                  >
                    {ex}
                  </button>
                ))}
              </div>
            </div>
          )}

          {active?.messages.map((m) => (
            <motion.div
              key={m.id}
              initial={{ opacity: 0, y: 8 }}
              animate={{ opacity: 1, y: 0 }}
              className={cn('max-w-3xl', m.role === 'user' ? 'ml-auto' : '')}
            >
              {m.role === 'user' ? (
                <div className="rounded-lg bg-amen-navy px-4 py-3 text-sm text-white">{m.content}</div>
              ) : (
                <div className="rounded-lg border border-amen-border bg-white p-4 shadow-soft">
                  {m.answer && (
                    <>
                      <div className="mb-3 flex flex-wrap items-center gap-2">
                        <AnswerStatusBadge status={statusFromAnswer(m.answer)} />
                        <Badge variant="muted">Simulation — pas d’IA réelle</Badge>
                        <span className="text-xs text-amen-muted">
                          Langue : {m.answer.language === 'ar' ? 'Arabe' : 'Français'}
                        </span>
                      </div>
                      <p className="text-sm font-medium text-amen-navy">{m.answer.synthetic}</p>
                      {statusFromAnswer(m.answer) !== 'escalade' && (
                        <p className="mt-3 text-sm text-amen-muted">{m.answer.detailed}</p>
                      )}
                      {m.answer.reservations && (
                        <p className="mt-2 text-xs text-amen-warn">{m.answer.reservations}</p>
                      )}
                      <div className="mt-4">
                        <div className="mb-1 flex justify-between text-xs">
                          <span>Fiabilité estimée : {formatReliability(m.answer.reliabilityScore)}</span>
                          <span className="text-amen-muted">Score simulé (0 à 1)</span>
                        </div>
                        <Progress
                          value={reliabilityPercent(m.answer.reliabilityScore)}
                          barClassName={
                            statusFromAnswer(m.answer) === 'confirmee'
                              ? 'bg-amen-green'
                              : statusFromAnswer(m.answer) === 'a_verifier'
                                ? 'bg-amen-warn'
                                : 'bg-amen-danger'
                          }
                        />
                      </div>
                      {statusFromAnswer(m.answer) === 'confirmee' && (
                        <div className="mt-3 space-y-2">
                          <p className="text-xs text-amen-green">
                            Statut : confirmée pour ce prototype, sous réserve de sources pertinentes. Ce n’est pas un avis juridique.
                          </p>
                          <div className="flex flex-wrap gap-2">
                            <Button size="sm" variant="outline" onClick={() => toast.success('Merci pour votre évaluation')}>
                              Utile
                            </Button>
                            <Button size="sm" variant="ghost" onClick={() => toast.message('Évaluation enregistrée')}>
                              À améliorer
                            </Button>
                          </div>
                        </div>
                      )}
                      {statusFromAnswer(m.answer) === 'a_verifier' && (
                        <div className="mt-3 rounded-md border border-amber-200 bg-amber-50 p-3 text-sm text-amber-800">
                          Réponse provisoire — une validation humaine est recommandée.
                          <Button
                            size="sm"
                            variant="warn"
                            className="mt-2"
                            onClick={() =>
                              openEscalade(
                                active.messages.find((x) => x.role === 'user' && x.createdAt <= m.createdAt)?.content ??
                                  active.title,
                                m.answer,
                              )
                            }
                          >
                            Demander une validation à un expert
                          </Button>
                        </div>
                      )}
                      {statusFromAnswer(m.answer) === 'escalade' && (
                        <div className="mt-3 rounded-md border border-red-200 bg-red-50 p-3 text-sm text-red-800">
                          <Button
                            size="sm"
                            className="mt-1"
                            onClick={() =>
                              openEscalade(
                                active.messages.find((x) => x.role === 'user' && x.createdAt <= m.createdAt)?.content ??
                                  active.title,
                                m.answer,
                              )
                            }
                          >
                            Transmettre la question à un expert
                          </Button>
                        </div>
                      )}
                      {m.answer.sources.length > 0 && (
                        <div className="mt-4 border-t border-amen-border pt-3">
                          <p className="mb-2 text-xs font-semibold uppercase text-amen-muted">Sources (démo)</p>
                          {m.answer.sources.map((s) => (
                            <button
                              key={s.id}
                              className="mb-2 flex w-full items-start gap-2 rounded-md border border-amen-border px-3 py-2 text-left hover:bg-slate-50"
                              onClick={() => setSource(s)}
                            >
                              <BookOpen className="mt-0.5 h-4 w-4 text-amen-green" />
                              <span>
                                <span className="block text-sm font-medium text-amen-navy">{s.title}</span>
                                <span className="text-xs text-amen-muted">
                                  {s.reference} · {formatDate(s.date)}
                                </span>
                              </span>
                            </button>
                          ))}
                        </div>
                      )}
                    </>
                  )}
                </div>
              )}
            </motion.div>
          ))}

          {loading && (
            <div className="flex items-center gap-2 text-sm text-amen-muted">
              <span className="h-2 w-2 animate-pulse-soft rounded-full bg-amen-green" />
              Analyse du corpus de démonstration…
            </div>
          )}
        </div>

        <div className="border-t border-amen-border p-3">
          <div className="flex gap-2">
            <Textarea
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Posez votre question en français ou en arabe…"
              className="min-h-[48px] resize-none"
              onKeyDown={(e) => {
                if (e.key === 'Enter' && !e.shiftKey) {
                  e.preventDefault()
                  void send()
                }
              }}
            />
            <Button onClick={() => void send()} disabled={loading || !input.trim()} className="shrink-0">
              <Send className="h-4 w-4" />
            </Button>
          </div>
        </div>
      </div>

      <Modal open={!!source} onClose={() => setSource(null)} title="Extrait source" description="Donnée de démonstration">
        {source && (
          <div className="space-y-3 text-sm">
            <p className="font-medium text-amen-navy">{source.title}</p>
            <p className="text-amen-muted">
              {source.reference} · {formatDate(source.date)}
            </p>
            <p className="rounded-md bg-slate-50 p-3 leading-relaxed">{source.excerpt}</p>
            {source.url && (
              <a href={source.url} target="_blank" rel="noreferrer" className="text-amen-green hover:underline">
                Consulter la source officielle
              </a>
            )}
          </div>
        )}
      </Modal>

      <Modal
        open={!!escalade}
        onClose={() => setEscalade(null)}
        title="Transmettre à un expert"
        className="max-w-xl"
        footer={
          <>
            <Button variant="secondary" onClick={() => setEscalade(null)}>
              Annuler
            </Button>
            <Button onClick={submitEscalade}>Envoyer la demande</Button>
          </>
        }
      >
        {escalade && (
          <div className="space-y-3 text-sm">
            <div>
              <Label>Question</Label>
              <p className="mt-1 rounded-md bg-slate-50 p-2">{escalade.question}</p>
            </div>
            {escalade.answer && (
              <div>
                <Label>Réponse IA (démo)</Label>
                <p className="mt-1 rounded-md bg-slate-50 p-2">{escalade.answer.synthetic}</p>
              </div>
            )}
            <div>
              <Label>Motif</Label>
              <InputLike value={motif} onChange={setMotif} />
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div>
                <Label>Domaine</Label>
                <Select
                  className="mt-1"
                  value={domain}
                  onChange={(e) => setDomain(e.target.value as 'juridique' | 'fiscal')}
                >
                  <option value="juridique">Juridique</option>
                  <option value="fiscal">Fiscal</option>
                </Select>
              </div>
              <div>
                <Label>Expert actif</Label>
                <Select className="mt-1" value={expertId} onChange={(e) => setExpertId(e.target.value)}>
                  <option value="">Sélectionner…</option>
                  {experts.map((ex) => (
                    <option key={ex.id} value={ex.id}>
                      {ex.firstName} {ex.lastName}
                    </option>
                  ))}
                </Select>
              </div>
            </div>
            <div>
              <Label>Commentaire (facultatif)</Label>
              <Textarea className="mt-1" value={comment} onChange={(e) => setComment(e.target.value)} />
            </div>
          </div>
        )}
      </Modal>
    </div>
  )
}

function InputLike({ value, onChange }: { value: string; onChange: (v: string) => void }) {
  return (
    <input
      className="mt-1 flex h-10 w-full rounded-md border border-amen-border px-3 text-sm"
      value={value}
      onChange={(e) => onChange(e.target.value)}
    />
  )
}
