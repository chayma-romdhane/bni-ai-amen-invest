import type { ReactNode } from 'react'
import { cn } from '@/utils/cn'

/**
 * Bandeau d’accueil commun aux tableaux de bord des trois rôles.
 * - colonne principale : salutation + action principale du rôle
 *   (collaborateur : poser une question ; comité : examiner ; expert : répondre)
 * - `aside` : ce qui attend l’utilisateur (« Le point du jour »)
 * - `footer` : rail d’accès rapides sur fond clair
 */
export function DashboardHero({
  overline,
  title,
  lead,
  children,
  aside,
  footer,
  className,
  style,
}: {
  overline?: string
  title: string
  lead?: ReactNode
  children?: ReactNode
  aside?: ReactNode
  footer?: ReactNode
  className?: string
  style?: React.CSSProperties
}) {
  return (
    <section className={cn('ds-hero', className)} style={style}>
      <div className={cn('grid', aside && 'lg:grid-cols-[minmax(0,1fr)_19.5rem]')}>
        <div className="min-w-0 px-5 pb-7 pt-7 sm:px-8 sm:pb-8 sm:pt-8">
          <span className="ds-hero__rule" aria-hidden="true" />
          {overline && <p className="ds-hero-overline">{overline}</p>}
          <h1 className="mt-2 font-serif text-[1.875rem] font-medium leading-[1.12] tracking-[-0.01em] text-white sm:text-[2.375rem]">
            {title}
          </h1>
          {lead && <p className="mt-2 max-w-2xl text-[15px] leading-relaxed text-white/75">{lead}</p>}
          {children}
        </div>
        {aside && (
          <div className="border-t border-white/10 bg-amen-deep/45 px-5 py-6 sm:px-8 lg:border-l lg:border-t-0 lg:px-7 lg:py-8">
            {aside}
          </div>
        )}
      </div>
      {footer}
    </section>
  )
}
