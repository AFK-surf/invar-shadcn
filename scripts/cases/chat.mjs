// The chat components' parity cases (Message, Bubble, Marker, Trace, Attachment, Code Block): see
// scripts/shadcn_cases.mjs for what a case says. Their Invar twins are in packages/shadcn_twins/src/parity_chat.pion.
//
// The reference is each component's registry example (`/preview/radix/<slug>-example`, the Nova style this library
// draws), not its documentation page: the documentation pages of these components show their examples in the Rhea
// style (docs/parity/chat.md).

const nth = (example, slot, n) => ({ example, sel: `[data-slot=${slot}]`, nth: n });
const WIDE = [520, 120];

const messageCases = [
  { id: 'end', cell: WIDE, find: nth('Message', 'message', 0) },
  { id: 'start-muted', cell: WIDE, find: nth('Message', 'message', 1) },
];

const bubbleCases = [
  { id: 'default', cell: WIDE, find: nth('Variants', 'bubble', 0) },
  { id: 'secondary', cell: WIDE, find: nth('Variants', 'bubble', 1) },
  { id: 'muted', cell: WIDE, find: nth('Variants', 'bubble', 2) },
  { id: 'tinted-end', cell: WIDE, find: nth('Variants', 'bubble', 3) },
  { id: 'outline', cell: WIDE, find: nth('Variants', 'bubble', 4) },
  { id: 'destructive', cell: WIDE, find: nth('Variants', 'bubble', 5) },
  { id: 'align-end', cell: WIDE, find: nth('Alignment', 'bubble', 1) },
  { id: 'multiline-start', cell: WIDE, find: nth('Alignment', 'bubble', 2) },
  // Its content a link or a button (`asChild`): at rest, hovered, with the keys' focus.
  { id: 'link', cell: WIDE, find: nth('Button & Links', 'bubble', 0) },
  { id: 'button-hover', cell: WIDE, find: nth('Button & Links', 'bubble', 1), steps: [{ hover: nth('Button & Links', 'bubble-content', 1) }, { wait: 300 }] },
  { id: 'button-focus', cell: WIDE, find: nth('Button & Links', 'bubble', 1), steps: [{ focus: nth('Button & Links', 'bubble-content', 1) }, { wait: 300 }] },
];

const markerCases = [
  { id: 'default', cell: [520, 48], find: nth('Markers', 'marker', 0) },
  { id: 'icon', cell: [520, 48], find: nth('Markers', 'marker', 1) },
  { id: 'spinner', cell: [520, 48], find: nth('Markers', 'marker', 2) },
  { id: 'shimmer-spinner', cell: [520, 48], find: nth('Markers', 'marker', 3) },
  { id: 'shimmer', cell: [520, 48], find: nth('Markers', 'marker', 4) },
  { id: 'joined', cell: [520, 48], find: nth('Markers', 'marker', 7) },
  // A marker that is a link or a button (`asChild`).
  { id: 'link', cell: [520, 48], find: nth('Markers', 'marker', 5) },
  { id: 'link-hover', cell: [520, 48], find: nth('Markers', 'marker', 5), steps: [{ hover: nth('Markers', 'marker', 5) }, { wait: 300 }] },
  { id: 'button', cell: [520, 48], find: nth('Markers', 'marker', 6) },
  { id: 'border', cell: [520, 56], find: nth('Border', 'marker', 0) },
  { id: 'separator', cell: [520, 48], find: nth('Separator', 'marker', 0) },
  { id: 'shimmer-separator', cell: [520, 48], find: nth('Separator', 'marker', 2) },
  { id: 'separator-icon', cell: [520, 48], find: nth('Separator', 'marker', 3) },
];

const traceCases = [
  { id: 'running', cell: [520, 48], find: nth('Rows', 'trace-line', 0) },
  { id: 'read', cell: [520, 48], find: nth('Rows', 'trace-line', 2) },
  { id: 'searched', cell: [520, 48], find: nth('Rows', 'trace-line', 4) },
  // A line that is a link (`<a>`): hovered, with the keys' focus (Tab from the collapsible's trigger before it).
  { id: 'read-hover', cell: [520, 48], find: nth('Rows', 'trace-line', 2), steps: [{ hover: nth('Rows', 'trace-line', 2) }, { wait: 300 }] },
  { id: 'read-focus', cell: [520, 48], find: nth('Rows', 'trace-line', 2), steps: [{ focus: nth('Rows', 'trace-collapsible-trigger', 0) }, { key: ['Tab', 'Tab', 9] }, { wait: 300 }] },
  // The collapsible: closed, hovered, open (its trigger pressed: the chevron turned, the content beside its rail).
  { id: 'collapsible', cell: [520, 48], find: nth('Rows', 'trace-collapsible', 0) },
  { id: 'collapsible-hover', cell: [520, 48], find: nth('Rows', 'trace-collapsible', 0), steps: [{ hover: nth('Rows', 'trace-collapsible-trigger', 0) }, { wait: 300 }] },
  { id: 'collapsible-open', cell: [520, 140], find: nth('Rows', 'trace-collapsible', 0), steps: [{ click: nth('Rows', 'trace-collapsible-trigger', 0) }, { wait: 500 }] },
];

