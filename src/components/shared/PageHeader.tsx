import { ChevronRight } from 'lucide-react'
import { Link } from 'react-router-dom'

export function PageHeader({
  title,
  description,
  breadcrumbs,
  actions,
  overline,
}: {
  title: string
  description?: string
  breadcrumbs?: { label: string; href?: string }[]
  actions?: React.ReactNode
  overline?: string
}) {
  return (
    <div className="mb-7 flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
      <div>
        {breadcrumbs && breadcrumbs.length > 0 && (
          <nav aria-label="Fil d’Ariane" className="mb-2 flex flex-wrap items-center gap-1 text-[12.5px] text-amen-muted">
            {breadcrumbs.map((b, i) => (
              <span key={b.label} className="flex items-center gap-1">
                {i > 0 && <ChevronRight className="h-3 w-3" aria-hidden="true" />}
                {b.href ? (
                  <Link to={b.href} className="hover:text-amen-blue">
                    {b.label}
                  </Link>
                ) : (
                  <span className="text-amen-text-2">{b.label}</span>
                )}
              </span>
            ))}
          </nav>
        )}
        {overline && <p className="text-xs font-medium uppercase tracking-[0.08em] text-amen-muted">{overline}</p>}
        <h1 className="mt-1 text-[28px] leading-tight sm:text-[32px]">{title}</h1>
        {description && <p className="mt-2 max-w-3xl text-sm text-amen-text-2">{description}</p>}
      </div>
      {actions && <div className="flex flex-wrap gap-2">{actions}</div>}
    </div>
  )
}
