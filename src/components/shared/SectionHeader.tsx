import { Link } from 'react-router-dom'

export function SectionHeader({
  title,
  href,
  linkLabel,
  count,
  description,
}: {
  title: string
  href?: string
  linkLabel?: string
  count?: number
  description?: string
}) {
  return (
    <div className="flex flex-wrap items-start justify-between gap-x-4 gap-y-1 px-5 pb-1 pt-5 sm:px-6">
      <div className="min-w-0">
        <h2 className="ds-h2 flex items-center gap-2.5">
          {title}
          {count !== undefined && count > 0 && (
            <span className="ds-count">
              {count}
              <span className="sr-only"> élément{count > 1 ? 's' : ''}</span>
            </span>
          )}
        </h2>
        {description && <p className="mt-1 text-caption text-amen-muted">{description}</p>}
      </div>
      {href && linkLabel && (
        <Link to={href} className="ds-link mt-1 whitespace-nowrap">
          {linkLabel} <span aria-hidden="true">→</span>
        </Link>
      )}
    </div>
  )
}
