// The surfaces' parity cases (Card, Alert, Badge, Avatar, Separator, Skeleton, Spinner, Kbd, Empty, Item, AspectRatio,
// Progress): see scripts/shadcn_cases.mjs for what a case says. Their Invar twins are in
// packages/shadcn_twins/src/parity_surfaces.pion.

const CARD_CELL = [432, 300];
const cardCases = [
  { id: 'default', cell: CARD_CELL, find: { example: 'Default Size', sel: '[data-slot=card]' } },
  { id: 'small', cell: CARD_CELL, find: { example: 'Small Size', sel: '[data-slot=card]' } },
  { id: 'header-border', cell: CARD_CELL, find: { example: 'Header with Border', sel: '[data-slot=card]' } },
  { id: 'footer-border', cell: CARD_CELL, find: { example: 'Footer with Border', sel: '[data-slot=card]' } },
  { id: 'header-action', cell: [432, 96], find: { example: 'Meeting Notes', sel: '[data-slot=card-header]' } },
];

// What turns forever (a spinner, a skeleton's pulse) is stopped at its first frame, as the twin draws it.
const STILL = { eval: "document.querySelectorAll('[data-slot=spinner],[data-slot=skeleton],.animate-spin,.animate-pulse').forEach((e) => { e.style.animation = 'none'; })" };
const still = 'animation stopped at its first frame';

// The first child of an example's content (the row or column the example lays out), or its nth.
const content = (example, nth = 0) => ({ example, sel: '[data-slot=example-content] > *', nth });

// Alert: every alert of the example page (the inside-card one alone, the card's form set aside).
const ALERT_CELL = [560, 96];
const ALERT_TALL = [560, 240];
const alertCases = [
  { id: 'title', cell: ALERT_CELL, find: { example: 'Basic', sel: '[data-slot=alert]', nth: 0 } },
  { id: 'title-description', cell: ALERT_CELL, find: { example: 'Basic', sel: '[data-slot=alert]', nth: 1 } },
  { id: 'description', cell: ALERT_CELL, find: { example: 'Basic', sel: '[data-slot=alert]', nth: 2 } },
  { id: 'icon-title-link', cell: ALERT_CELL, find: { example: 'With Icons', sel: '[data-slot=alert]', nth: 0 } },
  { id: 'icon-description-links', cell: ALERT_CELL, find: { example: 'With Icons', sel: '[data-slot=alert]', nth: 1 } },
  { id: 'icon-title-description', cell: ALERT_CELL, find: { example: 'With Icons', sel: '[data-slot=alert]', nth: 2 } },
  { id: 'icon-long-title', cell: ALERT_CELL, find: { example: 'With Icons', sel: '[data-slot=alert]', nth: 3 } },
  { id: 'icon-long-description', cell: ALERT_CELL, find: { example: 'With Icons', sel: '[data-slot=alert]', nth: 4 } },
  { id: 'icon-long-both', cell: ALERT_TALL, find: { example: 'With Icons', sel: '[data-slot=alert]', nth: 5 } },
  { id: 'destructive', cell: ALERT_CELL, find: { example: 'Destructive', sel: '[data-slot=alert]', nth: 0 } },
  { id: 'destructive-list', cell: ALERT_TALL, find: { example: 'Destructive', sel: '[data-slot=alert]', nth: 1 } },
  { id: 'action-button', cell: ALERT_CELL, find: { example: 'With Actions', sel: '[data-slot=alert]', nth: 0 } },
  { id: 'action-badge', cell: ALERT_CELL, find: { example: 'With Actions', sel: '[data-slot=alert]', nth: 1 } },
  { id: 'in-card', cell: ALERT_CELL, find: { example: 'Inside Card', sel: '[data-slot=alert]', nth: 0 } },
];

