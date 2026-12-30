import * as React from 'react'
import type { Spec } from './types'
import { cn } from '@/lib/utils'
import { Icon } from '@/components/icon'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Checkbox } from '@/components/ui/choice'
import { controlBox, Field, Input, Label, Textarea } from '@/components/ui/field'
import { Select } from '@/components/ui/select'
import { Segmented } from '@/components/ui/segmented'
import { Progress, Skeleton, Spinner, toast } from '@/components/ui/feedback'
import { Popover, PopoverContent, PopoverTrigger, Tooltip } from '@/components/ui/overlay'
import { Table, Td, Th, Tr } from '@/components/ui/table'

export function Stepper({ min = 0, max = 99, start = 12, unit, disabled, ...a }: { min?: number; max?: number; start?: number; unit?: string; disabled?: boolean; id?: string; 'aria-describedby'?: string; 'aria-invalid'?: boolean; 'aria-label'?: string }) {
  const [v, set] = React.useState(String(start))
  const n = Number(v), clamp = (x: number) => String(Math.min(max, Math.max(min, x)))
  const b = 'grid h-full w-[38px] shrink-0 place-items-center text-fg2 enabled:hover:bg-cream disabled:opacity-40'
  return (
    <div className={cn('flex h-10 w-44 items-center overflow-hidden rounded-md border border-input bg-white transition-[border-color,box-shadow] focus-within:border-red focus-within:shadow-[var(--eav-ring-soft)]', disabled && 'opacity-40')}>
      <button type="button" className={b} aria-label="Decrease" disabled={disabled || n <= min} onClick={() => set(clamp(n - 1))}><Icon name="remove" /></button>
      <input {...a} role="spinbutton" aria-valuenow={n} aria-valuemin={min} aria-valuemax={max} disabled={disabled} inputMode="numeric" value={v} onChange={e => set(e.target.value.replace(/\D/g, ''))} onBlur={() => set(clamp(n || min))}
        onKeyDown={e => { if (e.key === 'ArrowUp' || e.key === 'ArrowDown') { e.preventDefault(); set(clamp(n + (e.key === 'ArrowUp' ? 1 : -1))) } }} className="w-full min-w-0 bg-transparent text-center text-[14px] tabular-nums outline-none" />
      {unit && <span className="pr-1 text-[14px] text-fg2">{unit}</span>}
      <button type="button" className={b} aria-label="Increase" disabled={disabled || n >= max} onClick={() => set(clamp(n + 1))}><Icon name="add" /></button>
    </div>
  )
}
export function MultiSelect({ options, start, label }: { options: string[]; start: string[]; label: string }) {
  const [on, set] = React.useState(start)
  const toggle = (o: string) => set(s => (s.includes(o) ? s.filter(x => x !== o) : [...s, o]))
  return (
    <div className="flex flex-col gap-1.5"><Label asChild><span>{label}</span></Label>
      <div className={cn(controlBox, 'flex min-h-10 flex-wrap items-center gap-1.5 px-2 py-1.5')}>
        {on.map(o => <span key={o} className="inline-flex items-center gap-1 rounded-pill border bg-cream py-1 pl-2.5 pr-1 text-[13px]">{o}<button type="button" aria-label={'Remove ' + o} onClick={() => toggle(o)} className="grid rounded-full p-0.5 text-fg2 hover:text-red"><Icon name="close" size={15} /></button></span>)}
        <Popover><PopoverTrigger className="ml-auto flex items-center gap-1 rounded-sm px-1.5 py-1 text-[13px] text-fg2 hover:text-ink">Choose<Icon name="expand_more" size={18} /></PopoverTrigger>
          <PopoverContent align="end" aria-label={label} className="w-52">{options.map(o => <label key={o} className="flex cursor-pointer items-center gap-2.5 rounded-sm px-2.5 py-2 text-[14px] hover:bg-cream"><Checkbox checked={on.includes(o)} onCheckedChange={() => toggle(o)} />{o}</label>)}</PopoverContent></Popover>
      </div>
    </div>
  )
}
const ROWS = [['Precision fermentation pilot', 'Test', 'Madrid', 'Live', 12], ['Cold-chain validation', 'Build', 'Verona', 'In progress', 7], ['LatAm market entry', 'Scale', 'Bogotá', 'Closed', 21], ['Upcycled fibre trial', 'Test', 'Lisbon', 'In progress', 4]] as const
const statusBadge = (s: string) => s === 'Live' ? <Badge dot>{s}</Badge> : <Badge variant={s === 'Closed' ? 'burgundy' : 'cream'}>{s}</Badge>
function TableDemo() {
  const [sort, set] = React.useState<{ i: number; up: boolean }>({ i: 0, up: true })
  const rows = [...ROWS].sort((a, b) => (a[sort.i] > b[sort.i] ? 1 : -1) * (sort.up ? 1 : -1))
  const head = ['Project', 'Phase', 'Hub', 'Status', 'Weeks']
  return <div className="w-full"><Table label="Pilots"><thead><tr>{head.map((h, i) => <Th key={h} aria-sort={sort.i === i ? (sort.up ? 'ascending' : 'descending') : 'none'} className={i === 4 ? 'text-right' : ''}><button className="inline-flex items-center gap-1 font-bold uppercase tracking-[.06em] hover:text-ink" onClick={() => set(s => ({ i, up: s.i === i ? !s.up : true }))}>{h}<Icon name={sort.i !== i ? 'unfold_more' : sort.up ? 'arrow_upward' : 'arrow_downward'} size={15} className={sort.i === i ? 'text-red' : 'text-fg3'} /></button></Th>)}</tr></thead>
    <tbody>{rows.map(r => <Tr key={r[0]}><Td className="min-w-52 font-medium">{r[0]}</Td><Td className="text-fg2">{r[1]}</Td><Td className="text-fg2">{r[2]}</Td><Td>{statusBadge(r[3])}</Td><Td className="text-right tabular-nums">{r[4]}</Td></Tr>)}</tbody></Table></div>
}
function InputDemo() {
  const [q, set] = React.useState('')
  return <div className="grid w-full max-w-xl gap-6 sm:grid-cols-2"><Field label="Company" helper="Legal name, without the country."><Input placeholder="Demo Foods" /></Field>
    <div className="flex flex-col gap-1.5"><Label htmlFor="demo-search">Search</Label><div className="relative"><Icon name="search" className="pointer-events-none absolute left-3 top-2.5 text-fg3" /><Input id="demo-search" value={q} onChange={e => set(e.target.value)} placeholder="Search startups" className="rounded-pill pl-10 pr-10" />{q && <button aria-label="Clear search" onClick={() => set('')} className="absolute right-3 top-2.5 grid text-fg2"><Icon name="close" /></button>}</div></div></div>
}
function FormGroupDemo() {
  const [v, set] = React.useState('maria@demo'), [touched, setT] = React.useState(true)
  const bad = touched && !/^\S+@\S+\.\S+$/.test(v)
  return <div className="grid w-full max-w-xl gap-6 sm:grid-cols-2"><Field label="Pilot name" required helper="Format: technology, partner."><Input defaultValue="Cold chain, Demo Client" /></Field><Field label="Contact email" required error={bad ? 'Enter a full address, such as name@company.com.' : undefined} helper="We only write about this pilot."><Input type="email" autoComplete="off" value={v} onChange={e => { set(e.target.value); setT(false) }} onBlur={() => setT(true)} /></Field></div>
}
function TextareaDemo() {
  const [v, set] = React.useState('Validate the fermentation line at 1.000 L with the partner’s own recipe.')
  return <div className="w-full max-w-md"><Field label="Objective" helper={<span className="flex justify-between gap-3"><span>One sentence that a partner understands.</span><span className="tabular-nums">{v.length} / 200</span></span>}><Textarea maxLength={200} value={v} onChange={e => set(e.target.value)} /></Field></div>
}
function LoadingDemo() {
  const [p, set] = React.useState(0), [run, setRun] = React.useState(false)
  React.useEffect(() => { if (!run) return; const t = setInterval(() => set(x => { if (x >= 100) { clearInterval(t); setRun(false); return 100 } return x + 5 }), 120); return () => clearInterval(t) }, [run])
  return <div className="grid w-full max-w-2xl gap-6 sm:grid-cols-3">
    <div className="grid content-start gap-3"><div className="text-[13px] font-medium">Spinner</div><div className="flex items-center gap-3 text-[14px] text-fg2"><Spinner />Saving</div></div>
    <div className="grid content-start gap-3"><div className="text-[13px] font-medium">Progress</div><Progress value={p} label="Import" /><div className="flex items-center justify-between text-[13px] text-fg2"><span className="tabular-nums">{p}%</span><Button size="sm" variant="ghost" disabled={run} onClick={() => { set(0); setRun(true) }}>{p ? 'Run again' : 'Start import'}</Button></div></div>
    <div className="grid content-start gap-2.5"><div className="text-[13px] font-medium">Skeleton</div><Skeleton className="h-5 w-2/3" /><Skeleton className="h-3.5" /><Skeleton className="h-3.5 w-5/6" /></div></div>
}
function SegDemo() {
  const [v, set] = React.useState<'overview' | 'startups' | 'milestones'>('overview'), [l, setL] = React.useState<'list' | 'grid'>('list')
  return <><Segmented label="Pilot view" value={v} onChange={set} options={[{ value: 'overview', label: 'Overview', icon: 'dashboard' }, { value: 'startups', label: 'Startups', icon: 'groups' }, { value: 'milestones', label: 'Milestones', icon: 'timeline' }]} /><Segmented iconOnly label="Layout" value={l} onChange={setL} options={[{ value: 'list', label: 'List', icon: 'view_list' }, { value: 'grid', label: 'Grid', icon: 'grid_view' }]} /></>
}
const FakeToast = ({ err, t, d }: { err?: boolean; t: string; d: string }) => <div className={cn('flex w-full max-w-72 gap-3 rounded-[12px] border bg-white p-3 text-[13px] shadow-[var(--shadow-md)]', err && 'border-l-[3px] border-l-red')}><Icon name={err ? 'error' : 'check_circle'} className="text-red" /><div><div className="font-medium">{t}</div><div className="text-[12px] text-fg2">{d}</div></div></div>
const inputStyle: [string, string, string][] = [['Field', 'border', '--input'], ['Field', 'border-radius', '--radius-md'], ['Field, hover', 'border', '--fg4'], ['Field, focus', 'border', '--red'], ['Field, focus', 'box-shadow', '--eav-ring-soft'], ['Field, error', 'border', '--red'], ['Value', 'font', '14px / 400'], ['Disabled', 'opacity', '40%']]
const inputStates = <div className="grid w-full max-w-2xl gap-5 sm:grid-cols-2"><Field label="Rest"><Input placeholder="Demo Foods" /></Field><Field label="Focus"><Input defaultValue="Demo Foods" className="border-red shadow-[var(--eav-ring-soft)]" /></Field><Field label="Error" error="Enter the legal name."><Input defaultValue="D" /></Field><Field label="Disabled"><Input disabled defaultValue="Demo Foods" /></Field></div>

