import * as React from 'react'
import { Label as L } from 'radix-ui'
import { cn } from '@/lib/utils'
import { Icon } from '@/components/icon'

export function Label({ className, ...p }: React.ComponentProps<typeof L.Root>) {
  return <L.Root data-slot="label" className={cn('text-[11px] font-bold uppercase leading-4 tracking-[.08em] text-fg2', className)} {...p} />
}
const box = 'w-full rounded-md border border-input bg-white text-[14px] text-ink transition-[border-color,box-shadow] placeholder:text-fg3 enabled:hover:border-fg4 focus-visible:border-red focus-visible:shadow-[var(--eav-ring-soft)] focus-visible:outline-none disabled:cursor-not-allowed disabled:opacity-40 aria-invalid:border-red aria-invalid:shadow-[0_0_0_3px_rgba(188,45,41,.18)]'
export const controlBox = box
export function Input({ className, ...p }: React.ComponentProps<'input'>) {
  return <input data-slot="input" className={cn(box, 'h-10 px-[13px]', className)} {...p} />
}
export function Textarea({ className, ...p }: React.ComponentProps<'textarea'>) {
  return <textarea data-slot="textarea" className={cn(box, 'min-h-24 resize-y px-[13px] py-[10px] leading-[1.5]', className)} {...p} />
}
/** The form group: label, control, then a helper or an error. It wires ids and aria for the control. */
export function Field({ label, helper, error, required, children, className }: {
  label: string; helper?: React.ReactNode; error?: string; required?: boolean; className?: string
  children: React.ReactElement<{ id?: string; 'aria-describedby'?: string; 'aria-invalid'?: boolean; required?: boolean }>
}) {
  const id = React.useId()
  const note = helper || error ? id + '-note' : undefined
  return (
    <div className={cn('flex flex-col gap-1.5', className)}>
      <Label htmlFor={id}>{label}{required && <span className="text-red" aria-hidden> *</span>}</Label>
      {React.cloneElement(children, { id, 'aria-describedby': note, 'aria-invalid': error ? true : undefined, ...(required ? { required: true } : {}) })}
      {error
        ? <p id={note} role="alert" className="flex items-center gap-1 text-[12px] leading-4 text-red"><Icon name="error" size={15} />{error}</p>
        : helper && <p id={note} className="text-[12px] leading-4 text-fg2">{helper}</p>}
    </div>
  )
}
