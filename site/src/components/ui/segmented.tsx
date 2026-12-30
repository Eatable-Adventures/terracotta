import * as React from 'react'
import { ToggleGroup as T } from 'radix-ui'
import { cn } from '@/lib/utils'
import { Icon } from '@/components/icon'
export function Segmented<V extends string>({ options, value, onChange, label, className, iconOnly }: {
  options: { value: V; label: string; icon?: string }[]; value: V; onChange: (v: V) => void; label: string; className?: string; iconOnly?: boolean
}) {
  return (
    <T.Root type="single" value={value} onValueChange={v => v && onChange(v as V)} aria-label={label} className={cn('inline-flex max-w-full gap-1 overflow-x-auto rounded-pill bg-cream p-1', className)}>
      {options.map(o => (
        <T.Item key={o.value} value={o.value} aria-label={iconOnly ? o.label : undefined} className={cn('inline-flex shrink-0 items-center gap-1.5 whitespace-nowrap rounded-pill text-[14px] font-medium text-fg2 transition-colors hover:text-ink data-[state=on]:bg-white data-[state=on]:text-red data-[state=on]:shadow-[var(--shadow-sm)]', iconOnly ? 'p-[7px]' : 'px-4 py-[7px]')}>
          {o.icon && <Icon name={o.icon} size={iconOnly ? 20 : 18} />}{!iconOnly && o.label}
        </T.Item>
      ))}
    </T.Root>
  )
}
