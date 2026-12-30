import * as React from 'react'
import { DayPicker } from 'react-day-picker'
import { Icon } from '@/components/icon'
const day = 'mx-auto grid size-8 place-items-center rounded-full text-[13px] tabular-nums hover:bg-cream'
export function Calendar(p: React.ComponentProps<typeof DayPicker>) {
  return <DayPicker weekStartsOn={1} {...p} components={{ Chevron: ({ orientation }) => <Icon name={orientation === 'left' ? 'chevron_left' : 'chevron_right'} size={18} /> }}
    classNames={{
      root: 'relative p-2', month_caption: 'flex h-7 items-center px-1.5 text-[14px] font-medium', nav: 'absolute right-2 top-2 flex gap-1',
      button_previous: 'grid size-7 place-items-center rounded-sm text-fg2 hover:bg-cream', button_next: 'grid size-7 place-items-center rounded-sm text-fg2 hover:bg-cream',
      month_grid: 'mt-2 border-collapse', weekday: 'size-8 text-[10px] font-bold uppercase tracking-[.06em] text-fg2', day: 'p-px text-center', day_button: day,
      today: '[&>button]:bg-cream [&>button]:font-medium', outside: 'text-fg3', disabled: 'opacity-40',
      selected: '[&>button]:!bg-red [&>button]:!text-white', range_middle: 'bg-cream [&>button]:!bg-transparent [&>button]:!text-ink', range_start: 'rounded-l-full bg-cream', range_end: 'rounded-r-full bg-cream',
    }} />
}
