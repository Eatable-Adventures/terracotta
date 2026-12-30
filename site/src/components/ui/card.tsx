import * as React from 'react'
import { cn } from '@/lib/utils'
export function Card({ className, tone = 'white', ...p }: React.ComponentProps<'div'> & { tone?: 'white' | 'cream' }) {
  return <div data-slot="card" className={cn('rounded-lg border p-[18px]', tone === 'cream' ? 'border-faint bg-cream' : 'bg-white shadow-[var(--shadow-sm)]', className)} {...p} />
}
