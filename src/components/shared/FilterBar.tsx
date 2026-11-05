import type { ReactNode } from 'react'
import { Link } from 'react-router-dom'
import { cn } from '@/utils/cn'

/** Rangée de filtres — à brancher sur actualités, historique, veille, audit. */
export function FilterBar({ children, className }: { children: ReactNode; className?: string }) {
  return <div className={cn('mb-5 flex flex-wrap items-end gap-3', className)}>{children}</div>
}

/** Liste de travail cliquable — dashboards comité et expert. */
export function WorkList({ children }: { children: ReactNode }) {
  return <ul className="divide-y divide-amen-border-soft">{children}</ul>
}

export function WorkListItem({
  to,
  title,
  meta,
  trailing,
}: {
  to: string
  title: string
  meta?: ReactNode
  trailing?: ReactNode
}) {
  return (
    <li>
      <Link
        to={to}
        className="flex items-center justify-between gap-3 px-1 py-3 text-left transition-colors hover:bg-amen-surface"
      >
        <span className="min-w-0">
          <span className="block truncate text-sm font-medium text-amen-text">{title}</span>
          {meta && <span className="mt-0.5 block text-caption text-amen-muted">{meta}</span>}
        </span>
        {trailing}
      </Link>
    </li>
  )
}
