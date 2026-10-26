import { Link, useParams } from 'react-router-dom'
import { PageHeader } from '@/components/shared/PageHeader'
import { NoveltyStatusBadge } from '@/components/shared/StatusBadge'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'
import { useAppStore } from '@/hooks/useAppStore'
import { formatDate } from '@/utils/format'
import { domainLabel, documentTypeLabel } from '@/utils/labels'

export function NewsDetailPage() {
  const { id } = useParams()
  const { state } = useAppStore()
  const n = state.novelties.find((x) => x.id === id)

  if (!n) {
    return (
      <div>
        <p>Document introuvable.</p>
        <Button asChild className="mt-4"><Link to="/collaborateur/actualites">Retour</Link></Button>
      </div>
    )
  }

  return (
    <div>
      <PageHeader
        title={n.title}
        breadcrumbs={[
          { label: 'Actualités', href: '/collaborateur/actualites' },
          { label: 'Détail' },
        ]}
        actions={
          <Button asChild variant="outline">
            <a href={n.authorityUrl} target="_blank" rel="noreferrer">Source officielle</a>
          </Button>
        }
      />
      <div className="mb-4 flex flex-wrap gap-2">
        <Badge>{domainLabel[n.domain]}</Badge>
        <Badge variant="outline">{documentTypeLabel[n.type]}</Badge>
        <NoveltyStatusBadge status={n.status} />
        <Badge variant="muted">Donnée de démonstration</Badge>
      </div>
      <div className="grid gap-4 lg:grid-cols-3">
        <Card className="lg:col-span-2">
          <CardContent className="space-y-4 p-5">
            <section>
              <h3 className="font-semibold text-amen-navy">Résumé</h3>
              <p className="mt-1 text-sm text-amen-muted">{n.summary}</p>
            </section>
            {n.changes && (
              <section>
                <h3 className="font-semibold text-amen-navy">Changements identifiés</h3>
                <ul className="mt-1 list-disc space-y-1 pl-5 text-sm text-amen-muted">
                  {n.changes.map((c) => <li key={c}>{c}</li>)}
                </ul>
              </section>
            )}
            {n.articles && (
              <section>
                <h3 className="font-semibold text-amen-navy">Articles concernés</h3>
                <ul className="mt-1 list-disc space-y-1 pl-5 text-sm text-amen-muted">
                  {n.articles.map((c) => <li key={c}>{c}</li>)}
                </ul>
              </section>
            )}
            {n.businessConsequences && (
              <section>
                <h3 className="font-semibold text-amen-navy">Conséquences métier</h3>
                <ul className="mt-1 list-disc space-y-1 pl-5 text-sm text-amen-muted">
                  {n.businessConsequences.map((c) => <li key={c}>{c}</li>)}
                </ul>
              </section>
            )}
          </CardContent>
        </Card>
        <Card>
          <CardContent className="space-y-3 p-5 text-sm">
            <div><p className="text-xs text-amen-muted">Autorité</p><p>{n.authority}</p></div>
            <div><p className="text-xs text-amen-muted">Publication</p><p>{formatDate(n.publicationDate)}</p></div>
            <div><p className="text-xs text-amen-muted">Date d’effet</p><p>{formatDate(n.effectiveDate)}</p></div>
            <div><p className="text-xs text-amen-muted">Langue</p><p>{n.language === 'ar' ? 'Arabe' : 'Français'}</p></div>
            <div><p className="text-xs text-amen-muted">Impact potentiel</p><p>{n.impact}</p></div>
            {n.references && (
              <div>
                <p className="text-xs text-amen-muted">Références</p>
                {n.references.map((r) => <p key={r}>{r}</p>)}
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
