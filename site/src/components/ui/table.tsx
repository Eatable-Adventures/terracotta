import * as React from 'react'
import { cn } from '@/lib/utils'
export function Table({ className, label, ...p }: React.ComponentProps<'table'> & { label?: string }) {
  return <div tabIndex={0} role="region" aria-label={label ?? 'Table'} className="overflow-x-auto rounded-lg border bg-white"><table data-slot="table" className={cn('w-full border-collapse text-left text-[14px] leading-5', className)} {...p} /></div>
}
export const Th = ({ className, ...p }: React.ComponentProps<'th'>) => <th scope="col" className={cn('whitespace-nowrap border-b bg-cream px-4 py-[11px] text-[11px] font-bold uppercase tracking-[.06em] text-fg2', className)} {...p} />
export const Tr = ({ className, ...p }: React.ComponentProps<'tr'>) => <tr className={cn('border-b border-faint transition-colors last:border-0 hover:bg-cream', className)} {...p} />
export const Td = ({ className, ...p }: React.ComponentProps<'td'>) => <td className={cn('px-4 py-3 align-top', className)} {...p} />
