import * as React from 'react'
import * as d3 from 'd3'
import { ASKS, CHARTS } from '@/charts/charts'
import { C, Chart, ease, text, type Draw } from '@/charts/base'
import { Body, Shell } from '@/components/docs/shell'
import { Code, DoDont, List, PageHead, Rows, Section, Source, Swatch } from '@/components/docs/blocks'
import { Callout } from '@/components/ui/feedback'
import { Segmented } from '@/components/ui/segmented'

const mini = (cols: (i: number) => string, vals = [42, 58, 81, 51, 37]): Draw => (g, w, h, t) => {
  const x = d3.scaleBand(d3.range(vals.length).map(String), [0, w]).padding(.3), y = d3.scaleLinear([0, 90], [h, 0])
  vals.forEach((v, i) => { g.append('rect').attr('x', x(String(i))!).attr('width', x.bandwidth()).attr('rx', 5).attr('fill', cols(i)).attr('y', t(1) ? h : y(v)).attr('height', t(1) ? 0 : h - y(v)).transition().delay(t(1) ? i * 60 : 0).duration(t(600)).ease(ease).attr('y', y(v)).attr('height', h - y(v)); text(g, x(String(i))! + x.bandwidth() / 2, y(v) - 7, String(v), { a: 'middle', w: 500, f: C.ink }) })
  g.append('line').attr('x2', w).attr('y1', h).attr('y2', h).attr('stroke', C.ink)
}
const one = mini(i => (i === 2 ? C.focus : C.neutral)), allRed = mini(() => C.focus), rainbow = mini(i => ['#3B82F6', '#22C55E', '#BC2D29', '#A855F7', '#F59E0B'][i])
const family = mini(i => C.ramp[i], [81, 64, 52, 40, 28])
const two: Draw = (g, w, h, t) => { const x = d3.scaleBand(['Price', 'Taste', 'Range'], [0, w]).padding(.3), y = d3.scaleLinear([0, 5], [h, 0]); [[3.1, 3.6], [4.4, 3.2], [3.8, 4.1]].forEach((p, i) => { const k = x.domain()[i]; p.forEach((v, j) => { const b = x.bandwidth() / 2 - 2; g.append('rect').attr('x', x(k)! + j * (b + 4)).attr('width', b).attr('rx', 5).attr('fill', j ? C.ref : C.focus).attr('y', t(1) ? h : y(v)).attr('height', t(1) ? 0 : h - y(v)).transition().duration(t(600)).ease(ease).attr('y', y(v)).attr('height', h - y(v)); text(g, x(k)! + j * (b + 4) + b / 2, y(v) - 7, v.toFixed(1), { a: 'middle', w: 500, f: C.ink }) }); text(g, x(k)! + x.bandwidth() / 2, h + 19, k, { a: 'middle' }) }); g.append('line').attr('x2', w).attr('y1', h).attr('y2', h).attr('stroke', C.ink) }
const M: [number, number, number, number] = [22, 4, 24, 4]

export function ColourRule() {
  const [k, set] = React.useState<'one' | 'family' | 'two'>('one')
  const o = { one: { draw: one, t: 'One series: grey, with one red focus', p: 'The red element is the one that the title talks about. Everything else is context.', c: ['--chart-neutral', '--chart-1'] }, family: { draw: family, t: 'Categories of one family: the red ramp', p: 'Use it for ordered levels, parts of a total and the stages of a funnel. Five steps at most, from dark to light.', c: ['--ramp-1', '--ramp-2', '--ramp-3', '--ramp-4', '--ramp-5'] }, two: { draw: two, t: 'Two things of a different nature: red and dark grey', p: 'Us against a benchmark, or a candidate against the average. The dark grey is the reference.', c: ['--chart-1', '--chart-reference'] } }[k]
  return (
    <Shell page="data-colour">
      <PageHead eyebrow="Data visualisation" title={<>One rule for <b className="font-bold">every chart</b></>}>Grey tells the context and red tells the message. The same rule works in a deck, in a report and in an app.</PageHead>
      <Body dep="data-colour">
        <Section title="The rule" intro="First ask what your data is. The answer decides the colours.">
          <div className="rounded-lg border p-5 sm:p-7">
            <Segmented label="Kind of data" value={k} onChange={set} options={[{ value: 'one', label: 'One series' }, { value: 'family', label: 'One family' }, { value: 'two', label: 'Two natures' }]} />
            <div className="mt-6 grid items-center gap-8 md:grid-cols-[1.4fr_1fr]"><Chart key={k} replay={false} draw={o.draw} h={240} m={M} label={o.t} /><div><h3 className="text-[18px] leading-6">{o.t}</h3><p className="mt-2 text-[14px] leading-[1.5] text-fg2">{o.p}</p><ul className="m-0 mt-4 grid list-none gap-2 p-0">{o.c.map(c => <li key={c} className="flex items-center gap-2"><Swatch v={c} /><code>{c}</code></li>)}</ul></div></div>
          </div>
        </Section>
        <Section title="Do and don’t">
          <DoDont good={<div className="w-full"><Chart replay={false} draw={one} h={170} m={M} label="One red column among grey ones" /></div>} goodText="Paint in red only what the title says." bad={<div className="w-full"><Chart replay={false} draw={allRed} h={170} m={M} label="All columns in red" /></div>} badText="Paint everything in red. The reader has to look for the message." />
          <DoDont good={<div className="w-full"><Chart replay={false} draw={family} h={170} m={M} label="Columns in the red ramp" /></div>} goodText="Use the red ramp when the categories are one family." bad={<div className="w-full"><Chart replay={false} draw={rainbow} h={170} m={M} label="Columns in five unrelated colours" /></div>} badText="Give each category a colour from outside the palette." />
        </Section>
        <Section title="Special colours"><Rows head={['Colour', 'Only for']} rows={[[<span key="a" className="flex items-center gap-2"><Swatch v="--validacion" />Green</span>, 'Validated, approved or favourable, in status pieces. Never a series or “advantages”.'], [<span key="b" className="flex items-center gap-2"><Swatch v="--yellow" />Yellow</span>, 'The light point, such as the headquarters on a map, and the middle light of a traffic light.'], [<span key="c" className="flex items-center gap-2"><Swatch v="--orange" />Orange</span>, 'A step in the brand gradient. Not for data.']]} /></Section>
        <Section title="Drawing rules"><List items={['The title says the finding: “Online is now almost as large as retail”, and not “Sales by channel”.', 'Write the figure on the element, one per element. Then you do not need the axis values.', 'Name the lines at their end. Add a legend only when the label does not fit.', 'Five series or parts at most.', 'Thin axes and dashed guides. No boxes around the plot, no 3D, no shadows and no full pies.', 'Charts always start at zero when they use bars.', 'Write the source below the chart, or in the slide footer.']} /></Section>
      </Body>
    </Shell>
  )
}

