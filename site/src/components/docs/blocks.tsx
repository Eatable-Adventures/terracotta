import * as React from 'react'
import { cn } from '@/lib/utils'
import { Icon } from '@/components/icon'
import { Table, Td, Th, Tr } from '@/components/ui/table'
import { src } from '@/nav'

const slug = (s: string) => 's-' + s.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '')

export function PageHead({ eyebrow, title, children, meta }: { eyebrow: string; title: React.ReactNode; children?: React.ReactNode; meta?: React.ReactNode }) {
  return (
    <header className="border-b bg-white px-4 pb-8 pt-8 sm:px-8 lg:px-12 lg:pt-12">
      <div className="eyebrow eyebrow-red">{eyebrow}</div>
      <h1 className="mt-3 max-w-[22ch] text-[32px] leading-[1.08] sm:text-[46px]">{title}</h1>
      {children && <p className="lead mt-4 max-w-[62ch]">{children}</p>}
      {meta && <div className="mt-5 flex flex-wrap items-center gap-x-5 gap-y-2 text-[13px] text-fg2">{meta}</div>}
    </header>
  )
}
export function Section({ title, children, intro }: { title: string; children?: React.ReactNode; intro?: React.ReactNode }) {
  return (
    <section id={slug(title)} data-toc={title} className="pt-12 first:pt-0">
      <h2 className="text-[28px] font-normal leading-[1.12]">{title}</h2>
      {intro && <div className="prose-t mt-3">{typeof intro === 'string' ? <p>{intro}</p> : intro}</div>}
      <div className="mt-6 grid grid-cols-[minmax(0,1fr)] gap-6">{children}</div>
    </section>
  )
}
export const Sub = ({ title, children }: { title: string; children?: React.ReactNode }) => (
  <div className="grid grid-cols-[minmax(0,1fr)] gap-4"><h3 className="text-[18px] leading-6">{title}</h3>{children}</div>
)
export const Prose = ({ children }: { children: React.ReactNode }) => <div className="prose-t">{children}</div>
export const List = ({ items }: { items: React.ReactNode[] }) => <div className="prose-t"><ul className="!mt-0">{items.map((x, i) => <li key={i}>{x}</li>)}</ul></div>

export function Stage({ children, className, tone = 'grey', label }: { children: React.ReactNode; className?: string; tone?: 'grey' | 'white' | 'cream'; label?: string }) {
  return (
    <figure className="m-0">
      <div className={cn('flex min-h-40 flex-wrap items-center justify-center gap-4 rounded-lg border p-5 sm:p-8', tone === 'grey' ? 'bg-light' : tone === 'cream' ? 'bg-cream' : 'bg-white', className)}>{children}</div>
      {label && <figcaption className="mt-2 text-[13px] text-fg2">{label}</figcaption>}
    </figure>
  )
}
export type Rule = { good: React.ReactNode; goodText: string; bad: React.ReactNode; badText: string }
function Side({ ok, children, text }: { ok: boolean; children: React.ReactNode; text: string }) {
  return (
    <figure className="m-0 flex min-w-0 flex-col">
      {/* examples are pictures of a rule, so they stay out of the tab order */}
      <div inert className={cn('flex min-h-44 flex-1 flex-wrap items-center justify-center gap-3 overflow-hidden rounded-t-lg border border-b-0 bg-light p-5')}>{children}</div>
      <figcaption className={cn('flex gap-2 rounded-b-lg border border-t-[3px] bg-white px-4 py-3 text-[14px] leading-[1.45] text-fg2', ok ? 'border-t-[var(--validacion)]' : 'border-t-red')}>
        <Icon name={ok ? 'check' : 'close'} className={ok ? 'text-[var(--validacion)]' : 'text-red'} />
        <span><b className="font-medium text-ink">{ok ? 'Do. ' : 'Don’t. '}</b>{text}</span>
      </figcaption>
    </figure>
  )
}
export const DoDont = ({ good, goodText, bad, badText }: Rule) => (
  <div className="grid gap-4 md:grid-cols-2"><Side ok text={goodText}>{good}</Side><Side ok={false} text={badText}>{bad}</Side></div>
)
export function Rows({ head, rows, label }: { head: string[]; rows: React.ReactNode[][]; label?: string }) {
  return <Table label={label ?? head.join(', ')}><thead><tr>{head.map(h => <Th key={h}>{h}</Th>)}</tr></thead><tbody>{rows.map((r, i) => <Tr key={i}>{r.map((c, j) => <Td key={j} className={j ? 'min-w-40 text-fg2' : 'font-medium'}>{c}</Td>)}</Tr>)}</tbody></Table>
}
export function CopyButton({ text, label = 'Copy' }: { text: string; label?: string }) {
  const [state, set] = React.useState<'idle' | 'ok' | 'fail'>('idle')
  React.useEffect(() => { if (state === 'idle') return; const t = setTimeout(() => set('idle'), 1600); return () => clearTimeout(t) }, [state])
  return <button aria-live="polite" onClick={() => navigator.clipboard.writeText(text).then(() => set('ok'), () => set('fail'))} className="inline-flex items-center gap-1.5 rounded-pill px-3 py-1.5 text-[13px] font-medium text-fg2 hover:bg-cream hover:text-ink">
    <Icon name={state === 'ok' ? 'check' : 'content_copy'} size={16} />{state === 'ok' ? 'Copied' : state === 'fail' ? 'Select and copy' : label}</button>
}
export function Code({ children, title, wrap }: { children: string; title?: string; wrap?: boolean }) {
  const text = children.replace(/^\n|\s+$/g, '')
  return (
    <div className="overflow-hidden rounded-lg border bg-white">
      <div className="flex min-h-11 items-center justify-between gap-3 border-b bg-light px-4 text-[13px] text-fg2"><span className="truncate">{title ?? 'Code'}</span><CopyButton text={text} /></div>
      <pre tabIndex={0} aria-label={title ?? 'Code'} className={cn('m-0 overflow-x-auto p-4 text-[13px] leading-[1.6]', wrap && 'whitespace-pre-wrap text-[14px] [&_code]:font-sans')}><code>{text}</code></pre>
    </div>
  )
}
export const Source = ({ path, children }: { path: string; children?: React.ReactNode }) => (
  <a className="a inline-flex items-center gap-1 text-[13px]" href={src(path)}>{children ?? path}<Icon name="north_east" size={15} /></a>
)
export const Swatch = ({ v, className }: { v: string; className?: string }) => <span className={cn('inline-block size-4 shrink-0 rounded-[5px] border border-black/10 align-[-3px]', className)} style={{ background: v.startsWith('--') ? `var(${v})` : v }} />
