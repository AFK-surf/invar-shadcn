// The navigation components' parity cases (Tabs, ...): see scripts/shadcn_cases.mjs for what a case says. Their Invar
// twins are in packages/shadcn_twins/src/parity_navigation.pion.

const LIST = '[data-slot=tabs-list]';
const TABS = '[data-slot=tabs]';
const LIST_CELL = [360, 64];
const trig = (example, text) => ({ example, sel: '[data-slot=tabs-trigger]', text });
const tabsCases = [
  { id: 'basic', cell: LIST_CELL, find: { example: 'Basic', sel: LIST } },
  { id: 'line', cell: LIST_CELL, find: { example: 'Line', sel: LIST } },
  { id: 'disabled', cell: LIST_CELL, find: { example: 'Disabled', sel: LIST } },
  { id: 'icons', cell: LIST_CELL, find: { example: 'With Icons', sel: LIST } },
  { id: 'icon-only', cell: LIST_CELL, find: { example: 'Icon Only', sel: LIST } },
  { id: 'multiple', cell: LIST_CELL, find: { example: 'Multiple', sel: LIST } },
  { id: 'line-disabled', cell: LIST_CELL, find: { example: 'Line Disabled', sel: LIST } },
  { id: 'hover', cell: LIST_CELL, find: { example: 'Multiple', sel: LIST }, steps: [{ hover: trig('Multiple', 'Analytics') }, { wait: 300 }] },
  { id: 'focus', cell: LIST_CELL, find: { example: 'Multiple', sel: LIST }, steps: [{ focus: trig('Multiple', 'Overview') }, { wait: 300 }] },
  { id: 'line-focus', cell: LIST_CELL, find: { example: 'Line', sel: LIST }, steps: [{ focus: trig('Line', 'Overview') }, { wait: 300 }] },
  {
    id: 'chosen', cell: LIST_CELL, find: { example: 'Multiple', sel: LIST },
    steps: [{ click: trig('Multiple', 'Reports') }, { wait: 300 }],
  },
  { id: 'content', cell: [440, 160], find: { example: 'With Content', sel: TABS } },
  { id: 'line-content', cell: [440, 160], find: { example: 'Line With Content', sel: TABS } },
  { id: 'vertical', cell: [440, 160], find: { example: 'Vertical', sel: TABS } },
];

const ACC = '[data-slot=accordion]';
const accTrig = (example, text) => ({ example, sel: '[data-slot=accordion-trigger]', text });
const accordionCases = [
  { id: 'basic', cell: [560, 200], find: { example: 'Basic', sel: ACC } },
  {
    id: 'basic-open', cell: [560, 240], find: { example: 'Basic', sel: ACC },
    steps: [{ click: accTrig('Basic', 'Is it accessible?') }, { wait: 500 }],
  },
  { id: 'hover', cell: [560, 200], find: { example: 'Basic', sel: ACC }, steps: [{ hover: accTrig('Basic', 'Is it styled?') }, { wait: 300 }] },
  { id: 'focus', cell: [560, 200], find: { example: 'Basic', sel: ACC }, steps: [{ focus: accTrig('Basic', 'Is it accessible?') }, { wait: 300 }] },
  {
    id: 'disabled', cell: [560, 200], find: { example: 'Basic', sel: ACC }, forced: 'disabled attribute on the second header',
    steps: [{ eval: "window.__find({ example: 'Basic', sel: '[data-slot=accordion-trigger]', text: 'Is it styled?' }).setAttribute('disabled', '')" }, { wait: 300 }],
  },
  {
    id: 'multiple-open', cell: [560, 560], find: { example: 'Multiple', sel: ACC },
    steps: [
      { click: { example: 'Multiple', sel: '[data-slot=accordion-trigger]', nth: 0 } }, { wait: 400 },
      { click: { example: 'Multiple', sel: '[data-slot=accordion-trigger]', nth: 1 } }, { wait: 500 },
    ],
  },
];

const collapsibleCases = [
  { id: 'settings', cell: [400, 260], find: { example: 'Settings', sel: '[data-slot=card]' } },
  {
    id: 'settings-open', cell: [400, 300], find: { example: 'Settings', sel: '[data-slot=card]' },
    steps: [{ click: { example: 'Settings', sel: '[data-slot=collapsible-trigger]' } }, { wait: 300 }],
  },
];

