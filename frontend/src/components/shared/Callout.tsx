import type { ReactNode } from 'react'
import { cn } from '@/utils/cn'

const tones = {
  neutral: 'border-amen-border-soft bg-white text-amen-text-2',
  info: 'border-[#D5DDEE] bg-amen-blue-50 text-amen-blue',
  success: 'border-amen-green-50 bg-amen-green-50 text-[#0F5E17]',
  warn: 'border-amen-warn-50 bg-amen-warn-50 text-[#7A4F0E]',
  danger: 'border-amen-danger-50 bg-amen-danger-50 text-[#8E1B12]',
} as const

export function Callout({
  tone = 'neutral',
  title,
  children,
  className,
}: {
  tone?: keyof typeof tones
  title?: string
  children: ReactNode
  className?: string
}) {
  return (
    <div className={cn('flex gap-3 rounded-lg border px-4 py-3 text-ui', tones[tone], className)}>
      <span
        className={cn(
          'mt-1.5 h-4 w-0.5 shrink-0 rounded-full',
          tone === 'warn' && 'bg-amen-warn',
          tone === 'danger' && 'bg-amen-danger',
          tone === 'success' && 'bg-amen-green',
          tone === 'info' && 'bg-amen-blue',
          tone === 'neutral' && 'bg-amen-green-light',
        )}
        aria-hidden="true"
      />
      <div className="min-w-0">
        {title && <p className="font-medium text-amen-text">{title}</p>}
        <div className={title ? 'mt-0.5' : undefined}>{children}</div>
      </div>
    </div>
  )
}
