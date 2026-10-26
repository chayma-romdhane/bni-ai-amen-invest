import { Inbox } from 'lucide-react'

export function EmptyState({ title, description }: { title: string; description?: string }) {
  return (
    <div className="flex flex-col items-center justify-center rounded-lg border border-dashed border-amen-border bg-white px-6 py-12 text-center">
      <Inbox className="mb-3 h-8 w-8 text-amen-muted" />
      <p className="font-medium text-amen-navy">{title}</p>
      {description && <p className="mt-1 max-w-md text-sm text-amen-muted">{description}</p>}
    </div>
  )
}