// Badge: each variant plain, with an icon at either end, with a spinner, and as a link (at rest, hovered, focused).
const BADGE_VARIANTS = ['default', 'secondary', 'destructive', 'outline', 'ghost', 'link'];
const BADGE_CELL = [160, 40];
const badge = (example, v, tag = 'span') => ({ example, sel: `${tag}[data-slot=badge][data-variant=${v}]` });
const badgeCases = [
  ...BADGE_VARIANTS.map((v) => ({ id: v, cell: BADGE_CELL, find: badge('Variants', v) })),
  ...BADGE_VARIANTS.map((v) => ({ id: `${v}-icon-start`, cell: BADGE_CELL, find: badge('Icon Left', v) })),
  ...BADGE_VARIANTS.map((v) => ({ id: `${v}-icon-end`, cell: BADGE_CELL, find: badge('Icon Right', v) })),
  ...BADGE_VARIANTS.map((v) => ({ id: `${v}-spinner`, cell: BADGE_CELL, find: badge('With Spinner', v), steps: [STILL], forced: still })),
  ...BADGE_VARIANTS.map((v) => ({ id: `${v}-link`, cell: BADGE_CELL, find: badge('asChild', v, 'a') })),
  ...BADGE_VARIANTS.map((v) => ({ id: `${v}-link-hover`, cell: BADGE_CELL, find: badge('asChild', v, 'a'), steps: [{ hover: true }, { wait: 300 }] })),
  ...['default', 'outline', 'destructive'].map((v) => ({ id: `${v}-link-focus`, cell: BADGE_CELL, find: badge('asChild', v, 'a'), steps: [{ focus: true }, { wait: 300 }] })),
  { id: 'long-text', cell: [400, 40], find: badge('Long Text', 'secondary') },
];

// Avatar: each row of the example (images and fallbacks, badges, groups and their counts) and the one in an empty
// state.
const AVATAR_CELL = [400, 64];
const avatarCases = [
  { id: 'sizes-image', cell: AVATAR_CELL, find: content('Sizes', 0) },
  { id: 'sizes-fallback', cell: AVATAR_CELL, find: content('Sizes', 1) },
  { id: 'badge-image', cell: AVATAR_CELL, find: content('Badge', 0) },
  { id: 'badge-fallback', cell: AVATAR_CELL, find: content('Badge', 1) },
  { id: 'badge-icon-image', cell: AVATAR_CELL, find: content('Badge with Icon', 0) },
  { id: 'badge-icon-fallback', cell: AVATAR_CELL, find: content('Badge with Icon', 1) },
  ...['sm', 'md', 'lg'].map((s, i) => ({ id: `group-${s}`, cell: AVATAR_CELL, find: { example: 'Group', sel: '[data-slot=avatar-group]', nth: i } })),
  ...['sm', 'md', 'lg'].map((s, i) => ({ id: `group-count-${s}`, cell: AVATAR_CELL, find: { example: 'Group with Count', sel: '[data-slot=avatar-group]', nth: i } })),
  ...['sm', 'md', 'lg'].map((s, i) => ({ id: `group-icon-count-${s}`, cell: AVATAR_CELL, find: { example: 'Group with Icon Count', sel: '[data-slot=avatar-group]', nth: i } })),
  { id: 'in-empty', cell: [400, 320], find: { example: 'In Empty', sel: '[data-slot=empty]' } },
];

// Separator: the four examples, each whole.
const SEP_CELL = [400, 160];
const separatorCases = [
  { id: 'horizontal', cell: SEP_CELL, find: content('Horizontal') },
  { id: 'vertical', cell: [400, 64], find: content('Vertical') },
  { id: 'vertical-menu', cell: [400, 96], find: content('Vertical Menu') },
  { id: 'in-list', cell: SEP_CELL, find: content('In List') },
];

