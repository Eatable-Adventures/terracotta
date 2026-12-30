import * as React from 'react'
import { Tabs } from 'radix-ui'
import { cn } from '@/lib/utils'
import { A } from '@/content/components-a'
import { B } from '@/content/components-b'
import type { Spec } from '@/content/types'
import { Body, Shell } from '@/components/docs/shell'
import { Code, DoDont, List, PageHead, Rows, Section, Source, Stage, Swatch } from '@/components/docs/blocks'

export const SPECS: Record<string, Spec> = { ...A, ...B }
const TABS = ['usage', 'style', 'code', 'accessibility'] as const
type Tab = (typeof TABS)[number]

export function ComponentPage({ id, tab }: { id: string; tab: Tab }) {
  const s = SPECS[id], base = 'components-' + id
  return (
    <Shell page={base}>
      <PageHead eyebrow="Components" title={<b className="font-bold">{s.name}</b>} meta={<><Source path={s.specimen}>Original specimen</Source><Source path={'site/src/components/ui/' + s.file.split('/').pop()!}>Source used here</Source></>}>{s.summary}</PageHead>
      <Tabs.Root value={tab} onValueChange={t => { location.hash = t === 'usage' ? base : `${base}-${t}` }}>
        <div className="sticky top-16 z-20 overflow-x-auto border-b bg-white px-4 sm:px-8 lg:px-12">
          <Tabs.List aria-label={s.name + ' documentation'} className="flex gap-6">
            {TABS.map(t => <Tabs.Trigger key={t} value={t} className={cn('-mb-px whitespace-nowrap border-b-[3px] border-transparent py-3.5 text-[14px] font-medium capitalize text-fg2 hover:text-ink data-[state=active]:border-red data-[state=active]:text-red')}>{t}</Tabs.Trigger>)}
          </Tabs.List>
        </div>
        <Body dep={base + tab}>
          <Tabs.Content value="usage" className="focus-visible:outline-none">
            <Section title="Live demo"><Stage className="min-h-52"><s.Demo /></Stage></Section>
            <Section title="Overview"><div className="grid gap-4 md:grid-cols-2">
              <div className="rounded-lg border p-5"><h3 className="mb-3 text-[16px]">When to use</h3><List items={s.when} /></div>
              <div className="rounded-lg border p-5"><h3 className="mb-3 text-[16px]">When not to use</h3><List items={s.whenNot} /></div></div></Section>
            {s.variants && <Section title="Variants"><Rows head={['Variant', 'Example', 'Use']} rows={s.variants.map(v => [v.name, <div inert key="n">{v.node}</div>, v.use])} /></Section>}
            <Section title="Anatomy"><ol className="m-0 grid list-none gap-0 overflow-hidden rounded-lg border p-0">{s.anatomy.map(([a, b], i) => <li key={a} className="flex items-baseline gap-4 border-b border-faint px-5 py-3 last:border-0"><span className="w-4 shrink-0 font-medium tabular-nums text-red">{i + 1}</span><span><b className="font-medium">{a}.</b> <span className="text-fg2">{b}</span></span></li>)}</ol></Section>
            <Section title="Do and don’t">{s.rules.map((r, i) => <DoDont key={i} {...r} />)}</Section>
            {s.content && <Section title="Content"><List items={s.content} /></Section>}
            <Section title="Behaviour"><List items={s.behaviour} /></Section>
            <Section title="Related"><div className="flex flex-wrap gap-2">{s.related.map(r => <a key={r} href={'#components-' + r} className="rounded-pill border border-red bg-white px-4 py-2 text-[14px] font-medium text-red no-underline hover:bg-tint">{SPECS[r].name}</a>)}</div></Section>
          </Tabs.Content>
          <Tabs.Content value="style" className="focus-visible:outline-none">
            {s.states && <Section title="States" intro="A control is finished only when all its states are designed."><Stage tone="white"><div inert className="contents">{s.states}</div></Stage></Section>}
            <Section title="Tokens" intro="Use the token and not the value, so a change in the system reaches your page."><Rows head={['Element', 'Property', 'Token or value']} rows={s.style.map(([a, b, c]) => { const t = c.match(/--[\w-]+/)?.[0]; return [a, <code key="b">{b}</code>, <span key="c" className="inline-flex items-center gap-2 whitespace-nowrap">{t && !/radius|shadow|pulse|ring/.test(t) && <Swatch v={t} />}<code>{c}</code></span>] })} /></Section>
          </Tabs.Content>
          <Tabs.Content value="code" className="focus-visible:outline-none">
            <Section title="Install" intro={<p>{id === 'button' ? 'Button is the one coded component that the repository ships today, in components/Button.jsx. This site uses its own version, built on shadcn/ui with the same look.' : 'The repository holds this component as an HTML specimen, not as a package. This site builds it on shadcn/ui, and you can copy that file into your app.'}</p>}>
              {s.shadcn.startsWith('none') ? null : <Code title="Terminal">{`npx shadcn@latest add ${s.shadcn.replace(/ \(.*/, '')}`}</Code>}
              <p className="text-fg2">Then replace or compare it with <Source path={s.file.startsWith('..') ? 'site/src/content/components-b.tsx' : 'site/src/components/ui/' + s.file} />.</p></Section>
            <Section title="Example"><Code title="React">{s.code}</Code></Section>
          </Tabs.Content>
          <Tabs.Content value="accessibility" className="focus-visible:outline-none">
            <Section title="Keyboard">{s.keys.length ? <Rows head={['Key', 'What it does']} rows={s.keys.map(([k, d]) => [k, d])} /> : <p className="text-fg2">This component does not take focus.</p>}</Section>
            <Section title="Design and code notes"><List items={s.a11y} /></Section>
          </Tabs.Content>
        </Body>
      </Tabs.Root>
    </Shell>
  )
}
export function parseComponent(hash: string): { id: string; tab: Tab } | null {
  const m = hash.replace(/^components-/, ''), t = TABS.find(x => m.endsWith('-' + x))
  const id = t ? m.slice(0, -t.length - 1) : m
  return SPECS[id] ? { id, tab: t ?? 'usage' } : null
}
