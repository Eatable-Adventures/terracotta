import * as React from 'react'
import { Checkbox as C, RadioGroup as R, Switch as S } from 'radix-ui'
import { cn } from '@/lib/utils'
import { Icon } from '@/components/icon'
export function Checkbox({ className, ...p }: React.ComponentProps<typeof C.Root>) {
  return <C.Root data-slot="checkbox" className={cn('grid size-[18px] shrink-0 place-items-center rounded-[5px] border border-fg3 bg-white text-white transition-colors hover:border-ink disabled:cursor-not-allowed disabled:opacity-40 data-[state=checked]:border-red data-[state=checked]:bg-red', className)} {...p}>
    <C.Indicator className="grid place-items-center"><Icon name="check" size={16} /></C.Indicator></C.Root>
}
export const RadioGroup = ({ className, ...p }: React.ComponentProps<typeof R.Root>) => <R.Root className={cn('grid gap-3', className)} {...p} />
export function Radio({ className, ...p }: React.ComponentProps<typeof R.Item>) {
  return <R.Item data-slot="radio" className={cn('grid size-[18px] shrink-0 place-items-center rounded-full border border-fg3 bg-white transition-colors hover:border-ink disabled:opacity-40 data-[state=checked]:border-red', className)} {...p}>
    <R.Indicator className="block size-[10px] rounded-full bg-red" /></R.Item>
}
export function Switch({ className, ...p }: React.ComponentProps<typeof S.Root>) {
  return <S.Root data-slot="switch" className={cn('inline-flex h-[22px] w-[38px] shrink-0 items-center rounded-pill bg-fg3 p-[3px] transition-colors disabled:cursor-not-allowed disabled:opacity-40 data-[state=checked]:bg-red', className)} {...p}>
    <S.Thumb className="block size-4 rounded-full bg-white transition-transform data-[state=checked]:translate-x-4" /></S.Root>
}
