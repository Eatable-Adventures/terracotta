import * as React from 'react'
import { cva, type VariantProps } from 'class-variance-authority'
import { cn } from '@/lib/utils'
const badgeVariants = cva('inline-flex w-fit shrink-0 items-center gap-1.5 whitespace-nowrap rounded-pill border px-3 py-[3px] text-[11px] font-medium leading-[16px]', {
  variants: { variant: {
    default: 'border-transparent bg-red text-white', cream: 'border-faint bg-cream text-ink',
    outline: 'border-input bg-white text-fg2', burgundy: 'border-transparent bg-burgundy text-cream',
  } }, defaultVariants: { variant: 'default' },
})
export function Badge({ className, variant, dot, children, ...p }: React.ComponentProps<'span'> & VariantProps<typeof badgeVariants> & { dot?: boolean }) {
  return <span data-slot="badge" className={cn(badgeVariants({ variant }), className)} {...p}>{dot && <span className="size-[7px] rounded-full bg-current" />}{children}</span>
}
