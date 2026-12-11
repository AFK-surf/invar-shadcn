// The actions' parity cases (Button, Toggle, ToggleGroup, ButtonGroup): see scripts/shadcn_cases.mjs for what a case says. Their Invar twins are in
// packages/shadcn_twins/src/parity_actions.pion.

const VARIANTS = ['default', 'secondary', 'outline', 'ghost', 'destructive', 'link'];
const SIZES = ['xs', 'sm', 'default', 'lg'];
export const LABEL = { default: 'Default', secondary: 'Secondary', outline: 'Outline', ghost: 'Ghost', destructive: 'Destructive', link: 'Link' };
const btn = (variant, size) => `button[data-slot=button][data-variant=${variant}][data-size=${size}]`;
const CELL = [200, 64];

const buttonCases = [
  ...SIZES.flatMap((size) => VARIANTS.map((variant) => ({
    id: `${variant}-${size}`, cell: CELL, find: { example: 'Variants & Sizes', sel: btn(variant, size) },
  }))),
  ...['default', 'outline', 'secondary'].map((variant) => ({
    id: `${variant}-icon-end`, cell: CELL, find: { example: 'Icon Right', sel: btn(variant, 'default') },
  })),
  { id: 'outline-sm-icon-end', cell: CELL, find: { example: 'Icon Right', sel: btn('outline', 'sm') } },
  ...['default', 'outline'].map((variant) => ({
    id: `${variant}-icon-start`, cell: CELL, find: { example: 'Icon Left', sel: btn(variant, 'default') },
  })),
  ...['icon-xs', 'icon-sm', 'icon', 'icon-lg'].flatMap((size) => ['default', 'outline'].map((variant) => ({
    id: `${variant}-${size}`, cell: CELL, find: { example: 'Icon Only', sel: btn(variant, size) },
  }))),
  ...['default', 'outline', 'secondary', 'ghost', 'destructive'].map((variant) => ({
    id: `${variant}-invalid`, cell: CELL, find: { example: 'Invalid States', sel: btn(variant, 'default') },
  })),
  ...['default', 'outline', 'destructive'].map((variant) => ({
    id: `${variant}-disabled`, cell: CELL, find: { example: 'Variants & Sizes', sel: btn(variant, 'default') },
    steps: [{ attr: ['disabled', ''] }], forced: 'disabled attribute',
  })),
  ...['default', 'outline', 'destructive'].map((variant) => ({
    id: `${variant}-focus`, cell: CELL, find: { example: 'Variants & Sizes', sel: btn(variant, 'default') },
    steps: [{ focus: true }],
  })),
  ...VARIANTS.map((variant) => ({
    id: `${variant}-hover`, cell: CELL, find: { example: 'Variants & Sizes', sel: btn(variant, 'default') },
    steps: [{ hover: true }, { wait: 300 }],
  })),
];

// Toggle: each variant off, on, hovered and with the keys' focus; the sizes; words beside an icon; disabled; invalid.
const TOGGLE_CELL = [140, 64];
const tog = (example, nth = 0) => ({ example, sel: 'button[data-slot=toggle]', nth });
const toggleCases = [
  { id: 'default-on', cell: TOGGLE_CELL, find: tog('Basic', 0) },
  { id: 'default-off', cell: TOGGLE_CELL, find: tog('Basic', 1) },
  { id: 'default-hover', cell: TOGGLE_CELL, find: tog('Basic', 1), steps: [{ hover: true }, { wait: 300 }] },
  { id: 'default-focus', cell: TOGGLE_CELL, find: tog('Basic', 1), steps: [{ focus: true }] },
  { id: 'outline-off', cell: TOGGLE_CELL, find: tog('Outline', 0) },
  { id: 'outline-on', cell: TOGGLE_CELL, find: tog('Outline', 0), steps: [{ click: true }, { wait: 300 }] },
  { id: 'outline-hover', cell: TOGGLE_CELL, find: tog('Outline', 0), steps: [{ hover: true }, { wait: 300 }] },
  { id: 'outline-focus', cell: TOGGLE_CELL, find: tog('Outline', 0), steps: [{ focus: true }] },
  { id: 'outline-sm', cell: TOGGLE_CELL, find: tog('Sizes', 0) },
  { id: 'outline-default', cell: TOGGLE_CELL, find: tog('Sizes', 1) },
  { id: 'outline-lg', cell: TOGGLE_CELL, find: tog('Sizes', 2) },
  { id: 'text-sm', cell: TOGGLE_CELL, find: tog('With Button Text', 0) },
  { id: 'icon-text-default', cell: TOGGLE_CELL, find: tog('With Button Icon + Text', 1) },
  { id: 'disabled', cell: TOGGLE_CELL, find: tog('Disabled', 0) },
  { id: 'disabled-outline', cell: TOGGLE_CELL, find: tog('Disabled', 1) },
  { id: 'with-icon-on', cell: TOGGLE_CELL, find: tog('With Icon', 0) },
  { id: 'with-icon-text', cell: TOGGLE_CELL, find: tog('With Icon', 1) },
  { id: 'outline-invalid', cell: TOGGLE_CELL, find: tog('Outline', 0), steps: [{ attr: ['aria-invalid', 'true'] }], forced: 'aria-invalid attribute' },
];

