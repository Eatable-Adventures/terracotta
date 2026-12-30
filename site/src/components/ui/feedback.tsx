import * as React from 'react'
import { toast as sonner, Toaster as SonnerToaster } from 'sonner'
import { cn } from '@/lib/utils'
import { Icon } from '@/components/icon'

const tones = {
  info: { box: 'border-dark-cream bg-cream', icon: 'info', ic: 'text-fg2', t: 'text-ink' },
  warning: { box: 'bg-white', icon: 'warning', ic: 'text-ink', t: 'text-ink' },
  error: { box: 'border-[#F0C9C4] border-l-[3px] border-l-red bg-tint', icon: 'error', ic: 'text-red', t: 'text-red-strong' },
}
export function Callout({ tone = 'info', title, children, className }: { tone?: keyof typeof tones; title: string; children?: React.ReactNode; className?: string }) {
  const t = tones[tone]
  return (
    <div role={tone === 'error' ? 'alert' : 'note'} className={cn('flex items-start gap-3 rounded-md border px-4 py-3.5', t.box, className)}>
      <Icon name={t.icon} className={cn('mt-px', t.ic)} />
      <div className="min-w-0 text-[13px] leading-[1.5]"><div className={cn('font-medium', t.t)}>{title}</div>{children && <div className="mt-0.5 text-fg2">{children}</div>}</div>
    </div>
  )
}
export const Toaster = () => <SonnerToaster position="bottom-right" toastOptions={{ unstyled: true }} mobileOffset={{ bottom: 88 }} />
export function toast(title: string, o: { description?: string; error?: boolean; action?: { label: string; onClick: () => void } } = {}) {
  sonner.custom(id => (
    <div className={cn('flex w-[340px] max-w-[calc(100vw-32px)] items-start gap-3 rounded-[12px] border bg-white px-3.5 py-[13px] shadow-[var(--shadow-md)]', o.error && 'border-l-[3px] border-l-red')}>
      <Icon name={o.error ? 'error' : 'check_circle'} className="mt-px text-red" />
      <div className="flex-1 text-[13px] leading-[1.4]"><div className="font-medium">{title}</div>
        <div className="mt-0.5 text-[12px] text-fg2">{o.description} {o.action && <button className="font-medium text-red" onClick={() => { o.action!.onClick(); sonner.dismiss(id) }}>{o.action.label}</button>}</div></div>
      <button aria-label="Dismiss" className="text-fg2" onClick={() => sonner.dismiss(id)}><Icon name="close" size={18} /></button>
    </div>
  ), { duration: o.error ? 8000 : 5000 })
}
export function Spinner({ size = 20, label = 'Loading' }: { size?: number; label?: string }) {
  return <span role="status" aria-label={label} className="inline-block animate-spin rounded-full border-2 border-dark-cream border-t-red" style={{ width: size, height: size }} />
}
export function Progress({ value, label }: { value: number; label: string }) {
  return <div role="progressbar" aria-label={label} aria-valuenow={Math.round(value)} aria-valuemin={0} aria-valuemax={100} className="h-1.5 w-full overflow-hidden rounded-pill bg-dark-cream"><div className="h-full rounded-pill bg-red transition-[width] duration-300" style={{ width: value + '%' }} /></div>
}
export const Skeleton = ({ className }: { className?: string }) => <div aria-hidden className={cn('animate-pulse rounded-sm bg-dark-cream', className)} />
export function EmptyState({ icon, title, children, action }: { icon: string; title: string; children: React.ReactNode; action?: React.ReactNode }) {
  return <div className="flex flex-col items-center gap-3 rounded-lg border bg-white px-8 py-12 text-center"><Icon name={icon} size={44} className="text-fg4" /><div className="text-[18px] leading-6 tracking-[-.01em]">{title}</div><p className="max-w-80 text-[13px] leading-[1.5] text-fg2">{children}</p>{action && <div className="mt-1.5">{action}</div>}</div>
}
