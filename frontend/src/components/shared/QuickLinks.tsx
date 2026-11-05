import type { ComponentType } from 'react'
import { ChevronRight } from 'lucide-react'
import { Link } from 'react-router-dom'
import { cn } from '@/utils/cn'

export type QuickLink = {
  to: string
  label: string
  sub: string
  icon: ComponentType<{ className?: string }>
  /** Lien vers le module Conseil patrimonial et fiscal (identifié en bleu) */
  module?: boolean
}

/**
 * Accès rapides.
 * - `stack` : colonne latérale d’un panneau
 * - `rail` : rangée sous le bandeau d’accueil (3 colonnes sur ordinateur, pile sur mobile)
 */
export function QuickLinks({
  items,
  label = 'Accès rapide',
  layout = 'stack',
}: {
  items: QuickLink[]
  label?: string
  layout?: 'stack' | 'rail'
}) {
  const rail = layout === 'rail'
  return (
    <nav
      aria-label={label}
      className={cn(
        rail
          ? 'grid bg-white md:grid-cols-3'
          : 'flex flex-col border-t border-amen-border-soft bg-amen-surface lg:border-l lg:border-t-0',
      )}
    >
      {items.map((item, i) => (
        <Link
          key={item.to}
          to={item.to}
          className={cn(
            'group grid flex-1 grid-cols-[38px_minmax(0,1fr)_14px] items-center gap-3.5 px-5 py-4 transition-colors duration-150 hover:bg-amen-surface sm:px-6',
            i > 0 && (rail ? 'border-t border-amen-border-soft md:border-l md:border-t-0' : 'border-t border-amen-border-soft'),
          )}
        >
          <span
            className={cn(
              'grid h-[38px] w-[38px] place-items-center rounded-lg border transition-colors duration-150',
              item.module
                ? 'border-[#D5DDEE] bg-amen-blue-50 text-amen-blue group-hover:border-amen-blue group-hover:bg-amen-blue group-hover:text-white'
                : 'border-amen-border bg-amen-surface text-amen-navy group-hover:border-amen-navy group-hover:bg-amen-navy group-hover:text-white',
            )}
          >
            <item.icon className="h-[18px] w-[18px]" aria-hidden="true" />
          </span>
          <span className="min-w-0">
            <span className="block text-[13.5px] font-medium leading-snug text-amen-text group-hover:text-amen-navy">{item.label}</span>
            <small className="mt-0.5 block text-caption leading-snug text-amen-muted">{item.sub}</small>
          </span>
          <ChevronRight
            className="h-3.5 w-3.5 text-amen-muted transition-transform duration-150 group-hover:translate-x-0.5 group-hover:text-amen-navy"
            aria-hidden="true"
          />
        </Link>
      ))}
    </nav>
  )
}