export function ChartTypes() {
  const [ask, set] = React.useState<string>('All')
  const list = CHARTS.filter(c => ask === 'All' || c.ask === ask)
  return (
    <Shell page="data-charts">
      <PageHead eyebrow="Data visualisation" title={<>Choose a chart by <b className="font-bold">what it must say</b></>}>Seventeen chart types, drawn live with D3. Start with your question, and leave the chart you always use for the end.</PageHead>
      <div className="px-4 pt-8 sm:px-8 lg:px-12">
        <Segmented label="What the chart must say" value={ask} onChange={set} options={['All', ...ASKS].map(v => ({ value: v, label: v }))} />
        <div className="mt-6 grid gap-6 lg:grid-cols-2">
          {list.map(c => (
            <article key={c.id} id={'chart-' + c.id} className="flex min-w-0 flex-col rounded-lg border bg-white">
              <div className="flex-1 p-5 sm:p-6"><div className="text-[13px] text-fg2">{c.name}</div><h2 className="mb-6 mt-1 pr-8 text-[18px] font-medium leading-6">{c.finding}</h2><Chart draw={c.draw} h={c.h} m={c.m} label={`${c.name}: ${c.finding}`} /></div>
              <dl className="m-0 grid grid-cols-[88px_minmax(0,1fr)] gap-x-3 gap-y-1.5 rounded-b-lg border-t bg-light px-5 py-4 text-[13px] leading-[1.45] sm:px-6"><dt className="font-medium">Data</dt><dd className="m-0 text-fg2">{c.data}</dd><dt className="font-medium">Avoid when</dt><dd className="m-0 text-fg2">{c.avoid}</dd><dt className="font-medium">In a deck</dt><dd className="m-0"><code>X.{c.piece}()</code></dd></dl>
            </article>
          ))}
        </div>
        <p className="mt-6 text-[13px] text-fg2">All the data on this page is invented.</p>
      </div>
      <Body dep={'data-charts' + ask}>
        <Section title="Where the charts live" intro="Terracotta has one source for charts: the presentation layer, in Python, which draws a static version for decks and PDF. This page repeats the same designs in D3, for screens.">
          <Rows head={['You are making', 'Use', 'Where']} rows={[['A deck or a PDF report', 'The Python piece', <Source key="1" path="presentaciones/ea_elementos/__init__.py">presentaciones/ea_elementos</Source>], ['An app or a web page', 'The D3 functions of this site', <Source key="2" path="site/src/charts/charts.tsx" />], ['Something not on this page', <a key="3" className="a" href="#slides-elements">The element finder</a>, '162 visual elements, by intention']]} />
        </Section>
        <Section title="Animation" intro="A chart draws itself once, when it comes into view, in less than two seconds. The movement follows the reading order. It never repeats alone, and it does not run when the reader asks for less motion."><Code title="Draw a chart in your app">{`import { Chart } from '@/charts/base'\nimport { funnel } from '@/charts/charts'\n\n<Chart draw={funnel} h={340} label="Funnel: from 240 companies to 3 pilots" />`}</Code></Section>
      </Body>
    </Shell>
  )
}

