import { useEffect, useRef, useState } from 'react'

const reduceMotion = () => typeof window !== 'undefined' && window.matchMedia('(prefers-reduced-motion: reduce)').matches

/**
 * Fait monter un nombre jusqu’à sa valeur (courbe douce, 700 ms par défaut).
 * Désactivé si l’utilisateur demande moins d’animations ; la valeur finale est alors affichée directement.
 */
export function useCountUp(target: number, duration = 700) {
  const [value, setValue] = useState(() => (reduceMotion() ? target : 0))
  const from = useRef(value)

  useEffect(() => {
    if (reduceMotion()) {
      setValue(target)
      return
    }
    const start = performance.now()
    const origin = from.current
    let frame = 0
    const tick = (now: number) => {
      const t = Math.min(1, (now - start) / duration)
      const eased = 1 - Math.pow(1 - t, 3)
      const v = Math.round(origin + (target - origin) * eased)
      setValue(v)
      from.current = v
      if (t < 1) frame = requestAnimationFrame(tick)
    }
    frame = requestAnimationFrame(tick)
    return () => cancelAnimationFrame(frame)
  }, [target, duration])

  return value
}
