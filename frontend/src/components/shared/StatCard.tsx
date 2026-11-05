import { Card, CardContent } from '@/components/ui/card'
import { cn } from '@/utils/cn'

// Indicateur sobre : chiffre en serif, sans animation de comptage (principe « mouvement discret »).
export function StatCard({
  label,
  value,
  icon: Icon,
  hint,
  className,
}: {
  label: string
  value: number | string
  icon?: React.ComponentType<{ className?: string }>
  hint?: string
  className?: string
}) {
  return (
    <Card className={cn('overflow-hidden', className)}>
      <CardContent className="p-5">
        <div className="flex items-start justify-between gap-3">
          <p className="text-[13px] text-amen-text-2">{label}</p>
          {Icon && <Icon className="h-4 w-4 shrink-0 text-amen-muted" aria-hidden="true" />}
        </div>
        <p className="mt-1 font-serif text-3xl font-medium leading-tight text-amen-navy">{value}</p>
        {hint && <p className="mt-0.5 text-xs text-amen-muted">{hint}</p>}
      </CardContent>
    </Card>
  )
}