// Skeleton: the five examples, the pulse stopped.
const skeletonCases = [
  { id: 'avatar', cell: [400, 80], find: content('Avatar'), steps: [STILL], forced: still },
  { id: 'card', cell: [400, 480], find: content('Card'), steps: [STILL], forced: still },
  { id: 'text', cell: [400, 96], find: content('Text'), steps: [STILL], forced: still },
  { id: 'form', cell: [400, 240], find: content('Form'), steps: [STILL], forced: still },
  { id: 'table', cell: [400, 96], find: content('Table'), steps: [STILL], forced: still },
];

// Spinner: alone, in buttons, in badges, in an empty state, the turn stopped.
const spinnerCases = [
  { id: 'basic', cell: [400, 64], find: content('Basic'), steps: [STILL], forced: still },
  { id: 'buttons', cell: [400, 112], find: content('In Buttons'), steps: [STILL], forced: still },
  { id: 'badges', cell: [400, 64], find: content('In Badges'), steps: [STILL], forced: still },
  { id: 'empty', cell: [880, 340], find: { example: 'In Empty State', sel: '[data-slot=empty]' }, steps: [STILL], forced: still },
];

// Kbd: the examples made of keys alone (the input group's and the tooltip's belong to those components).
const KBD_CELL = [400, 48];
const kbdCases = [
  { id: 'basic', cell: KBD_CELL, find: content('Basic') },
  { id: 'modifier', cell: KBD_CELL, find: content('Modifier Keys') },
  { id: 'group', cell: KBD_CELL, find: content('KbdGroup') },
  { id: 'arrows', cell: KBD_CELL, find: content('Arrow Keys') },
  { id: 'icons', cell: KBD_CELL, find: content('With Icons') },
  { id: 'icons-text', cell: KBD_CELL, find: content('With Icons and Text') },
  { id: 'samp', cell: KBD_CELL, find: content('With samp') },
];

// Empty: the examples made of this library's parts (the two with an input group compare their other parts).
const EMPTY_CELL = [880, 300];
const emptyCases = [
  { id: 'basic', cell: EMPTY_CELL, find: { example: 'Basic', sel: '[data-slot=empty]' } },
  { id: 'muted', cell: EMPTY_CELL, find: { example: 'With Muted Background', sel: '[data-slot=empty]' } },
  { id: 'icon', cell: EMPTY_CELL, find: { example: 'With Icon', sel: '[data-slot=empty]' } },
  { id: 'in-card', cell: EMPTY_CELL, find: { example: 'In Card', sel: '[data-slot=empty]' } },
];