const BC = '[data-slot=breadcrumb]';
const breadcrumbCases = [
  { id: 'basic', cell: [360, 64], find: { example: 'Basic', sel: BC } },
  { id: 'ellipsis', cell: [360, 64], find: { example: 'With Link', sel: BC } },
  { id: 'hover', cell: [360, 64], find: { example: 'Basic', sel: BC }, steps: [{ hover: { example: 'Basic', sel: '[data-slot=breadcrumb-link]', text: 'Components' } }, { wait: 300 }] },
];

const PG = '[data-slot=pagination]';
const pgLink = (example, text) => ({ example, sel: '[data-slot=pagination-link]', text });
const paginationCases = [
  { id: 'basic', cell: [440, 72], find: { example: 'Basic', sel: '[data-slot=pagination-content]' } },
  { id: 'simple', cell: [440, 72], find: { example: 'Simple', sel: '[data-slot=pagination-content]' } },
  { id: 'hover', cell: [440, 72], find: { example: 'Basic', sel: '[data-slot=pagination-content]' }, steps: [{ hover: pgLink('Basic', '3') }, { wait: 300 }] },
  { id: 'focus', cell: [440, 72], find: { example: 'Basic', sel: '[data-slot=pagination-content]' }, steps: [{ focus: pgLink('Basic', '1') }, { wait: 300 }] },
];

const SA = '[data-slot=scroll-area]';
const scrollCases = [
  { id: 'vertical', cell: [240, 320], find: { example: 'Vertical', sel: SA } },
  { id: 'vertical-hover', cell: [240, 320], find: { example: 'Vertical', sel: SA }, steps: [{ hover: true }, { wait: 400 }] },
  {
    id: 'vertical-scrolled', cell: [240, 320], find: { example: 'Vertical', sel: SA }, forced: 'scrolled 200 points by script',
    steps: [{ eval: "document.querySelector('[data-slot=scroll-area-viewport]').scrollTop = 200" }, { hover: true }, { wait: 400 }],
  },
];

const RG = '[data-slot=resizable-panel-group]';
const resizableCases = [
  { id: 'horizontal', cell: [400, 240], find: { example: 'Horizontal', sel: RG } },
  { id: 'vertical', cell: [400, 240], find: { example: 'Vertical', sel: RG } },
  { id: 'with-handle', cell: [400, 240], find: { example: 'With Handle', sel: RG } },
  { id: 'focus', cell: [400, 240], find: { example: 'With Handle', sel: RG }, steps: [{ focus: { example: 'With Handle', sel: '[role=separator]' } }, { wait: 300 }] },
];

const TB = '[data-slot=table-container]';
const tableCases = [
  { id: 'basic', cell: [420, 400], find: { example: 'Basic', sel: TB } },
  { id: 'footer', cell: [420, 440], find: { example: 'With Footer', sel: TB } },
  { id: 'simple', cell: [420, 200], find: { example: 'Simple', sel: TB } },
  { id: 'hover', cell: [420, 200], find: { example: 'Simple', sel: TB }, steps: [{ hover: { example: 'Simple', sel: 'td', text: 'Marc Rodriguez' } }, { wait: 300 }] },
];

// The navigation menu: the menu (`find`), its viewport or the open content taken in (`union`). Opened by a press on
// its trigger, the pointer left on it (hovered, open); `focus`, the keys' ring on the first trigger.
const NM = '[data-slot=navigation-menu]';
const nmTrig = (example, text) => ({ example, sel: '[data-slot=navigation-menu-trigger]', text });
const nmOpen = (id, cell, example, text, union) => ({
  id, cell, find: { example, sel: NM }, union, inViewport: true,
  steps: [{ click: nmTrig(example, text), stay: true }, { until: `document.querySelector('${union}')` }, { wait: 600 }],
});
const VP = '[data-slot=navigation-menu-viewport]';
const NC = '[data-slot=navigation-menu-content][data-state=open]';
const navigationMenuCases = [
  { id: 'viewport', cell: [440, 72], find: { example: 'With Viewport', sel: NM } },
  { id: 'focus', cell: [440, 72], find: { example: 'With Viewport', sel: NM }, steps: [{ focus: nmTrig('With Viewport', 'Getting started') }, { wait: 300 }] },
  {
    id: 'link-hover', cell: [440, 72], find: { example: 'With Viewport', sel: NM },
    steps: [{ hover: { example: 'With Viewport', sel: '[data-slot=navigation-menu-link]', text: 'Documentation' } }, { wait: 300 }],
  },
  nmOpen('open-start', [480, 240], 'With Viewport', 'Getting started', VP),
  nmOpen('open-components', [680, 320], 'With Viewport', 'Components', VP),
  { id: 'no-viewport', cell: [480, 72], find: { example: 'Without Viewport', sel: NM } },
  nmOpen('open-list', [480, 260], 'Without Viewport', 'List', NC),
  nmOpen('open-simple', [480, 200], 'Without Viewport', 'Simple List', NC),
  nmOpen('open-icon', [520, 200], 'Without Viewport', 'With Icon', NC),
];

