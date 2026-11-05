import * as React from 'react'
import { cn } from '@/utils/cn'

export const Select = React.forwardRef<
  HTMLSelectElement,
  React.SelectHTMLAttributes<HTMLSelectElement>
>(({ className, children, ...props }, ref) => (
  <select
    className={cn(
      'flex h-10 w-full rounded-lg border border-amen-border bg-white px-3 py-2 text-sm text-amen-text transition-[border-color,box-shadow] duration-150 focus-visible:border-amen-blue focus-visible:outline-none focus-visible:ring-[3px] focus-visible:ring-amen-blue/15',
      className,
    )}
    ref={ref}
    {...props}
  >
    {children}
  </select>
))
Select.displayName = 'Select'
