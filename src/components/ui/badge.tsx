import { cva, type VariantProps } from 'class-variance-authority'
import { cn } from '@/utils/cn'

const badgeVariants = cva(
  'inline-flex items-center rounded-md px-2 py-0.5 text-xs font-medium transition-colors',
  {
    variants: {
      variant: {
        default: 'bg-amen-navy/10 text-amen-navy',
        success: 'bg-emerald-50 text-amen-green',
        warn: 'bg-amber-50 text-amber-700',
        danger: 'bg-red-50 text-red-700',
        muted: 'bg-slate-100 text-amen-muted',
        outline: 'border border-amen-border text-amen-muted',
      },
    },
    defaultVariants: { variant: 'default' },
  },
)

export function Badge({
  className,
  variant,
  ...props
}: React.HTMLAttributes<HTMLDivElement> & VariantProps<typeof badgeVariants>) {
  return <div className={cn(badgeVariants({ variant }), className)} {...props} />
}
