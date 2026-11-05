import { ArrowRight } from 'lucide-react'
import type { ReactNode } from 'react'

/**
 * Champ de question à l’assistant — même composant pour le dashboard et, ensuite, l’assistant.
 * Entrée envoie, Maj + Entrée passe à la ligne. Le texte suit la direction de la langue saisie.
 */
export function AskBox({
  id,
  label,
  value,
  onChange,
  onSubmit,
  busy = false,
  busyLabel = 'L’assistant consulte le corpus',
  placeholder = 'Posez votre question en français ou en arabe…',
  meta,
  rows = 3,
}: {
  id: string
  label: string
  value: string
  onChange: (value: string) => void
  onSubmit: (value: string) => void
  busy?: boolean
  busyLabel?: string
  placeholder?: string
  meta?: ReactNode
  rows?: number
}) {
  return (
    <form
      className="rounded-xl border border-amen-border bg-white shadow-[0_1px_0_rgba(1,41,88,0.04)] transition-[border-color,box-shadow] duration-200 focus-within:border-amen-blue focus-within:ring-4 focus-within:ring-amen-blue/15"
      onSubmit={(e) => {
        e.preventDefault()
        onSubmit(value)
      }}
    >
      <label htmlFor={id} className="sr-only">
        {label}
      </label>
      <textarea
        id={id}
        rows={rows}
        value={value}
        onChange={(e) => onChange(e.target.value)}
        onKeyDown={(e) => {
          if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault()
            onSubmit(value)
          }
        }}
        dir="auto"
        placeholder={placeholder}
        className="block min-h-[4.75rem] w-full resize-none rounded-t-xl bg-transparent px-4 pb-1 pt-4 text-[15px] leading-relaxed text-amen-text outline-none placeholder:text-amen-muted sm:px-5"
        disabled={busy}
      />
      <div className="flex flex-wrap items-center gap-x-4 gap-y-2 px-4 pb-3 pt-2 text-caption text-amen-muted sm:pl-5 sm:pr-3">
        {meta}
        <button
          type="submit"
          disabled={busy || !value.trim()}
          className="group ml-auto inline-flex h-10 items-center gap-2 rounded-lg bg-amen-green px-4 text-sm font-medium text-white transition-colors duration-150 hover:bg-amen-green-hover focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-amen-blue focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:bg-amen-border-soft disabled:text-amen-muted"
        >
          {busy ? (
            <>
              {busyLabel}
              <span className="inline-flex gap-0.5" aria-hidden="true">
                {[0, 1, 2].map((i) => (
                  <i key={i} className="h-1 w-1 animate-dot rounded-full bg-current" style={{ animationDelay: `${i * 150}ms` }} />
                ))}
              </span>
            </>
          ) : (
            <>
              Envoyer
              <ArrowRight className="h-4 w-4 transition-transform duration-200 group-hover:translate-x-0.5" aria-hidden="true" />
            </>
          )}
        </button>
      </div>
      <p className="sr-only" role="status">
        {busy ? `${busyLabel}.` : ''}
      </p>
    </form>
  )
}
