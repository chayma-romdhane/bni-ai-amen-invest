import { motion, useInView } from 'framer-motion'
import { useEffect, useRef, useState } from 'react'
import { Card, CardContent } from '@/components/ui/card'
import { cn } from '@/utils/cn'

function useCountUp(target: number, enabled: boolean) {
  const [value, setValue] = useState(0)
  useEffect(() => {
    if (!enabled) return
    let frame = 0
    const steps = 24
    const tick = () => {
      frame += 1
      setValue(Math.round((target * frame) / steps))
      if (frame < steps) requestAnimationFrame(tick)
    }
    requestAnimationFrame(tick)
  }, [target, enabled])
  return value
}

export function StatCard({
  label,
  value,
  icon: Icon,
  hint,
  className,
}: {
  label: string
  value: number | string
  icon?: React.ComponentType<{ className?: string }>
  hint?: string
  className?: string
}) {
  const ref = useRef(null)
  const inView = useInView(ref, { once: true })
  const numeric = typeof value === 'number'
  const animated = useCountUp(numeric ? value : 0, inView && numeric)

  return (
    <motion.div
      ref={ref}
      initial={{ opacity: 0, y: 8 }}
      animate={inView ? { opacity: 1, y: 0 } : undefined}
      transition={{ duration: 0.35 }}
    >
      <Card className={cn('overflow-hidden', className)}>
        <CardContent className="flex items-start gap-3 p-4">
          {Icon && (
            <div className="rounded-md bg-amen-navy/5 p-2 text-amen-navy">
              <Icon className="h-4 w-4" />
            </div>
          )}
          <div>
            <p className="text-xs font-medium uppercase tracking-wide text-amen-muted">{label}</p>
            <p className="mt-1 text-2xl font-semibold text-amen-navy">
              {numeric ? animated : value}
            </p>
            {hint && <p className="mt-0.5 text-xs text-amen-muted">{hint}</p>}
          </div>
        </CardContent>
      </Card>
    </motion.div>
  )
}
