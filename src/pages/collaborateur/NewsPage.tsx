import { useMemo, useState } from 'react'
import { Link } from 'react-router-dom'
import { EmptyState } from '@/components/shared/EmptyState'
import { PageHeader } from '@/components/shared/PageHeader'
import { NoveltyStatusBadge } from '@/components/shared/StatusBadge'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Select } from '@/components/ui/select'
import { useAppStore } from '@/hooks/useAppStore'
import type { DocumentType, Domain } from '@/types'
import { formatDate } from '@/utils/format'
import { documentTypeLabel, domainLabel } from '@/utils/labels'
import { cn } from '@/utils/cn'

export function NewsPage() {
  const { state } = useAppStore()
  const [q, setQ] = useState('')
  const [domain, setDomain] = useState<Domain | 'all'>('all')
  const [authority, setAuthority] = useState('all')
  const [docType, setDocType] = useState('all')
  const [from, setFrom] = useState('')
  const [page, setPage] = useState(1)
  const [view, setView] = useState<'cards' | 'list'>('cards')
  const published = state.novelties.filter((n) => n.status === 'integre' || n.status === 'valide')
  const authorities = [...new Set(published.map((n) => n.authority))]
  const pageSize = 6

  const filtered = useMemo(() => {
    return published
      .filter((n) => {
        const matchQ =
          n.title.toLowerCase().includes(q.toLowerCase()) ||
          n.summary.toLowerCase().includes(q.toLowerCase())
        const matchD = domain === 'all' || n.domain === domain
        const matchA = authority === 'all' || n.authority === authority
        const matchT = docType === 'all' || n.type === docType
        const matchDate = !from || n.publicationDate >= from
        return matchQ && matchD && matchA && matchT && matchDate
      })
      .sort((a, b) => b.publicationDate.localeCompare(a.publicationDate))
  }, [published, q, domain, authority, docType, from])

  const paged = filtered.slice(0, page * pageSize)

  return (
    <div>
      <PageHeader
        title="Actualités réglementaires"
        description="Nouveautés validées par le comité des risques. Documents fictifs de démonstration — non officiels."
      />
      <div className="mb-4 flex flex-wrap gap-3">
        <Input className="max-w-xs" placeholder="Rechercher…" value={q} onChange={(e) => setQ(e.target.value)} />
        <Select className="w-48" value={domain} onChange={(e) => setDomain(e.target.value as Domain | 'all')}>
          <option value="all">Tous domaines</option>
          {Object.entries(domainLabel).map(([k, v]) => (
            <option key={k} value={k}>{v}</option>
          ))}
        </Select>
        <Select className="w-56" value={authority} onChange={(e) => setAuthority(e.target.value)}>
          <option value="all">Toutes autorités</option>
          {authorities.map((a) => (
            <option key={a} value={a}>{a}</option>
          ))}
        </Select>
        <Select className="w-48" value={docType} onChange={(e) => setDocType(e.target.value)}>
          <option value="all">Tous types</option>
          {Object.entries(documentTypeLabel).map(([k, v]) => (
            <option key={k} value={k as DocumentType}>{v}</option>
          ))}
        </Select>
        <Input className="w-44" type="date" value={from} onChange={(e) => setFrom(e.target.value)} />
        <div className="flex gap-1">
          <Button size="sm" variant={view === 'cards' ? 'navy' : 'secondary'} onClick={() => setView('cards')}>Cartes</Button>
          <Button size="sm" variant={view === 'list' ? 'navy' : 'secondary'} onClick={() => setView('list')}>Liste</Button>
        </div>
      </div>

      {filtered.length === 0 ? (
        <EmptyState title="Aucune actualité" description="Les nouveautés validées apparaîtront ici." />
      ) : view === 'cards' ? (
        <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
          {paged.map((n) => (
            <article key={n.id} className="flex flex-col rounded-lg border border-amen-border bg-white p-5 shadow-soft">
              <div className="flex flex-wrap gap-2">
                <Badge variant="outline">{domainLabel[n.domain]}</Badge>
                <NoveltyStatusBadge status={n.status} />
              </div>
              <h3 className="mt-3 font-semibold text-amen-navy">{n.title}</h3>
              <p className="mt-2 line-clamp-3 flex-1 text-sm text-amen-muted">{n.summary}</p>
              <p className="mt-3 text-xs text-amen-muted">
                {n.authority} · {formatDate(n.publicationDate)} · {n.type}
              </p>
              <p className="mt-1 text-xs text-amen-warn">Impact : {n.impact}</p>
              <div className="mt-4 flex gap-2">
                <Button asChild size="sm">
                  <Link to={`/collaborateur/actualites/${n.id}`}>Consulter les détails</Link>
                </Button>
                <Button asChild size="sm" variant="outline">
                  <a href={n.authorityUrl} target="_blank" rel="noreferrer">Source</a>
                </Button>
              </div>
            </article>
          ))}
        </div>
      ) : (
        <div className="overflow-hidden rounded-lg border border-amen-border bg-white">
          {paged.map((n) => (
            <Link
              key={n.id}
              to={`/collaborateur/actualites/${n.id}`}
              className={cn('block border-b border-amen-border px-4 py-3 hover:bg-slate-50 last:border-0')}
            >
              <p className="font-medium text-amen-navy">{n.title}</p>
              <p className="text-xs text-amen-muted">
                {formatDate(n.publicationDate)} · {domainLabel[n.domain]} · {n.authority}
              </p>
            </Link>
          ))}
        </div>
      )}
      {paged.length < filtered.length && (
        <div className="mt-4">
          <Button variant="outline" onClick={() => setPage((p) => p + 1)}>
            Charger plus
          </Button>
        </div>
      )}
    </div>
  )
}
