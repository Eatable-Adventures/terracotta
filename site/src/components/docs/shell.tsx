import * as React from 'react'
import { Command } from 'cmdk'
import { cn } from '@/lib/utils'
import { Icon } from '@/components/icon'
import { Sheet, SheetContent, SheetTrigger } from '@/components/ui/overlay'
import { Dialog as D } from 'radix-ui'
import { ALL, NAV, REPO, sectionOf } from '@/nav'

export const AppMark = ({ size = 32 }: { size?: number }) => (
  <span aria-hidden className="grid shrink-0 place-items-center rounded-[25%] bg-red font-bold text-white" style={{ width: size, height: size, fontSize: size * .42 }}>EA</span>
)

/* The site follows its own navigation pattern: white paper, one "you are here", children only inside the current section. */
function NavRows({ page, onGo }: { page: string; onGo?: () => void }) {
  const here = sectionOf(page)
  const row = 'flex min-h-10 items-center gap-3 rounded-md px-3 text-[14px] no-underline transition-colors'
  const active = 'relative bg-tint font-medium text-red before:absolute before:inset-y-2 before:left-0 before:w-[3px] before:rounded-full before:bg-red'
  return (
    <ul className="m-0 grid list-none gap-0.5 p-0">
      <li><a href="#home" onClick={onGo} aria-current={page === 'home' ? 'page' : undefined} className={cn(row, page === 'home' ? active : 'text-fg2 hover:bg-cream hover:text-ink')}><Icon name="home" />Home</a></li>
      {NAV.map(s => {
        const open = here?.id === s.id
        return (
          <li key={s.id}>
            <a href={'#' + s.items[0].id} onClick={onGo} className={cn(row, 'text-fg2 hover:bg-cream hover:text-ink', open && 'font-medium text-ink')}><Icon name={s.icon} />{s.label}</a>
            {open && <ul className="my-1 ml-[21px] grid list-none gap-px border-l p-0 pl-2">
              {s.items.map(i => <li key={i.id}><a href={'#' + i.id} onClick={onGo} aria-current={page === i.id ? 'page' : undefined} className={cn(row, 'min-h-8 px-2.5 py-1.5 text-[13px] leading-[1.3]', page === i.id ? active : 'text-fg2 hover:bg-cream hover:text-ink')}>{i.label}</a></li>)}
            </ul>}
          </li>
        )
      })}
    </ul>
  )
}

function Search() {
  const [open, set] = React.useState(false)
  React.useEffect(() => {
    const h = (e: KeyboardEvent) => {
      const typing = (e.target as HTMLElement).closest?.('input,textarea,[contenteditable]')
      if ((e.key === 'k' && (e.metaKey || e.ctrlKey)) || (e.key === '/' && !typing)) { e.preventDefault(); set(true) }
    }
    addEventListener('keydown', h); return () => removeEventListener('keydown', h)
  }, [])
  const go = (id: string) => { set(false); location.hash = id }
  return (
    <D.Root open={open} onOpenChange={set}>
      <D.Trigger aria-label="Search the documentation" className="flex h-10 items-center gap-2 rounded-pill border border-input bg-white px-3 text-[14px] text-fg2 hover:border-fg4 md:w-64">
        <Icon name="search" /><span className="hidden md:inline">Search</span><kbd className="ml-auto hidden rounded-[5px] bg-fill px-1.5 font-sans text-[12px] md:inline">/</kbd>
      </D.Trigger>
      <D.Portal>
        <D.Overlay className="fixed inset-0 z-40 bg-[rgba(30,30,30,.35)]" />
        <D.Content aria-describedby={undefined} className="fixed inset-x-4 top-[10vh] z-50 mx-auto max-w-[560px] overflow-hidden rounded-lg bg-white shadow-[var(--shadow-lg)]">
          <D.Title className="sr-only">Search the documentation</D.Title>
          <Command label="Search">
            <div className="flex items-center gap-3 border-b px-4"><Icon name="search" className="text-fg2" /><Command.Input autoFocus placeholder="Search components, tokens, charts" className="h-14 w-full bg-transparent text-[16px] outline-none placeholder:text-fg3" /></div>
            <Command.List className="max-h-[50vh] overflow-y-auto p-2">
              <Command.Empty className="px-3 py-8 text-center text-[14px] text-fg2">No page matches that search. Try a simpler word.</Command.Empty>
              {NAV.map(s => <Command.Group key={s.id} heading={s.label} className="[&_[cmdk-group-heading]]:px-3 [&_[cmdk-group-heading]]:pb-1 [&_[cmdk-group-heading]]:pt-3 [&_[cmdk-group-heading]]:text-[11px] [&_[cmdk-group-heading]]:font-bold [&_[cmdk-group-heading]]:uppercase [&_[cmdk-group-heading]]:tracking-[.08em] [&_[cmdk-group-heading]]:text-fg2">
                {s.items.map(i => <Command.Item key={i.id} value={i.label + ' ' + s.label} keywords={[i.words ?? '']} onSelect={() => go(i.id)} className="flex cursor-pointer items-center gap-3 rounded-md px-3 py-2.5 text-[14px] data-[selected=true]:bg-cream data-[selected=true]:text-red"><Icon name={s.icon} size={18} />{i.label}</Command.Item>)}
              </Command.Group>)}
            </Command.List>
          </Command>
        </D.Content>
      </D.Portal>
    </D.Root>
  )
}

