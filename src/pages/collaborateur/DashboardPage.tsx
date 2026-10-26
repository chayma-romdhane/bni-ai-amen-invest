import { ClipboardList, MessageSquare, Newspaper, Wallet } from 'lucide-react'
import { Link } from 'react-router-dom'
import { PageHeader } from '@/components/shared/PageHeader'
import { StatCard } from '@/components/shared/StatCard'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { useAppStore } from '@/hooks/useAppStore'
import { formatDate } from '@/utils/format'
import { domainLabel, expertiseStatusLabel } from '@/utils/labels'

export function DashboardPage() {
  const { currentUser, state } = useAppStore()
  const myConvs = state.conversations.filter((c) => c.userId === currentUser?.id)
  const myExp = state.expertiseRequests.filter((e) => e.collaboratorId === currentUser?.id)
  const confirmed = myConvs.flatMap((c) => c.messages).filter((m) => m.answer?.category === 1).length
  const pendingExp = myExp.filter((e) =>
    ['en_attente_comite', 'assignee', 'en_cours'].includes(e.status),
  ).length
  const news = state.novelties
    .filter((n) => n.status === 'integre' || n.status === 'valide')
    .sort((a, b) => b.publicationDate.localeCompare(a.publicationDate))
    .slice(0, 4)

  return (
    <div className="space-y-6">
      <PageHeader
        title={`Bonjour ${currentUser?.firstName},`}
        description="Que souhaitez-vous consulter aujourd’hui ? Retrouvez rapidement les informations réglementaires, juridiques et fiscales dont vous avez besoin."
      />

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard label="Questions posées" value={myConvs.length} icon={MessageSquare} />
        <StatCard label="Réponses confirmées" value={confirmed} icon={ClipboardList} />
        <StatCard label="Expertises en cours" value={pendingExp} icon={ClipboardList} />
        <StatCard label="Nouveautés récentes" value={news.length} icon={Newspaper} />
      </div>

      <div className="grid gap-4 lg:grid-cols-4">
        {[
          { to: '/collaborateur/assistant', label: 'Poser une question réglementaire', icon: MessageSquare },
          { to: '/collaborateur/actualites', label: 'Consulter les nouveautés', icon: Newspaper },
          { to: '/collaborateur/expertise', label: 'Suivre mes demandes d’expertise', icon: ClipboardList },
          { to: '/collaborateur/fiscal', label: 'Créer un rapport personnalisé', icon: Wallet },
        ].map((a) => (
          <Link
            key={a.to}
            to={a.to}
            className="group rounded-lg border border-amen-border bg-white p-4 shadow-soft transition hover:border-amen-green/40 hover:shadow-card"
          >
            <a.icon className="h-5 w-5 text-amen-navy transition group-hover:text-amen-green" />
            <p className="mt-3 text-sm font-medium text-amen-navy">{a.label}</p>
          </Link>
        ))}
      </div>

      <div className="grid gap-6 lg:grid-cols-5">
        <Card className="lg:col-span-3">
          <CardHeader className="flex-row items-center justify-between">
            <CardTitle>Actualités récentes</CardTitle>
            <Button asChild variant="outline" size="sm">
              <Link to="/collaborateur/actualites">Tout voir</Link>
            </Button>
          </CardHeader>
          <CardContent className="space-y-4">
            {news.map((n) => (
              <Link
                key={n.id}
                to={`/collaborateur/actualites/${n.id}`}
                className="block border-b border-amen-border pb-4 last:border-0 last:pb-0 hover:opacity-90"
              >
                <div className="flex flex-wrap items-center gap-2 text-xs text-amen-muted">
                  <span>{formatDate(n.publicationDate)}</span>
                  <Badge variant="outline">{domainLabel[n.domain]}</Badge>
                  <Badge variant="muted">{n.authority}</Badge>
                </div>
                <p className="mt-1 font-medium text-amen-navy">{n.title}</p>
                <p className="mt-1 line-clamp-2 text-sm text-amen-muted">{n.summary}</p>
              </Link>
            ))}
          </CardContent>
        </Card>

        <Card className="lg:col-span-2">
          <CardHeader>
            <CardTitle>Mes activités récentes</CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            {myConvs.slice(0, 3).map((c) => (
              <Link
                key={c.id}
                to={`/collaborateur/assistant?conv=${c.id}`}
                className="block rounded-md border border-amen-border px-3 py-2 hover:bg-slate-50"
              >
                <p className="text-sm font-medium text-amen-navy line-clamp-1">{c.title}</p>
                <p className="text-xs text-amen-muted">{formatDate(c.updatedAt)}</p>
              </Link>
            ))}
            {myExp.slice(0, 3).map((e) => (
              <Link
                key={e.id}
                to="/collaborateur/expertise"
                className="block rounded-md border border-amen-border px-3 py-2 hover:bg-slate-50"
              >
                <p className="text-sm font-medium text-amen-navy line-clamp-1">{e.question}</p>
                <p className="text-xs text-amen-muted">Expertise · {expertiseStatusLabel[e.status]}</p>
              </Link>
            ))}
            {myConvs.length === 0 && myExp.length === 0 && (
              <p className="text-sm text-amen-muted">Aucune activité pour le moment.</p>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
