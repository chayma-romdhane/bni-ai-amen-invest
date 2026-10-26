import { X } from 'lucide-react'
import { useEffect } from 'react'
import { Button } from './button'
import { cn } from '@/utils/cn'

export function Modal({
  open,
  onClose,
  title,
  description,
  children,
  className,
  footer,
}: {
  open: boolean
  onClose: () => void
  title: string
  description?: string
  children: React.ReactNode
  className?: string
  footer?: React.ReactNode
}) {
  useEffect(() => {
    if (!open) return
    const onKey = (e: KeyboardEvent) => e.key === 'Escape' && onClose()
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [open, onClose])

  if (!open) return null

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
      <button className="absolute inset-0 bg-amen-navy/40 backdrop-blur-[2px]" onClick={onClose} aria-label="Fermer" />
      <div
        className={cn(
          'relative z-10 w-full max-w-lg animate-fade-in rounded-lg border border-amen-border bg-white shadow-card',
          className,
        )}
        role="dialog"
        aria-modal="true"
      >
        <div className="flex items-start justify-between gap-4 border-b border-amen-border px-5 py-4">
          <div>
            <h2 className="text-lg font-semibold text-amen-navy">{title}</h2>
            {description && <p className="mt-1 text-sm text-amen-muted">{description}</p>}
          </div>
          <Button variant="ghost" size="icon" onClick={onClose} aria-label="Fermer">
            <X className="h-4 w-4" />
          </Button>
        </div>
        <div className="max-h-[70vh] overflow-y-auto px-5 py-4">{children}</div>
        {footer && <div className="flex justify-end gap-2 border-t border-amen-border px-5 py-3">{footer}</div>}
      </div>
    </div>
  )
}
