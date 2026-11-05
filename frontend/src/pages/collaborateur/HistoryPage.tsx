import { useMemo, useState } from 'react'
import { Link } from 'react-router-dom'
import { EmptyState } from '@/components/shared/EmptyState'
import { PageHeader } from '@/components/shared/PageHeader'
import { Badge } from '@/components/ui/badge'
import { Input } from '@/components/ui/input'
import { Select } from '@/components/ui/select'
import { useAppStore } from '@/hooks/useAppStore'
import { formatDate } from '@/utils/format'
import { formatReliability, statusFromAnswer, answerStatusLabel } from '@/utils/reliability'

export function HistoryPage() {
  const { state, currentUser } = useAppStore()
  const [q, setQ] = useState('')
  const [cat, setCat] = useState('all')
  const rows = useMemo(() => {
    return state.conversations
      .filter((c) => c.userId === currentUser?.id)
      .map((c) => {
        const last = [...c.messages].reverse().find((m) => m.answer)
        return {
          id: c.id,
          date: c.updatedAt,
          question: c.title,
          domain: c.domain,
          score: last?.answer?.reliabilityScore,
          category: last?.answer?.category,
          status: last?.answer ? statusFromAnswer(last.answer) : undefined,
        }
      })
      .filter((r) => {
        const matchQ = r.question.toLowerCase().includes(q.toLowerCase())
        const matchC = cat === 'all' || String(r.category) === cat
        return matchQ && matchC
      })
      .sort((a, b) => b.date.localeCompare(a.date))
  }, [state.conversations, currentUser, q, cat])

  return (
    <div>
      <PageHeader
        title="Historique de mes questions"
        description="Retrouvez vos conversations avec l’assistant réglementaire."
      />
      <div className="mb-4 flex flex-wrap gap-3">
        <Input className="max-w-sm" placeholder="Rechercher…" value={q} onChange={(e) => setQ(e.target.value)} />
        <Select className="w-48" value={cat} onChange={(e) => setCat(e.target.value)}>
          <option value="all">Toutes catégories</option>
          <option value="1">Confirmée</option>
          <option value="2">À vérifier</option>
          <option value="3">À transmettre</option>
        </Select>
      </div>
      {rows.length === 0 ? (
        <EmptyState title="Aucune question" description="Posez une première question à l’assistant." />
      ) : (
        <div className="overflow-hidden rounded-lg border border-amen-border bg-white">
          <table className="w-full text-sm">
            <thead className="bg-slate-50 text-left text-xs uppercase text-amen-muted">
              <tr>
                <th className="px-4 py-3">Date</th>
                <th className="px-4 py-3">Question</th>
                <th className="px-4 py-3">Score</th>
                <th className="px-4 py-3">Statut</th>
                <th className="px-4 py-3" />
              </tr>
            </thead>
            <tbody>
              {rows.map((r) => (
                <tr key={r.id} className="border-t border-amen-border hover:bg-slate-50/80">
                  <td className="px-4 py-3 whitespace-nowrap">{formatDate(r.date)}</td>
                  <td className="px-4 py-3">{r.question}</td>
                  <td className="px-4 py-3">{r.score != null ? formatReliability(r.score) : '—'}</td>
                  <td className="px-4 py-3">
                    {r.status ? (
                      <Badge variant={r.status === 'confirmee' ? 'success' : r.status === 'a_verifier' ? 'warn' : 'danger'}>
                        {answerStatusLabel[r.status]}
                      </Badge>
                    ) : '—'}
                  </td>
                  <td className="px-4 py-3 text-right">
                    <Link to={`/collaborateur/assistant?conv=${r.id}`} className="text-amen-green hover:underline">
                      Voir la conversation
                    </Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}
