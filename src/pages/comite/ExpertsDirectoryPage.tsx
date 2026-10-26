import { useState } from 'react'
import { PageHeader } from '@/components/shared/PageHeader'
import { Badge } from '@/components/ui/badge'
import { Card, CardContent } from '@/components/ui/card'
import { Select } from '@/components/ui/select'
import { useAppStore } from '@/hooks/useAppStore'

export function ExpertsDirectoryPage() {
  const { state } = useAppStore()
  const [filter, setFilter] = useState<'all' | 'juridique' | 'fiscale'>('all')
  const experts = state.users.filter(
    (u) =>
      u.status === 'actif' &&
      (u.role === 'expert_juridique' || u.role === 'expert_fiscal') &&
      (filter === 'all' || u.specialty === filter),
  )

  return (
    <div>
      <PageHeader title="Gestion des experts" description="Répertoire des experts actifs disponibles pour les demandes." />
      <Select className="mb-4 w-48" value={filter} onChange={(e) => setFilter(e.target.value as typeof filter)}>
        <option value="all">Toutes spécialités</option>
        <option value="juridique">Juridique</option>
        <option value="fiscale">Fiscale</option>
      </Select>
      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
        {experts.map((ex) => {
          const ongoing = state.expertiseRequests.filter(
            (r) => r.expertId === ex.id && ['assignee', 'en_cours', 'complements_demandes'].includes(r.status),
          ).length
          const done = state.expertiseRequests.filter(
            (r) => r.expertId === ex.id && r.status === 'reponse_apportee',
          ).length
          return (
            <Card key={ex.id}>
              <CardContent className="p-4">
                <div className="flex items-center gap-3">
                  <div className="flex h-10 w-10 items-center justify-center rounded-full bg-amen-navy text-sm text-white">
                    {ex.avatarInitials}
                  </div>
                  <div>
                    <p className="font-medium text-amen-navy">{ex.firstName} {ex.lastName}</p>
                    <p className="text-xs text-amen-muted">{ex.email}</p>
                  </div>
                </div>
                <div className="mt-3 flex flex-wrap gap-2">
                  <Badge>{ex.specialty}</Badge>
                  <Badge variant="success">Actif</Badge>
                </div>
                <p className="mt-3 text-sm text-amen-muted">En cours : {ongoing} · Traitées : {done}</p>
              </CardContent>
            </Card>
          )
        })}
      </div>
    </div>
  )
}
