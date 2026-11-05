import { Link } from 'react-router-dom'
import { Calculator, FileSpreadsheet, Landmark, Wallet } from 'lucide-react'
import { PageHeader } from '@/components/shared/PageHeader'
import { StatCard } from '@/components/shared/StatCard'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { useAppStore } from '@/hooks/useAppStore'
import { formatDate } from '@/utils/format'
import { fiscalFileStatusLabel } from '@/utils/labels'

export function FiscalHubPage() {
  const { state } = useAppStore()
  const files = state.clientFiles

  return (
    <div className="space-y-6">
      <PageHeader
        title="Rapport personnalisé — Conseil patrimonial et fiscal"
        description="Modules de démonstration pour dossiers clients fictifs, simulations et rapports. Aucune donnée ne correspond à de vrais clients."
      />
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard label="Dossiers créés" value={files.length} icon={Wallet} />
        <StatCard label="En préparation" value={files.filter((f) => f.status === 'en_preparation').length} />
        <StatCard label="Simulations" value={files.filter((f) => f.simulation).length} />
        <StatCard label="Rapports générés" value={files.filter((f) => f.report).length} />
      </div>

      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        {[
          { to: '/collaborateur/fiscal/dossier/nouveau', label: 'Nouveau dossier / rapport', icon: FileSpreadsheet },
          { to: '/collaborateur/fiscal/declaration', label: 'Déclaration annuelle', icon: FileSpreadsheet },
          { to: '/collaborateur/fiscal/fortune', label: 'Impôt sur la fortune', icon: Landmark },
          { to: '/collaborateur/fiscal/cea', label: 'Simulateur CEA', icon: Calculator },
        ].map((m) => (
          <Link key={m.to} to={m.to} className="rounded-lg border border-amen-border bg-white p-4 shadow-soft hover:border-amen-green/40">
            <m.icon className="h-5 w-5 text-amen-navy" />
            <p className="mt-3 text-sm font-medium text-amen-navy">{m.label}</p>
          </Link>
        ))}
      </div>

      <Card>
        <CardHeader className="flex-row items-center justify-between">
          <CardTitle>Dossiers clients fictifs</CardTitle>
          <Button asChild size="sm"><Link to="/collaborateur/fiscal/dossier/nouveau">Créer</Link></Button>
        </CardHeader>
        <CardContent className="space-y-2">
          {files.length === 0 && <p className="text-sm text-amen-muted">Aucun dossier pour le moment.</p>}
          {files.map((f) => (
            <div key={f.id} className="flex flex-wrap items-center justify-between gap-2 rounded-md border border-amen-border px-3 py-2">
              <div>
                <p className="font-medium text-amen-navy">{f.firstName} {f.lastName}</p>
                <p className="text-xs text-amen-muted">{f.internalId} · maj {formatDate(f.updatedAt)}</p>
              </div>
              <div className="flex items-center gap-2">
                <Badge variant="outline">{fiscalFileStatusLabel[f.status]}</Badge>
                <Button asChild size="sm" variant="outline">
                  <Link to={`/collaborateur/fiscal/dossier/${f.id}`}>Ouvrir</Link>
                </Button>
                {f.report && (
                  <Button asChild size="sm" variant="secondary">
                    <Link to={`/collaborateur/fiscal/rapport/${f.id}`}>Rapport</Link>
                  </Button>
                )}
              </div>
            </div>
          ))}
        </CardContent>
      </Card>
    </div>
  )
}
