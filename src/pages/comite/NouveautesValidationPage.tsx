import { useState } from 'react'
import { Link } from 'react-router-dom'
import { toast } from 'sonner'
import { PageHeader } from '@/components/shared/PageHeader'
import { NoveltyStatusBadge } from '@/components/shared/StatusBadge'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'
import { Modal } from '@/components/ui/modal'
import { Textarea } from '@/components/ui/textarea'
import { useAppStore } from '@/hooks/useAppStore'
import type { RegulatoryNovelty } from '@/types'
import { formatDate } from '@/utils/format'
import { domainLabel } from '@/utils/labels'

export function NouveautesValidationPage() {
  const { state, decideNovelty } = useAppStore()
  const items = state.novelties.filter((n) =>
    ['en_attente_validation', 'en_analyse', 'detecte'].includes(n.status),
  )
  const [selected, setSelected] = useState<RegulatoryNovelty | null>(null)
  const [refuseOpen, setRefuseOpen] = useState(false)
  const [reason, setReason] = useState('')
  const [confirmValidate, setConfirmValidate] = useState(false)

  return (
    <div>
      <PageHeader
        title="Nouveautés à valider"
        description="Examinez, validez ou refusez les documents détectés avant intégration au corpus de démonstration."
      />
      <div className="space-y-3">
        {items.map((n) => (
          <Card key={n.id}>
            <CardContent className="p-4">
              <div className="flex flex-wrap items-start justify-between gap-3">
                <div className="min-w-0 flex-1">
                  <div className="mb-1 flex flex-wrap gap-2">
                    <NoveltyStatusBadge status={n.status} />
                    <span className="text-xs text-amen-muted">{domainLabel[n.domain]}</span>
                  </div>
                  <h3 className="font-semibold text-amen-navy">{n.title}</h3>
                  <p className="mt-1 text-sm text-amen-muted">{n.summary}</p>
                  <p className="mt-2 text-xs text-amen-muted">
                    {n.authority} · Publié {formatDate(n.publicationDate)} · Détecté {formatDate(n.detectionDate)}
                  </p>
                </div>
                <div className="flex flex-wrap gap-2">
                  <Button size="sm" variant="outline" onClick={() => setSelected(n)}>
                    Dossier détaillé
                  </Button>
                  <Button
                    size="sm"
                    onClick={() => {
                      setSelected(n)
                      setConfirmValidate(true)
                    }}
                  >
                    Valider et intégrer
                  </Button>
                  <Button
                    size="sm"
                    variant="danger"
                    onClick={() => {
                      setSelected(n)
                      setRefuseOpen(true)
                    }}
                  >
                    Refuser
                  </Button>
                  <Button
                    size="sm"
                    variant="warn"
                    onClick={() => {
                      decideNovelty(n.id, 'request_changes', 'Modifications demandées')
                      toast.message('Modifications demandées')
                    }}
                  >
                    Demander des modifications
                  </Button>
                </div>
              </div>
            </CardContent>
          </Card>
        ))}
        {items.length === 0 && <p className="text-sm text-amen-muted">Aucune nouveauté en attente.</p>}
      </div>

      <Modal open={!!selected && !refuseOpen && !confirmValidate} onClose={() => setSelected(null)} title="Dossier détaillé" className="max-w-2xl">
        {selected && (
          <div className="space-y-3 text-sm">
            <p>{selected.summary}</p>
            <p className="text-amen-warn">Impact : {selected.impact}</p>
            {selected.changes && (
              <ul className="list-disc pl-5">
                {selected.changes.map((c) => <li key={c}>{c}</li>)}
              </ul>
            )}
            {selected.previousVersionId && (
              <p>
                Version précédente :{' '}
                <Link className="text-amen-green" to={`/comite/veille`}>
                  {selected.previousVersionId}
                </Link>
              </p>
            )}
            <Button asChild variant="outline" size="sm">
              <a href={selected.authorityUrl} target="_blank" rel="noreferrer">Consulter le document (lien source)</a>
            </Button>
          </div>
        )}
      </Modal>

      <Modal
        open={confirmValidate}
        onClose={() => setConfirmValidate(false)}
        title="Confirmer l’intégration"
        description="Le document sera intégré à la base documentaire du prototype et publié dans les actualités."
        footer={
          <>
            <Button variant="secondary" onClick={() => setConfirmValidate(false)}>Annuler</Button>
            <Button
              onClick={() => {
                if (selected) {
                  decideNovelty(selected.id, 'validate')
                  toast.success('Document validé et intégré')
                }
                setConfirmValidate(false)
                setSelected(null)
              }}
            >
              Confirmer
            </Button>
          </>
        }
      >
        <p className="text-sm">{selected?.title}</p>
      </Modal>

      <Modal
        open={refuseOpen}
        onClose={() => setRefuseOpen(false)}
        title="Refuser la nouveauté"
        footer={
          <>
            <Button variant="secondary" onClick={() => setRefuseOpen(false)}>Annuler</Button>
            <Button
              variant="danger"
              onClick={() => {
                if (!reason.trim()) {
                  toast.error('Motif requis')
                  return
                }
                if (selected) {
                  decideNovelty(selected.id, 'refuse', reason)
                  toast.message('Document refusé')
                }
                setRefuseOpen(false)
                setReason('')
                setSelected(null)
              }}
            >
              Refuser
            </Button>
          </>
        }
      >
        <Textarea placeholder="Motif du refus" value={reason} onChange={(e) => setReason(e.target.value)} />
      </Modal>
    </div>
  )
}
