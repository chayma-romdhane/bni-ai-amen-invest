import { useState } from 'react'
import { toast } from 'sonner'
import { PageHeader } from '@/components/shared/PageHeader'
import { ExpertiseStatusBadge } from '@/components/shared/StatusBadge'
import { Button } from '@/components/ui/button'
import { Modal } from '@/components/ui/modal'
import { Select } from '@/components/ui/select'
import { Textarea } from '@/components/ui/textarea'
import { useActiveExperts, useAppStore } from '@/hooks/useAppStore'
import type { ExpertiseRequest } from '@/types'
import { formatDateTime } from '@/utils/format'
import { formatReliability } from '@/utils/reliability'

export function ExpertiseComitePage() {
  const { state, decideExpertise } = useAppStore()
  const [selected, setSelected] = useState<ExpertiseRequest | null>(null)
  const [refuseReason, setRefuseReason] = useState('')
  const [reassignId, setReassignId] = useState('')
  const [mode, setMode] = useState<'view' | 'refuse' | 'reassign' | null>(null)
  const experts = useActiveExperts(selected?.domain === 'fiscal' ? 'fiscale' : 'juridique')

  const rows = [...state.expertiseRequests].sort((a, b) => b.updatedAt.localeCompare(a.updatedAt))

  return (
    <div>
      <PageHeader title="Demandes d’expertise" description="Approuvez, refusez ou réassignez les demandes des collaborateurs." />
      <div className="overflow-auto rounded-lg border border-amen-border bg-white">
        <table className="w-full min-w-[800px] text-sm">
          <thead className="bg-slate-50 text-left text-xs uppercase text-amen-muted">
            <tr>
              <th className="px-3 py-3">ID</th>
              <th className="px-3 py-3">Collaborateur</th>
              <th className="px-3 py-3">Question</th>
              <th className="px-3 py-3">Domaine</th>
              <th className="px-3 py-3">Score</th>
              <th className="px-3 py-3">Expert</th>
              <th className="px-3 py-3">Date</th>
              <th className="px-3 py-3">Statut</th>
              <th className="px-3 py-3" />
            </tr>
          </thead>
          <tbody>
            {rows.map((e) => {
              const col = state.users.find((u) => u.id === e.collaboratorId)
              const exp = state.users.find((u) => u.id === (e.expertId ?? e.requestedExpertId))
              return (
                <tr key={e.id} className="border-t border-amen-border">
                  <td className="px-3 py-3 whitespace-nowrap">{e.id}</td>
                  <td className="px-3 py-3">{col ? `${col.firstName} ${col.lastName}` : '—'}</td>
                  <td className="px-3 py-3 max-w-xs truncate">{e.question}</td>
                  <td className="px-3 py-3">{e.domain}</td>
                  <td className="px-3 py-3">{e.aiAnswer ? formatReliability(e.aiAnswer.reliabilityScore) : '—'}</td>
                  <td className="px-3 py-3">{exp ? `${exp.firstName} ${exp.lastName}` : '—'}</td>
                  <td className="px-3 py-3 whitespace-nowrap">{formatDateTime(e.createdAt)}</td>
                  <td className="px-3 py-3"><ExpertiseStatusBadge status={e.status} /></td>
                  <td className="px-3 py-3">
                    <Button size="sm" variant="outline" onClick={() => { setSelected(e); setMode('view') }}>Ouvrir</Button>
                  </td>
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>

      <Modal
        open={mode === 'view' && !!selected}
        onClose={() => setMode(null)}
        title="Détail de la demande"
        className="max-w-2xl"
        footer={
          selected?.status === 'en_attente_comite' ? (
            <>
              <Button variant="danger" onClick={() => setMode('refuse')}>Refuser</Button>
              <Button variant="secondary" onClick={() => { setReassignId(selected.requestedExpertId ?? ''); setMode('reassign') }}>Réassigner</Button>
              <Button
                onClick={() => {
                  decideExpertise(selected.id, 'approve')
                  toast.success('Demande transmise à l’expert')
                  setMode(null)
                }}
              >
                Approuver et transmettre
              </Button>
            </>
          ) : undefined
        }
      >
        {selected && (
          <div className="space-y-3 text-sm">
            <p className="font-medium">{selected.question}</p>
            <p className="text-amen-muted">Motif : {selected.motif}</p>
            {selected.comment && <p>Commentaire : {selected.comment}</p>}
            {selected.aiAnswer && (
              <div className="rounded-md bg-slate-50 p-3">
                <p className="font-medium">Réponse simulée — score {formatReliability(selected.aiAnswer.reliabilityScore)}</p>
                <p className="mt-1">{selected.aiAnswer.synthetic}</p>
              </div>
            )}
          </div>
        )}
      </Modal>

      <Modal
        open={mode === 'refuse'}
        onClose={() => setMode('view')}
        title="Refuser la demande"
        footer={
          <Button
            variant="danger"
            onClick={() => {
              if (!selected || !refuseReason.trim()) {
                toast.error('Motif requis')
                return
              }
              decideExpertise(selected.id, 'refuse', { reason: refuseReason })
              toast.message('Demande refusée')
              setMode(null)
              setRefuseReason('')
            }}
          >
            Confirmer le refus
          </Button>
        }
      >
        <Textarea value={refuseReason} onChange={(e) => setRefuseReason(e.target.value)} placeholder="Motif" />
      </Modal>

      <Modal
        open={mode === 'reassign'}
        onClose={() => setMode('view')}
        title="Réassigner à un autre expert"
        footer={
          <Button
            onClick={() => {
              if (!selected || !reassignId) return
              decideExpertise(selected.id, 'reassign', { expertId: reassignId })
              toast.success('Demande réassignée')
              setMode(null)
            }}
          >
            Réassigner
          </Button>
        }
      >
        <Select value={reassignId} onChange={(e) => setReassignId(e.target.value)}>
          <option value="">Choisir…</option>
          {experts.map((ex) => (
            <option key={ex.id} value={ex.id}>{ex.firstName} {ex.lastName}</option>
          ))}
        </Select>
      </Modal>
    </div>
  )
}
