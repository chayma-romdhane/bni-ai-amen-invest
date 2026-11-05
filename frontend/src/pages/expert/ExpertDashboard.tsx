import { Link } from 'react-router-dom'
import { PageHeader } from '@/components/shared/PageHeader'
import { ExpertiseStatusBadge } from '@/components/shared/StatusBadge'
import { StatCard } from '@/components/shared/StatCard'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { useAppStore } from '@/hooks/useAppStore'
import { formatDate } from '@/utils/format'
import { ClipboardList, CheckCircle2, PenLine, Hourglass } from 'lucide-react'

export function ExpertDashboard() {
  const { state, currentUser } = useAppStore()
  const mine = state.expertiseRequests.filter((e) => e.expertId === currentUser?.id)
  const pending = mine.filter((e) => e.status === 'assignee').length
  const ongoing = mine.filter((e) => e.status === 'en_cours' || e.status === 'complements_demandes').length
  const drafted = mine.filter((e) => e.status === 'en_cours' && e.expertDraft).length
  const done = mine.filter((e) => e.status === 'reponse_apportee').length

  return (
    <div className="space-y-6">
      <PageHeader
        title={`Bonjour ${currentUser?.firstName}`}
        description="Traitez les questions qui vous sont assignées et capitalisez vos réponses dans BNI-AI."
      />
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard label="En attente" value={pending} icon={Hourglass} />
        <StatCard label="En cours" value={ongoing} icon={PenLine} />
        <StatCard label="Brouillons" value={drafted} icon={ClipboardList} />
        <StatCard label="Réponses validées" value={done} icon={CheckCircle2} />
      </div>
      <Card>
        <CardHeader>
          <CardTitle>Questions assignées</CardTitle>
        </CardHeader>
        <CardContent className="space-y-2">
          {mine.filter((e) => !['reponse_apportee', 'classee', 'refusee'].includes(e.status)).map((e) => (
            <Link
              key={e.id}
              to={`/expert/questions/${e.id}`}
              className="flex items-center justify-between rounded-md border border-amen-border px-3 py-2 hover:bg-slate-50"
            >
              <div>
                <p className="text-sm font-medium text-amen-navy line-clamp-1">{e.question}</p>
                <p className="text-xs text-amen-muted">{e.id} · {formatDate(e.updatedAt)}</p>
              </div>
              <ExpertiseStatusBadge status={e.status} />
            </Link>
          ))}
          {mine.length === 0 && <p className="text-sm text-amen-muted">Aucune question assignée.</p>}
        </CardContent>
      </Card>
    </div>
  )
}
