import type { ReactNode } from 'react'
import { useCountUp } from '@/hooks/useCountUp'
import { cn } from '@/utils/cn'

export type KpiItem = {
  label: string
  value: number
  sub?: string
  hint: ReactNode
  /** Signale un indicateur qui appelle une action (pastille ocre + mention lue par les lecteurs d’écran) */
  attention?: boolean
}

function Kpi({ label, value, sub, hint, attention }: KpiItem) {
  const shown = useCountUp(value)
  return (
    <div className="flex h-full min-w-0 flex-col px-5 py-5 sm:px-6">
      {/* Libellé sur deux lignes réservées : les chiffres restent alignés d’une colonne à l’autre */}
      <p className="flex min-h-[2.5em] items-start gap-1.5 text-caption font-medium leading-[1.25] text-amen-text-2">
        {attention && (
          <>
            <i className="mt-[5px] h-1.5 w-1.5 shrink-0 rounded-full bg-amen-warn" aria-hidden="true" />
            <span className="sr-only">À suivre :</span>
          </>
        )}
        {label}
      </p>
      <p className="ds-num mt-2 text-[2rem] leading-none sm:text-[2.375rem]">
        <span className="sr-only">
          {value}
          {sub ? ` ${sub}` : ''}
        </span>
        <span aria-hidden="true">{shown}</span>
        {sub && (
          <small className="ml-1.5 font-sans text-sm font-normal tracking-normal text-amen-muted" aria-hidden="true">
            {sub}
          </small>
        )}
      </p>
      <p className="mt-auto pt-2.5 text-caption leading-snug text-amen-muted">{hint}</p>
    </div>
  )
}

/** Bandeau d’indicateurs — même langage pour les trois rôles. */
export function KpiStrip({ items, label = 'Indicateurs' }: { items: KpiItem[]; label?: string }) {
  const five = items.length === 5
  // Filets de séparation obtenus par l’espace de 1 px entre cellules : justes quel que soit le nombre de colonnes.
  // À 5 indicateurs, le dernier occupe la place restante (2 colonnes sur mobile et tablette).
  return (
    <section aria-label={label} className="ds-panel overflow-hidden">
      <div className={cn('grid grid-cols-2 gap-px bg-amen-border-soft', five ? 'md:grid-cols-3 xl:grid-cols-5' : 'xl:grid-cols-4')}>
        {items.map((item, i) => (
          <div
            key={item.label}
            className={cn('bg-white', five && i === 4 && 'col-span-2 xl:col-span-1', items.length % 2 === 1 && !five && i === items.length - 1 && 'col-span-2 xl:col-span-1')}
          >
            <Kpi {...item} />
          </div>
        ))}
      </div>
    </section>
  )
}