export const B: Record<string, Spec> = {
  'form-group': {
    name: 'Form group', summary: 'The form group is the real unit of a form: a label, a control, and a line below for help or for the error.',
    specimen: 'preview/component-form-group.html', file: 'field.tsx', shadcn: 'form label input', Demo: FormGroupDemo,
    when: ['For every field, always. A control alone is not finished.'], whenNot: ['For a search box in a toolbar, where the icon and an accessible name are enough.'],
    anatomy: [['Label', '11px bold uppercase. Always visible.'], ['Required mark', 'An asterisk after the label.'], ['Control', 'Any input of the system.'], ['Helper or error', 'One line. The error takes the place of the helper.']],
    rules: [
      { good: <div className="w-60"><Field label="Company"><Input placeholder="Demo Foods" /></Field></div>, goodText: 'Keep the label above the field.', bad: <div className="w-60"><Input placeholder="Company" /></div>, badText: 'Use the placeholder as a label. It disappears as soon as someone types.' },
      { good: <div className="w-60"><Field label="Email" error="Enter a full address, such as name@company.com."><Input defaultValue="maria@demo" /></Field></div>, goodText: 'Say how to fix the error.', bad: <div className="w-60"><Field label="Email"><Input defaultValue="maria@demo" className="border-red" /></Field></div>, badText: 'Show the error only with a red border. Colour alone is not a message.' },
    ],
    content: ['Labels name the data: “Contact email”.', 'Errors say what to do: “Enter a full address”, not “Invalid field”.'],
    behaviour: ['Check a field when focus leaves it, not at each key.', 'Keep the error until the value is right.', 'On submit, move focus to the first field with an error.', 'Leave 24px between groups.'],
    states: inputStates, style: [['Label', 'font', '11px / 700'], ['Label', 'color', '--fg2'], ['Helper', 'font', '12px / 400'], ['Error', 'color', '--red'], ['Label to control', 'gap', '6px'], ['Between groups', 'gap', '24px']],
    code: `import { Field, Input } from '@/components/ui/field'\n\n<Field label="Contact email" required\n  error={invalid ? 'Enter a full address, such as name@company.com.' : undefined}\n  helper="We only write about this pilot.">\n  <Input type="email" />\n</Field>`,
    keys: [['Tab', 'Moves to the next field.']], a11y: ['The label, the helper and the error are linked to the control, so a screen reader reads them together.', 'The error has role="alert".', 'The specimen writes helpers in the third grey, which is below AA at this size. This page uses the second one.'], related: ['input', 'select', 'textarea'],
  },
  input: {
    name: 'Input and search', summary: 'An input takes a short text. The search version is a pill, with an icon and a way to clear it.',
    specimen: 'preview/component-inputs.html', file: 'field.tsx', shadcn: 'input', Demo: InputDemo,
    when: ['For short, free text: names, addresses, codes.', 'Search: to filter a list or find a record.'], whenNot: ['For more than one line. Use a textarea.', 'When the answers are known. Use a select.', 'For amounts that change by small steps. Use a numeric stepper.'],
    variants: [{ name: 'Text', node: <Input aria-label="Example" placeholder="Demo Foods" className="w-44" />, use: 'Rounded at 10px, inside a form group.' }, { name: 'Search', node: <Input aria-label="Example search" placeholder="Search startups" className="w-44 rounded-pill" />, use: 'A pill, in toolbars and headers.' }],
    anatomy: [['Field', '40px high, white, with a warm border.'], ['Placeholder (optional)', 'An example of the format.'], ['Icon (search)', 'On the left. The clear button is on the right.']],
    rules: [{ good: <div className="w-56"><Field label="VAT number" helper="Two letters and nine characters."><Input placeholder="ESB12345678" className="w-40" /></Field></div>, goodText: 'Match the width to the expected answer.', bad: <div className="w-full"><Field label="VAT number"><Input /></Field></div>, badText: 'Stretch a short field across the page and leave the format to guesswork.' }],
    behaviour: ['Set the type and autocomplete, so the phone shows the right keyboard and offers saved data.', 'Search filters while people type, after a short pause.'],
    states: inputStates, style: inputStyle, code: `import { Field, Input } from '@/components/ui/field'\n\n<Field label="Company" helper="Legal name, without the country.">\n  <Input placeholder="Demo Foods" />\n</Field>\n\n<Input aria-label="Search startups" className="rounded-pill" />`,
    keys: [['Tab', 'Moves to the field.'], ['Escape', 'Clears a search, when the browser supports it.']], a11y: ['A search box without a visible label needs aria-label.', 'A placeholder does not replace the label.'], related: ['form-group', 'textarea', 'select'],
  },
  loading: {
    name: 'Loading', summary: 'Three honest ways to say “wait”: a spinner for short moments, progress when the total is known, a skeleton when the layout is known.',
    specimen: 'preview/component-loading.html', file: 'feedback.tsx', shadcn: 'progress skeleton spinner', Demo: LoadingDemo,
    when: ['Spinner: a wait of a few seconds inside a small area.', 'Progress: imports and uploads, where the total is known.', 'Skeleton: the first load of a table, a card or a page.'], whenNot: ['For waits under about a third of a second. Show nothing, to avoid a flash.', 'A spinner over the whole page. Load by parts.'],
    anatomy: [['Indicator', 'EAV Red over dark cream.'], ['Text', 'Says what is happening: “Saving”.']],
    rules: [{ good: <div className="grid w-52 gap-2"><Skeleton className="h-5 w-2/3" /><Skeleton className="h-3.5" /><Skeleton className="h-3.5 w-5/6" /></div>, goodText: 'Give the skeleton the shape of the real content.', bad: <div className="grid h-24 w-52 place-items-center rounded-md border bg-white"><Spinner size={40} /></div>, badText: 'Put a large spinner where the layout is already known.' }],
    behaviour: ['The content does not move when it arrives.', 'After ten seconds, explain the delay or offer to cancel.'],
    style: [['Indicator', 'color', '--red'], ['Track', 'background', '--dark-cream'], ['Progress', 'height', '6px'], ['Skeleton', 'background', '--dark-cream']],
    code: `import { Progress, Skeleton, Spinner } from '@/components/ui/feedback'\n\n<Spinner label="Saving" />\n<Progress value={60} label="Import" />\n<Skeleton className="h-4 w-2/3" />`,
    keys: [], a11y: ['The spinner uses role="status" with a name.', 'Progress gives its value to assistive technology.', 'Skeletons are hidden from screen readers. Set aria-busy on the region that loads.'], related: ['empty-state', 'button'],
  },
  number: {
    name: 'Numeric stepper', summary: 'A stepper changes a quantity in small steps, and people can also type the number.',
    specimen: 'preview/component-numeric.html', file: '../../content/components-b.tsx', shadcn: 'input button', Demo: () => <div className="flex flex-wrap justify-center gap-6"><Field label="Startups per cohort" helper="Between 5 and 25."><Stepper min={5} max={25} start={12} /></Field><Field label="Equity" helper="Up to 10%."><Stepper max={10} start={6} unit="%" /></Field></div>,
    when: ['For small whole numbers with a known range.', 'When the usual change is one or two units.'], whenNot: ['For large amounts, such as a budget. Use an input with the unit.', 'For years or codes. They are text, even if they contain digits.'],
    anatomy: [['Decrease and increase', '38px wide, at both ends.'], ['Value', 'Centred, with tabular figures. Can be typed.'], ['Unit (optional)', 'Next to the value.']],
    rules: [{ good: <Field label="Equity" helper="Up to 10%."><Stepper max={10} start={6} unit="%" /></Field>, goodText: 'Show the unit and say the limits.', bad: <Field label="Budget"><Stepper max={999999} start={250000} /></Field>, badText: 'Make people reach a large amount one by one.' }],
    behaviour: ['The button at the limit is disabled.', 'A typed value outside the range goes to the nearest limit when focus leaves.'],
    style: [['Container', 'border', '--input'], ['Container', 'border-radius', '--radius-md'], ['Button, hover', 'background', '--cream'], ['Value', 'font', '14px, tabular figures']],
    code: `<Field label="Startups per cohort" helper="Between 5 and 25.">\n  <Stepper min={5} max={25} start={12} />\n</Field>`,
    keys: [['Arrow Up, Arrow Down', 'Add or take one.'], ['Digits', 'Write the value.']], a11y: ['It uses role="spinbutton", with its minimum, maximum and value.'], related: ['input', 'form-group'],
  },
  popover: {
    name: 'Popover and tooltip', summary: 'A popover holds a small set of controls next to its trigger. A tooltip only names something.',
    specimen: 'preview/component-popover-tooltip.html', file: 'overlay.tsx', shadcn: 'popover tooltip',
    Demo: () => <><Popover><PopoverTrigger asChild><Button variant="outline"><Icon name="person_add" size={18} />Assign</Button></PopoverTrigger><PopoverContent aria-label="Assign to" className="w-52"><div className="px-2 pb-1 pt-1.5 text-[11px] font-bold uppercase tracking-[.08em] text-fg2">Team</div>{['Ana', 'Luca', 'Marta'].map(n => <button key={n} className="flex w-full items-center gap-2.5 rounded-sm p-2 text-left text-[13px] hover:bg-cream"><span className="grid size-6 place-items-center rounded-full bg-tint text-[11px] font-medium text-red">{n[0]}</span>{n}</button>)}</PopoverContent></Popover><Tooltip text="Download report"><Button size="icon" variant="ghost" className="border-input bg-white" aria-label="Download report"><Icon name="download" /></Button></Tooltip></>,
    when: ['Popover: a quick choice or a small filter, without leaving the page.', 'Tooltip: the name of an icon-only button, or the full text of something cut.'], whenNot: ['A tooltip for information people need. Touch screens may never show it.', 'A popover with a long form. Use a dialog or a drawer.'],
    variants: [{ name: 'Popover', node: <Badge variant="outline">On click</Badge>, use: 'Can hold controls. Stays until it is closed.' }, { name: 'Tooltip', node: <Badge variant="outline">On hover and focus</Badge>, use: 'Text only, a few words.' }],
    anatomy: [['Trigger', 'A button.'], ['Panel', 'White for a popover, black for a tooltip.'], ['Arrow (tooltip)', 'Points to the trigger.']],
    rules: [{ good: <span className="rounded-[8px] bg-ink px-2.5 py-1.5 text-[12px] text-white">Download report</span>, goodText: 'Keep a tooltip to a few words.', bad: <span className="max-w-56 rounded-[8px] bg-ink px-2.5 py-1.5 text-[12px] leading-[1.4] text-white">Downloads the report. You need editor rights, and the file expires after 24 hours.</span>, badText: 'Hide rules or conditions in it. Put them on the page.' }],
    behaviour: ['Both move to the other side when there is no space.', 'Escape closes them. A click outside closes a popover.'],
    style: [['Popover', 'border-radius', '--radius-md'], ['Popover', 'box-shadow', '--shadow-lg'], ['Tooltip', 'background', '--black'], ['Tooltip', 'font', '12px / 400']],
    code: `<Tooltip text="Download report">\n  <Button size="icon" variant="ghost" aria-label="Download report">\n    <Icon name="download" />\n  </Button>\n</Tooltip>`,
    keys: [['Enter or Space', 'Opens the popover.'], ['Tab', 'Shows the tooltip when the trigger takes focus.'], ['Escape', 'Closes it.']], a11y: ['The icon button has its own accessible name. The tooltip repeats it for sighted people.'], related: ['button', 'dialog', 'select'],
  },
  segmented: {
    name: 'Segmented control', summary: 'A segmented control switches between two to five views of the same content.',
    specimen: 'preview/component-segmented.html', file: 'segmented.tsx', shadcn: 'toggle-group (or tabs)', Demo: SegDemo,
    when: ['To change the view, the period or the layout.', 'When all the options fit in one line and are worth seeing.'], whenNot: ['For more than five options. Use a select.', 'To go to another page. Use navigation.', 'For an on and off setting. Use a switch.'],
    anatomy: [['Rail', 'A cream pill.'], ['Active segment', 'A white pill with a red label.'], ['Icon (optional)', 'On every segment, or on none.']],
    rules: [{ good: <Segmented label="Period" value="q" onChange={() => {}} options={[{ value: 'm', label: 'Month' }, { value: 'q', label: 'Quarter' }, { value: 'y', label: 'Year' }]} />, goodText: 'Use short labels of the same kind.', bad: <Segmented label="Mixed" value="m" onChange={() => {}} options={[{ value: 'm', label: 'Month' }, { value: 'q', label: 'Export' }]} />, badText: 'Mix views and actions in one control.' }],
    behaviour: ['One segment is always active.', 'The change is immediate. There is no Apply button.', 'On a narrow screen the rail scrolls sideways.'],
    style: [['Rail', 'background', '--cream'], ['Rail', 'padding', '4px'], ['Active', 'background', '--paper'], ['Active', 'color', '--red'], ['Active', 'box-shadow', '--shadow-sm'], ['Label', 'font', '14px / 500']],
    code: `<Segmented label="Period" value={period} onChange={setPeriod}\n  options={[\n    { value: 'month', label: 'Month' },\n    { value: 'quarter', label: 'Quarter' },\n  ]} />`,
    keys: [['Tab', 'Moves to the control.'], ['Arrow keys', 'Move between segments.'], ['Enter or Space', 'Chooses the segment.']], a11y: ['The group has a name, even if it is not visible.', 'Icon-only segments have a text name.'], related: ['checkbox', 'select'],
  },
  select: {
    name: 'Select and multi-select', summary: 'A select picks one option from a list. A multi-select keeps several, as pills that can be removed.',
    specimen: 'preview/component-select.html', file: 'select.tsx', shadcn: 'select command popover', Demo: () => <div className="grid w-full max-w-xl gap-6 sm:grid-cols-2"><Field label="Sector"><Select options={['Innovative food', 'Agritech', 'Ingredients', 'Foodtech', 'Waste and circularity']} defaultValue="Innovative food" /></Field><MultiSelect label="Hubs" options={['Madrid', 'Verona', 'Bogotá', 'Lisbon']} start={['Madrid', 'Verona']} /></div>,
    when: ['For six options or more, with one valid answer.', 'Multi-select: for filters and tags.'], whenNot: ['For two to five options. Radios or a segmented control show them all.', 'For more than about fifteen options. Add a search inside the list.'],
    anatomy: [['Field', 'Like an input, with an arrow.'], ['List', 'White panel. The chosen option is red with a check.'], ['Pills (multi-select)', 'Cream, each with its remove button.']],
    rules: [{ good: <div className="w-56"><Field label="Sector"><Select options={['Agritech']} placeholder="Select a sector" /></Field></div>, goodText: 'Invite a choice when no option is safe by default.', bad: <div className="w-56"><Field label="Sector"><Select options={['Agritech']} defaultValue="Agritech" /></Field></div>, badText: 'Preselect the first of the list only because it is first.' }],
    behaviour: ['Order the options by use or alphabetically.', 'Typing a letter jumps to the first option that starts with it.'],
    states: <div className="grid w-full max-w-2xl gap-5 sm:grid-cols-3"><Field label="Rest"><Select options={['Agritech']} /></Field><Field label="Error" error="Choose a sector."><Select options={['Agritech']} /></Field><Field label="Disabled"><Select disabled options={['Agritech']} defaultValue="Agritech" /></Field></div>,
    style: [...inputStyle.slice(0, 5), ['List', 'box-shadow', '--shadow-md'], ['Option, hover', 'background', '--cream'], ['Option, chosen', 'color', '--red'], ['Pill', 'background', '--cream']],
    code: `<Field label="Sector">\n  <Select options={sectors} value={sector} onValueChange={setSector} />\n</Field>`,
    keys: [['Enter, Space or Arrow Down', 'Opens the list.'], ['Arrow keys', 'Move between options.'], ['Letters', 'Jump to an option.'], ['Escape', 'Closes without changing.']], a11y: ['Each pill’s remove button has its own name: “Remove Madrid”.'], related: ['form-group', 'segmented', 'checkbox'],
  },
  table: {
    name: 'Table', summary: 'A table compares many items on the same fields. Its header is cream and its lines are almost invisible.',
    specimen: 'preview/component-table.html', file: 'table.tsx', shadcn: 'table', Demo: TableDemo,
    when: ['To compare, sort and scan items with several fields.', 'To work through a list and open the details.'], whenNot: ['For one or two fields per item. Use a list.', 'To show a trend. Use a chart.'],
    anatomy: [['Container', 'Rounded at 16px. It scrolls sideways when needed.'], ['Header', 'Cream, 11px bold uppercase.'], ['Rows', 'Hairline dividers, cream on hover.'], ['Sort mark', 'Red on the active column.']],
    rules: [{ good: <table className="text-[13px]"><tbody>{[['Madrid', '1.250'], ['Verona', '980'], ['Lisbon', '75']].map(r => <tr key={r[0]}><td className="border-b px-3 py-1.5">{r[0]}</td><td className="border-b px-3 py-1.5 text-right tabular-nums">{r[1]}</td></tr>)}</tbody></table>, goodText: 'Align text to the left and numbers to the right.', bad: <table className="text-center text-[13px]"><tbody>{[['Madrid', '1250'], ['Verona', '980'], ['Lisbon', '75']].map(r => <tr key={r[0]}><td className="border px-3 py-1.5">{r[0]}</td><td className="border px-3 py-1.5">{r[1]}</td></tr>)}</tbody></table>, badText: 'Centre everything and draw every line. The numbers cannot be compared.' }],
    content: ['One or two words per header.', 'If a value is missing, write “No data”, not an empty cell.'],
    behaviour: ['A click on a header sorts. A second click inverts the order.', 'The first column names the row and stays in bold.', 'With no rows, show an empty state inside the container.'],
    style: [['Container', 'border-radius', '--radius-lg'], ['Header', 'background', '--cream'], ['Header', 'font', '11px / 700'], ['Row', 'border', '--border-2'], ['Row, hover', 'background', '--cream'], ['Sort mark', 'color', '--red'], ['Cell', 'padding', '12px 16px']],
    code: `import { Table, Td, Th, Tr } from '@/components/ui/table'\n\n<Table label="Pilots">\n  <thead><tr><Th aria-sort="ascending">Project</Th><Th>Hub</Th></tr></thead>\n  <tbody><Tr><Td>Cold-chain validation</Td><Td>Verona</Td></Tr></tbody>\n</Table>`,
    keys: [['Tab', 'Moves to the sortable headers and to the links of the rows.'], ['Enter or Space', 'Sorts by that column.'], ['Arrow keys', 'Scroll the table sideways when it has focus.']], a11y: ['Headers use th with scope, and the sorted one says its direction with aria-sort.', 'The scroll area can take focus, so people without a mouse can scroll it.'], related: ['badge', 'drawer', 'empty-state'],
  },
  textarea: {
    name: 'Textarea', summary: 'A textarea takes a text of several lines, with a counter when there is a limit.',
    specimen: 'preview/component-textarea.html', file: 'field.tsx', shadcn: 'textarea', Demo: TextareaDemo,
    when: ['For descriptions, comments and objectives.'], whenNot: ['For an answer of a few words. Use an input: the size of the field says how much to write.'],
    anatomy: [['Field', 'At least 96px high. It can be made taller.'], ['Counter (optional)', 'Below, on the right.']],
    rules: [{ good: <div className="w-64"><Field label="Objective" helper="One sentence, up to 200 characters."><Textarea /></Field></div>, goodText: 'Say how much is expected.', bad: <div className="w-64"><Field label="Objective"><Textarea className="min-h-10 h-10" /></Field></div>, badText: 'Give a one-line box for a long answer.' }],
    behaviour: ['It resizes only in height, so the layout does not break.', 'The counter is visible from the start, not only at the limit.'], states: <div className="grid w-full max-w-2xl gap-5 sm:grid-cols-2"><Field label="Rest"><Textarea placeholder="What should this pilot prove?" /></Field><Field label="Error" error="Write one sentence at least."><Textarea /></Field></div>,
    style: inputStyle, code: `<Field label="Objective" helper="Up to 200 characters.">\n  <Textarea maxLength={200} />\n</Field>`,
    keys: [['Tab', 'Moves to the next field. It does not write a tab.'], ['Enter', 'Starts a new line.']], a11y: ['Say the limit in the helper, so it is read before writing.'], related: ['input', 'form-group'],
  },
  toast: {
    name: 'Toast', summary: 'A toast confirms that something happened, in a corner, and goes away by itself.',
    specimen: 'preview/component-toast.html', file: 'feedback.tsx', shadcn: 'sonner', Demo: () => <><Button onClick={() => toast('Pilot saved', { description: 'Changes are live for the team.' })}>Save pilot</Button><Button variant="outline" onClick={() => toast('Couldn’t save', { error: true, description: 'Network error.', action: { label: 'Retry', onClick: () => toast('Pilot saved', { description: 'The second try worked.' }) } })}>Save with an error</Button></>,
    when: ['To confirm an action that people just did.', 'To offer Undo for a short time.'], whenNot: ['For something people must read or answer. It may disappear before they see it.', 'To confirm a deletion. Use an alert dialog.', 'For an error that stays. Use a callout as well.'],
    variants: [{ name: 'Confirmation', node: <FakeToast t="Pilot saved" d="Changes are live." />, use: 'Lasts 5 seconds.' }, { name: 'Error', node: <FakeToast err t="Couldn’t save" d="Network error. Retry" />, use: 'Lasts 8 seconds, with a red edge. The same action is also on the page.' }],
    anatomy: [['Icon', 'Check or error.'], ['Title', 'What happened.'], ['Text and link (optional)', 'One sentence, one action.'], ['Close', 'Always present.']],
    rules: [{ good: <FakeToast t="Pilot saved" d="Changes are live for the team." />, goodText: 'Repeat the verb of the button: Save, saved.', bad: <FakeToast t="Success!" d="The operation was completed." />, badText: 'Celebrate without saying what happened.' }],
    behaviour: ['Bottom right on a computer. On a phone, above the tab bar.', 'Several toasts pile up, with the newest in front.', 'The timer stops while the pointer is over it.'],
    style: [['Container', 'width', '340px'], ['Container', 'border-radius', '12px'], ['Container', 'box-shadow', '--shadow-md'], ['Error', 'border-left', '3px --red'], ['Title', 'font', '13px / 500']],
    code: `import { toast, Toaster } from '@/components/ui/feedback'\n\n// once, at the root of the app\n<Toaster />\n\ntoast('Pilot saved', { description: 'Changes are live for the team.' })`,
    keys: [['Alt + T', 'Moves focus to the toasts.'], ['Escape', 'Leaves them.']], a11y: ['Toasts are announced in a polite live region.', 'Any action in a toast must also exist somewhere permanent.'], related: ['callout', 'alert-dialog'],
  },
}
