import * as React from 'react'
import { Select as S } from 'radix-ui'
import { cn } from '@/lib/utils'
import { Icon } from '@/components/icon'
import { controlBox } from './field'
/** Stock shadcn select, reduced to one call: options in, value out. */
export function Select({ options, placeholder = 'Select an option', id, className, ...p }: React.ComponentProps<typeof S.Root> & {
  options: string[]; placeholder?: string; id?: string; className?: string; 'aria-describedby'?: string; 'aria-invalid'?: boolean; 'aria-label'?: string
}) {
  const { 'aria-describedby': d, 'aria-invalid': inv, 'aria-label': al, ...root } = p
  return (
    <S.Root {...root}>
      <S.Trigger id={id} aria-describedby={d} aria-invalid={inv} aria-label={al} data-slot="select-trigger" className={cn(controlBox, 'flex h-10 items-center justify-between gap-2 px-[13px] text-left data-[placeholder]:text-fg3', className)}>
        <S.Value placeholder={placeholder} /><S.Icon asChild><Icon name="expand_more" className="text-fg3" /></S.Icon>
      </S.Trigger>
      <S.Portal>
        <S.Content position="popper" sideOffset={6} className="z-50 max-h-72 min-w-[var(--radix-select-trigger-width)] overflow-hidden rounded-md border bg-white p-[5px] shadow-[var(--shadow-md)]" style={{ animation: 'pop-in .15s ease-out' }}>
          <S.Viewport>
            {options.map(o => (
              <S.Item key={o} value={o} className="flex cursor-pointer select-none items-center justify-between gap-3 rounded-sm px-[11px] py-[9px] text-[14px] outline-none data-[highlighted]:bg-cream data-[state=checked]:font-medium data-[state=checked]:text-red">
                <S.ItemText>{o}</S.ItemText><S.ItemIndicator><Icon name="check" size={18} /></S.ItemIndicator>
              </S.Item>
            ))}
          </S.Viewport>
        </S.Content>
      </S.Portal>
    </S.Root>
  )
}