function TabBar({ page }: { page: string }) {
  const [more, setMore] = React.useState(false)
  const here = page === 'home' ? 'home' : sectionOf(page)?.id
  const tabs = [['home', 'Home', 'home', '#home'], ...['foundations', 'components', 'data'].map(id => { const s = NAV.find(n => n.id === id)!; return [id, id === 'data' ? 'Charts' : s.label, s.icon, '#' + s.items[0].id] })]
  const cls = 'flex min-h-14 flex-col items-center justify-center gap-0.5 text-[11px] no-underline'
  const pill = (on: boolean) => cn('grid h-7 w-12 place-items-center rounded-pill', on && 'bg-tint text-red')
  return (
    <nav aria-label="Main, mobile" className="fixed inset-x-0 bottom-0 z-30 border-t bg-white md:hidden" style={{ paddingBottom: 'env(safe-area-inset-bottom, 0px)' }}>
      <div className="mx-auto grid max-w-md grid-cols-5">
        {tabs.map(([id, label, icon, href]) => <a key={id} href={href} aria-current={here === id ? 'page' : undefined} className={cn(cls, here === id ? 'font-medium text-ink' : 'text-fg2')}><span className={pill(here === id)}><Icon name={icon} size={22} /></span>{label}</a>)}
        <Sheet open={more} onOpenChange={setMore}>
          <SheetTrigger className={cn(cls, !tabs.some(t => t[0] === here) ? 'font-medium text-ink' : 'text-fg2')}><span className={pill(!tabs.some(t => t[0] === here))}><Icon name="more_horiz" size={22} /></span>More</SheetTrigger>
          <SheetContent side="bottom" title="All sections" hideTitle><div className="px-5 pb-1 pt-3 text-[18px]">Go to</div><nav aria-label="All pages" className="max-h-[calc(80svh-2rem)] overflow-y-auto overscroll-contain px-3 pb-8"><NavRows page={page} onGo={() => setMore(false)} /></nav></SheetContent>
        </Sheet>
      </div>
    </nav>
  )
}

export function Toc({ dep }: { dep: string }) {
  const [items, set] = React.useState<{ id: string; t: string }[]>([])
  const [on, setOn] = React.useState('')
  React.useEffect(() => {
    let io: IntersectionObserver | undefined
    const read = () => {
      const els = [...document.querySelectorAll<HTMLElement>('main [data-toc]')]
      set(els.map(e => ({ id: e.id, t: e.dataset.toc! }))); setOn(els[0]?.id ?? '')
      io?.disconnect()
      io = new IntersectionObserver(es => es.forEach(e => e.isIntersecting && setOn(e.target.id)), { rootMargin: '-90px 0px -65% 0px' })
      els.forEach(e => io!.observe(e))
    }
    const t = setTimeout(read, 60), t2 = setTimeout(read, 900) // the second pass catches pages that load on demand
    return () => { clearTimeout(t); clearTimeout(t2); io?.disconnect() }
  }, [dep])
  if (items.length < 2) return <aside className="hidden w-48 shrink-0 xl:block" />
  return (
    <aside className="hidden w-48 shrink-0 xl:block">
      <nav aria-label="On this page" className="sticky top-24 text-[13px]">
        <div className="text-[11px] font-bold uppercase tracking-[.08em] text-fg2">On this page</div>
        <ul className="mt-3 grid list-none gap-0.5 border-l p-0">
          {items.map(i => <li key={i.id}><button onClick={() => { document.getElementById(i.id)?.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }); setOn(i.id) }} className={cn('-ml-px w-full border-l-2 border-transparent py-1 pl-3 text-left leading-[1.35]', on === i.id ? 'border-red font-medium text-red' : 'text-fg2 hover:text-ink')}>{i.t}</button></li>)}
        </ul>
      </nav>
    </aside>
  )
}

