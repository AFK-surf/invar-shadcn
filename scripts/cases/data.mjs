// The data components' parity cases (Carousel, Calendar, Chart): see scripts/shadcn_cases.mjs for what a case says.
// Their Invar twins are in packages/shadcn_twins/src/parity_data.pion.

const nth = (example, slot, n) => ({ example, sel: `[data-slot=${slot}]`, nth: n });

const carouselCases = [
  { id: 'basic', cell: [520, 460], find: nth('Basic', 'carousel', 0) },
  {
    id: 'basic-next',
    cell: [520, 460],
    find: nth('Basic', 'carousel', 0),
    steps: [{ click: nth('Basic', 'carousel-next', 0) }, { wait: 800 }],
  },
  {
    id: 'basic-next-hover',
    cell: [520, 460],
    find: nth('Basic', 'carousel', 0),
    steps: [{ hover: nth('Basic', 'carousel-next', 0) }, { wait: 300 }],
  },
  {
    id: 'basic-next-focus',
    cell: [520, 460],
    find: nth('Basic', 'carousel', 0),
    steps: [{ focus: nth('Basic', 'carousel-next', 0) }, { wait: 300 }],
  },
  { id: 'multiple', cell: [520, 240], find: nth('Multiple', 'carousel', 0) },
  { id: 'with-gap', cell: [520, 280], find: nth('With Gap', 'carousel', 0) },
];

// Frozen wall clock for Calendar cases: 2026-06-12T12:00:00Z (UTC) — Friday in row 2 (not first/last row), so today,
// outside days, single/range across months, week numbers and custom day cells are all visible and deterministic.
const CALENDAR_CLOCK = '2026-06-12T12:00:00Z';

const calendarCases = [
  { id: 'in-card', cell: [260, 290], find: nth('In Card', 'calendar', 0) },
  { id: 'single-dropdown', cell: [260, 290], find: nth('Single', 'calendar', 0) },
  { id: 'range-two-months', cell: [480, 290], find: nth('Range', 'calendar', 0) },
  { id: 'week-numbers', cell: [290, 290], find: nth('Week Numbers', 'calendar', 0) },
  { id: 'custom-days', cell: [400, 420], find: nth('Custom Days', 'calendar', 0) },
  {
    id: 'day-hover',
    cell: [260, 290],
    find: nth('In Card', 'calendar', 0),
    steps: [{ hover: { example: 'In Card', sel: '[data-slot=calendar] button', text: '15' } }, { wait: 250 }],
  },
  {
    id: 'day-focus',
    cell: [260, 290],
    find: nth('In Card', 'calendar', 0),
    steps: [{ focus: { example: 'In Card', sel: '[data-slot=calendar] button', text: '15' } }, { wait: 250 }],
  },
  {
    id: 'nav-next-hover',
    cell: [260, 290],
    find: nth('In Card', 'calendar', 0),
    steps: [{ hover: { example: 'In Card', sel: '[data-slot=calendar] button[aria-label="Go to the Next Month"]' } }, { wait: 250 }],
  },
];

const chartCases = [
  {
    id: 'bar',
    cell: [460, 260],
    inViewport: true,
    find: nth('Bar Chart', 'chart', 0),
    steps: [{ wait: 1800 }],
  },
  {
    id: 'bar-hover',
    cell: [460, 260],
    inViewport: true,
    find: nth('Bar Chart', 'chart', 0),
    steps: [
      { wait: 1800 },
      { hover: { example: 'Bar Chart', sel: '.recharts-bar-rectangle path', nth: 1 } },
      { wait: 400 },
    ],
  },
  {
    id: 'bar-card',
    cell: [460, 400],
    inViewport: true,
    find: nth('Bar Chart', 'card', 0),
    steps: [{ wait: 1800 }],
  },
];

const dataTableCases = [
  {
    id: 'basic',
    cell: [640, 320],
    inViewport: true,
    find: { sel: '[data-slot=component-preview] .rounded-md.border', nth: 0 },
  },
  {
    id: 'selected',
    cell: [640, 320],
    inViewport: true,
    find: { sel: '[data-slot=component-preview] .rounded-md.border', nth: 0 },
    steps: [
      { click: { sel: '[data-slot=component-preview] tbody [data-slot=checkbox]', nth: 0 } },
      { wait: 250 },
    ],
  },
  {
    id: 'empty',
    cell: [640, 200],
    inViewport: true,
    find: { sel: '[data-slot=component-preview] .rounded-md.border', nth: 0 },
    steps: [
      { click: { sel: '[data-slot=component-preview] input[placeholder="Filter emails..."]', nth: 0 }, stay: true },
      { type: 'zzz' },
      { wait: 250 },
    ],
  },
];

export const CASES = {
  carousel: {
    example: 'carousel-example',
    cases: carouselCases,
    docs: {
      order: [
        'carousel-demo',
        'carousel-size',
        'carousel-spacing',
        'carousel-orientation',
        'carousel-api',
        'carousel-plugin',
        'carousel-rtl',
      ],
      skip: ['carousel-rtl'],
    },
  },
  calendar: {
    example: 'calendar-example',
    clock: CALENDAR_CLOCK,
    timezone: 'UTC',
    docs: {
      order: [
        'calendar-demo',
        'calendar-hijri',
        'calendar-basic',
        'calendar-range',
        'calendar-caption',
        'calendar-presets',
        'calendar-time',
        'calendar-booked-dates',
        'calendar-custom-days',
        'calendar-week-numbers',
        'calendar-rtl',
      ],
      skip: [
        'calendar-hijri',
        'calendar-rtl',
      ],
    },
    cases: calendarCases,
  },
  'date-picker': {
    clock: CALENDAR_CLOCK,
    timezone: 'UTC',
    docs: {
      order: [
        'date-picker-demo',
        'date-picker-basic',
        'date-picker-range',
        'date-picker-dob',
        'date-picker-input',
        'date-picker-time',
        'date-picker-natural-language',
        'date-picker-rtl',
      ],
      skip: [
        'date-picker-natural-language',
        'date-picker-rtl',
      ],
    },
    cases: [],
  },
  chart: {
    example: 'chart-example',
    docs: {
      // These five previews live in the chart registry, outside the docs walkthrough.
      views: {
        'chart-area-demo': 'chart-area-gradient',
        'chart-line-demo': 'chart-line-multiple',
        'chart-pie-demo': 'chart-pie-donut-text',
        'chart-radar-demo': 'chart-radar-multiple',
        'chart-radial-demo': 'chart-radial-stacked',
      },
      viewSelector: '[data-slot=chart]',
      viewHeight: 320,
      order: [
        'chart-demo',
        'chart-example',
        'chart-example-grid',
        'chart-example-axis',
        'chart-example-tooltip',
        'chart-example-legend',
        'chart-area-demo',
        'chart-line-demo',
        'chart-pie-demo',
        'chart-radar-demo',
        'chart-radial-demo',
        'chart-tooltip',
        'chart-rtl',
      ],
      skip: [
        'chart-tooltip',
        'chart-rtl',
      ],
    },
    cases: chartCases,
  },
  'data-table': {
    example: '/docs/components/radix/data-table',
    cases: dataTableCases,
    docs: { order: ['data-table-demo', 'data-table-rtl'], skip: ['data-table-rtl'] },
  },
};

// This category's components by wave (JSON: scripts/parity_report.py reads it): a wave's report and its
// docs/parity/<wave>.md take them in.
export const WAVES = {"data": ["carousel", "calendar", "date-picker", "chart", "data-table"]};