// Item: in each variant by each size the item alone, with a description, with all its parts, with two actions; links
// at rest, hovered and focused; groups, separators, headers, footers, images.
const ITEM_CELL = [400, 96];
const ITEM_SETS = [
  ['default', 'Default'], ['outline', 'Outline'], ['muted', 'Muted'],
  ['default-sm', 'Small'], ['outline-sm', 'Outline - Small'], ['muted-sm', 'Muted - Small'],
  ['default-xs', 'Extra Small'], ['outline-xs', 'Outline - Extra Small'], ['muted-xs', 'Muted - Extra Small'],
];
const item = (example, nth) => ({ example, sel: '[data-slot=item]', nth });
const itemCases = [
  ...ITEM_SETS.flatMap(([id, ex]) => [
    { id: `${id}-title`, cell: ITEM_CELL, find: item(ex, 0) },
    { id: `${id}-button`, cell: ITEM_CELL, find: item(ex, 1) },
    { id: `${id}-description`, cell: ITEM_CELL, find: item(ex, 2) },
    { id: `${id}-media`, cell: ITEM_CELL, find: item(ex, 4) },
    { id: `${id}-all`, cell: [400, 128], find: item(ex, 7) },
    { id: `${id}-actions`, cell: ITEM_CELL, find: item(ex, 8) },
  ]),
  ...[['default', 'asChild'], ['outline', 'Outline - asChild'], ['muted', 'Muted - asChild']].flatMap(([id, ex]) => [
    { id: `${id}-link`, cell: ITEM_CELL, find: item(ex, 3) },
    { id: `${id}-link-hover`, cell: ITEM_CELL, find: item(ex, 3), steps: [{ hover: true }, { wait: 300 }] },
    { id: `${id}-link-focus`, cell: ITEM_CELL, find: item(ex, 3), steps: [{ focus: true }, { wait: 300 }] },
  ]),
  { id: 'group', cell: [400, 240], find: { example: 'ItemGroup', sel: '[data-slot=item-group]' } },
  { id: 'group-outline', cell: [400, 260], find: { example: 'Outline - ItemGroup', sel: '[data-slot=item-group]' } },
  { id: 'group-muted', cell: [400, 260], find: { example: 'Muted - ItemGroup', sel: '[data-slot=item-group]' } },
  { id: 'separator', cell: [400, 440], find: { example: 'ItemSeparator', sel: '[data-slot=item-group]' } },
  ...[0, 1, 2].map((n) => ({ id: `header-${['default', 'outline', 'muted'][n]}`, cell: [400, 160], find: item('ItemHeader', n) })),
  ...[0, 1, 2].map((n) => ({ id: `footer-${['default', 'outline', 'muted'][n]}`, cell: [400, 160], find: item('ItemFooter', n) })),
  ...[0, 1, 2].map((n) => ({ id: `header-footer-${['default', 'outline', 'muted'][n]}`, cell: [400, 180], find: item('ItemHeader + ItemFooter', n) })),
  { id: 'image', cell: ITEM_CELL, find: item('Default - ItemMedia image', 0) },
  { id: 'image-action', cell: ITEM_CELL, find: item('Default - ItemMedia image', 2) },
  { id: 'image-outline', cell: ITEM_CELL, find: item('Outline - ItemMedia image', 0) },
  { id: 'image-outline-sm', cell: ITEM_CELL, find: item('Outline - ItemMedia image - Small', 0) },
  { id: 'image-outline-xs', cell: ITEM_CELL, find: item('Outline - ItemMedia image - Extra Small', 0) },
  { id: 'image-muted', cell: ITEM_CELL, find: item('Muted - ItemMedia image', 0) },
];

// AspectRatio: the four ratios.
const aspectCases = [
  { id: '16x9', cell: [400, 240], find: { example: '16:9', sel: '[data-slot=aspect-ratio]' } },
  { id: '21x9', cell: [400, 200], find: { example: '21:9', sel: '[data-slot=aspect-ratio]' } },
  { id: '1x1', cell: [400, 400], find: { example: '1:1', sel: '[data-slot=aspect-ratio]' } },
  { id: '9x16', cell: [400, 660], find: { example: '9:16', sel: '[data-slot=aspect-ratio]' } },
];

// Progress: each value, and the file list's bars.
const progressCases = [
  ...[0, 25, 50, 75, 100].map((v, i) => ({ id: `value-${v}`, cell: [400, 24], find: { example: 'Progress Bar', sel: '[data-slot=progress]', nth: i } })),
  { id: 'values', cell: [400, 96], find: content('Progress Bar') },
  { id: 'file-list', cell: [400, 200], find: { example: 'File Upload List', sel: '[data-slot=item-group]' } },
];

