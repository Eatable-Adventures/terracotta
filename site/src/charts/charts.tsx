import * as d3 from 'd3'
import { sankey, sankeyLinkHorizontal } from 'd3-sankey'
import { C, count, drawLine, ease, fadeIn, text, type Draw, type G } from './base'

const roundTop = (x: number, y: number, w: number, h: number, r = 6) => { const k = Math.min(r, h, w / 2); return `M${x},${y + h}V${y + k}Q${x},${y} ${x + k},${y}H${x + w - k}Q${x + w},${y} ${x + w},${y + k}V${y + h}Z` }
const axis = (g: G, w: number, y: number) => g.append('line').attr('x2', w).attr('y1', y).attr('y2', y).attr('stroke', C.ink)
const guide = (g: G, x1: number, x2: number, y: number) => g.append('line').attr('x1', x1).attr('x2', x2).attr('y1', y).attr('y2', y).attr('stroke', C.line).attr('stroke-dasharray', '3 4')

export const kpi: Draw = (g, w, _h, t) => {
  const data = [18, 20, 22, 24, 27, 31]
  count(text(g, 0, 66, '31%', { z: 64, w: 500, f: C.ink }), 31, t(900), n => Math.round(n) + '%')
  text(g, 2, 100, 'Share of the category', { z: 14 })
  const pill = g.append('g').attr('transform', 'translate(0,122)')
  pill.append('rect').attr('width', 104).attr('height', 28).attr('rx', 14).attr('fill', '#E3EEE7')
  text(pill, 52, 19, '▲ 4 points', { a: 'middle', w: 500, f: '#246239' })
  const x0 = Math.max(w * .5, 170), x = d3.scaleLinear([0, 5], [x0, w - 40]), y = d3.scaleLinear([16, 32], [150, 30])
  const p = g.append('path').attr('d', d3.line<number>((_, i) => x(i), y)(data)).attr('fill', 'none').attr('stroke', C.neutral).attr('stroke-width', 3).attr('stroke-linecap', 'round')
  drawLine(p, t(900))
  fadeIn(g.append('circle').attr('cx', x(5)).attr('cy', y(31)).attr('r', 6).attr('fill', C.focus), t(800), t(200))
  text(g, x0, 182, '2021', {}); text(g, w - 40, 182, '2026', { a: 'middle' })
}
export const bar: Draw = (g, w, h, t) => {
  const d = [['2022', 42], ['2023', 51], ['2024', 58], ['2025', 66], ['2026', 81]] as [string, number][]
  const x = d3.scaleBand(d.map(r => r[0]), [0, w]).padding(.34), y = d3.scaleLinear([0, 90], [h, 0])
  d.forEach(([k, v], i) => {
    const b = g.append('path').attr('fill', i === 4 ? C.focus : C.neutral), full = roundTop(x(k)!, y(v), x.bandwidth(), h - y(v))
    if (t(1)) b.transition().delay(i * 80).duration(700).ease(ease).attrTween('d', () => p => roundTop(x(k)!, h - (h - y(v)) * p, x.bandwidth(), (h - y(v)) * p)); else b.attr('d', full)
    const l = text(g, x(k)! + x.bandwidth() / 2, y(v) - 9, String(v), { a: 'middle', w: i === 4 ? 700 : 500, f: i === 4 ? C.focus : C.ink, z: 14 }); count(l, v, t(700 + i * 80), n => String(Math.round(n))); fadeIn(l, i * 80, t(300))
    text(g, x(k)! + x.bandwidth() / 2, h + 20, k, { a: 'middle' })
  })
  axis(g, w, h)
}
export const hbar: Draw = (g, w, h, t) => {
  const d = [['Dairy alternatives', 34], ['Functional drinks', 27], ['Upcycled ingredients', 19], ['Precision fermentation', 14], ['Smart packaging', 8]] as [string, number][]
  const L = Math.min(158, w * .46), y = d3.scaleBand(d.map(r => r[0]), [0, h]).padding(.38), x = d3.scaleLinear([0, 34], [0, w - L - 34])
  d.forEach(([k, v], i) => {
    const c = y(k)! + y.bandwidth() / 2 + 5
    text(g, L - 12, c, k, { a: 'end', w: i === 0 ? 500 : 400, f: i === 0 ? C.ink : C.text })
    g.append('rect').attr('x', L).attr('y', y(k)!).attr('height', y.bandwidth()).attr('rx', 5).attr('fill', i === 0 ? C.focus : C.neutral).attr('width', t(1) ? 0 : x(v)).transition().delay(t(1) ? i * 80 : 0).duration(t(700)).ease(ease).attr('width', x(v))
    count(text(g, L + x(v) + 8, c, String(v), { w: i === 0 ? 700 : 500, f: i === 0 ? C.focus : C.ink }), v, t(800), n => String(Math.round(n)))
  })
}
export const line: Draw = (g, w, h, t) => {
  const yrs = [2020, 2021, 2022, 2023, 2024, 2025, 2026], R = 92
  const s = [['Category leader', [20, 22, 23, 25, 26, 27, 28], C.neutral, -4], ['Own label', [8, 9, 11, 12, 13, 15, 16], C.neutral, 4], ['Our brand', [12, 13, 15, 18, 22, 27, 31], C.focus, 4]] as [string, number[], string, number][]
  const x = d3.scalePoint(yrs, [0, w - R]), y = d3.scaleLinear([0, 34], [h, 0])
  ;[10, 20, 30].forEach(v => { guide(g, 0, w - R, y(v)) })
  s.forEach(([n, d, c, dy], i) => {
    const f = c === C.focus
    drawLine(g.append('path').attr('d', d3.line<number>((_, j) => x(yrs[j])!, y).curve(d3.curveMonotoneX)(d)).attr('fill', 'none').attr('stroke', c).attr('stroke-width', f ? 3.5 : 2.5).attr('stroke-linecap', 'round'), t(1000), i * 120)
    const e = g.append('g'); e.append('circle').attr('cx', w - R).attr('cy', y(d[6])).attr('r', f ? 5 : 4).attr('fill', c)
    text(e, w - R + 10, y(d[6]) + dy, n === 'Category leader' ? 'Leader 28%' : `${n} ${d[6]}%`.replace('Our brand', 'Us'), { w: f ? 700 : 400, f: f ? C.focus : C.text }); fadeIn(e, 900 + i * 120, t(250))
  })
  ;[10, 20, 30].forEach(v => text(g, 0, y(v) - 5, v + '%', { z: 12 }).attr('stroke', '#fff').attr('stroke-width', 4).attr('paint-order', 'stroke'))
  yrs.forEach((k, i) => (i % 2 === 0 || w > 460) && text(g, x(k)!, h + 20, String(k), { a: i ? 'middle' : 'start' }))
  axis(g, w - R, h)
}
export const area: Draw = (g, w, h, t) => {
  const yrs = [2021, 2022, 2023, 2024, 2025, 2026], keys = ['Retail', 'Food service', 'Online'], R = 88
  const rows = [[22, 9, 3], [25, 11, 5], [27, 13, 9], [29, 15, 14], [30, 17, 21], [31, 19, 30]].map((r, i) => ({ y: yrs[i], ...Object.fromEntries(keys.map((k, j) => [k, r[j]])) })) as Record<string, number>[]
  const x = d3.scalePoint(yrs, [0, w - R]), y = d3.scaleLinear([0, 84], [h, 0]), col = [C.ramp[0], C.ramp[2], C.ramp[4]]
  const st = d3.stack<Record<string, number>>().keys(keys)(rows)
  const clip = 'a' + Math.random().toString(36).slice(2)
  g.append('clipPath').attr('id', clip).append('rect').attr('y', -10).attr('height', h + 10).attr('width', t(1) ? 0 : w).transition().duration(t(1100)).ease(d3.easeCubicInOut).attr('width', w - R)
  const a = d3.area<d3.SeriesPoint<Record<string, number>>>().x(d => x(d.data.y)!).y0(d => y(d[0])).y1(d => y(d[1])).curve(d3.curveMonotoneX)
  st.forEach((s, i) => { g.append('path').attr('clip-path', `url(#${clip})`).attr('d', a(s)).attr('fill', col[i]).attr('stroke', '#fff').attr('stroke-width', 1.5)
    const e = s[5]; fadeIn(text(g, w - R + 10, y((e[0] + e[1]) / 2) + 4, keys[i], { w: 500, f: C.ink }), 900, t(250)); fadeIn(text(g, w - R + 10, y((e[0] + e[1]) / 2) + 20, `${rows[5][keys[i]]} M€`), 900, t(250)) })
  yrs.forEach((k, i) => (i % 2 === 1 || w > 460) && text(g, x(k)!, h + 20, String(k), { a: i ? 'middle' : 'start' })); axis(g, w - R, h)
}
export const donut: Draw = (g, w, h, t) => {
  const d = [['Ingredients', 38], ['Agritech', 27], ['Foodtech', 21], ['Circularity', 14]] as [string, number][], r = Math.min(h / 2, w * .27)
  const arc = d3.arc<d3.PieArcDatum<[string, number]>>().innerRadius(r * .64).outerRadius(r).cornerRadius(3), o = g.append('g').attr('transform', `translate(${r},${h / 2})`)
  d3.pie<[string, number]>().sort(null).padAngle(.018).value(k => k[1])(d).forEach((a, i) => {
    const p = o.append('path').attr('fill', C.ramp[i]); if (t(1)) p.transition().duration(1000).ease(d3.easeCubicInOut).attrTween('d', () => k => arc({ ...a, startAngle: a.startAngle * k, endAngle: a.endAngle * k })!); else p.attr('d', arc(a))
    const y = h / 2 - 54 + i * 36, X = r * 2 + Math.min(40, w * .07); g.append('circle').attr('cx', X).attr('cy', y - 4).attr('r', 6).attr('fill', C.ramp[i])
    text(g, X + 14, y, `${d[i][1]}%`, { w: 700, f: C.ink, z: 15 }); text(g, X + 54, y, d[i][0], { z: 14 })
  })
  count(text(o, 0, 6, '112', { a: 'middle', z: 34, w: 500, f: C.ink }), 112, t(1000), n => String(Math.round(n))); text(o, 0, 26, 'startups', { a: 'middle' })
}
export const stacked: Draw = (g, w, h, t) => {
  const rows = [['Spain', [52, 28, 12, 8]], ['Portugal', [48, 30, 9, 13]], ['Italy', [45, 25, 14, 16]], ['France', [41, 22, 21, 16]]] as [string, number[]][], keys = ['Supermarket', 'Discount', 'Online', 'Other'], col = [C.neutral, C.focus, '#EDE9E2', '#F6F3EE'], L = 68
  const y = d3.scaleBand(rows.map(r => r[0]), [34, h]).padding(.32), x = d3.scaleLinear([0, 100], [L, w])
  let lx = L; keys.forEach((k, i) => { g.append('rect').attr('x', lx).attr('y', 2).attr('width', 12).attr('height', 12).attr('rx', 3).attr('fill', col[i]).attr('stroke', i > 1 ? '#DCD6CC' : 'none'); const n = text(g, lx + 17, 12, w < 380 && i === 0 ? 'Super' : k, { z: 12, w: i === 1 ? 700 : 400 }); lx += 17 + (n.node() as SVGTextElement).getComputedTextLength() + 13 })
  rows.forEach(([k, v], j) => { text(g, L - 10, y(k)! + y.bandwidth() / 2 + 5, k, { a: 'end' }); let c = 0
    v.forEach((n, i) => { const x0 = x(c); c += n; g.append('rect').attr('y', y(k)!).attr('height', y.bandwidth()).attr('fill', col[i]).attr('x', t(1) ? L : x0).attr('width', t(1) ? 0 : x(c) - x0 - 2).transition().delay(t(1) ? j * 90 : 0).duration(t(800)).ease(ease).attr('x', x0).attr('width', x(c) - x0 - 2)
      if (x(c) - x0 > 24) fadeIn(text(g, (x0 + x(c)) / 2 - 1, y(k)! + y.bandwidth() / 2 + 5, String(n), { a: 'middle', w: i === 1 ? 700 : 400, f: i === 1 ? '#fff' : C.ink }), 600 + j * 90, t(250)) }) })
}
/** Canonical stacked discs: charts/funnel.md. Steps are fixed, never proportional to the value. */
export const funnel: Draw = (g, w, h, t) => {
  const d = [['Universe', 'Companies screened', 240], ['Contacted', '75% of the universe', 180], ['Interviewed', '30% of contacted', 54], ['Shortlisted', '22% of interviewed', 12], ['Pilot', '25% of shortlisted', 3]] as [string, string, number][]
  const rim = ['#5A0C10', '#80171A', '#9C231F', '#C23F3B', '#DC8581'], LW = 136, badge = w > 420 ? 40 : 0, max = Math.min(340, w - LW - badge - 24), step = Math.min(44, (max - 92) / 4), pitch = h / 5, H = pitch - 9, ry = 7, cx = badge + max / 2
  d.forEach(([n, s, v], i) => {
    const y = i * pitch, wt = max - step * i, wb = wt * .93, yb = y + H - ry, e = g.append('g')
    e.append('path').attr('d', `M${cx - wt / 2},${y + ry}L${cx - wb / 2},${yb}A${wb / 2},${ry} 0 0 0 ${cx + wb / 2},${yb}L${cx + wt / 2},${y + ry}Z`).attr('fill', C.ramp[i])
    e.append('ellipse').attr('cx', cx).attr('cy', y + ry).attr('rx', wt / 2).attr('ry', ry).attr('fill', rim[i])
    count(text(e, cx, y + H / 2 + 11, String(v), { a: 'middle', z: 21, w: 700, f: i === 4 ? '#5A0C10' : '#fff' }), v, t(700 + i * 120), k => String(Math.round(k)))
    const c = y + H / 2 + 3
    if (badge) { e.append('rect').attr('y', c - 12).attr('width', 24).attr('height', 24).attr('fill', C.ramp[i]); text(e, 12, c + 5, String(i + 1), { a: 'middle', w: 700, f: i === 4 ? '#5A0C10' : '#fff' }) }
    e.append('line').attr('x1', cx + wt / 2 + 4).attr('x2', w - LW - 6).attr('y1', c).attr('y2', c).attr('stroke', '#D9D4CE').attr('stroke-dasharray', '1 4').attr('stroke-width', 2).attr('stroke-linecap', 'round')
    text(e, w - LW, c - 2, n, { w: i === 4 ? 700 : 600, f: C.ink, z: 14 }); text(e, w - LW, c + 15, s, { z: 12 })
    if (t(1)) e.attr('opacity', 0).attr('transform', 'translate(0,-14)').transition().delay(i * 130).duration(420).ease(ease).attr('opacity', 1).attr('transform', 'translate(0,0)')
  })
}
export const progress: Draw = (g, w, h, t) => {
  const d = [['Pilots signed', 18, 24, 30], ['Startups screened', 210, 200, 260], ['Partners active', 9, 14, 20]] as [string, number, number, number][], row = h / 3
  d.forEach(([k, v, goal, max], i) => { const y = i * row + 18, x = d3.scaleLinear([0, max], [0, w]), ok = v >= goal
    text(g, 0, y - 4, k, { w: 500, f: C.ink, z: 14 }); text(g, w, y - 4, `${v} of ${goal}`, { a: 'end' })
    g.append('rect').attr('y', y + 6).attr('width', w).attr('height', 16).attr('rx', 8).attr('fill', '#F3F3F3')
    g.append('rect').attr('y', y + 6).attr('height', 16).attr('rx', 8).attr('fill', i === 2 ? C.focus : C.neutral).attr('width', t(1) ? 0 : x(v)).transition().delay(t(1) ? i * 120 : 0).duration(t(900)).ease(ease).attr('width', x(v))
    g.append('rect').attr('x', x(goal) - 1).attr('y', y + 1).attr('width', 2.5).attr('height', 26).attr('fill', C.ink); text(g, x(goal), y + 41, ok ? 'Target reached' : 'Target', { a: x(goal) > w - 50 ? 'end' : 'middle', z: 12 }) })
}
export const heatmap: Draw = (g, w, h, t) => {
  const cols = ['Taste', 'Price', 'Health', 'Planet', 'Ease'], rows = ['Under 25', '25 to 39', '40 to 54', '55 or more'], v = [[62, 71, 38, 55, 66], [70, 58, 61, 49, 72], [76, 64, 69, 31, 54], [81, 60, 84, 28, 40]], L = 76
  const x = d3.scaleBand(cols, [L, w]).padding(.05), y = d3.scaleBand(rows, [26, h]).padding(.07), c = d3.scaleQuantize([25, 85], ['#F6EFEA', '#F3D5D1', '#EFA39F', '#DE5A55', '#BC2D29'])
  cols.forEach(k => text(g, x(k)! + x.bandwidth() / 2, 14, k, { a: 'middle' }))
  rows.forEach((r, j) => { text(g, L - 10, y(r)! + y.bandwidth() / 2 + 5, r, { a: 'end' }); cols.forEach((k, i) => { const e = g.append('g'); e.append('rect').attr('x', x(k)!).attr('y', y(r)!).attr('width', x.bandwidth()).attr('height', y.bandwidth()).attr('rx', 6).attr('fill', c(v[j][i])); text(e, x(k)! + x.bandwidth() / 2, y(r)! + y.bandwidth() / 2 + 5, String(v[j][i]), { a: 'middle', w: 500, f: v[j][i] >= 73 ? '#fff' : C.ink, z: 14 }); fadeIn(e, (i + j) * 60, t(350)) }) })
}
export const sunburst: Draw = (g, w, h, t) => {
  const data = { name: 'All', children: [{ name: 'Ingredients', children: [['Proteins', 18], ['Fibres', 11], ['Sweeteners', 9]] }, { name: 'Agritech', children: [['Sensors', 14], ['Inputs', 13]] }, { name: 'Foodtech', children: [['Ferments', 12], ['Processing', 9]] }] }
  type N = { name?: string; children?: any; value?: number } | [string, number]
  const root = d3.partition<N>().size([2 * Math.PI, 3])(d3.hierarchy<N>(data as N, d => (Array.isArray(d) ? undefined : d.children)).sum(d => (Array.isArray(d) ? d[1] : 0)))
  const R = Math.min(h / 2, w / 2), r = d3.scaleLinear([1, 3], [R * .26, R]), a = d3.arc<any>().startAngle(d => d.x0).endAngle(d => d.x1).padAngle(.012).innerRadius(d => r(d.y0)).outerRadius(d => r(d.y1) - 2).cornerRadius(2), o = g.append('g').attr('transform', `translate(${w / 2},${h / 2})`)
  const base = ['#7A1217', '#BC2D29', '#DE5A55'], soft = ['#B98386', '#DFA3A1', '#F1C2BF']
  root.descendants().filter(d => d.depth).forEach(d => { const top = d.depth === 1 ? d : d.parent!, i = root.children!.indexOf(top), n = Array.isArray(d.data) ? d.data[0] : d.data.name!, p = o.append('path').attr('fill', d.depth === 1 ? base[i] : soft[i])
    if (t(1)) p.transition().delay((d.depth - 1) * 350).duration(800).ease(ease).attrTween('d', () => k => a({ ...d, x0: d.x0, x1: d.x0 + (d.x1 - d.x0) * k, y0: d.y0, y1: d.y1 })!); else p.attr('d', a(d))
    const [X, Y] = a.centroid(d); const e = o.append('g'); text(e, X, Y, n, { a: 'middle', z: 11.5, w: 500, f: d.depth === 1 ? '#fff' : C.ink }); text(e, X, Y + 14, String(d.value), { a: 'middle', z: 12, f: d.depth === 1 ? '#fff' : C.ink }); fadeIn(e, 900, t(250)) })
  text(o, 0, 3, String(root.value), { a: 'middle', z: 22, w: 500, f: C.ink }); text(o, 0, 18, 'startups', { a: 'middle', z: 12 })
}
export const gantt: Draw = (g, w, h, t) => {
  const d = [['Discovery', 0, 5, 1], ['Scouting', 3, 10, 1], ['Validation', 9, 17, 2], ['Pilot', 15, 24, 0], ['Decision', 23, 26, 0]] as [string, number, number, number][], L = 74, mo = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun']
  const x = d3.scaleLinear([0, 26], [L, w]), y = d3.scaleBand(d.map(r => r[0]), [28, h]).padding(.36)
  mo.forEach((m, i) => { const X = x(i * 26 / 6); g.append('line').attr('x1', X).attr('x2', X).attr('y1', 22).attr('y2', h).attr('stroke', C.line); text(g, X + 4, 13, m, { z: 12 }) })
  d.forEach(([k, a, b, s], i) => { text(g, 0, y(k)! + y.bandwidth() / 2 + 5, k, { w: s === 2 ? 700 : 400, f: s === 2 ? C.focus : C.text }); g.append('rect').attr('x', x(a)).attr('y', y(k)!).attr('height', y.bandwidth()).attr('rx', 6).attr('fill', s === 2 ? C.focus : s ? C.ref : '#EDE9E2').attr('stroke', s ? 'none' : '#DCD6CC').attr('width', t(1) ? 0 : x(b) - x(a)).transition().delay(t(1) ? i * 110 : 0).duration(t(600)).ease(ease).attr('width', x(b) - x(a)) })
  const n = g.append('g'); n.append('line').attr('x1', x(13)).attr('x2', x(13)).attr('y1', 22).attr('y2', h + 6).attr('stroke', C.ink).attr('stroke-width', 1.5); text(n, x(13), h + 21, 'Today', { a: 'middle', w: 700, f: C.ink }); fadeIn(n, 700, t(250))
}
export const radar: Draw = (g, w, h, t) => {
  const k = ['Technology', 'Team', 'Market', 'Traction', 'Fit', 'Capital'], us = [4.4, 4, 3.2, 2.4, 4.6, 2.8], av = [3, 3.2, 3.4, 3.1, 2.8, 3.3], R = Math.min(h / 2 - 22, w / 2 - 74), o = g.append('g').attr('transform', `translate(${w / 2},${h / 2})`)
  const p = (v: number, i: number, m = 1): [number, number] => { const a = i / 6 * 2 * Math.PI - Math.PI / 2; return [Math.cos(a) * R * v / 5 * m, Math.sin(a) * R * v / 5 * m] }, path = (v: number[], m = 1) => 'M' + v.map((x, i) => p(x, i, m)).join('L') + 'Z'
  ;[1, 2, 3, 4, 5].forEach(l => o.append('path').attr('d', path(Array(6).fill(l))).attr('fill', 'none').attr('stroke', C.line))
  k.forEach((n, i) => { const [x, y] = p(5, i); o.append('line').attr('x2', x).attr('y2', y).attr('stroke', C.line); const [X, Y] = p(5.6, i); text(o, X, Y + 4, n, { a: Math.abs(X) < 5 ? 'middle' : X > 0 ? 'start' : 'end' }) })
  ;([[av, C.ref, .1], [us, C.focus, .16]] as [number[], string, number][]).forEach(([v, c, op], j) => { const s = o.append('path').attr('fill', c).attr('fill-opacity', op).attr('stroke', c).attr('stroke-width', j ? 3 : 2).attr('stroke-linejoin', 'round').attr('d', path(v, t(1) ? .02 : 1)); s.transition().delay(t(1) ? j * 250 : 0).duration(t(800)).ease(ease).attr('d', path(v)) })
  text(g, 0, 8, 'Candidate', { w: 700, f: C.focus }); text(g, 0, 26, 'Average', { w: 500 })
}
export const scatter: Draw = (g, w, h, t) => {
  const d = [['Fibre A', 2.1, 3.2, 8], ['Yeast B', 3.4, 2.4, 12], ['Enzyme C', 4.2, 4.3, 20], ['Protein D', 1.6, 1.8, 6], ['Lipid E', 2.9, 3.9, 10], ['Starch F', 3.8, 1.5, 14], ['Culture G', 1.2, 4.1, 5]] as [string, number, number, number][]
  const x = d3.scaleLinear([.6, 5], [0, w]), y = d3.scaleLinear([.8, 5], [h, 0]), r = d3.scaleSqrt([0, 20], [0, 24])
  g.append('line').attr('x1', w / 2).attr('x2', w / 2).attr('y2', h).attr('stroke', C.line).attr('stroke-dasharray', '3 4'); guide(g, 0, w, h / 2)
  d.forEach(([n, a, b, z], i) => { const f = n === 'Enzyme C', e = g.append('g'); e.append('circle').attr('cx', x(a)).attr('cy', y(b)).attr('fill', f ? C.focus : C.neutral).attr('stroke', '#fff').attr('stroke-width', 1.5).attr('r', t(1) ? 0 : r(z)).transition().delay(t(1) ? i * 70 : 0).duration(t(600)).ease(ease).attr('r', r(z)); fadeIn(text(e, x(a), y(b) - r(z) - 6, n, { a: 'middle', w: f ? 700 : 400, f: f ? C.focus : C.text, z: 12 }), 500 + i * 70, t(250)) })
  axis(g, w, h); text(g, w, h + 20, 'Technical maturity', { a: 'end' }); text(g, 0, -2, 'Fit with the line', {})
}
export const waterfall: Draw = (g, w, h, t) => {
  const d = [['Today', 18, 0], ['Sweetener', -3.5, 1], ['Fibre', -1.5, 1], ['Enzyme', -1, 1], ['Taste', .5, 1], ['Target', 12.5, 0]] as [string, number, number][], x = d3.scaleBand(d.map(r => r[0]), [0, w]).padding(.24), y = d3.scaleLinear([0, 20], [h, 0]); let run = 0
  d.forEach(([k, v, delta], i) => { const a = delta ? run : 0, b = delta ? run + v : v; run = b; const top = y(Math.max(a, b)), H = Math.abs(y(a) - y(b)), down = v < 0
    const s = g.append('rect').attr('x', x(k)!).attr('width', x.bandwidth()).attr('rx', 4).attr('fill', !delta ? (i ? C.focus : C.ref) : down ? C.ramp[4] : C.neutral)
    if (t(1)) s.attr('y', down ? top : top + H).attr('height', 0).transition().delay(i * 160).duration(420).ease(ease).attr('y', top).attr('height', H); else s.attr('y', top).attr('height', H)
    if (i < 5) fadeIn(g.append('line').attr('x1', x(k)! + x.bandwidth()).attr('x2', x(d[i + 1][0])!).attr('y1', y(b)).attr('y2', y(b)).attr('stroke', C.ref).attr('stroke-dasharray', '2 3'), i * 160 + 300, t(200))
    fadeIn(text(g, x(k)! + x.bandwidth() / 2, top - 8, `${delta && v > 0 ? '+' : ''}${v}`.replace('-', '−'), { a: 'middle', w: i === 5 ? 700 : 500, f: i === 5 ? C.focus : C.ink, z: 14 }), i * 160 + 200, t(250)); text(g, x(k)! + x.bandwidth() / 2, h + 20, k, { a: 'middle', z: w < 420 ? 11 : 13 }) }); axis(g, w, h)
}
export const treemap: Draw = (g, w, h, t) => {
  const d = [['Dairy', 32], ['Bakery', 21], ['Drinks', 17], ['Snacks', 12], ['Meals', 9], ['Sauces', 5], ['Other', 4]] as [string, number][]
  const root = d3.treemap<any>().size([w, h]).paddingInner(4).tile(d3.treemapSquarify.ratio(1.2))(d3.hierarchy<any>({ children: d }, n => n.children).sum(n => (Array.isArray(n) ? n[1] : 0)))
  root.leaves().forEach((l, i) => { const f = i === 0, e = g.append('g').attr('transform', `translate(${l.x0},${l.y0})`); e.append('rect').attr('width', l.x1 - l.x0).attr('height', l.y1 - l.y0).attr('rx', 6).attr('fill', f ? C.focus : i < 4 ? C.neutral : '#EDE9E2'); if (l.x1 - l.x0 > 44) { text(e, 12, 24, l.data[0], { w: 500, f: f ? '#fff' : C.ink, z: 13 }); if (l.y1 - l.y0 > 46) text(e, 12, f ? 54 : 44, l.data[1] + '%', { z: f ? 28 : 16, w: 500, f: f ? '#fff' : C.ink }) } fadeIn(e, i * 90, t(400)) })
}
export const sankeyChart: Draw = (g, w, h, t) => {
  const nodes = ['Whey', 'Bran', 'Pulp', 'Protein', 'Fibre', 'Feed'].map(name => ({ name })), links = [[0, 3, 34], [0, 5, 8], [1, 4, 22], [1, 5, 10], [2, 4, 12], [2, 5, 16]].map(([source, target, value]) => ({ source, target, value })), P = 72
  const s = sankey<{ name: string }, {}>().nodeWidth(12).nodePadding(20).extent([[P, 6], [w - P, h - 2]])({ nodes: nodes.map(n => ({ ...n })), links }), mx = s.links.reduce((a, b) => (a.value > b.value ? a : b))
  s.links.forEach((l, i) => drawLine(g.append('path').attr('d', sankeyLinkHorizontal()(l as any)).attr('fill', 'none').attr('stroke', l === mx ? C.focus : C.neutral).attr('stroke-opacity', l === mx ? .75 : .6).attr('stroke-width', l.width!), t(900), i * 60))
  s.nodes.forEach(n => { const L = n.x0! < w / 2, f = n.name === 'Whey' || n.name === 'Protein'; g.append('rect').attr('x', n.x0!).attr('y', n.y0!).attr('width', 12).attr('height', n.y1! - n.y0!).attr('rx', 3).attr('fill', f ? C.focus : C.ref); const X = L ? n.x0! - 10 : n.x1! + 10, Y = (n.y0! + n.y1!) / 2; text(g, X, Y, n.name, { a: L ? 'end' : 'start', w: f ? 700 : 500, f: C.ink }); text(g, X, Y + 17, n.value + ' t', { a: L ? 'end' : 'start' }) })
}

