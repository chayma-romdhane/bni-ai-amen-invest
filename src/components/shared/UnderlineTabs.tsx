import { useLayoutEffect, useRef, useState } from 'react'
import { cn } from '@/utils/cn'

export function UnderlineTabs<T extends string>({
  tabs,
  value,
  onChange,
  ariaLabel,
}: {
  tabs: readonly { value: T; label: string }[]
  value: T
  onChange: (value: T) => void
  ariaLabel: string
}) {
  const ref = useRef<HTMLDivElement>(null)
  const [indicator, setIndicator] = useState({ left: 0, width: 0 })

  useLayoutEffect(() => {
    const place = () => {
      const el = ref.current?.querySelector<HTMLElement>('[aria-selected="true"]')
      if (el) setIndicator({ left: el.offsetLeft, width: el.offsetWidth })
    }
    place()
    window.addEventListener('resize', place)
    return () => window.removeEventListener('resize', place)
  }, [value])

  return (
    <div
      ref={ref}
      role="tablist"
      aria-label={ariaLabel}
      className="relative flex gap-6 overflow-x-auto overflow-y-hidden border-b border-amen-border-soft px-6"
    >
      {tabs.map((tab) => (
        <button
          key={tab.value}
          type="button"
          role="tab"
          aria-selected={value === tab.value}
          onClick={() => onChange(tab.value)}
          className={cn(
            'whitespace-nowrap pb-2.5 pt-2 text-ui transition-colors duration-200',
            value === tab.value ? 'font-medium text-amen-navy' : 'text-amen-muted hover:text-amen-text',
          )}
        >
          {tab.label}
        </button>
      ))}
      <span
        className="absolute bottom-0 h-0.5 rounded-full bg-amen-navy transition-[left,width] duration-300 ease-out"
        style={indicator}
        aria-hidden="true"
      />
    </div>
  )
}