const attachmentCases = [
  { id: 'file', cell: [560, 80], find: nth('Files', 'attachment', 0) },
  { id: 'idle', cell: [560, 80], find: nth('States', 'attachment', 0) },
  { id: 'size-default', cell: [560, 80], find: nth('Sizes', 'attachment', 0) },
  { id: 'size-sm', cell: [560, 80], find: nth('Sizes', 'attachment', 1) },
  { id: 'size-xs', cell: [560, 80], find: nth('Sizes', 'attachment', 2) },
  // Its trigger (a link over the card) with the keys' focus: the card's `focus-within:ring-1`.
  { id: 'trigger-focus', cell: [560, 80], find: nth('Triggers', 'attachment', 0), steps: [{ focus: nth('Triggers', 'attachment-trigger', 0) }, { wait: 300 }] },
];

const codeCases = [
  { id: "plain", cell: [880, 360], find: nth('Plain', 'code-block', 0) },
  { id: 'wrap', cell: [880, 160], find: nth('Wrap', 'code-block', 0) },
  { id: 'header', cell: [880, 240], find: nth('Header', 'code-block', 0) },
  { id: 'destructive', cell: [880, 200], find: nth('Destructive', 'code-block', 0) },
  { id: 'small', cell: [880, 220], find: nth('Small', 'code-block', 0) },
  { id: 'small-destructive', cell: [880, 140], find: nth('Small Destructive', 'code-block', 0) },
];

export const CASES = {
  message: {
    example: 'message-example',
    cases: messageCases,
    docs: {
      order: [
        'message-demo', 'message-avatar', 'message-group',
        'message-header-footer', 'message-actions', 'message-attachment',
      ],
      skip: [],
    },
  },
  bubble: {
    example: 'bubble-example',
    cases: bubbleCases,
    docs: {
      order: [
        'bubble-demo', 'bubble-variants', 'bubble-alignment',
        'bubble-group-demo', 'bubble-link-button', 'bubble-reactions',
        'bubble-collapsible', 'bubble-tooltip', 'bubble-popover',
      ],
      skip: [],
    },
  },
  marker: {
    example: 'marker-example',
    cases: markerCases,
    docs: {
      order: [
        'marker-demo', 'marker-variants', 'marker-status', 'marker-shimmer',
        'marker-separator', 'marker-border', 'marker-icon', 'marker-link-button',
      ],
      skip: [],
    },
  },
  trace: {
    example: 'trace-example',
    cases: traceCases,
    docs: {
      order: [
        'trace-demo',
        'trace-static',
        'trace-status',
        'trace-description',
        'trace-collapsible',
        'trace-open',
        'trace-link',
        'trace-dialog',
        'trace-sheet',
        'trace-group',
        'trace-sources',
        'trace-steps',
        'trace-commit',
        'trace-turn',
        'trace-thinking',
        'trace-tool-calls',
      ],
      skip: [],
    },
  },
  attachment: {
    example: 'attachment-example',
    cases: attachmentCases,
    docs: {
      order: [
        'attachment-demo', 'attachment-image', 'attachment-states',
        'attachment-sizes', 'attachment-group', 'attachment-trigger',
      ],
      skip: [],
    },
  },
  'code-block': {
    example: 'code-block-example',
    cases: codeCases,
    docs: {
      order: [
        'code-block-demo',
        'code-block-basic',
        'code-block-header',
        'code-block-actions',
        'code-block-floating-actions',
        'code-block-line-numbers',
        'code-block-start-line',
        'code-block-wrap',
        'code-block-highlighted-lines',
        'code-block-diff',
        'code-block-height',
        'code-block-show-more',
        'code-block-show-more-scroll',
        'code-block-size',
        'code-block-destructive',
        'code-block-trace',
        'code-block-tabs',
        'code-block-chat',
        'code-block-typeset',
        'code-block-rtl',
        'code-block-highlighting',
        'code-block-languages',
        'code-block-ansi',
        'code-block-streaming',
        'code-block-markdown',
      ],
      skip: [],
    },
  },
  'message-scroller': {
    example: 'message-scroller-example',
    cases: [],
    docs: {
      order: [
        'message-scroller-demo',
        'message-scroller-anchoring',
        'message-scroller-group-chat',
        'message-scroller-previous-context',
        'message-scroller-streaming',
        'message-scroller-opening-position',
        'message-scroller-load-history',
        'message-scroller-animation',
        'message-scroller-commands',
        'message-scroller-visibility',
        'message-scroller-scrollable',
      ],
      skip: [],
    },
  },
};

// This category's components by wave (JSON: scripts/parity_report.py reads it).
export const WAVES = {"chat": ["message", "bubble", "marker", "trace", "attachment", "code-block", "message-scroller"]};
