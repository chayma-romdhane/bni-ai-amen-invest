import { Search } from 'lucide-react'
import { useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAppStore } from '@/hooks/useAppStore'

export function GlobalSearch() {
  const { state, currentUser } = useAppStore()
  const [q, setQ] = useState('')
  const [open, setOpen] = useState(false)
  const navigate = useNavigate()

  const results = useMemo(() => {
    const query = q.trim().toLowerCase()
    if (query.length < 2) return []
    const items: { label: string; to: string; kind: string }[] = []
    state.novelties
      .filter((n) => n.title.toLowerCase().includes(query) && (n.status === 'valide' || n.status === 'integre'))
      .slice(0, 4)
      .forEach((n) => items.push({ kind: 'Actualité', label: n.title, to: `/collaborateur/actualites/${n.id}` }))
    state.conversations
      .filter((c) => c.userId === currentUser?.id && c.title.toLowerCase().includes(query))
      .slice(0, 3)
      .forEach((c) => items.push({ kind: 'Question', label: c.title, to: `/collaborateur/assistant?conv=${c.id}` }))
    state.expertiseRequests
      .filter((e) => e.question.toLowerCase().includes(query))
      .slice(0, 3)
      .forEach((e) =>
        items.push({
          kind: 'Expertise',
          label: e.question,
          to: currentUser?.role.startsWith('expert') ? `/expert/questions/${e.id}` : '/collaborateur/expertise',
        }),
      )
    return items
  }, [q, state, currentUser])

  return (
    <div className="relative hidden min-w-0 max-w-xl flex-1 md:block">
      <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-amen-muted" />
      <input
        className="h-10 w-full rounded-lg border border-amen-border bg-amen-bg py-2 pl-9 pr-3 text-ui text-amen-text placeholder:text-amen-muted transition-[border-color,box-shadow] duration-150 focus-visible:border-amen-blue focus-visible:bg-white focus-visible:outline-none focus-visible:ring-[3px] focus-visible:ring-amen-blue/15"
        placeholder="Rechercher une actualité, une question ou une expertise…"
        aria-label="Recherche dans BNI-AI"
        value={q}
        onChange={(e) => {
          setQ(e.target.value)
          setOpen(true)
        }}
        onFocus={() => setOpen(true)}
        onBlur={() => setTimeout(() => setOpen(false), 180)}
      />
      {open && results.length > 0 && (
        <div className="absolute z-30 mt-1.5 w-full origin-top animate-pop rounded-xl border border-amen-border bg-white p-1.5 shadow-card">
          {results.map((r) => (
            <button
              key={r.to + r.label}
              className="block w-full rounded-md px-2.5 py-2 text-left hover:bg-amen-surface"
              onMouseDown={(e) => e.preventDefault()}
              onClick={() => {
                navigate(r.to)
                setQ('')
                setOpen(false)
              }}
            >
              <span className="block text-[11px] font-medium uppercase tracking-[0.06em] text-amen-muted">{r.kind}</span>
              <span className="line-clamp-1 text-ui text-amen-text">{r.label}</span>
            </button>
          ))}
        </div>
      )}
    </div>
  )
}
