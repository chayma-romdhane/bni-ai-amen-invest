import { Search } from 'lucide-react'
import { useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Input } from '@/components/ui/input'
import { useAppStore } from '@/hooks/useAppStore'

export function GlobalSearch() {
  const { state, currentUser } = useAppStore()
  const [q, setQ] = useState('')
  const [open, setOpen] = useState(false)
  const navigate = useNavigate()

  const results = useMemo(() => {
    const query = q.trim().toLowerCase()
    if (query.length < 2) return []
    const items: { label: string; to: string }[] = []
    state.novelties
      .filter((n) => n.title.toLowerCase().includes(query) && (n.status === 'valide' || n.status === 'integre'))
      .slice(0, 4)
      .forEach((n) => items.push({ label: `Actualité · ${n.title}`, to: `/collaborateur/actualites/${n.id}` }))
    state.conversations
      .filter((c) => c.userId === currentUser?.id && c.title.toLowerCase().includes(query))
      .slice(0, 3)
      .forEach((c) =>
        items.push({ label: `Question · ${c.title}`, to: `/collaborateur/assistant?conv=${c.id}` }),
      )
    state.expertiseRequests
      .filter((e) => e.question.toLowerCase().includes(query))
      .slice(0, 3)
      .forEach((e) => items.push({ label: `Expertise · ${e.id}`, to: currentUser?.role.startsWith('expert') ? `/expert/questions/${e.id}` : '/collaborateur/expertise' }))
    return items
  }, [q, state, currentUser])

  return (
    <div className="relative hidden max-w-xs flex-1 md:block">
      <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-amen-muted" />
      <Input
        className="pl-9"
        placeholder="Rechercher…"
        value={q}
        onChange={(e) => {
          setQ(e.target.value)
          setOpen(true)
        }}
        onFocus={() => setOpen(true)}
        onBlur={() => setTimeout(() => setOpen(false), 180)}
      />
      {open && results.length > 0 && (
        <div className="absolute z-30 mt-1 w-full rounded-md border border-amen-border bg-white p-1 shadow-card">
          {results.map((r) => (
            <button
              key={r.to + r.label}
              className="block w-full rounded px-2 py-2 text-left text-sm hover:bg-slate-50"
              onMouseDown={(e) => e.preventDefault()}
              onClick={() => {
                navigate(r.to)
                setQ('')
                setOpen(false)
              }}
            >
              {r.label}
            </button>
          ))}
        </div>
      )}
    </div>
  )
}
