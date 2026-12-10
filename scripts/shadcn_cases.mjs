// The parity cases of each shadcn component: which control of the live ui.shadcn.com example page to look at
// (`find`: a selector, inside the example titled `example`, with its words `text`), how to bring it into its state
// (clicks, hovers, keyboard focus, keys, or an attribute its own styles read, marked `forced`), and the cell it is
// centred in (points; pictures are 3x). `target`: what is measured once the steps ran (a portal's content);
// `union`: a second element the picture also takes in; `inViewport`: taken without resizing the page's viewport (what a
// resize closes stays open); `keep`: what stays visible when the rest is hidden.
//
// Every case id here has a twin cell in packages/shadcn_shots/src/parity.pion drawn with the same words, icon,
// variant, size and state.

/// The page query (`preset=none`: no preset code, so the parameters below are read as they are): the Radix components in the Nova style on the neutral theme, set in Geist, Lucide icons.
export const QUERY = 'preset=none&style=nova&theme=neutral&baseColor=neutral&chartColor=neutral&font=geist&fontHeading=inherit&iconLibrary=lucide&radius=default&menuAccent=subtle&menuColor=default';

const VARIANTS = ['default', 'secondary', 'outline', 'ghost', 'destructive', 'link'];
const SIZES = ['xs', 'sm', 'default', 'lg'];
const LABEL = { default: 'Default', secondary: 'Secondary', outline: 'Outline', ghost: 'Ghost', destructive: 'Destructive', link: 'Link' };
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

// Sets an input's value as typing would, without a caret in the picture (React reads the native setter).
const SET_VALUE = (v) => `(() => { const e = document.activeElement; const set = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set; set.call(e, ${JSON.stringify(v)}); e.dispatchEvent(new Event('input', { bubbles: true })); e.blur(); })()`;

const INPUT_CELL = [400, 64];
const inputCases = [
  { id: 'placeholder', cell: INPUT_CELL, find: { example: 'Basic', sel: 'input[data-slot=input]' } },
  { id: 'invalid', cell: INPUT_CELL, find: { example: 'Invalid', sel: 'input[data-slot=input]' } },
  { id: 'disabled', cell: INPUT_CELL, find: { example: 'Disabled', sel: 'input[data-slot=input]' } },
  { id: 'focus', cell: INPUT_CELL, find: { example: 'Basic', sel: 'input[data-slot=input]' }, steps: [{ focus: true }, { eval: "document.documentElement.style.caretColor = 'transparent'" }] },
  {
    id: 'filled', cell: INPUT_CELL, find: { example: 'Basic', sel: 'input[data-slot=input]' },
    steps: [{ focus: true }, { eval: SET_VALUE('hello@example.com') }], forced: 'value set by script',
  },
];

const CARD_CELL = [432, 300];
const cardCases = [
  { id: 'default', cell: CARD_CELL, find: { example: 'Default Size', sel: '[data-slot=card]' } },
  { id: 'small', cell: CARD_CELL, find: { example: 'Small Size', sel: '[data-slot=card]' } },
  { id: 'header-border', cell: CARD_CELL, find: { example: 'Header with Border', sel: '[data-slot=card]' } },
  { id: 'footer-border', cell: CARD_CELL, find: { example: 'Footer with Border', sel: '[data-slot=card]' } },
  { id: 'header-action', cell: [432, 96], find: { example: 'Meeting Notes', sel: '[data-slot=card-header]' } },
];

const dialogCases = [
  {
    // Radix gives the first input the focus with its words picked: the pick collapsed and the caret hidden, so the
    // picture is the focused field at rest.
    id: 'form', cell: [448, 440], find: { example: 'With Form', sel: 'button' }, target: '[data-slot=dialog-content]',
    keep: ['[data-slot=dialog-overlay]'],
    steps: [
      { click: true }, { until: "document.querySelector('[data-slot=dialog-content]')" }, { wait: 400 },
      { eval: "const e = document.activeElement; e.setSelectionRange(e.value.length, e.value.length); document.documentElement.style.caretColor = 'transparent'" },
    ],
  },
  {
    id: 'no-close', cell: [448, 200], find: { example: 'No Close Button', sel: 'button' }, target: '[data-slot=dialog-content]',
    keep: ['[data-slot=dialog-overlay]'], steps: [{ click: true }, { until: "document.querySelector('[data-slot=dialog-content]')" }, { wait: 400 }],
  },
];

const SELECT_CELL = [240, 64];
const trigger = (example, nth = 0) => ({ example, sel: 'button[data-slot=select-trigger]', nth });
const selectCases = [
  { id: 'placeholder', cell: SELECT_CELL, find: trigger('Basic') },
  { id: 'sm', cell: SELECT_CELL, find: trigger('Sizes', 0) },
  { id: 'invalid', cell: SELECT_CELL, find: trigger('Invalid') },
  { id: 'disabled', cell: SELECT_CELL, find: trigger('Disabled') },
  { id: 'focus', cell: SELECT_CELL, find: trigger('Basic'), steps: [{ focus: true }] },
  {
    // Opened from the keyboard (its first item highlighted), in the popper placement.
    id: 'open', cell: [240, 260], find: trigger('Popper'), union: '[data-slot=select-content]', inViewport: true,
    keep: ['[data-radix-popper-content-wrapper]'],
    steps: [{ focus: true }, { key: ['ArrowDown', 'ArrowDown', 40] }, { until: "document.querySelector('[data-slot=select-content]')" }, { wait: 400 }],
  },
  {
    id: 'open-chosen', cell: [240, 260], find: trigger('Popper'), union: '[data-slot=select-content]', inViewport: true,
    keep: ['[data-radix-popper-content-wrapper]'],
    steps: [
      { focus: true }, { key: ['ArrowDown', 'ArrowDown', 40] }, { until: "document.querySelector('[data-slot=select-content]')" }, { wait: 300 },
      { key: ['ArrowDown', 'ArrowDown', 40] }, { key: ['Enter', 'Enter', 13] }, { wait: 400 },
      { key: ['ArrowDown', 'ArrowDown', 40] }, { until: "document.querySelector('[data-slot=select-content]')" }, { wait: 400 },
    ],
  },
  {
    // The content alone (labels, separator, items): its placement here is Radix's item-aligned one, compared apart.
    id: 'groups-content', cell: [240, 280], find: trigger('With Groups & Labels'), target: '[data-slot=select-content]', inViewport: true,
    keep: ['[data-radix-select-viewport]'],
    steps: [{ focus: true }, { key: ['ArrowDown', 'ArrowDown', 40] }, { until: "document.querySelector('[data-slot=select-content]')" }, { wait: 400 }],
  },
];

export const CASES = {
  button: {
    example: 'button-example',
    cases: buttonCases,
    overview: [{ find: { sel: '[data-slot=example]', nth: 0 }, margin: 0 }],
  },
  input: { example: 'input-example', cases: inputCases },
  card: { example: 'card-example', cases: cardCases },
  dialog: { example: 'dialog-example', cases: dialogCases },
  select: { example: 'select-example', cases: selectCases },
};

export { LABEL };
