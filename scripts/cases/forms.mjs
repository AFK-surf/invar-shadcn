// The forms' parity cases (Input, Select): see scripts/shadcn_cases.mjs for what a case says. Their Invar twins are in
// packages/shadcn_shots/src/parity_forms.pion.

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
  input: { example: 'input-example', cases: inputCases },
  select: { example: 'select-example', cases: selectCases },
};

// This category's components by wave (JSON: scripts/parity_report.py reads it): a wave's report and its
// docs/parity/<wave>.md take them in.
export const WAVES = {"w0": ["input", "select"]};
