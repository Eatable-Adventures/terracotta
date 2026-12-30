export type NavItem = { id: string; label: string; words?: string }
export type NavSection = { id: string; label: string; icon: string; items: NavItem[] }
/** One list feeds the sidebar, the tab bar, the More sheet, search and the pager. */
export const NAV: NavSection[] = [
  { id: 'start', label: 'Get started', icon: 'rocket_launch', items: [
    { id: 'start-about', label: 'About Terracotta', words: 'principles brand intensity' },
    { id: 'start-designing', label: 'Designing', words: 'documents decks reports consulting which intensity' },
    { id: 'start-templates', label: 'Document templates', words: 'word google docs powerpoint slides a4 report pdf docx pptx download' },
    { id: 'start-developing', label: 'Developing', words: 'shadcn tailwind css install tokens code' },
    { id: 'start-claude', label: 'Claude skill', words: 'download install plugin ai agent' },
  ] },
  { id: 'foundations', label: 'Foundations', icon: 'palette', items: [
    { id: 'foundations-color', label: 'Colour', words: 'color palette tokens red cream contrast hex' },
    { id: 'foundations-typography', label: 'Typography', words: 'rubik font scale headline' },
    { id: 'foundations-spacing', label: 'Spacing and grid', words: 'layout columns baseline 8px margin gutter' },
    { id: 'foundations-shape', label: 'Shape and elevation', words: 'radius shadow rounded' },
    { id: 'foundations-light', label: 'Light point and gradients', words: 'yellow pulse hero' },
    { id: 'foundations-motion', label: 'Motion', words: 'animation duration' },
    { id: 'foundations-icons', label: 'Icons', words: 'material symbols' },
    { id: 'foundations-logo', label: 'Logo', words: 'wordmark app mark brand' },
    { id: 'foundations-voice', label: 'Voice and content', words: 'writing copy tone numbers dates' },
    { id: 'foundations-accessibility', label: 'Accessibility', words: 'contrast wcag keyboard' },
  ] },
  { id: 'components', label: 'Components', icon: 'widgets', items: [
    ['alert-dialog', 'Alert dialog', 'delete confirm destructive'], ['badge', 'Badge', 'pill tag status chip'], ['button', 'Button', 'cta action'],
    ['callout', 'Callout', 'inline alert notification banner'], ['card', 'Card', 'box tile metric'], ['checkbox', 'Checkbox, radio and switch', 'toggle selection'],
    ['date-field', 'Date field', 'calendar picker range'], ['dialog', 'Dialog', 'modal'], ['drawer', 'Drawer', 'sheet side panel'],
    ['empty-state', 'Empty state', 'no results zero'], ['form-group', 'Form group', 'label helper error field'], ['input', 'Input and search', 'text field'],
    ['loading', 'Loading', 'spinner skeleton progress'], ['number', 'Numeric stepper', 'number quantity unit'], ['popover', 'Popover and tooltip', 'menu hint'],
    ['segmented', 'Segmented control', 'tabs switcher'], ['select', 'Select and multi-select', 'dropdown combobox'], ['table', 'Table', 'data grid sort'],
    ['textarea', 'Textarea', 'long text'], ['toast', 'Toast', 'notification snackbar sonner'],
  ].map(([id, label, words]) => ({ id: 'components-' + id, label, words })) },
  { id: 'patterns', label: 'Patterns', icon: 'dashboard', items: [
    { id: 'patterns-navigation', label: 'Navigation', words: 'sidebar rail tab bar more sheet mobile iphone' },
    { id: 'patterns-forms', label: 'Forms', words: 'validation fields submit' },
    { id: 'patterns-feedback', label: 'Status and feedback', words: 'toast callout dialog empty which' },
  ] },
  { id: 'data', label: 'Data visualisation', icon: 'bar_chart', items: [
    { id: 'data-colour', label: 'The chart colour rule', words: 'color focus ramp neutral' },
    { id: 'data-charts', label: 'Chart types', words: 'bar line donut funnel sankey waterfall treemap radar gantt d3' },
    { id: 'data-maps', label: 'Maps', words: 'geography choropleth hubs flows' },
  ] },
  { id: 'slides', label: 'Presentations', icon: 'slideshow', items: [
    { id: 'slides-overview', label: 'Deck anatomy', words: 'cover agenda divider closing python ea_deck' },
    { id: 'slides-grids', label: 'Slide grids', words: 'layout columns rejilla' },
    { id: 'slides-elements', label: 'Element finder', words: 'visual piece intention ea_elementos' },
  ] },
]
export const ALL = NAV.flatMap(s => s.items.map(i => ({ ...i, section: s })))
export const sectionOf = (page: string) => NAV.find(s => s.items.some(i => i.id === page))
export const REPO = 'https://github.com/Eatable-Adventures/terracotta'
export const src = (path: string) => `${REPO}/blob/main/${path.split('/').map(encodeURIComponent).join('/')}`