const SB = '[data-slot=sidebar-container]';
const sidebarCases = [
  { id: 'basic', cell: [256, 900], find: { sel: SB }, inViewport: true },
  { id: 'hover', cell: [256, 900], find: { sel: SB }, inViewport: true, steps: [{ hover: { sel: '[data-slot=sidebar-menu-button]', text: 'Routing' } }, { wait: 300 }] },
  { id: 'focus', cell: [256, 900], find: { sel: SB }, inViewport: true, steps: [{ focus: { sel: '[data-slot=sidebar-menu-button]', text: 'Installation' } }, { wait: 300 }] },
  { id: 'trigger', cell: [64, 64], find: { sel: '[data-slot=sidebar-trigger]' } },
];

export const CASES = {
  tabs: {
    example: 'tabs-example',
    cases: tabsCases,
    docs: {
      order: ['tabs-demo', 'tabs-line', 'tabs-vertical', 'tabs-disabled', 'tabs-icons', 'tabs-rtl'],
      skip: ['tabs-rtl'],
    },
  },
  accordion: {
    example: 'accordion-example',
    cases: accordionCases,
    docs: {
      order: ['accordion-demo', 'accordion-basic', 'accordion-multiple', 'accordion-disabled', 'accordion-borders', 'accordion-card', 'accordion-rtl'],
      skip: ['accordion-rtl'],
    },
  },
  collapsible: {
    example: 'collapsible-example',
    cases: collapsibleCases,
    docs: {
      order: ['collapsible-demo', 'collapsible-basic', 'collapsible-settings', 'collapsible-file-tree', 'collapsible-rtl'],
      skip: ['collapsible-rtl'],
    },
  },
  breadcrumb: {
    example: 'breadcrumb-example',
    cases: breadcrumbCases,
    docs: {
      order: ['breadcrumb-demo', 'breadcrumb-basic', 'breadcrumb-separator', 'breadcrumb-dropdown', 'breadcrumb-ellipsis', 'breadcrumb-link', 'breadcrumb-rtl'],
      skip: ['breadcrumb-rtl'],
    },
  },
  pagination: {
    example: 'pagination-example',
    cases: paginationCases,
    docs: {
      order: ['pagination-demo', 'pagination-simple', 'pagination-icons-only', 'pagination-rtl'],
      skip: ['pagination-rtl'],
    },
  },
  'scroll-area': {
    example: 'scroll-area-example',
    cases: scrollCases,
    docs: {
      order: ['scroll-area-demo', 'scroll-area-horizontal-demo', 'scroll-area-rtl'],
      skip: ['scroll-area-rtl'],
    },
  },
  resizable: {
    example: 'resizable-example',
    cases: resizableCases,
    docs: {
      order: ['resizable-demo', 'resizable-vertical', 'resizable-handle', 'resizable-rtl'],
      skip: ['resizable-rtl'],
    },
  },
  table: {
    example: 'table-example',
    cases: tableCases,
    docs: {
      order: ['table-demo', 'table-footer', 'table-actions', 'table-rtl'],
      skip: ['table-rtl'],
    },
  },
  'navigation-menu': {
    example: 'navigation-menu-example',
    cases: navigationMenuCases,
    docs: { order: ['navigation-menu-demo', 'navigation-menu-rtl'], skip: ['navigation-menu-rtl'] },
  },
  sidebar: { example: 'sidebar-example', cases: sidebarCases, docs: { order: ['sidebar-demo'], skip: [], selector: 'figure > div:has(iframe[src="/view/radix-nova/sidebar-demo"])' } },
};

// This category's components by wave (JSON: scripts/parity_report.py reads it): a wave's report and its
// docs/parity/<wave>.md take them in.
export const WAVES = {"navigation": ["tabs", "accordion", "collapsible", "breadcrumb", "pagination", "scroll-area", "resizable", "table", "navigation-menu", "sidebar"]};
