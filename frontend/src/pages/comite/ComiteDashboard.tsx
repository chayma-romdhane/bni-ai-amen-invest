import { BookOpen, ClipboardList, Shield, Users } from 'lucide-react'
import { Link } from 'react-router-dom'
import { PageHeader } from '@/components/shared/PageHeader'
import { StatCard } from '@/components/shared/StatCard'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { useAppStore } from '@/hooks/useAppStore'
import { formatDateTime } from '@/utils/format'

export function ComiteDashboard() {
  const { state } = useAppStore()
  const pendingNov = state.novelties.filter((n) => n.status === 'en_attente_validation').length
  const pendingExp = state.expertiseRequests.filter((e) => e.status === 'en_attente_comite').length
  const pendingAccounts = state.users.filter(
    (u) => u.status === 'en_attente' && (u.role === 'expert_juridique' || u.role === 'expert_fiscal'),
  ).length
  const activeExperts = state.users.filter(
    (u) => u.status === 'actif' && (u.role === 'expert_juridique' || u.role === 'expert_fiscal'),
  ).length

  const actions = [
    pendingNov > 0 && { to: '/comite/nouveautes', label: `${pendingNov} nouveauté(s) à examiner` },
    pendingExp > 0 && { to: '/comite/expertise', label: `${pendingExp} demande(s) d’expertise à approuver` },
    pendingAccounts > 0 && { to: '/comite/comptes-experts', label: `${pendingAccounts} compte(s) expert en attente` },
  ].filter(Boolean) as { to: string; label: string }[]

  return (
    <div className="space-y-6">
      <PageHeader
        title="Tableau de bord du comité"
        description="Priorisez les validations documentaires, les demandes d’expertise et l’activation des comptes experts."
      />
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard label="Nouveautés à examiner" value={pendingNov} icon={BookOpen} />
        <StatCard label="Expertises à approuver" value={pendingExp} icon={ClipboardList} />
        <StatCard label="Comptes experts" value={pendingAccounts} icon={Users} />
        <StatCard label="Experts actifs" value={activeExperts} icon={Shield} />
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>Actions prioritaires</CardTitle>
          </CardHeader>
          <CardContent className="space-y-2">
            {actions.length === 0 && <p className="text-sm text-amen-muted">Aucune action urgente.</p>}
            {actions.map((a) => (
              <Link
                key={a.to}
                to={a.to}
                className="flex items-center justify-between rounded-md border border-amber-200 bg-amber-50 px-3 py-2 text-sm text-amber-900 hover:bg-amber-100"
              >
                {a.label}
                <Button size="sm" variant="warn">Traiter</Button>
              </Link>
            ))}
          </CardContent>
        </Card>
        <Card>
          <CardHeader>
            <CardTitle>Décisions récentes</CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            {state.auditLog.slice(0, 6).map((a) => (
              <div key={a.id} className="border-b border-amen-border pb-2 last:border-0">
                <p className="text-sm font-medium text-amen-navy">{a.action}</p>
                <p className="text-xs text-amen-muted">
                  {a.userName} · {formatDateTime(a.timestamp)} · {a.objectId}
                </p>
              </div>
            ))}
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
