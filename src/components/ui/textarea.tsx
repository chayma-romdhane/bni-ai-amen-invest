import * as React from 'react'
import { cn } from '@/utils/cn'

export const Textarea = React.forwardRef<
  HTMLTextAreaElement,
  React.TextareaHTMLAttributes<HTMLTextAreaElement>
>(({ className, ...props }, ref) => (
  <textarea
    className={cn(
      'flex min-h-[96px] w-full rounded-lg border border-amen-border bg-white px-3 py-2 text-sm leading-relaxed text-amen-text placeholder:text-amen-muted transition-[border-color,box-shadow] duration-150 focus-visible:border-amen-blue focus-visible:outline-none focus-visible:ring-[3px] focus-visible:ring-amen-blue/15 disabled:cursor-not-allowed disabled:opacity-50',
      className,
    )}
    ref={ref}
    {...props}
  />
))
Textarea.displayName = 'Textarea'
