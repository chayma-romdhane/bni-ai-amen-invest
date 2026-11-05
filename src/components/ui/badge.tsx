import { cva, type VariantProps } from 'class-variance-authority'
import { cn } from '@/utils/cn'

// Statuts : toujours accompagnés d’un libellé ; les couleurs d’état ne sont jamais décoratives.
const badgeVariants = cva(
  'inline-flex items-center gap-1.5 whitespace-nowrap rounded-full px-2.5 py-0.5 text-xs font-medium',
  {
    variants: {
      variant: {
        default: 'bg-amen-blue-50 text-amen-blue',
        success: 'bg-amen-green-50 text-[#0F5E17]',
        warn: 'bg-amen-warn-50 text-[#7A4F0E]',
        danger: 'bg-amen-danger-50 text-[#8E1B12]',
        muted: 'bg-amen-bg text-amen-text-2 ring-1 ring-inset ring-amen-border',
        outline: 'rounded-md border border-amen-border text-amen-muted',
      },
    },
    defaultVariants: { variant: 'default' },
  },
)

export function Badge({
  className,
  variant,
  ...props
}: React.HTMLAttributes<HTMLSpanElement> & VariantProps<typeof badgeVariants>) {
  return <span className={cn(badgeVariants({ variant }), className)} {...props} />
}
