import { cn } from '@/utils/cn'

export function BrandLogo({
  variant = 'onLight',
  className,
}: {
  variant?: 'onLight' | 'onDark'
  className?: string
}) {
  const image = (
    <img
      src="/logo-amen-dark.png"
      alt="Amen Invest"
      className={cn('h-8 w-auto object-contain object-left', className)}
    />
  )

  if (variant === 'onDark') {
    return <div className="rounded-sm bg-white px-2 py-1.5">{image}</div>
  }

  return image
}
