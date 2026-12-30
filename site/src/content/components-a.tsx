import * as React from 'react'
import type { Spec } from './types'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Card } from '@/components/ui/card'
import { Checkbox, Radio, RadioGroup, Switch } from '@/components/ui/choice'
import { Field, Input, Label } from '@/components/ui/field'
import { Icon } from '@/components/icon'
import { Callout, EmptyState, toast } from '@/components/ui/feedback'
import { AlertDialog, AlertDialogAction, AlertDialogCancel, AlertDialogContent, AlertDialogTrigger, Dialog, DialogClose, DialogContent, DialogFooter, DialogTrigger, Popover, PopoverContent, PopoverTrigger, Sheet, SheetContent, SheetTrigger } from '@/components/ui/overlay'
import { Calendar } from '@/components/ui/calendar'
import { Segmented } from '@/components/ui/segmented'
import { Progress } from '@/components/ui/feedback'
import { format } from 'date-fns'
import type { DateRange } from 'react-day-picker'

/** A flat picture of a dialog, for examples that must not open anything. */
export const Mock = ({ title, text, children }: { title: string; text: string; children: React.ReactNode }) => (
  <div className="w-full max-w-[320px] rounded-lg bg-white p-4 shadow-[var(--shadow-lg)]"><div className="text-[16px]">{title}</div><p className="mt-1.5 text-[13px] leading-[1.5] text-fg2">{text}</p><div className="mt-4 flex justify-end gap-2">{children}</div></div>
)

function ButtonDemo() {
  const [variant, setV] = React.useState<'default' | 'cta' | 'outline' | 'ghost'>('default')
  const [size, setS] = React.useState<'default' | 'sm'>('default')
  const [icon, setI] = React.useState(false), [disabled, setD] = React.useState(false)
  return (
    <div className="grid w-full gap-6">
      <div className="grid min-h-28 place-items-center"><Button variant={variant} size={size} disabled={disabled}>{icon && <Icon name="add" size={size === 'sm' ? 16 : 18} />}{variant === 'cta' ? 'Let’s Beat' : 'Create pilot'}</Button></div>
      <div className="flex flex-wrap items-center justify-center gap-x-6 gap-y-3 border-t pt-5">
        <Segmented label="Variant" value={variant} onChange={setV} options={[{ value: 'default', label: 'Primary' }, { value: 'cta', label: 'CTA' }, { value: 'outline', label: 'Outline' }, { value: 'ghost', label: 'Ghost' }]} />
        <Segmented label="Size" value={size} onChange={setS} options={[{ value: 'default', label: 'Medium' }, { value: 'sm', label: 'Small' }]} />
        <label className="flex items-center gap-2 text-[14px]"><Switch checked={icon} onCheckedChange={setI} />Icon</label>
        <label className="flex items-center gap-2 text-[14px]"><Switch checked={disabled} onCheckedChange={setD} />Disabled</label>
      </div>
    </div>
  )
}
function ChoiceDemo() {
  const [v, set] = React.useState('grow')
  return (
    <div className="grid w-full max-w-lg gap-8 sm:grid-cols-3">
      <fieldset className="m-0 grid content-start gap-3 border-0 p-0"><legend className="mb-3 p-0 text-[13px] font-medium">Sectors</legend>{['Ingredients', 'Agritech', 'Foodtech'].map((x, i) => <label key={x} className="flex items-center gap-2.5 text-[14px]"><Checkbox defaultChecked={i === 0} />{x}</label>)}</fieldset>
      <div><div id="stage-l" className="mb-3 text-[13px] font-medium">Stage</div><RadioGroup aria-labelledby="stage-l" value={v} onValueChange={set}>{[['seed', 'Seed'], ['grow', 'Growth'], ['scale', 'Scale']].map(([k, l]) => <label key={k} className="flex items-center gap-2.5 text-[14px]"><Radio value={k} />{l}</label>)}</RadioGroup></div>
      <div className="grid content-start gap-3"><div className="text-[13px] font-medium">Alerts</div><label className="flex items-center gap-2.5 text-[14px]"><Switch defaultChecked />Weekly summary</label><label className="flex items-center gap-2.5 text-[14px]"><Switch />New matches</label></div>
    </div>
  )
}
export function DateField({ range }: { range?: boolean }) {
  const [d, setD] = React.useState<Date | undefined>(new Date(2027, 1, 15))
  const [r, setR] = React.useState<DateRange | undefined>({ from: new Date(2027, 1, 8), to: new Date(2027, 1, 19) })
  const [open, set] = React.useState(false)
  const id = React.useId(), f = (x?: Date) => (x ? format(x, 'd MMM yyyy') : '…')
  return (
    <div className="flex w-full max-w-60 flex-col gap-1.5"><Label id={id}>{range ? 'Pilot window' : 'Pilot start'}</Label>
      <Popover open={open} onOpenChange={set}>
        <PopoverTrigger aria-labelledby={id + ' ' + id + 'v'} className="flex h-10 items-center gap-2.5 rounded-md border border-input bg-white px-[13px] text-[14px] hover:border-fg4 data-[state=open]:border-red data-[state=open]:shadow-[var(--eav-ring-soft)]"><Icon name="calendar_today" size={19} className="text-fg3" /><span id={id + 'v'}>{range ? `${f(r?.from)} to ${f(r?.to)}` : d ? f(d) : 'Choose a date'}</span></PopoverTrigger>
        <PopoverContent aria-label="Calendar">{range ? <Calendar mode="range" selected={r} onSelect={setR} defaultMonth={r?.from} /> : <Calendar mode="single" selected={d} onSelect={x => { setD(x); set(false) }} defaultMonth={d} />}</PopoverContent>
      </Popover>
    </div>
  )
}
const StaticDate = ({ v }: { v: string }) => <div className="flex h-10 w-52 items-center gap-2.5 rounded-md border border-input bg-white px-3 text-[14px]"><Icon name="calendar_today" size={19} className="text-fg3" />{v}</div>

