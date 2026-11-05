import { cn } from '@/utils/cn'

/**
 * Logo officiel Amen Invest.
 * - onDark : version blanche (public/logo-amen-dark.png), posée directement sur le fond marine.
 * - onLight : version couleur (public/logo-amen-couleur.jpg, fond blanc opaque) — uniquement sur surface blanche ;
 *   le cadre recadre les marges blanches du fichier sans en modifier le rendu.
 */
export function BrandLogo({
  variant = 'onLight',
  className,
}: {
  variant?: 'onLight' | 'onDark'
  className?: string
}) {
  if (variant === 'onDark') {
    return <img src="/logo-amen-dark.png" alt="Amen Invest" className={cn('h-8 w-auto object-contain object-left', className)} />
  }
  return (
    <span className={cn('block aspect-[1844/485] h-9 w-auto overflow-hidden', className)}>
      <img
        src="/logo-amen-couleur.jpg"
        alt="Amen Invest"
        className="block max-w-none"
        style={{ width: '105.26%', margin: '-5.26% 0 0 -2.6%' }}
      />
    </span>
  )
}
