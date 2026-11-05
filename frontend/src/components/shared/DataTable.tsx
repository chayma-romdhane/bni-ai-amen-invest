import type { ReactNode } from 'react'
import { cn } from '@/utils/cn'

type Column = string | { label: string; className?: string }

export function DataTable({
  columns,
  children,
  caption,
  className,
}: {
  columns: Column[]
  children: ReactNode
  caption?: string
  className?: string
}) {
  const cols = columns.map((c) => (typeof c === 'string' ? { label: c } : c))
  return (
    <div className={cn('overflow-x-auto', className)}>
      <table className="ds-table">
        {caption && <caption className="sr-only">{caption}</caption>}
        <thead>
          <tr>
            {cols.map((col) => (
              <th key={col.label || 'empty'} className={col.className}>
                {col.label}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>{children}</tbody>
      </table>
    </div>
  )
}

export function DataTableEmpty({ colSpan, children }: { colSpan: number; children: ReactNode }) {
  return (
    <tr>
      <td colSpan={colSpan} className="px-6 py-10 text-center text-sm text-amen-muted">
        {children}
      </td>
    </tr>
  )
}
