import { useState } from 'react'
import { toast } from 'sonner'
import { PageHeader } from '@/components/shared/PageHeader'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Modal } from '@/components/ui/modal'
import { Textarea } from '@/components/ui/textarea'
import { useAppStore } from '@/hooks/useAppStore'
import { formatDate } from '@/utils/format'

export function ExpertAccountsPage() {
  const { state, decideExpertAccount } = useAppStore()
  const pending = state.users.filter(
    (u) => u.status === 'en_attente' && (u.role === 'expert_juridique' || u.role === 'expert_fiscal'),
  )
  const [refuseId, setRefuseId] = useState<string | null>(null)
  const [reason, setReason] = useState('')

  return (
    <div>
      <PageHeader title="Demandes de comptes experts" description="Acceptez ou refusez les inscriptions experts." />
      <div className="space-y-3">
        {pending.map((u) => (
          <div key={u.id} className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-amen-border bg-white p-4">
            <div>
              <p className="font-medium text-amen-navy">{u.firstName} {u.lastName}</p>
              <p className="text-sm text-amen-muted">{u.email} · {u.specialty} · {formatDate(u.createdAt)}</p>
              <Badge className="mt-1" variant="warn">En attente</Badge>
            </div>
            <div className="flex gap-2">
              <Button
                size="sm"
                onClick={() => {
                  decideExpertAccount(u.id, true)
                  toast.success('Compte expert activé')
                }}
              >
                Accepter
              </Button>
              <Button size="sm" variant="danger" onClick={() => setRefuseId(u.id)}>
                Refuser
              </Button>
            </div>
          </div>
        ))}
        {pending.length === 0 && <p className="text-sm text-amen-muted">Aucune demande en attente.</p>}
      </div>

      <Modal
        open={!!refuseId}
        onClose={() => setRefuseId(null)}
        title="Refuser la demande"
        footer={
          <Button
            variant="danger"
            onClick={() => {
              if (!refuseId || !reason.trim()) {
                toast.error('Motif requis')
                return
              }
              decideExpertAccount(refuseId, false, reason)
              toast.message('Demande refusée')
              setRefuseId(null)
              setReason('')
            }}
          >
            Confirmer
          </Button>
        }
      >
        <Textarea value={reason} onChange={(e) => setReason(e.target.value)} placeholder="Motif" />
      </Modal>
    </div>
  )
}
