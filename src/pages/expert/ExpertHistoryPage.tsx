import { Link } from 'react-router-dom'
import { PageHeader } from '@/components/shared/PageHeader'
import { useAppStore } from '@/hooks/useAppStore'
import { formatDate } from '@/utils/format'

export function ExpertHistoryPage() {
  const { state, currentUser } = useAppStore()
  const rows = state.expertiseRequests
    .filter((e) => e.expertId === currentUser?.id && e.status === 'reponse_apportee')
    .sort((a, b) => (b.answeredAt ?? b.updatedAt).localeCompare(a.answeredAt ?? a.updatedAt))

  return (
    <div>
      <PageHeader title="Historique de mes réponses" />
      <div className="space-y-3">
        {rows.map((e) => (
          <Link
            key={e.id}
            to={`/expert/questions/${e.id}`}
            className="block rounded-lg border border-amen-border bg-white p-4 hover:shadow-soft"
          >
            <p className="font-medium text-amen-navy">{e.question}</p>
            <p className="mt-1 text-sm text-amen-muted line-clamp-2">{e.expertAnswer}</p>
            <p className="mt-2 text-xs text-amen-muted">{formatDate(e.answeredAt)}</p>
          </Link>
        ))}
        {rows.length === 0 && <p className="text-sm text-amen-muted">Aucune réponse envoyée pour le moment.</p>}
      </div>
    </div>
  )
}
