import { Inbox } from 'lucide-react'

export function EmptyState({ title, description }: { title: string; description?: string }) {
  return (
    <div className="flex flex-col items-center justify-center rounded-xl border border-dashed border-amen-border bg-amen-surface px-6 py-12 text-center">
      <Inbox className="mb-3 h-7 w-7 text-amen-muted" aria-hidden="true" />
      <p className="font-serif text-lg text-amen-navy">{title}</p>
      {description && <p className="mt-1 max-w-md text-sm text-amen-muted">{description}</p>}
    </div>
  )
}