export const A: Record<string, Spec> = {
  button: {
    name: 'Button', summary: 'A button starts an action. It is a pill, and the primary one answers the pointer with a soft red pulse: the heartbeat of the brand.',
    specimen: 'preview/component-buttons.html', file: 'button.tsx', shadcn: 'button', Demo: ButtonDemo,
    when: ['To start an action: create, save, send, delete.', 'To move a task to its next step.', 'To close a page with one clear request, with the CTA variant.'],
    whenNot: ['To move to another page inside a sentence. Use a link.', 'To switch between views of the same content. Use a segmented control.', 'To turn a setting on or off. Use a switch.'],
    variants: [
      { name: 'Primary', node: <Button>Create pilot</Button>, use: 'The main action of the view. One per view or dialog.' },
      { name: 'CTA', node: <Button variant="cta">Let’s Beat</Button>, use: 'Closings and moments of depth, in burgundy. Rare inside a product.' },
      { name: 'Outline', node: <Button variant="outline">Export</Button>, use: 'A second action that still matters, next to a primary one.' },
      { name: 'Ghost', node: <Button variant="ghost">Cancel</Button>, use: 'Low-weight actions: cancel, clear filters, toolbars.' },
    ],
    anatomy: [['Container', 'A pill. It never stretches just to fill space.'], ['Label', 'A verb and an object, in sentence case.'], ['Icon (optional)', 'One Material Symbol before the label, 18px.']],
    rules: [
      { good: <><Button variant="ghost">Cancel</Button><Button>Save changes</Button></>, goodText: 'Give each view one primary button, so the main action is clear.', bad: <><Button>Cancel</Button><Button>Save changes</Button></>, badText: 'Put two primary buttons side by side. They compete, and neither one leads.' },
      { good: <Button><Icon name="download" size={18} />Download report</Button>, goodText: 'Name the action and its object.', bad: <Button>OK</Button>, badText: 'Use a label that only makes sense after reading the text above it.' },
      { good: <Button variant="cta">Let’s Beat</Button>, goodText: 'Keep burgundy for closings.', bad: <Button style={{ background: 'var(--yellow)', color: '#1E1E1E' }}>Create pilot</Button>, badText: 'Colour a button yellow or orange. Yellow is only the light point, and orange only a step in the gradient.' },
    ],
    content: ['Sentence case: “Create pilot”, not “Create Pilot”.', 'Two or three words. If it needs more, the explanation belongs in the text above.', 'The label of a dialog button repeats the verb of the dialog title.'],
    behaviour: ['On hover the primary button darkens to the strong red and the pulse appears. It does not grow or move.', 'While an action runs, keep the button in place and show a spinner inside it.', 'In a footer, actions sit on the right and the primary one comes last.'],
    states: <><Button>Rest</Button><Button className="!bg-red-strong shadow-[var(--pulse-red-on)]">Hover</Button><Button className="outline-2 outline-offset-2 outline-red">Focus</Button><Button disabled>Disabled</Button></>,
    style: [['Container', 'border-radius', '--radius-pill'], ['Primary', 'background', '--red'], ['Primary, hover', 'background', '--brand-strong'], ['Primary, hover', 'box-shadow', '--pulse-red-on'], ['CTA', 'background', '--burgundy'], ['CTA', 'color', '--cream'], ['Outline', 'border and text', '--red'], ['Outline, hover', 'background', '--brand-tint'], ['Ghost, hover', 'background', '--cream'], ['Label', 'font', '14px / 500'], ['Medium', 'padding', '10px 18px'], ['Small', 'padding', '7px 14px'], ['Disabled', 'opacity', '40%']],
    code: `import { Button } from '@/components/ui/button'\n\n<Button>Create pilot</Button>\n<Button variant="outline" size="sm">Export</Button>\n<Button variant="cta">Let’s Beat</Button>`,
    keys: [['Tab', 'Moves focus to the button.'], ['Enter or Space', 'Runs the action.']],
    a11y: ['White on red has a contrast of 5.9:1, and cream on burgundy is higher still.', 'An icon-only button needs an accessible name and a tooltip.', 'Do not remove the focus ring. It is red and always visible.'],
    related: ['segmented', 'dialog', 'loading'],
  },
  badge: {
    name: 'Badge', summary: 'A badge gives a status or a category in one or two words, next to the thing it describes.',
    specimen: 'preview/component-badges.html', file: 'badge.tsx', shadcn: 'badge',
    Demo: () => <><Badge dot>Live</Badge><Badge variant="cream">In progress</Badge><Badge variant="outline">Draft</Badge><Badge variant="burgundy">Closed</Badge><Badge variant="outline"><Icon name="science" size={14} />Validation</Badge></>,
    when: ['To show the state of an item in a table, a card or a header.', 'To tag an item with a category.'],
    whenNot: ['To start an action. Use a button.', 'To explain a problem. Use a callout, which has room for the reason.'],
    variants: [
      { name: 'Red', node: <Badge dot>Live</Badge>, use: 'The active state, the one to notice. Add the dot for something running now.' },
      { name: 'Cream', node: <Badge variant="cream">In progress</Badge>, use: 'A state on its way. Calm.' },
      { name: 'Outline', node: <Badge variant="outline">Draft</Badge>, use: 'Neutral states and category tags, with an optional icon.' },
      { name: 'Burgundy', node: <Badge variant="burgundy">Closed</Badge>, use: 'Finished or closed.' },
    ],
    anatomy: [['Pill', 'Fully rounded, 24px high.'], ['Dot or icon (optional)', 'A 7px dot for a live status, or a 14px icon for a category.'], ['Label', 'One or two words.']],
    rules: [
      { good: <><Badge dot>Live</Badge><Badge variant="cream">In progress</Badge><Badge variant="outline">Draft</Badge></>, goodText: 'Keep red for the state that matters most in the list.', bad: <><Badge>Live</Badge><Badge>In progress</Badge><Badge>Draft</Badge></>, badText: 'Make every badge red. If everything stands out, nothing does.' },
      { good: <Badge variant="cream">In progress</Badge>, goodText: 'Use the four approved styles.', bad: <Badge style={{ background: '#3B82F6' }}>In progress</Badge>, badText: 'Add blue, purple or amber to tell more states apart. The word already does that.' },
    ],
    content: ['Initial capital: “In progress”.', 'Use the same word for the same state across the product.'],
    behaviour: ['A badge is static. It does not react to hover or focus.', 'It never wraps. If the text does not fit, it is not a badge.'],
    style: [['Container', 'border-radius', '--radius-pill'], ['Label', 'font', '11px / 500'], ['Red', 'background', '--red'], ['Cream', 'background', '--cream'], ['Outline', 'border', '--input'], ['Burgundy', 'background', '--burgundy']],
    code: `import { Badge } from '@/components/ui/badge'\n\n<Badge dot>Live</Badge>\n<Badge variant="cream">In progress</Badge>\n<Badge variant="burgundy">Closed</Badge>`,
    keys: [], a11y: ['The word carries the meaning. The colour only supports it.', 'If a badge changes while the page is open, announce the change in a live region.'],
    related: ['table', 'callout'],
  },
  callout: {
    name: 'Callout', summary: 'A callout is a message that stays in the page, close to what it talks about, until the situation changes.',
    specimen: 'preview/component-callout.html', file: 'feedback.tsx', shadcn: 'alert',
    Demo: () => <div className="grid w-full max-w-xl gap-3"><Callout title="Pilot window opens on 1 July">Startups can be matched with partners until 15 August.</Callout><Callout tone="warning" title="Two milestones are overdue">Update progress to keep the partner dashboard accurate.</Callout><Callout tone="error" title="Sync with the CRM failed">Startup records may be out of date. Reconnect to update them.</Callout></div>,
    when: ['To give context that people need while they work on the page.', 'To report a problem that lasts, with the way to fix it.'],
    whenNot: ['To confirm that something worked. Use a toast.', 'To ask before a destructive action. Use an alert dialog.', 'To mark one wrong field. Put the error in its form group.'],
    variants: [
      { name: 'Info', node: <Callout title="Window opens on 1 July" />, use: 'Neutral context, on cream.' },
      { name: 'Warning', node: <Callout tone="warning" title="Two milestones are overdue" />, use: 'Something needs attention soon. White, with an icon.' },
      { name: 'Error', node: <Callout tone="error" title="Sync failed" />, use: 'Something is broken now. Red tint, icon and text.' },
    ],
    anatomy: [['Icon', 'Says the type before the text is read.'], ['Title', 'What happened, in one line.'], ['Text (optional)', 'The effect, and what to do next.']],
    rules: [
      { good: <Callout tone="error" title="Sync with the CRM failed">Reconnect to update the records.</Callout>, goodText: 'Say what happened and how to fix it.', bad: <Callout tone="error" title="Error 502">Something went wrong.</Callout>, badText: 'Leave people with a code and no next step.' },
      { good: <Callout tone="warning" title="Two milestones are overdue" />, goodText: 'Keep the warning white and let the icon do the work.', bad: <div className="rounded-md px-4 py-3 text-[13px] font-medium" style={{ background: 'var(--yellow)' }}>Two milestones are overdue</div>, badText: 'Fill it with yellow. Yellow is the light point, not a warning colour.' },
    ],
    content: ['Title of up to eight words, without a full stop.', 'Text of up to two sentences.'],
    behaviour: ['It stays until the cause is gone. It has no timer.', 'Place it above the content it affects. Show one at a time when you can.'],
    style: [['Container', 'border-radius', '--radius-md'], ['Info', 'background', '--cream'], ['Error', 'background', '--brand-tint'], ['Error', 'border-left', '3px --red'], ['Icon', 'size', '20px'], ['Text', 'font', '13px / 400']],
    code: `import { Callout } from '@/components/ui/feedback'\n\n<Callout tone="error" title="Sync with the CRM failed">\n  Startup records may be out of date. Reconnect to update them.\n</Callout>`,
    keys: [], a11y: ['An error callout that appears after loading uses role="alert", so screen readers announce it.', 'The icon, the title and the position carry the type, not only the colour.', 'The original specimen draws the warning icon in yellow, which has low contrast on white. This page uses ink.'],
    related: ['toast', 'alert-dialog', 'form-group'],
  },
  card: {
    name: 'Card', summary: 'A card groups what belongs together. White is for working content, and cream marks the one block to read first.',
    specimen: 'preview/component-cards.html', file: 'card.tsx', shadcn: 'card',
    Demo: () => <div className="grid w-full gap-4 sm:grid-cols-[1fr_1.3fr_.8fr]"><Card><span className="grid size-10 place-items-center rounded-full bg-tint text-red"><Icon name="cardiology" size={22} /></span><h3 className="mt-3 text-[17px] leading-5">Detect the obstacle</h3><p className="mt-2 text-[13px] leading-[1.5] text-fg2">Find what blocks adoption and where decisions stop.</p></Card><Card tone="cream" className="flex flex-col justify-center"><div className="eyebrow eyebrow-red text-[11px]">Highlighted block</div><div className="mt-2 text-[17px] leading-[1.35]">When a startup joins, it already knows <b className="font-bold">which company it will pilot with.</b></div></Card><Card className="flex flex-col justify-center"><div className="text-[40px] font-medium leading-none tabular-nums">70+</div><div className="mt-2 text-[12px] text-fg2">companies with real projects</div></Card></div>,
    when: ['To group a title, text and actions about one thing.', 'To show sibling items in a row, with the same structure.', 'To highlight one block with cream.'],
    whenNot: ['To compare many items on the same fields. Use a table.', 'Around a whole section. White space already separates it.'],
    variants: [
      { name: 'White', node: <Card className="w-full text-[13px]">Working content</Card>, use: 'The default. Hairline border and a very soft shadow.' },
      { name: 'Cream', node: <Card tone="cream" className="w-full text-[13px]">One highlighted block</Card>, use: 'An editorial pause. One per view.' },
    ],
    anatomy: [['Container', 'Rounded at 16px, with a hairline border.'], ['Icon or eyebrow (optional)', 'A short signal of the topic.'], ['Title and text', 'One idea.'], ['Action (optional)', 'At most one.']],
    rules: [
      { good: <><Card className="w-24 text-[13px]">Agritech</Card><Card className="w-24 text-[13px]">Foodtech</Card><Card tone="cream" className="w-24 text-[13px]">Next step</Card></>, goodText: 'Use cream once, for the block to read first.', bad: <><Card tone="cream" className="w-24 text-[13px]">Agritech</Card><Card tone="cream" className="w-24 text-[13px]">Foodtech</Card><Card tone="cream" className="w-24 text-[13px]">Next step</Card></>, badText: 'Make every card cream. The highlight disappears.' },
      { good: <Card className="w-52 text-[13px]"><b className="font-medium">Cold-chain validation</b><div className="mt-1 text-fg2">Build phase, Verona</div></Card>, goodText: 'Keep one level of card, and separate with space inside it.', bad: <Card className="w-52"><Card className="text-[13px]"><Card className="p-2">Cold chain</Card></Card></Card>, badText: 'Put cards inside cards.' },
    ],
    behaviour: ['Sibling cards have the same height and the same order of fields.', 'If the whole card is a link, the ground moves to cream on hover. The card does not grow.', 'The rounding goes away only when a block touches the edge of the format.', 'In decks, support blocks use neutral grey (#F3F3F3) instead of cream.'],
    style: [['Container', 'border-radius', '--radius-lg'], ['Container', 'border', '1px --border-1'], ['White', 'box-shadow', '--shadow-sm'], ['Cream', 'background', '--cream'], ['Container', 'padding', '18px'], ['Title', 'font', '17px / 500']],
    code: `import { Card } from '@/components/ui/card'\n\n<Card>…</Card>\n<Card tone="cream">…</Card>`,
    keys: [['Tab', 'Moves to the links or buttons inside. A static card takes no focus.']], a11y: ['Use a real heading for the title, at the right level for the page.', 'If the whole card is a link, its name is the title and not all the text inside.'],
    related: ['table', 'empty-state'],
  },
  checkbox: {
    name: 'Checkbox, radio and switch', summary: 'Three ways to choose. Checkbox for several, radio for only one, switch for a change that applies at once.',
    specimen: 'preview/component-checkbox-radio.html', file: 'choice.tsx', shadcn: 'checkbox radio-group switch', Demo: ChoiceDemo,
    when: ['Checkbox: choose none, one or several options.', 'Radio: choose exactly one from two to five options.', 'Switch: turn one setting on or off, with immediate effect.'],
    whenNot: ['More than five exclusive options. Use a select.', 'A switch inside a form that needs Save. Use a checkbox.', 'Two or three views of the same content. Use a segmented control.'],
    variants: [
      { name: 'Checkbox', node: <label className="flex items-center gap-2 text-[14px]"><Checkbox defaultChecked />Ingredients</label>, use: 'Several answers are valid.' },
      { name: 'Radio', node: <RadioGroup defaultValue="a" aria-label="Example"><label className="flex items-center gap-2 text-[14px]"><Radio value="a" />Growth</label></RadioGroup>, use: 'One answer is valid.' },
      { name: 'Switch', node: <label className="flex items-center gap-2 text-[14px]"><Switch defaultChecked />Alerts</label>, use: 'On or off, now.' },
    ],
    anatomy: [['Control', '18px, or a 38 × 22px switch. EAV Red when on.'], ['Label', 'Always visible, and part of the click area.'], ['Group title', 'Says what the options are about.']],
    rules: [
      { good: <label className="flex items-center gap-2 text-[14px]"><Switch defaultChecked />Weekly summary</label>, goodText: 'Name the thing that is on.', bad: <label className="flex items-center gap-2 text-[14px]"><Switch defaultChecked />Do not send summary</label>, badText: 'Write the label as a negative. Nobody knows what “on” means.' },
      { good: <RadioGroup defaultValue="b"><label className="flex items-center gap-2 text-[14px]"><Radio value="a" />Seed</label><label className="flex items-center gap-2 text-[14px]"><Radio value="b" />Growth</label></RadioGroup>, goodText: 'Stack the options, so the list is easy to scan.', bad: <div className="flex flex-wrap gap-2 text-[14px]"><label className="flex items-center gap-2"><Checkbox defaultChecked />Yes</label><label className="flex items-center gap-2"><Checkbox />No</label></div>, badText: 'Use checkboxes for answers that exclude each other.' },
    ],
    behaviour: ['A radio group starts with an option chosen when there is a safe default.', 'A click on the label changes the control.', 'A switch gives feedback at once. If the change fails, it goes back and a toast says why.'],
    states: <><label className="flex items-center gap-2 text-[14px]"><Checkbox />Off</label><label className="flex items-center gap-2 text-[14px]"><Checkbox defaultChecked />On</label><label className="flex items-center gap-2 text-[14px]"><Checkbox disabled />Disabled</label><label className="flex items-center gap-2 text-[14px]"><Switch disabled defaultChecked />Disabled, on</label></>,
    style: [['On', 'background', '--red'], ['Off', 'border', '--fg3'], ['Switch, off', 'background', '--fg3'], ['Label', 'font', '14px / 400'], ['Disabled', 'opacity', '40%']],
    code: `import { Checkbox, Radio, RadioGroup, Switch } from '@/components/ui/choice'\n\n<label className="flex items-center gap-2">\n  <Checkbox /> Ingredients\n</label>\n\n<RadioGroup defaultValue="growth">\n  <label><Radio value="growth" /> Growth</label>\n</RadioGroup>`,
    keys: [['Tab', 'Moves to the control. A radio group is one stop.'], ['Space', 'Changes a checkbox or a switch.'], ['Arrow keys', 'Move between the options of a radio group.']],
    a11y: ['Group related options with a fieldset and a legend, or with aria-labelledby.', 'The border of an empty control needs 3:1 contrast. This page uses the darker warm grey for that.'],
    related: ['select', 'segmented', 'form-group'],
  },
  'date-field': {
    name: 'Date field', summary: 'A date field opens a calendar to choose one day or a range.',
    specimen: 'preview/component-datefield.html', file: 'calendar.tsx', shadcn: 'calendar popover', Demo: () => <div className="flex w-full flex-wrap justify-center gap-8"><DateField /><DateField range /></div>,
    when: ['To choose a day near today, where the weekday helps.', 'To choose the start and end of a phase or a pilot.'],
    whenNot: ['For a distant date, such as a birth date. Use a text input with the format as helper.', 'For a month or a quarter. Use a select.'],
    anatomy: [['Label', 'Says which date it is.'], ['Field', 'Calendar icon and the chosen date.'], ['Calendar', 'Opens below, and the week starts on Monday.']],
    rules: [{ good: <StaticDate v="15 Feb 2027" />, goodText: 'Write the month in letters. It reads the same in every country.', bad: <StaticDate v="02/03/27" />, badText: 'Use a short numeric date in English text. It can be February or March.' }],
    content: ['In English product text: “15 Feb 2027”.', 'In decks, the presentation rules ask for DD-MM-YYYY: “15-02-2027”.'],
    behaviour: ['The calendar opens on the month of the chosen date.', 'Choosing a single day closes the calendar. A range stays open until it is complete.', 'Escape closes it and focus returns to the field.'],
    style: [['Field', 'border', '--input'], ['Field, open', 'border', '--red'], ['Chosen day', 'background', '--red'], ['Range and today', 'background', '--cream'], ['Calendar', 'box-shadow', '--shadow-lg']],
    code: `import { Calendar } from '@/components/ui/calendar'\nimport { Popover, PopoverContent, PopoverTrigger } from '@/components/ui/overlay'\n\n<Popover>\n  <PopoverTrigger>{format(date, 'd MMM yyyy')}</PopoverTrigger>\n  <PopoverContent>\n    <Calendar mode="single" selected={date} onSelect={setDate} />\n  </PopoverContent>\n</Popover>`,
    keys: [['Enter or Space', 'Opens the calendar, or chooses the day in focus.'], ['Arrow keys', 'Move by day and by week.'], ['Page Up, Page Down', 'Change the month.'], ['Escape', 'Closes the calendar.']],
    a11y: ['Each day has its full date as its name.', 'Accept typed dates as well when people enter many of them.'], related: ['form-group', 'popover', 'input'],
  },
  dialog: {
    name: 'Dialog', summary: 'A dialog holds one short task and stops the rest of the page until it is done or closed.',
    specimen: 'preview/component-dialog.html', file: 'overlay.tsx', shadcn: 'dialog',
    Demo: () => <Dialog><DialogTrigger asChild><Button>New pilot</Button></DialogTrigger><DialogContent title="New pilot" description="Connect a startup with a corporate partner to launch a validation pilot."><Field label="Pilot name" helper="Use the format technology, partner." className="mt-4"><Input placeholder="Precision fermentation, Demo Client" /></Field><DialogFooter><DialogClose asChild><Button variant="ghost">Cancel</Button></DialogClose><DialogClose asChild><Button onClick={() => toast('Pilot created', { description: 'This is a demo: nothing was saved.' })}>Create pilot</Button></DialogClose></DialogFooter></DialogContent></Dialog>,
    when: ['To create or edit something with one to five fields.', 'When the task needs full attention and is short.'],
    whenNot: ['To confirm a deletion. Use an alert dialog, which a click outside does not close.', 'To look at a record without losing the list. Use a drawer.', 'For a long form. Give it a page.'],
    anatomy: [['Scrim', 'Darkens the page behind.'], ['Title and close', 'Names the task. Always closable.'], ['Body', 'One task.'], ['Footer', 'Cancel, then the primary action, on the right.']],
    rules: [{ good: <Mock title="New pilot" text="Connect a startup with a partner."><Button size="sm" variant="ghost">Cancel</Button><Button size="sm">Create pilot</Button></Mock>, goodText: 'Repeat the verb of the task in the button.', bad: <Mock title="Notice" text="Do you want to create the pilot?"><Button size="sm">No</Button><Button size="sm">Yes</Button></Mock>, badText: 'Answer with Yes and No. People have to read everything to know what each one does.' }],
    behaviour: ['Focus moves into the dialog and stays there. On closing, it returns to the button that opened it.', 'Escape, the close button and a click on the scrim close it. If there are unsaved changes, ask first.', 'Never open one dialog on top of another.'],
    style: [['Container', 'width', '440px'], ['Container', 'border-radius', '--radius-lg'], ['Container', 'box-shadow', '--shadow-lg'], ['Scrim', 'background', 'rgba(30,30,30,.35)'], ['Title', 'font', '18px / 400']],
    code: `<Dialog>\n  <DialogTrigger asChild><Button>New pilot</Button></DialogTrigger>\n  <DialogContent title="New pilot" description="…">\n    <Field label="Pilot name"><Input /></Field>\n    <DialogFooter>…</DialogFooter>\n  </DialogContent>\n</Dialog>`,
    keys: [['Tab', 'Moves between the controls of the dialog, without leaving it.'], ['Escape', 'Closes the dialog.']], a11y: ['The title is the accessible name of the dialog.', 'The page behind cannot be reached by keyboard or screen reader while it is open.'], related: ['alert-dialog', 'drawer', 'form-group'],
  },
  'alert-dialog': {
    name: 'Alert dialog', summary: 'An alert dialog asks for a clear answer before something that cannot be undone.',
    specimen: 'preview/component-alertdialog.html', file: 'overlay.tsx', shadcn: 'alert-dialog',
    Demo: () => <AlertDialog><AlertDialogTrigger asChild><Button variant="outline"><Icon name="delete" size={18} />Delete pilot</Button></AlertDialogTrigger><AlertDialogContent title="Delete pilot?" description="“Precision fermentation” and its milestones will be removed for good. This cannot be undone."><AlertDialogCancel asChild><Button variant="ghost">Cancel</Button></AlertDialogCancel><AlertDialogAction asChild><Button>Delete pilot</Button></AlertDialogAction></AlertDialogContent></AlertDialog>,
    when: ['Before deleting data for good.', 'Before a step with consequences for other people, such as sending or publishing.'],
    whenNot: ['When the action can be undone. Do it, and offer Undo in a toast.', 'To give information. Use a callout or a dialog.'],
    anatomy: [['Icon', 'Warning, on red tint.'], ['Title', 'The action, as a question.'], ['Text', 'What will be lost, by name.'], ['Actions', 'Cancel, then the destructive action.']],
    rules: [{ good: <Mock title="Delete pilot?" text="“Cold-chain validation” and its 4 milestones will be removed."><Button size="sm" variant="ghost">Cancel</Button><Button size="sm">Delete pilot</Button></Mock>, goodText: 'Name the item and the consequence.', bad: <Mock title="Are you sure?" text="This action may have consequences."><Button size="sm" variant="ghost">Cancel</Button><Button size="sm">Accept</Button></Mock>, badText: 'Ask a general question. People accept it without reading.' }],
    behaviour: ['A click outside does not close it. The answer has to be explicit.', 'Focus starts on Cancel, the safe option.', 'Never replace it with a toast: a toast goes away by itself.'],
    style: [['Icon', 'background', '--brand-tint'], ['Icon', 'color', '--red'], ['Container', 'border-radius', '--radius-lg'], ['Destructive action', 'background', '--red'], ['Title', 'font', '18px / 400']],
    code: `<AlertDialog>\n  <AlertDialogTrigger asChild><Button variant="outline">Delete pilot</Button></AlertDialogTrigger>\n  <AlertDialogContent title="Delete pilot?" description="…">\n    <AlertDialogCancel asChild><Button variant="ghost">Cancel</Button></AlertDialogCancel>\n    <AlertDialogAction asChild><Button>Delete pilot</Button></AlertDialogAction>\n  </AlertDialogContent>\n</AlertDialog>`,
    keys: [['Tab', 'Moves between Cancel and the action.'], ['Escape', 'Cancels.']], a11y: ['It uses role="alertdialog", so the title and the text are read when it opens.', 'Terracotta has no separate red for danger: the icon, the title and the verb carry it.'], related: ['dialog', 'toast'],
  },
  drawer: {
    name: 'Drawer', summary: 'A drawer opens from the side with the detail of an item, and the list stays in place behind it.',
    specimen: 'preview/component-drawer.html', file: 'overlay.tsx', shadcn: 'sheet',
    Demo: () => <Sheet><SheetTrigger asChild><Button variant="outline">Open record</Button></SheetTrigger><SheetContent title="Cold-chain validation"><div className="grid gap-5 overflow-y-auto p-5 text-[14px]"><Badge variant="cream">In progress</Badge>{[['Hub', 'Verona'], ['Phase', 'Build'], ['Partner', 'Demo Client']].map(([a, b]) => <div key={a}><div className="label text-fg2">{a}</div><div className="mt-1">{b}</div></div>)}<div className="grid gap-2"><div className="flex justify-between"><span>Milestones</span><span className="tabular-nums">3 of 5</span></div><Progress value={60} label="Milestones done" /></div></div><div className="mt-auto flex justify-end gap-2 border-t p-4"><Button variant="ghost">Edit</Button><Button>Open pilot</Button></div></SheetContent></Sheet>,
    when: ['To look at a record from a table and go on to the next one.', 'For a set of filters too large for a popover.'],
    whenNot: ['For a short, blocking task. Use a dialog.', 'For content people visit often or share by link. Give it a page.'],
    anatomy: [['Header', 'Name of the record, and close.'], ['Body', 'Scrolls on its own.'], ['Footer (optional)', 'Actions, always visible.']],
    rules: [{ good: <div className="relative h-36 w-full max-w-72 overflow-hidden rounded-md border bg-white"><div className="grid gap-2 p-3">{[1, 2, 3, 4].map(i => <div key={i} className="h-3 w-3/4 rounded bg-fill" />)}</div><div className="absolute inset-y-0 right-0 w-1/3 border-l bg-white shadow-[var(--shadow-lg)]" /></div>, goodText: 'Let the list show behind, so people keep their place.', bad: <div className="relative h-36 w-full max-w-72 overflow-hidden rounded-md border bg-white"><div className="absolute inset-y-0 right-0 w-[96%] border-l bg-white shadow-[var(--shadow-lg)]" /></div>, badText: 'Cover the whole page. At that size, it is a page.' }],
    behaviour: ['It slides in 250ms, and does not slide when the person asks for less motion.', 'Escape, close and a click outside close it.', 'Below 768px, a bottom sheet is easier to reach with the thumb.'],
    style: [['Container', 'width', '380px'], ['Container', 'background', '--paper'], ['Container', 'box-shadow', '--shadow-lg'], ['Bottom sheet', 'border-radius', '--radius-xl'], ['Motion', 'duration', '250ms']],
    code: `<Sheet>\n  <SheetTrigger asChild><Button variant="outline">Open record</Button></SheetTrigger>\n  <SheetContent title="Cold-chain validation">…</SheetContent>\n</Sheet>`,
    keys: [['Tab', 'Moves inside the drawer.'], ['Escape', 'Closes it and returns focus to the row.']], a11y: ['It is a dialog for assistive technology: it has a title and keeps focus inside.'], related: ['dialog', 'table'],
  },
  'empty-state': {
    name: 'Empty state', summary: 'An empty state explains why there is nothing here and gives one way forward.',
    specimen: 'preview/component-empty-state.html', file: 'feedback.tsx', shadcn: 'none (built in this site)',
    Demo: () => <div className="w-full max-w-lg"><EmptyState icon="storefront" title="No startups yet" action={<Button size="sm">Add first startup</Button>}>Add the first startup to this hub to start matching it with corporate pilots.</EmptyState></div>,
    when: ['The first time, before there is any data.', 'When a search or a filter finds nothing.', 'When everything is done and the list is empty.'],
    whenNot: ['While data loads. Use a skeleton.', 'When data failed to load. Use an error callout with Retry.'],
    variants: [
      { name: 'First use', node: <Icon name="storefront" size={32} className="text-fg4" />, use: 'Icon, title, one sentence and a primary button.' },
      { name: 'No results', node: <Icon name="search_off" size={32} className="text-fg4" />, use: 'One line that repeats the search, and “Clear filters”.' },
    ],
    anatomy: [['Icon', '44px, in light warm grey.'], ['Title', 'The fact: “No startups yet”.'], ['Text', 'What people gain by acting.'], ['Action', 'Only one.']],
    rules: [{ good: <div className="text-center text-[13px]"><div className="text-[16px]">No results</div><div className="mt-1 text-fg2">No startups match “Series B, Iberia”.</div><Button size="sm" variant="ghost" className="mt-2 text-red">Clear filters</Button></div>, goodText: 'Say what was searched and how to go back.', bad: <div className="text-center text-[13px]"><div className="text-[16px]">Oops!</div><div className="mt-1 text-fg2">Nothing to see here.</div></div>, badText: 'Make a joke and leave people without a next step.' }],
    behaviour: ['It takes the place of the content, with a similar height, so the page does not jump.', 'It goes away with the first item.'],
    style: [['Container', 'border', '1px --border-1'], ['Container', 'border-radius', '--radius-lg'], ['Icon', 'color', '--fg4'], ['Title', 'font', '18px / 400'], ['Text', 'font', '13px / 400']],
    code: `<EmptyState icon="storefront" title="No startups yet"\n  action={<Button size="sm">Add first startup</Button>}>\n  Add the first startup to this hub to start matching it.\n</EmptyState>`,
    keys: [['Tab', 'Moves to the action.']], a11y: ['The icon is decorative and hidden from screen readers.', 'After a search, announce “No results” in a live region.'], related: ['loading', 'callout'],
  },
}
