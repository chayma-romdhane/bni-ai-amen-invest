import { useState } from 'react'
import { toast } from 'sonner'
import { ExpertiseStatusBadge } from '@/components/shared/StatusBadge'
import { EmptyState } from '@/components/shared/EmptyState'
import { PageHeader } from '@/components/shared/PageHeader'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'
import { Textarea } from '@/components/ui/textarea'
import { useAppStore } from '@/hooks/useAppStore'
import { formatDateTime } from '@/utils/format'
import { formatReliability } from '@/utils/reliability'

export function ExpertiseListPage() {
  const { state, currentUser, respondToComplement } = useAppStore()
  const [followUps, setFollowUps] = useState<Record<string, string>>({})
  const items = state.expertiseRequests
    .filter((e) => e.collaboratorId === currentUser?.id)
    .sort((a, b) => b.updatedAt.localeCompare(a.updatedAt))

  return (
    <div>
      <PageHeader
        title="Mes demandes d’expertise"
        description="Suivez le statut de vos demandes transmises au comité puis aux experts. Les changements sont enregistrés localement dans ce prototype."
      />
      {items.length === 0 ? (
        <EmptyState title="Aucune demande" description="Vous pouvez escalader depuis l’assistant lorsque la fiabilité est insuffisante." />
      ) : (
        <div className="space-y-3">
          {items.map((e) => {
            const expert = state.users.find((u) => u.id === (e.expertId ?? e.requestedExpertId))
            return (
              <Card key={e.id}>
                <CardContent className="space-y-2 p-4">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <p className="text-xs font-medium text-amen-muted">{e.id}</p>
                    <ExpertiseStatusBadge status={e.status} />
                  </div>
                  <p className="font-medium text-amen-navy">{e.question}</p>
                  <p className="text-sm text-amen-muted">
                    {e.domain} · {formatDateTime(e.createdAt)}
                    {expert ? ` · Expert : ${expert.firstName} ${expert.lastName}` : ''}
                    {e.aiAnswer ? ` · Score simulé ${formatReliability(e.aiAnswer.reliabilityScore)}` : ''}
                  </p>
                  {e.refusalReason && (
                    <p className="rounded-md bg-red-50 px-3 py-2 text-sm text-red-700">Motif du refus : {e.refusalReason}</p>
                  )}
                  {e.expertAnswer && (
                    <div className="space-y-2 rounded-md bg-emerald-50 px-3 py-2 text-sm text-emerald-900">
                      <p className="font-medium">Réponse de l’expert</p>
                      <p className="whitespace-pre-wrap">{e.expertAnswer}</p>
                      {e.expertReasoning && (
                        <p><span className="font-medium">Raisonnement :</span> {e.expertReasoning}</p>
                      )}
                      {e.expertReferences && (
                        <p><span className="font-medium">Références :</span> {e.expertReferences}</p>
                      )}
                      {e.expertReservations && (
                        <p><span className="font-medium">Réserves :</span> {e.expertReservations}</p>
                      )}
                      {e.expertRecommendations && (
                        <p><span className="font-medium">Recommandations :</span> {e.expertRecommendations}</p>
                      )}
                    </div>
                  )}
                  {e.status === 'complements_demandes' && (
                    <div className="rounded-md border border-amber-200 bg-amber-50 p-3">
                      <p className="text-sm text-amber-900">L’expert demande un complément d’information.</p>
                      <Textarea
                        className="mt-2 bg-white"
                        value={followUps[e.id] ?? e.collaboratorFollowUp ?? ''}
                        onChange={(ev) => setFollowUps((s) => ({ ...s, [e.id]: ev.target.value }))}
                        placeholder="Précisez le contexte ou joignez les éléments manquants (texte)."
                      />
                      <Button
                        size="sm"
                        className="mt-2"
                        onClick={() => {
                          const text = (followUps[e.id] ?? '').trim()
                          if (!text) {
                            toast.error('Saisissez un complément')
                            return
                          }
                          respondToComplement(e.id, text)
                          toast.success('Complément transmis à l’expert')
                        }}
                      >
                        Envoyer le complément
                      </Button>
                    </div>
                  )}
                </CardContent>
              </Card>
            )
          })}
        </div>
      )}
    </div>
  )
}
