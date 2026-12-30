import * as React from 'react'
import * as d3 from 'd3'
import 'd3-transition' // adds .transition() and .interrupt(): the d3 package alone is tree-shaken
import { Icon } from '@/components/icon'

export type G = d3.Selection<SVGGElement, unknown, null, undefined>
/** g: the drawing area, w and h: its size, t(ms): a duration that is 0 when the reader asks for less motion. */
export type Draw = (g: G, w: number, h: number, t: (ms: number) => number) => void
export const C = { focus: 'var(--chart-1)', neutral: 'var(--chart-neutral)', ref: 'var(--chart-reference)', ink: 'var(--fg1)', text: 'var(--fg2)', line: 'var(--border-1)', ramp: ['var(--ramp-1)', 'var(--ramp-2)', 'var(--ramp-3)', 'var(--ramp-4)', 'var(--ramp-5)'] }
export const ease = d3.easeCubicOut
const still = () => matchMedia('(prefers-reduced-motion: reduce)').matches

export function text(g: d3.Selection<any, any, any, any>, x: number, y: number, s: string, o: { a?: string; w?: number; f?: string; z?: number } = {}) {
  return g.append('text').attr('x', x).attr('y', y).attr('text-anchor', o.a ?? 'start').attr('font-size', o.z ?? 13).attr('font-weight', o.w ?? 400).attr('fill', o.f ?? C.text).text(s)
}
/** Counts a label up to its value. */
export function count(sel: d3.Selection<any, any, any, any>, to: number, ms: number, fmt: (n: number) => string) {
  if (!ms) { sel.text(fmt(to)); return }
  sel.transition().duration(ms).ease(ease).tween('text', function () { const i = d3.interpolateNumber(0, to); return p => { (this as SVGTextElement).textContent = fmt(i(p)) } })
}
export const fadeIn = (s: d3.Selection<any, any, any, any>, delay: number, ms: number) => ms ? s.attr('opacity', 0).transition().delay(delay).duration(ms).attr('opacity', 1) : s
export function drawLine(p: d3.Selection<any, any, any, any>, ms: number, delay = 0) {
  if (!ms) return
  const L = (p.node() as SVGPathElement).getTotalLength()
  p.attr('stroke-dasharray', `${L} ${L}`).attr('stroke-dashoffset', L).transition().delay(delay).duration(ms).ease(d3.easeCubicInOut).attr('stroke-dashoffset', 0).on('end', () => p.attr('stroke-dasharray', null))
}

export function Chart({ draw, h = 280, label, m = [12, 12, 28, 12], replay = true }: { draw: Draw; h?: number; label: string; m?: [number, number, number, number]; replay?: boolean }) {
  const box = React.useRef<HTMLDivElement>(null), svg = React.useRef<SVGSVGElement>(null)
  const run = React.useRef<(animate: boolean) => void>(() => {})
  React.useEffect(() => {
    const el = box.current!
    let width = 0, seen = false
    run.current = animate => {
      const s = d3.select(svg.current!); s.selectAll('*').interrupt(); s.selectAll('*').remove()
      const W = el.clientWidth; if (!W) return
      s.attr('viewBox', `0 0 ${W} ${h}`).attr('height', h)
      const g = s.append('g').attr('transform', `translate(${m[3]},${m[0]})`) as unknown as G
      draw(g, W - m[1] - m[3], h - m[0] - m[2], ms => (animate && !still() ? ms : 0))
    }
    const ro = new ResizeObserver(() => { if (el.clientWidth !== width) { width = el.clientWidth; run.current(false) } })
    const io = new IntersectionObserver(e => { if (e[0].isIntersecting && !seen) { seen = true; run.current(true); io.disconnect() } }, { threshold: .35 })
    ro.observe(el); io.observe(el)
    return () => { ro.disconnect(); io.disconnect() }
  }, [draw, h])
  return (
    <div className="relative w-full min-w-0">
      <div ref={box}><svg ref={svg} role="img" aria-label={label} width="100%" className="block overflow-visible font-sans" /></div>
      {replay && <button aria-label="Play the animation again" title="Play again" onClick={() => run.current(true)} className="absolute -right-1 -top-11 grid size-9 place-items-center rounded-full text-fg2 hover:bg-cream hover:text-red"><Icon name="replay" size={18} /></button>}
    </div>
  )
}
