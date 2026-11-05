import * as React from 'react'
import { cn } from '@/utils/cn'

export const Input = React.forwardRef<HTMLInputElement, React.InputHTMLAttributes<HTMLInputElement>>(
  ({ className, type, ...props }, ref) => (
    <input
      type={type}
      className={cn(
        'flex h-10 w-full rounded-lg border border-amen-border bg-white px-3 py-2 text-sm text-amen-text placeholder:text-amen-muted transition-[border-color,box-shadow] duration-150 focus-visible:border-amen-blue focus-visible:outline-none focus-visible:ring-[3px] focus-visible:ring-amen-blue/15 disabled:cursor-not-allowed disabled:opacity-50 aria-[invalid=true]:border-amen-danger',
        className,
      )}
      ref={ref}
      {...props}
    />
  ),
)
Input.displayName = 'Input'