// ToggleGroup: each example's group whole (its items, their spacing or seam, the one on).
const tgroup = (example) => ({ example, sel: '[data-slot=toggle-group]' });
const toggleGroupCases = [
  { id: 'basic', cell: [200, 64], find: tgroup('Basic') },
  { id: 'outline', cell: [200, 64], find: tgroup('Outline') },
  { id: 'outline-icons', cell: [200, 64], find: tgroup('Outline With Icons') },
  { id: 'sizes-sm', cell: [300, 64], find: { ...tgroup('Sizes'), nth: 0 } },
  { id: 'sizes-default', cell: [300, 64], find: { ...tgroup('Sizes'), nth: 1 } },
  { id: 'spacing', cell: [300, 64], find: tgroup('With Spacing') },
  { id: 'vertical', cell: [120, 160], find: tgroup('Vertical') },
  { id: 'vertical-outline', cell: [160, 160], find: tgroup('Vertical Outline') },
  { id: 'item-focus', cell: [200, 64], find: { example: 'Outline', sel: '[data-slot=toggle-group-item]' }, steps: [{ focus: true }] },
];

// ButtonGroup: groups of buttons, a text, groups in a group, a column; a part with the keys' focus over its neighbours.
const bgroup = (example, nth = 0) => ({ example, sel: '[data-slot=button-group]', nth });
const buttonGroupCases = [
  { id: 'basic', cell: [260, 64], find: bgroup('Basic') },
  { id: 'text', cell: [260, 64], find: bgroup('With Text', 0) },
  { id: 'icons', cell: [200, 64], find: bgroup('With Icons') },
  { id: 'pagination', cell: [400, 64], find: bgroup('Pagination') },
  { id: 'pagination-split', cell: [300, 64], find: bgroup('Pagination Split') },
  { id: 'vertical', cell: [100, 120], find: bgroup('Vertical') },
  { id: 'focus', cell: [260, 64], find: bgroup('Basic'), steps: [{ focus: { example: 'Basic', sel: '[data-slot=button-group] > [data-slot=button]', nth: 1 } }] },
  { id: 'focus-first', cell: [260, 64], find: bgroup('Basic'), steps: [{ focus: { example: 'Basic', sel: '[data-slot=button-group] > [data-slot=button]', nth: 0 } }] },
  { id: 'focus-middle', cell: [400, 64], find: bgroup('Pagination'), steps: [{ focus: { example: 'Pagination', sel: '[data-slot=button-group] > [data-slot=button]', nth: 3 } }] },
  { id: 'with-input', cell: [420, 64], find: bgroup('With Input', 0) },
  { id: 'with-input-first', cell: [420, 64], find: bgroup('With Input', 1) },
  { id: 'input-focus', cell: [420, 64], find: bgroup('With Input', 0), steps: [{ focus: { example: 'With Input', sel: '[data-slot=button-group] > input', nth: 0 } }] },
  { id: 'text-input', cell: [420, 64], find: bgroup('With Text', 1) },
  { id: 'select', cell: [420, 64], find: bgroup('With Select') },
  { id: 'select-input', cell: [420, 64], find: bgroup('With Select and Input') },
  { id: 'nested', cell: [420, 64], find: bgroup('Nested', 0) },
];

export const CASES = {
  button: {
    example: 'button-example',
    // The documentation page's examples, in its order (button.mdx); those drawn here are in
    // packages/shadcn_examples/src/actions.pion. button-rtl waits for visual right-to-left layout.
    docs: {
      order: ['button-demo', 'button-size', 'button-default', 'button-outline', 'button-secondary', 'button-ghost',
        'button-destructive', 'button-link', 'button-icon', 'button-with-icon', 'button-rounded', 'button-spinner',
        'button-group-demo', 'button-aschild', 'button-rtl'],
      skip: ['button-rtl'],
    },
    cases: buttonCases,
  },
  toggle: {
    example: 'toggle-example',
    docs: {
      order: ['toggle-demo', 'toggle-outline', 'toggle-text', 'toggle-sizes', 'toggle-disabled', 'toggle-rtl'],
      skip: ['toggle-rtl'],
    },
    cases: toggleCases,
  },
  'toggle-group': {
    example: 'toggle-group-example',
    docs: {
      order: ['toggle-group-demo', 'toggle-group-outline', 'toggle-group-sizes', 'toggle-group-spacing',
        'toggle-group-vertical', 'toggle-group-disabled', 'toggle-group-font-weight-selector', 'toggle-group-rtl'],
      skip: ['toggle-group-rtl'],
    },
    cases: toggleGroupCases,
  },
  'button-group': {
    example: 'button-group-example',
    docs: {
      order: ['button-group-demo', 'button-group-orientation', 'button-group-size', 'button-group-nested',
        'button-group-separator', 'button-group-split', 'button-group-input', 'button-group-input-group',
        'button-group-dropdown', 'button-group-select', 'button-group-popover', 'button-group-rtl'],
      skip: ['button-group-rtl'],
    },
    cases: buttonGroupCases,
  },
  direction: {
    docs: { order: ['card-rtl'], skip: ['card-rtl'] },
    cases: [],
  },
};

// This category's components by wave (JSON: scripts/parity_report.py reads it): a wave's report and its
// docs/parity/<wave>.md take them in.
export const WAVES = {"w0": ["button"], "actions": ["toggle", "toggle-group", "button-group"]};
