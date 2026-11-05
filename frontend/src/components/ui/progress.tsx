import { cn } from '@/utils/cn'

export function Progress({ value, className, barClassName }: { value: number; className?: string; barClassName?: string }) {
  return (
    <div className={cn('h-1.5 w-full overflow-hidden rounded-full bg-amen-border-soft', className)}>
      <div
        className={cn('h-full rounded-full bg-amen-green transition-[width] duration-150', barClassName)}
        style={{ width: `${Math.min(100, Math.max(0, value))}%` }}
      />
    </div>
  )
}
