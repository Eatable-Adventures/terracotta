import * as React from 'react'
import { AlertDialog as A, Dialog as D, Popover as P, Tooltip as T } from 'radix-ui'
import { cn } from '@/lib/utils'
import { Icon } from '@/components/icon'

const scrim = 'fixed inset-0 z-40 bg-[rgba(30,30,30,.35)]'
const fade = { animation: 'overlay-in .15s ease-out' }
const pop = { animation: 'pop-in .15s ease-out' }
const centre = 'fixed inset-0 z-50 m-auto h-fit max-h-[calc(100dvh-32px)] w-[440px] max-w-[calc(100vw-32px)] overflow-y-auto rounded-lg bg-white p-[22px] shadow-[var(--shadow-lg)] focus:outline-none'

export const Dialog = D.Root, DialogTrigger = D.Trigger, DialogClose = D.Close
export function DialogContent({ title, description, children, className }: { title: string; description?: string; children: React.ReactNode; className?: string }) {
  return (
    <D.Portal><D.Overlay className={scrim} style={fade} />
      <D.Content data-slot="dialog" aria-describedby={description ? undefined : ''} className={cn(centre, className)} style={pop}>
        <div className="flex items-start justify-between gap-3">
          <D.Title className="text-[18px] font-normal leading-6 tracking-[-.01em]">{title}</D.Title>
          <D.Close aria-label="Close" className="-m-1 grid rounded-pill p-1 text-fg2 hover:bg-cream"><Icon name="close" /></D.Close>
        </div>
        {description && <D.Description className="mt-2 text-[13px] leading-[1.55] text-fg2">{description}</D.Description>}
        {children}
      </D.Content>
    </D.Portal>
  )
}
export const DialogFooter = ({ children }: { children: React.ReactNode }) => <div className="mt-5 flex flex-wrap justify-end gap-2">{children}</div>

export const AlertDialog = A.Root, AlertDialogTrigger = A.Trigger, AlertDialogCancel = A.Cancel, AlertDialogAction = A.Action
export function AlertDialogContent({ title, description, children }: { title: string; description: string; children: React.ReactNode }) {
  return (
    <A.Portal><A.Overlay className={scrim} style={fade} />
      <A.Content data-slot="alert-dialog" className={centre} style={pop}>
        <div className="flex items-start gap-3.5">
          <span className="grid size-10 shrink-0 place-items-center rounded-full bg-tint text-red"><Icon name="warning" size={22} /></span>
          <div><A.Title className="mt-0.5 text-[18px] font-normal leading-6 tracking-[-.01em]">{title}</A.Title>
            <A.Description className="mt-2 text-[13px] leading-[1.55] text-fg2">{description}</A.Description></div>
        </div>
        <div className="mt-5 flex flex-wrap justify-end gap-2">{children}</div>
      </A.Content>
    </A.Portal>
  )
}

export const Sheet = D.Root, SheetTrigger = D.Trigger, SheetClose = D.Close
export function SheetContent({ title, side = 'right', hideTitle, children, className }: { title: string; side?: 'right' | 'bottom'; hideTitle?: boolean; children: React.ReactNode; className?: string }) {
  return (
    <D.Portal><D.Overlay className={scrim} style={fade} />
      <D.Content data-slot="sheet" aria-describedby={undefined} style={{ animation: `sheet-${side} .25s ease-out` }}
        className={cn('fixed z-50 bg-white shadow-[var(--shadow-lg)] focus:outline-none', side === 'right' ? 'inset-y-0 right-0 flex w-[380px] max-w-[calc(100vw-40px)] flex-col' : 'inset-x-0 bottom-0 rounded-t-xl', className)}>
        {side === 'bottom' && <div className="mx-auto mt-3 h-1 w-9 rounded-full bg-[var(--border-1)]" />}
        {hideTitle ? <D.Title className="sr-only">{title}</D.Title>
          : <div className="flex items-center justify-between border-b px-5 py-4"><D.Title className="text-[18px] font-normal leading-6">{title}</D.Title><D.Close aria-label="Close" className="-m-1 grid rounded-pill p-1 text-fg2 hover:bg-cream"><Icon name="close" /></D.Close></div>}
        {children}
      </D.Content>
    </D.Portal>
  )
}

export const Popover = P.Root, PopoverTrigger = P.Trigger, PopoverClose = P.Close
export const PopoverContent = ({ className, ...p }: React.ComponentProps<typeof P.Content>) => (
  <P.Portal><P.Content sideOffset={8} align="start" collisionPadding={16} data-slot="popover" style={pop} className={cn('z-50 rounded-md border bg-white p-1.5 shadow-[var(--shadow-lg)] focus:outline-none', className)} {...p} /></P.Portal>
)
export const TooltipProvider = T.Provider
export function Tooltip({ text, children }: { text: string; children: React.ReactNode }) {
  return <T.Root><T.Trigger asChild>{children}</T.Trigger><T.Portal>
    <T.Content sideOffset={8} style={pop} className="z-50 rounded-[8px] bg-ink px-2.5 py-1.5 text-[12px] leading-[1.3] text-white">{text}<T.Arrow className="fill-ink" /></T.Content>
  </T.Portal></T.Root>
}
