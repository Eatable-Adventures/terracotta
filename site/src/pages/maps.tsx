import * as React from 'react'
import * as d3 from 'd3'
import * as topojson from 'topojson-client'
import atlas from '@ds/presentaciones/assets/geo/countries-110m.json'
import { ease } from '@/charts/base'
import { Body, Shell } from '@/components/docs/shell'
import { Code, List, PageHead, Section, Source } from '@/components/docs/blocks'
import { Callout } from '@/components/ui/feedback'

type Geo = { countries: any; borders: any }
let geo: Geo
declare global { interface Window { d3: unknown; topojson: unknown; EAMaps: { render: Record<string, (el: SVGSVGElement, g: Geo) => void> } } }
let ready: Promise<void> | undefined
/** Runs the repository's own maps-brand.js, on the geometry stored in the repository. */
const loadMaps = () => (ready ??= (async () => {
  window.d3 = d3; window.topojson = topojson
  const a = atlas as any, countries = topojson.feature(a, a.objects.countries) as any
  countries.features = countries.features.filter((f: any) => f.id !== '010')
  geo = { countries, borders: topojson.mesh(a, a.objects.countries, (x: any, y: any) => x !== y) }
  await import("@ds/maps-brand.js")
})())
const MAPS = [
  { id: 'hubs', name: 'Hub network', use: 'Where the organisation is. The light point marks the headquarters, and red marks the hubs.', piece: 'mapa_actores', wide: true },
  { id: 'coverage', name: 'Coverage', use: 'Presence by country, in up to three states.', piece: 'mapa_coropletico', wide: true },
  { id: 'flows', name: 'Flow map', use: 'From one origin to several destinations. The width is the weight.', piece: 'mapa_flujos', wide: true },
  { id: 'bubbles', name: 'Bubble map', use: 'Amounts by place. The area is proportional to the value.', piece: 'mapa_burbujas', wide: true },
  { id: 'choropleth', name: 'Choropleth', use: 'One value per country, in up to four steps.', piece: 'mapa_coropletico' },
  { id: 'region', name: 'Region focus', use: 'One area in detail, with its cities.', piece: 'mapa_coropletico' },
]
function BrandMap({ id, name }: { id: string; name: string }) {
  const ref = React.useRef<SVGSVGElement>(null)
  React.useEffect(() => { let live = true
    loadMaps().then(() => { if (!live || !ref.current) return; window.EAMaps.render[id](ref.current, geo)
      if (matchMedia('(prefers-reduced-motion: reduce)').matches) return
      const s = d3.select(ref.current)
      s.selectAll<SVGPathElement, unknown>('g[stroke-linecap=round] path').each(function (_, i) { const L = this.getTotalLength(); d3.select(this).attr('stroke-dasharray', `${L} ${L}`).attr('stroke-dashoffset', L).transition().delay(i * 90).duration(900).attr('stroke-dashoffset', 0) })
      s.selectAll<SVGCircleElement, unknown>('circle').each(function (_, i) { const c = d3.select(this), r = c.attr('r'); c.attr('r', 0).transition().delay(200 + i * 40).duration(450).ease(ease).attr('r', r) })
    }); return () => { live = false } }, [id])
  return <svg ref={ref} role="img" aria-label={name} className="block" style={{ aspectRatio: ['choropleth', 'region'].includes(id) ? '560/440' : '900/430' }} />
}
export function Maps() {
  return (
    <Shell page="data-maps">
      <PageHead eyebrow="Data visualisation" title={<>Maps with <b className="font-bold">real geography</b></>}>The land stays quiet and the data has the colour. Every map uses Natural Earth geometry, never a shape drawn by hand.</PageHead>
      <Body dep="data-maps">
        <Section title="Six types" intro="These maps run maps-brand.js, the renderer of the repository. The figures are examples.">
          <div className="grid gap-6 md:grid-cols-2">{MAPS.map(m => <figure key={m.id} className={'m-0 min-w-0 overflow-hidden rounded-lg border ' + (m.wide ? 'md:col-span-2' : '')}><div className="p-3 sm:p-5"><BrandMap id={m.id} name={m.name} /></div><figcaption className="border-t bg-light px-5 py-3.5 text-[14px] text-fg2"><b className="font-medium text-ink">{m.name}.</b> {m.use} <span className="whitespace-nowrap">In a deck: <code>X.{m.piece}()</code></span></figcaption></figure>)}</div>
        </Section>
        <Section title="Rules"><List items={['Land in grey with white borders. No relief, no satellite image and no grid lines.', 'The world uses the Natural Earth projection, without Antarctica. A region uses Mercator, fitted to its area.', 'Red for what matters, and the red ramp for levels. Four steps at most.', 'The yellow light point marks the headquarters, and nothing else.', 'Name only the places that the message needs.', 'If the reader has to compare exact values, use ranked bars instead.']} /></Section>
        <Section title="Use it in an app"><Code title="HTML">{`<svg id="map"></svg>\n<script src="d3.min.js"></script>\n<script src="topojson-client.min.js"></script>\n<script src="maps-brand.js"></script>\n<script>\n  EAMaps.load().then(geo => EAMaps.render.hubs(document.getElementById('map'), geo))\n</script>`}</Code><p className="flex flex-wrap items-center gap-4"><Source path="maps-brand.js" /><Source path="Maps Catalogue.html" /></p></Section>
        <Callout title="Check the country status before you publish"><span>The maps show example data. Replace it with the real list of hubs and partners.</span></Callout>
      </Body>
    </Shell>
  )
}
