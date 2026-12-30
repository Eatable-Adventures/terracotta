import * as React from 'react'
import { Slot } from 'radix-ui'
import { cva, type VariantProps } from 'class-variance-authority'
import { cn } from '@/lib/utils'

export const buttonVariants = cva(
  'inline-flex shrink-0 items-center justify-center gap-[7px] whitespace-nowrap rounded-pill border border-transparent font-medium no-underline transition-[background-color,color,border-color,box-shadow] duration-150 disabled:cursor-not-allowed disabled:opacity-40',
  {
    variants: {
      variant: {
        default: 'bg-red text-white enabled:hover:bg-red-strong enabled:hover:shadow-[var(--pulse-red-on)] [a&]:hover:bg-red-strong [a&]:hover:shadow-[var(--pulse-red-on)]',
        cta: 'bg-burgundy text-cream enabled:hover:shadow-[0_6px_22px_rgba(69,14,20,.34)] [a&]:hover:shadow-[0_6px_22px_rgba(69,14,20,.34)]',
        outline: 'border-red bg-white text-red enabled:hover:bg-tint [a&]:hover:bg-tint',
        ghost: 'bg-transparent text-fg2 enabled:hover:bg-cream enabled:hover:text-ink [a&]:hover:bg-cream',
      },
      size: { default: 'px-[18px] py-[10px] text-[14px] leading-[18px]', sm: 'px-[14px] py-[7px] text-[13px] leading-[17px]', icon: 'size-9 p-0' },
    },
    defaultVariants: { variant: 'default', size: 'default' },
  },
)

export function Button({ className, variant = 'default', size, asChild, type = 'button', ...props }: React.ComponentProps<'button'> & VariantProps<typeof buttonVariants> & { asChild?: boolean }) {
  const Comp = asChild ? Slot.Root : 'button'
  return <Comp data-slot="button" data-variant={variant} type={asChild ? undefined : type} className={cn(buttonVariants({ variant, size }), className)} {...props} />
}
