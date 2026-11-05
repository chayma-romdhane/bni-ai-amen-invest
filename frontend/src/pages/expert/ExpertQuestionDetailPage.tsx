import { useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { toast } from 'sonner'
import { PageHeader } from '@/components/shared/PageHeader'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Textarea } from '@/components/ui/textarea'
import { useAppStore } from '@/hooks/useAppStore'
import { formatReliability } from '@/utils/reliability'

export function ExpertQuestionDetailPage() {
  const { id } = useParams()
  const { state, expertUpdateRequest } = useAppStore()
  const req = state.expertiseRequests.find((e) => e.id === id)
  const [answer, setAnswer] = useState(req?.expertDraft ?? req?.expertAnswer ?? '')
  const [reasoning, setReasoning] = useState(req?.expertReasoning ?? '')
  const [references, setReferences] = useState(req?.expertReferences ?? '')
  const [reservations, setReservations] = useState(req?.expertReservations ?? '')
  const [recommendations, setRecommendations] = useState(req?.expertRecommendations ?? '')
  const [attached, setAttached] = useState<string[]>([])

  if (!req) {
    return <p>Demande introuvable. <Link to="/expert/questions">Retour</Link></p>
  }

  const docs = state.novelties.filter((n) => n.status === 'integre' || n.status === 'valide')
  const col = state.users.find((u) => u.id === req.collaboratorId)

  return (
    <div>
      <PageHeader
        title={`Question ${req.id}`}
        breadcrumbs={[
          { label: 'Questions', href: '/expert/questions' },
          { label: req.id },
        ]}
      />
      <div className="grid gap-4 xl:grid-cols-3">
        <Card className="xl:col-span-1">
          <CardHeader><CardTitle>Question et contexte</CardTitle></CardHeader>
          <CardContent className="space-y-3 text-sm">
            <p className="font-medium text-amen-navy">{req.question}</p>
            <p className="text-amen-muted">Demandeur : {col ? `${col.firstName} ${col.lastName}` : '—'}</p>
            <p>Motif : {req.motif}</p>
            {req.comment && <p>Commentaire : {req.comment}</p>}
            {req.collaboratorFollowUp && <p>Complément collaborateur : {req.collaboratorFollowUp}</p>}
            {req.aiAnswer && (
              <div className="rounded-md bg-slate-50 p-3">
                <p className="font-medium">Réponse simulée (score {formatReliability(req.aiAnswer.reliabilityScore)})</p>
                <p className="mt-1">{req.aiAnswer.synthetic}</p>
              </div>
            )}
          </CardContent>
        </Card>

        <Card className="xl:col-span-1">
          <CardHeader><CardTitle>Recherche documentaire</CardTitle></CardHeader>
          <CardContent className="space-y-2 text-sm">
            {docs.slice(0, 6).map((d) => {
              const checked = attached.includes(d.id)
              return (
                <label key={d.id} className="block rounded-md border border-amen-border p-2">
                  <div className="flex items-start gap-2">
                    <input
                      type="checkbox"
                      className="mt-1"
                      checked={checked}
                      onChange={() =>
                        setAttached((ids) => (checked ? ids.filter((x) => x !== d.id) : [...ids, d.id]))
                      }
                    />
                    <span>
                      <span className="block font-medium text-amen-navy">{d.title}</span>
                      <span className="text-xs text-amen-muted">{d.references?.[0] ?? d.id} · {d.publicationDate}</span>
                      <a className="block text-xs text-amen-green" href={d.authorityUrl} target="_blank" rel="noreferrer">Lien source</a>
                    </span>
                  </div>
                </label>
              )
            })}
            {req.aiAnswer?.sources.map((s) => (
              <div key={s.id} className="rounded-md border border-dashed border-amen-border p-2">
                <p className="font-medium">{s.title}</p>
                <p className="text-xs text-amen-muted">{s.excerpt}</p>
              </div>
            ))}
          </CardContent>
        </Card>

        <Card className="xl:col-span-1">
          <CardHeader><CardTitle>Rédaction de la réponse</CardTitle></CardHeader>
          <CardContent className="space-y-3">
            <div>
              <p className="mb-1 text-xs font-medium text-amen-muted">Réponse finale</p>
              <Textarea value={answer} onChange={(e) => setAnswer(e.target.value)} className="min-h-[120px]" />
            </div>
            <div>
              <p className="mb-1 text-xs font-medium text-amen-muted">Raisonnement</p>
              <Textarea value={reasoning} onChange={(e) => setReasoning(e.target.value)} />
            </div>
            <div>
              <p className="mb-1 text-xs font-medium text-amen-muted">Références</p>
              <Textarea value={references} onChange={(e) => setReferences(e.target.value)} />
            </div>
            <div>
              <p className="mb-1 text-xs font-medium text-amen-muted">Réserves</p>
              <Textarea value={reservations} onChange={(e) => setReservations(e.target.value)} />
            </div>
            <div>
              <p className="mb-1 text-xs font-medium text-amen-muted">Recommandations</p>
              <Textarea value={recommendations} onChange={(e) => setRecommendations(e.target.value)} />
            </div>
            <div className="flex flex-wrap gap-2">
              <Button
                variant="secondary"
                onClick={() => {
                  expertUpdateRequest(req.id, {
                    expertDraft: answer,
                    expertReasoning: reasoning,
                    expertReferences: references,
                    expertReservations: reservations,
                    expertRecommendations: recommendations,
                  }, 'draft')
                  toast.success('Brouillon enregistré')
                }}
              >
                Enregistrer le brouillon
              </Button>
              <Button
                onClick={() => {
                  if (!answer.trim()) {
                    toast.error('Réponse requise')
                    return
                  }
                  const extra = docs
                    .filter((d) => attached.includes(d.id))
                    .map((d) => `${d.title} (${d.references?.[0] ?? d.id})`)
                    .join('\n')
                  expertUpdateRequest(req.id, {
                    expertAnswer: answer,
                    expertDraft: answer,
                    expertReasoning: reasoning,
                    expertReferences: [references, extra].filter(Boolean).join('\n'),
                    expertReservations: reservations,
                    expertRecommendations: recommendations,
                  }, 'send')
                  toast.success('Réponse envoyée au collaborateur')
                }}
              >
                Envoyer la réponse
              </Button>
              <Button
                variant="warn"
                onClick={() => {
                  expertUpdateRequest(req.id, {}, 'complement')
                  toast.message('Complément d’information demandé')
                }}
              >
                Demander un complément
              </Button>
              <Button
                variant="outline"
                onClick={() => {
                  expertUpdateRequest(req.id, {}, 'classify')
                  toast.message('Question classée')
                }}
              >
                Classer
              </Button>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
