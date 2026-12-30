import * as React from 'react'
import { ALL } from './nav'
import { TooltipProvider } from './components/ui/overlay'
import { Toaster } from './components/ui/feedback'
import { About, ClaudePage, Designing, Developing, Home } from './pages/start'
import { Templates } from './pages/templates'
import * as F from './pages/foundations'
import { Feedback, Forms, Navigation } from './pages/patterns'
import { ComponentPage, parseComponent } from './pages/component'
import { DeckAnatomy, Elements, SlideGrids } from './pages/slides'
import { ChartTypes, ColourRule } from './pages/data'
const Maps = React.lazy(() => import('./pages/maps').then(m => ({ default: m.Maps })))

const PAGES: Record<string, React.ComponentType> = {
  home: Home, 'start-about': About, 'start-designing': Designing, 'start-developing': Developing, 'start-templates': Templates, 'start-claude': ClaudePage,
  'foundations-color': F.Colour, 'foundations-typography': F.Typography, 'foundations-spacing': F.Spacing, 'foundations-shape': F.Shape, 'foundations-light': F.Light,
  'foundations-motion': F.Motion, 'foundations-icons': F.Icons, 'foundations-logo': F.Logo, 'foundations-voice': F.Voice, 'foundations-accessibility': F.Accessibility,
  'patterns-navigation': Navigation, 'patterns-forms': Forms, 'patterns-feedback': Feedback,
  'data-colour': ColourRule, 'data-charts': ChartTypes, 'data-maps': Maps,
  'slides-overview': DeckAnatomy, 'slides-grids': SlideGrids, 'slides-elements': Elements,
}
const read = () => location.hash.slice(1) || 'home'
export default function App() {
  const [hash, set] = React.useState(read)
  React.useEffect(() => { const h = () => set(read()); addEventListener('hashchange', h); return () => removeEventListener('hashchange', h) }, [])
  const comp = hash.startsWith('components-') ? parseComponent(hash) : null
  const page = comp ? 'components-' + comp.id : hash
  const first = React.useRef(true)
  React.useEffect(() => {
    const p = ALL.find(x => x.id === page)
    document.title = p ? `${p.label} · Terracotta` : 'Terracotta design system'
    if (first.current) { first.current = false; return }
    scrollTo({ top: 0, behavior: 'instant' }); document.getElementById('content')?.focus({ preventScroll: true })
  }, [page])
  const P = PAGES[hash] ?? Home
  return <TooltipProvider delayDuration={200}>{comp ? <ComponentPage key={comp.id} {...comp} /> : <React.Suspense fallback={<div className="min-h-screen" />}><P /></React.Suspense>}<Toaster /></TooltipProvider>
}