function Pager({ page }: { page: string }) {
  const i = ALL.findIndex(x => x.id === page)
  if (i < 0) return null
  const cell = (x: typeof ALL[number] | undefined, next: boolean) => x ? <a href={'#' + x.id} className={cn('group flex flex-1 items-center gap-3 rounded-lg border bg-white p-4 no-underline transition-colors hover:bg-cream', next && 'justify-end text-right')}>
    {!next && <Icon name="chevron_left" className="text-red" />}<span className="min-w-0"><span className="block text-[12px] text-fg2">{next ? 'Next' : 'Previous'}</span><span className="font-medium group-hover:text-red">{x.label}</span></span>{next && <Icon name="chevron_right" className="text-red" />}</a> : <span className="hidden flex-1 sm:block" />
  return <nav aria-label="Previous and next page" className="mt-16 flex flex-col gap-4 sm:flex-row">{cell(ALL[i - 1], false)}{cell(ALL[i + 1], true)}</nav>
}

const Footer = () => (
  <footer className="bg-[var(--black)] px-4 pb-28 pt-12 text-white sm:px-8 md:pb-12 lg:px-12">
    <div className="grid gap-8 lg:grid-cols-[1.4fr_1fr_1fr]">
      <div><div className="text-[22px] leading-[1.2]">The Beating Heart of <b className="font-bold">Food Innovation</b></div><p className="mt-3 max-w-[42ch] text-[14px] text-white/75">Terracotta is the design system of Eatable Adventures, adapted from the 2026 Brandbook.</p></div>
      {[['Repository', [['Source on GitHub', REPO], ['Report an issue', REPO + '/issues'], ['DESIGN.md', REPO + '/blob/main/DESIGN.md']]], ['On this site', [['Colour', '#foundations-color'], ['Chart types', '#data-charts'], ['Element finder', '#slides-elements']]]].map(([h, ls]) => (
        <div key={h as string}><div className="text-[13px] font-medium">{h as string}</div><ul className="m-0 mt-3 grid list-none gap-2 p-0 text-[14px]">{(ls as string[][]).map(([l, u]) => <li key={u}><a href={u} className="text-white/75 no-underline hover:text-white hover:underline">{l}</a></li>)}</ul></div>
      ))}
    </div>
  </footer>
)

export function Shell({ page, children, wide }: { page: string; children: React.ReactNode; wide?: boolean }) {
  return (
    <>
      <a href="#content" onClick={e => { e.preventDefault(); document.getElementById('content')?.focus() }} className="fixed left-3 top-3 z-50 -translate-y-20 rounded-pill bg-red px-4 py-2 text-white focus:translate-y-0">Skip to content</a>
      <header className="sticky top-0 z-30 flex h-16 items-center gap-3 border-b bg-white px-4 sm:px-5">
        <a href="#home" className="flex items-center gap-3 text-ink no-underline"><AppMark /><span className="leading-tight"><span className="block text-[16px] font-medium">Terracotta</span><span className="block text-[12px] text-fg2">Eatable Adventures</span></span></a>
        <div className="ml-auto flex items-center gap-2"><Search /><a href={REPO} className="hidden h-10 items-center gap-1.5 rounded-pill px-3 text-[14px] font-medium text-fg2 no-underline hover:bg-cream hover:text-ink sm:flex">GitHub<Icon name="north_east" size={16} /></a></div>
      </header>
      <div className="md:grid md:grid-cols-[224px_minmax(0,1fr)]">
        <nav aria-label="Main" className="sticky top-16 hidden h-[calc(100dvh-64px)] self-start overflow-y-auto border-r bg-white p-3 md:block"><NavRows page={page} /></nav>
        <div className="min-w-0">
          <main id="content" tabIndex={-1} key={page} data-page className="min-h-[70vh] !outline-none">{children}
            {!wide && page !== 'home' && <div className="px-4 pb-16 sm:px-8 lg:px-12"><Pager page={page} /></div>}
          </main>
          <Footer />
        </div>
      </div>
      <TabBar page={page} />
    </>
  )
}
export function Body({ children, dep }: { children: React.ReactNode; dep: string }) {
  return <div className="flex gap-12 px-4 pt-10 sm:px-8 lg:px-12"><div className="min-w-0 max-w-[860px] flex-1 [&>*+*:not(section)]:mt-10">{children}</div><Toc dep={dep} /></div>
}
