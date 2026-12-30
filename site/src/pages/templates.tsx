import * as React from 'react'
import { Body, Shell } from '@/components/docs/shell'
import { Code, List, PageHead, Rows, Section, Source } from '@/components/docs/blocks'
import { Button } from '@/components/ui/button'
import { Segmented } from '@/components/ui/segmented'
import { Callout } from '@/components/ui/feedback'
import { Icon } from '@/components/icon'
import { REPO } from '@/nav'

const raw = (f: string) => `${REPO}/raw/main/templates/documents/${f}`
type T = { l: string; use: string; pages: string[]; wide?: boolean; files: [string, string, string][]; inside: string[] }
const KINDS: Record<string, T> = {
  word: { l: 'Document', use: 'For a proposal, a report or a memo that other people will edit.', pages: ['Cover', 'Text page with a key message', 'Page with a chart and a table'],
    files: [['Word', 'terracotta-word-{l}.dotx', 'Double-click it. Word opens a new document from the template.'], ['Google Docs', 'terracotta-word-{l}.docx', 'Upload it to Drive. Choose Open with, then Google Docs.']],
    inside: ['Cover, contents and numbered headings', 'Lead paragraph, key message and row of figures', 'Lists, chart, tables with a caption and a source', 'Quote and next steps', 'A page with instructions: delete it before you deliver'] },
  powerpoint: { l: 'Slides', wide: true, use: 'For a deck that the client wants to edit. In other cases, the HTML deck is better, because it has all the visuals.', pages: ['Cover', 'Title and content', 'Chart and reading'],
    files: [['PowerPoint', 'terracotta-powerpoint-{l}.potx', 'Double-click it. PowerPoint opens a new presentation.'], ['Google Slides', 'terracotta-powerpoint-{l}.pptx', 'Upload it to Drive. Choose Open with, then Google Slides.']],
    inside: ['Eight layouts: cover, agenda, section, title and content, two columns, chart and reading, title only, closing', 'A native chart: right-click it to edit the data', 'The footer with the client’s name, edited once in View, Slide Master'] },
  a4: { l: 'A4 report', use: 'For a finished report in PDF, with Terracotta charts and maps. A Python script makes it, so you can also ask Claude.', pages: ['Cover', 'Text page with a key message', 'Page with a chart and a table'],
    files: [['Sample PDF', 'terracotta-a4-{l}.pdf', 'See how the pages look before you start.'], ['Script of the sample', 'build_a4.py', 'Copy it and change the content.']],
    inside: ['Cover, contents with page numbers, header and footer', 'The same text pieces as the Word template', 'Any deck visual up to 604px wide, inside figura()'] },
}
export function Templates() {
  const [k, set] = React.useState('word'), [lang, setLang] = React.useState('en'), x = KINDS[k]
  return <Shell page="start-templates"><PageHead eyebrow="Get started" title={<>Start from <b className="font-bold">a template</b></>}>Word, Google Docs, PowerPoint, Google Slides and A4 reports, with our cover, styles and colours already inside.</PageHead><Body dep="start-templates">
    <Section title="Choose a template"><div className="flex flex-wrap items-center justify-between gap-3"><Segmented label="Type" value={k} onChange={set} options={Object.entries(KINDS).map(([value, { l }]) => ({ value, label: l }))} /><Segmented label="Language" value={lang} onChange={setLang} options={[{ value: 'en', label: 'English' }, { value: 'es', label: 'Spanish' }]} /></div>
      <p className="max-w-[68ch] text-fg2">{x.use}</p>
      <figure className="m-0"><div className="rounded-lg bg-light p-4 sm:p-6"><div className={x.wide ? 'grid gap-4 sm:grid-cols-2' : 'grid grid-cols-2 gap-4 sm:grid-cols-3'}>{x.pages.map((p, i) => <img key={k + i} src={`./templates/${k}-${i + 1}.webp`} width={x.wide ? 1280 : 720} height={x.wide ? 720 : 1019} alt={p} className={`block h-auto w-full rounded-sm border bg-white shadow-[var(--shadow-sm)] ${!i ? (x.wide ? 'sm:col-span-2' : 'max-sm:col-span-2') : ''}`} />)}</div></div><figcaption className="mt-2 text-[13px] text-fg2">Preview of the English version, with sample text.</figcaption></figure>
      <div className="overflow-hidden rounded-lg border">{x.files.map(([n, f, how]) => { const file = f.replace('{l}', lang); return <div key={f} className="flex flex-wrap items-center gap-x-6 gap-y-3 border-b border-faint bg-white px-5 py-4 last:border-0"><div className="min-w-0 flex-1 basis-56"><div className="font-medium">{n}</div><div className="text-[14px] leading-[1.45] text-fg2">{how}</div></div><Button asChild size="sm" variant="outline"><a href={raw(file)} aria-label={`Download ${file}`}><Icon name="download" size={16} />{file.slice(file.lastIndexOf('.'))}</a></Button></div> })}</div>
      <div><h3 className="mb-3 text-[18px]">What is inside</h3><List items={x.inside} /></div></Section>
    <Section title="Rules inside the templates"><Rows head={['Topic', 'Rule']} rows={[['Titles', 'A conclusion, in bold, with one red fragment. In Word, use the style Terracotta Red. Never put red in body text.'], ['Support blocks', 'Grey with a red edge, not cream. Documents follow the rule of decks here.'], ['Charts', 'Grey, with the focus in red. For one series in Office, use Accent 5, and Accent 1 for the focus.'], ['Missing data', 'Mark it with the yellow style Terracotta Pending. None can remain when you deliver.'], ['Client name', 'On the cover and in the footer.']]} /></Section>
    <Section title="Typeface"><p className="max-w-[68ch] text-fg2">Google Docs and Google Slides have Rubik, and the Word files carry it inside. For PowerPoint, install the four files of the fonts folder first. If not, the text changes to another typeface.</p><Source path="templates/documents/fonts">Rubik font files</Source></Section>
    <Section title="Let Claude fill it" intro="The templates are also part of the Claude skill."><Code title="A Word report" wrap>With Terracotta, write a report in Word from the attached notes. Use the English template. Put the conclusion of each section in its title, and mark missing data as pending.</Code></Section>
    <Callout title="Keep client documents out of the repository">The repository is public. Save your documents in the folder of the client, and never here.</Callout>
  </Body></Shell>
}
