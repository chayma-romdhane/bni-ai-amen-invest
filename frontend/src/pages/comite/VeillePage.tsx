import { Link } from 'react-router-dom'
import { PageHeader } from '@/components/shared/PageHeader'
import { NoveltyStatusBadge } from '@/components/shared/StatusBadge'
import { Badge } from '@/components/ui/badge'
import { useAppStore } from '@/hooks/useAppStore'
import { formatDate } from '@/utils/format'
import { domainLabel } from '@/utils/labels'

export function VeillePage() {
  const { state } = useAppStore()
  const items = [...state.novelties].sort((a, b) => b.detectionDate.localeCompare(a.detectionDate))

  return (
    <div>
      <PageHeader title="Veille réglementaire" description="Vue d’ensemble des documents détectés, validés ou refusés." />
      <div className="space-y-2">
        {items.map((n) => (
          <div key={n.id} className="rounded-lg border border-amen-border bg-white p-4">
            <div className="flex flex-wrap items-center gap-2">
              <NoveltyStatusBadge status={n.status} />
              <Badge variant="outline">{domainLabel[n.domain]}</Badge>
            </div>
            <p className="mt-2 font-medium text-amen-navy">{n.title}</p>
            <p className="text-xs text-amen-muted">
              {n.authority} · détecté {formatDate(n.detectionDate)} · publié {formatDate(n.publicationDate)}
            </p>
            {(n.status === 'integre' || n.status === 'valide') && (
              <Link className="mt-2 inline-block text-sm text-amen-green" to="/collaborateur/actualites">
                Visible dans les actualités collaborateur
              </Link>
            )}
          </div>
        ))}
      </div>
    </div>
  )
}