export const CASES = {
  card: {
    example: 'card-example',
    docs: {
      order: ['card-demo', 'card-small', 'card-spacing', 'card-edge-to-edge', 'card-image', 'card-rtl'],
      skip: ['card-spacing', 'card-edge-to-edge', 'card-rtl'],
    },
    cases: cardCases,
  },
  alert: {
    example: 'alert-example',
    // the documentation page's examples (alert.mdx), those drawn here in packages/shadcn_examples/src/surfaces.pion
    docs: {
      order: ['alert-demo', 'alert-basic', 'alert-destructive', 'alert-action', 'alert-colors', 'alert-rtl'],
      skip: ['alert-rtl'],
    },
    cases: alertCases,
  },
  badge: {
    example: 'badge-example',
    docs: {
      order: ['badge-demo', 'badge-variants', 'badge-icon', 'badge-spinner', 'badge-link', 'badge-colors', 'badge-rtl'],
      skip: ['badge-rtl'],
    },
    cases: badgeCases,
  },
  avatar: {
    example: 'avatar-example',
    docs: {
      order: ['avatar-demo', 'avatar-basic', 'avatar-badge', 'avatar-badge-icon', 'avatar-group', 'avatar-group-count', 'avatar-group-count-icon', 'avatar-size', 'avatar-dropdown', 'avatar-rtl'],
      skip: ['avatar-rtl'],
    },
    cases: avatarCases,
  },
  separator: {
    example: 'separator-example',
    docs: {
      order: ['separator-demo', 'separator-vertical', 'separator-menu', 'separator-list', 'separator-rtl'],
      skip: ['separator-rtl'],
    },
    cases: separatorCases,
  },
  skeleton: {
    example: 'skeleton-example',
    docs: {
      order: ['skeleton-demo', 'skeleton-avatar', 'skeleton-card', 'skeleton-text', 'skeleton-form', 'skeleton-table', 'skeleton-rtl'],
      skip: ['skeleton-rtl'],
    },
    cases: skeletonCases,
  },
  spinner: {
    example: 'spinner-example',
    docs: {
      order: ['spinner-demo', 'spinner-custom', 'spinner-size', 'spinner-button', 'spinner-badge', 'spinner-input-group', 'spinner-empty', 'spinner-rtl'],
      skip: ['spinner-custom', 'spinner-rtl'],
    },
    cases: spinnerCases,
  },
  kbd: {
    example: 'kbd-example',
    docs: {
      order: ['kbd-demo', 'kbd-group', 'kbd-button', 'kbd-tooltip', 'kbd-input-group', 'kbd-rtl'],
      skip: ['kbd-rtl'],
    },
    cases: kbdCases,
  },
  empty: {
    example: 'empty-example',
    docs: {
      order: ['empty-demo', 'empty-outline', 'empty-background', 'empty-avatar', 'empty-avatar-group', 'empty-input-group', 'empty-rtl'],
      skip: ['empty-rtl'],
    },
    cases: emptyCases,
  },
  item: {
    example: 'item-example',
    docs: {
      order: ['item-demo', 'item-variant', 'item-size', 'item-icon', 'item-avatar', 'item-image', 'item-group', 'item-header', 'item-link', 'item-dropdown', 'item-rtl'],
      skip: ['item-rtl'],
    },
    cases: itemCases,
  },
  'aspect-ratio': {
    example: 'aspect-ratio-example',
    docs: {
      order: ['aspect-ratio-demo', 'aspect-ratio-square', 'aspect-ratio-portrait', 'aspect-ratio-rtl'],
      skip: ['aspect-ratio-rtl'],
    },
    cases: aspectCases,
  },
  progress: {
    example: 'progress-example',
    docs: {
      order: ['progress-demo', 'progress-label', 'progress-controlled', 'progress-rtl'],
      skip: ['progress-rtl'],
    },
    cases: progressCases,
  },
  typography: {
    docs: {
      viewBase: 'https://ui.shadcn.com/view/new-york-v4',
      autoHeight: ['typography-demo'],
      order: [
        'typography-demo',
        'typography-h1',
        'typography-h2',
        'typography-h3',
        'typography-h4',
        'typography-p',
        'typography-blockquote',
        'typography-table',
        'typography-list',
        'typography-inline-code',
        'typography-lead',
        'typography-large',
        'typography-small',
        'typography-muted',
      ],
      skip: [],
    },
    cases: [],
  },
};

// This category's components by wave (JSON: scripts/parity_report.py reads it): a wave's report and its
// docs/parity/<wave>.md take them in.
export const WAVES = {"w0": ["card"], "surfaces": ["alert", "badge", "avatar", "separator", "skeleton", "spinner", "kbd", "empty", "item", "aspect-ratio", "progress", "typography"]};
