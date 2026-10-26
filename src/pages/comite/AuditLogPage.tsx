import { PageHeader } from '@/components/shared/PageHeader'
import { useAppStore } from '@/hooks/useAppStore'
import { formatDateTime } from '@/utils/format'

export function AuditLogPage() {
  const { state } = useAppStore()

  return (
    <div>
      <PageHeader
        title="Journal d’audit"
        description="Historique de démonstration des décisions importantes. Conservé en LocalStorage — non inviolable."
      />
      <div className="overflow-auto rounded-lg border border-amen-border bg-white">
        <table className="w-full min-w-[900px] text-sm">
          <thead className="bg-slate-50 text-left text-xs uppercase text-amen-muted">
            <tr>
              <th className="px-3 py-3">Date</th>
              <th className="px-3 py-3">Utilisateur</th>
              <th className="px-3 py-3">Action</th>
              <th className="px-3 py-3">Objet</th>
              <th className="px-3 py-3">ID</th>
              <th className="px-3 py-3">Statuts</th>
              <th className="px-3 py-3">Motif</th>
            </tr>
          </thead>
          <tbody>
            {state.auditLog.map((a) => (
              <tr key={a.id} className="border-t border-amen-border">
                <td className="px-3 py-3 whitespace-nowrap">{formatDateTime(a.timestamp)}</td>
                <td className="px-3 py-3">{a.userName}</td>
                <td className="px-3 py-3">{a.action}</td>
                <td className="px-3 py-3">{a.objectType}</td>
                <td className="px-3 py-3">{a.objectId}</td>
                <td className="px-3 py-3 text-xs">
                  {a.oldStatus ?? '—'} → {a.newStatus ?? '—'}
                </td>
                <td className="px-3 py-3">{a.comment ?? '—'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
