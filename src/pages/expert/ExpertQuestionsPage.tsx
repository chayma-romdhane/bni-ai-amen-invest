import { useMemo, useState } from 'react'
import { Link } from 'react-router-dom'
import { PageHeader } from '@/components/shared/PageHeader'
import { ExpertiseStatusBadge } from '@/components/shared/StatusBadge'
import { Select } from '@/components/ui/select'
import { useAppStore } from '@/hooks/useAppStore'
import { formatDate } from '@/utils/format'
import { formatReliability } from '@/utils/reliability'

export function ExpertQuestionsPage() {
  const { state, currentUser } = useAppStore()
  const [status, setStatus] = useState('all')
  const rows = useMemo(() => {
    return state.expertiseRequests
      .filter((e) => e.expertId === currentUser?.id)
      .filter((e) => status === 'all' || e.status === status)
      .sort((a, b) => b.updatedAt.localeCompare(a.updatedAt))
  }, [state.expertiseRequests, currentUser, status])

  return (
    <div>
      <PageHeader title="Questions assignées" description="File de travail de l’expert." />
      <Select className="mb-4 w-56" value={status} onChange={(e) => setStatus(e.target.value)}>
        <option value="all">Tous statuts</option>
        <option value="assignee">Assignée</option>
        <option value="en_cours">En cours</option>
        <option value="reponse_apportee">Réponse apportée</option>
        <option value="complements_demandes">Compléments</option>
        <option value="classee">Classée</option>
      </Select>
      <div className="overflow-auto rounded-lg border border-amen-border bg-white">
        <table className="w-full min-w-[700px] text-sm">
          <thead className="bg-slate-50 text-left text-xs uppercase text-amen-muted">
            <tr>
              <th className="px-3 py-3">ID</th>
              <th className="px-3 py-3">Date</th>
              <th className="px-3 py-3">Collaborateur</th>
              <th className="px-3 py-3">Domaine</th>
              <th className="px-3 py-3">Question</th>
              <th className="px-3 py-3">Score IA</th>
              <th className="px-3 py-3">Statut</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((e) => {
              const col = state.users.find((u) => u.id === e.collaboratorId)
              return (
                <tr key={e.id} className="border-t border-amen-border hover:bg-slate-50">
                  <td className="px-3 py-3">
                    <Link className="text-amen-green hover:underline" to={`/expert/questions/${e.id}`}>{e.id}</Link>
                  </td>
                  <td className="px-3 py-3 whitespace-nowrap">{formatDate(e.createdAt)}</td>
                  <td className="px-3 py-3">{col ? `${col.firstName} ${col.lastName}` : '—'}</td>
                  <td className="px-3 py-3">{e.domain}</td>
                  <td className="px-3 py-3 max-w-sm truncate">{e.question}</td>
                  <td className="px-3 py-3">{e.aiAnswer ? formatReliability(e.aiAnswer.reliabilityScore) : '—'}</td>
                  <td className="px-3 py-3"><ExpertiseStatusBadge status={e.status} /></td>
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>
    </div>
  )
}
