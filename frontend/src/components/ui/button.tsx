import * as React from 'react'
import { Slot } from '@radix-ui/react-slot'
import { cva, type VariantProps } from 'class-variance-authority'
import { cn } from '@/utils/cn'

const buttonVariants = cva(
  'inline-flex items-center justify-center gap-2 whitespace-nowrap rounded-lg text-sm font-medium transition-colors duration-150 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-amen-blue focus-visible:ring-offset-2 disabled:pointer-events-none disabled:opacity-50 [&_svg]:shrink-0',
  {
    variants: {
      variant: {
        default: 'bg-amen-green text-white hover:bg-amen-green-hover',
        navy: 'bg-amen-navy text-white hover:bg-amen-deep',
        secondary: 'border border-amen-border bg-amen-surface text-amen-navy hover:border-[#CFC8BA] hover:bg-white',
        outline: 'border border-amen-border bg-white text-amen-navy hover:border-[#CFC8BA] hover:bg-amen-surface',
        ghost: 'text-amen-text-2 hover:bg-amen-bg hover:text-amen-text',
        danger: 'border border-[#E8C4BF] bg-white text-amen-danger hover:bg-amen-danger-50',
        warn: 'bg-amen-warn text-white hover:bg-[#7A4F0E]',
      },
      size: {
        default: 'h-10 px-4',
        sm: 'h-8 px-3 text-xs',
        lg: 'h-11 px-6',
        icon: 'h-9 w-9',
      },
    },
    defaultVariants: {
      variant: 'default',
      size: 'default',
    },
  },
)

export interface ButtonProps
  extends React.ButtonHTMLAttributes<HTMLButtonElement>,
    VariantProps<typeof buttonVariants> {
  asChild?: boolean
}

export const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant, size, asChild = false, ...props }, ref) => {
    const Comp = asChild ? Slot : 'button'
    return <Comp className={cn(buttonVariants({ variant, size, className }))} ref={ref} {...props} />
  },
)
Button.displayName = 'Button'