export type Meta = { id: string; name: string; ask: string; draw: Draw; h?: number; m?: [number, number, number, number]; finding: string; data: string; avoid: string; piece: string }
export const ASKS = ['Compare', 'Change over time', 'Part of a whole', 'Gap to a target', 'Process and flow', 'Position and pattern'] as const
export const CHARTS: Meta[] = [
  { id: 'bar', name: 'Columns', ask: 'Compare', draw: bar, m: [24, 0, 28, 0], finding: 'Sales grow every year and jump in 2026 (M€)', data: '1 series, 3 to 10 categories or periods', avoid: 'The labels are long. Use ranked bars.', piece: 'columnas' },
  { id: 'hbar', name: 'Ranked bars', ask: 'Compare', draw: hbar, m: [4, 0, 4, 0], finding: 'Dairy alternatives receive the most applications', data: '1 series, 5 to 15 items with long labels', avoid: 'The order is a time order. Use columns.', piece: 'barras_ranking' },
  { id: 'line', name: 'Line', ask: 'Change over time', draw: line, m: [8, 8, 28, 0], finding: 'We pass the category leader in 2026', data: '1 to 4 series over 5 or more periods', avoid: 'There are only two moments. Use a slope.', piece: 'linea' },
  { id: 'area', name: 'Stacked area', ask: 'Change over time', draw: area, m: [8, 0, 28, 0], finding: 'Online is now almost as large as retail', data: '2 to 4 parts of a total over time', avoid: 'People need the exact value of each part.', piece: 'area_apilada' },
  { id: 'waterfall', name: 'Waterfall', ask: 'Change over time', draw: waterfall, m: [8, 0, 28, 0], finding: 'Three levers take sugar from 18 to 12.5 g', data: 'A start value, 3 to 8 changes and an end value', avoid: 'The changes do not add up to the total.', piece: 'cascada' },
  { id: 'donut', name: 'Donut', ask: 'Part of a whole', draw: donut, h: 260, m: [8, 0, 8, 0], finding: 'Ingredients are the largest group', data: '2 to 5 parts, with a central figure', avoid: 'There are more than five parts. Use a treemap.', piece: 'donut' },
  { id: 'stacked', name: '100% stacked bars', ask: 'Part of a whole', draw: stacked, m: [4, 0, 4, 0], finding: 'Discount has around a quarter of sales', data: '3 to 6 parts in 2 to 8 rows', avoid: 'The total of each row matters too. Use a marimekko.', piece: 'barras_apiladas' },
  { id: 'treemap', name: 'Treemap', ask: 'Part of a whole', draw: treemap, m: [2, 0, 2, 0], finding: 'Dairy is almost a third of the portfolio', data: '5 to 15 parts of a total', avoid: 'The parts are almost equal. Use ranked bars.', piece: 'treemap' },
  { id: 'sunburst', name: 'Sunburst', ask: 'Part of a whole', draw: sunburst, h: 340, m: [2, 0, 2, 0], finding: 'Proteins lead the largest family', data: 'A total with two levels', avoid: 'There are more than about ten outer parts.', piece: 'sunburst' },
  { id: 'kpi', name: 'KPI with change', ask: 'Gap to a target', draw: kpi, h: 210, m: [4, 0, 4, 0], finding: 'Share is up four points', data: 'One figure, its change and a short trend', avoid: 'The figure needs a sentence to be understood.', piece: 'cifra_delta' },
  { id: 'progress', name: 'Progress to target', ask: 'Gap to a target', draw: progress, m: [4, 0, 8, 0], finding: 'Active partners are the gap to close', data: '3 to 6 KPIs with value, target and maximum', avoid: 'There is no agreed target.', piece: 'bala' },
  { id: 'funnel', name: 'Funnel', ask: 'Process and flow', draw: funnel, h: 340, m: [2, 0, 2, 0], finding: 'From 240 companies to 3 pilots', data: '3 to 5 stages of one filter, plus a goal', avoid: 'The stages do not filter each other. One funnel per block.', piece: 'embudo' },
  { id: 'sankey', name: 'Sankey', ask: 'Process and flow', draw: sankeyChart, m: [4, 0, 4, 0], finding: 'Most whey becomes protein', data: 'Volumes between two classifications', avoid: 'There are more than about ten flows.', piece: 'sankey' },
  { id: 'gantt', name: 'Gantt', ask: 'Process and flow', draw: gantt, finding: 'Validation is the phase in progress', m: [4, 0, 28, 0], data: 'Phases with dates, today and the decision', avoid: 'You only have milestones. Use a timeline.', piece: 'gantt' },
  { id: 'scatter', name: 'Scatter and bubbles', ask: 'Position and pattern', draw: scatter, m: [16, 4, 28, 4], finding: 'Enzyme C is mature and fits the line', data: '5 to 20 items on two numeric variables', avoid: 'The axes are opinions. Use a 2 × 2 matrix.', piece: 'dispersion' },
  { id: 'heatmap', name: 'Heatmap', ask: 'Position and pattern', draw: heatmap, m: [2, 0, 2, 0], finding: 'Health matters more with age', data: 'A matrix from 4 × 4 to 10 × 12', avoid: 'There is one row. Use columns.', piece: 'mapa_calor' },
  { id: 'radar', name: 'Radar', ask: 'Position and pattern', draw: radar, h: 310, m: [4, 0, 4, 0], finding: 'Strong in fit, weak in traction', data: '1 or 2 profiles on 5 to 8 criteria', avoid: 'You compare more than two profiles. Use a table.', piece: 'radar' },
]
