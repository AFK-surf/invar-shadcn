// The forms' parity cases (Input, Select, Label, Textarea, Checkbox, Switch, RadioGroup, Slider, Field, InputGroup,
// InputOTP, NativeSelect): see scripts/shadcn_cases.mjs for what a case says. Their Invar twins are in
// packages/shadcn_twins/src/parity_forms.pion.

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

const field = (example, nth = 0) => ({ example, sel: '[data-slot=field]', nth });
const labelCases = [
  { id: 'with-input', cell: [400, 96], find: field('With Input') },
  { id: 'disabled', cell: [400, 96], find: field('Disabled') },
  { id: 'with-checkbox', cell: [400, 64], find: field('With Checkbox') },
  { id: 'with-textarea', cell: [400, 128], find: field('With Textarea') },
];

// Sets a textarea's value as typing would, without a caret in the picture.
const SET_AREA = (v) => SET_VALUE(v).replace('HTMLInputElement', 'HTMLTextAreaElement');
const area = (example) => ({ example, sel: 'textarea[data-slot=textarea]' });
const textareaCases = [
  { id: 'placeholder', cell: [400, 112], find: area('Basic') },
  { id: 'invalid', cell: [400, 112], find: area('Invalid') },
  { id: 'with-label', cell: [400, 200], find: field('With Label') },
  { id: 'with-description', cell: [400, 240], find: field('With Description') },
  { id: 'disabled', cell: [400, 128], find: field('Disabled') },
  { id: 'focus', cell: [400, 112], find: area('Basic'), steps: [{ focus: true }, { eval: "document.documentElement.style.caretColor = 'transparent'" }] },
  {
    id: 'filled', cell: [400, 112], find: area('Basic'),
    steps: [{ focus: true }, { eval: SET_AREA('Hello there.\nA second line, and a third\nthat wraps.') }], forced: 'value set by script',
  },
];

const box = (example, nth = 0) => ({ example, sel: 'button[data-slot=checkbox]', nth });
const checkboxCases = [
  { id: 'basic', cell: [400, 64], find: field('Basic') },
  { id: 'with-description', cell: [400, 96], find: field('With Description') },
  { id: 'invalid', cell: [400, 64], find: field('Invalid') },
  { id: 'disabled', cell: [400, 64], find: field('Disabled') },
  { id: 'focus', cell: [64, 64], find: box('Basic'), steps: [{ focus: true }] },
  { id: 'checked-focus', cell: [64, 64], find: box('With Description'), steps: [{ focus: true }] },
  {
    // Radix's `checked="indeterminate"`: the checked box's root told so (its indicator stays, as Radix keeps it then).
    id: 'indeterminate', cell: [64, 64], find: box('With Description'), steps: [{ attr: ['data-state', 'indeterminate'] }],
    forced: 'data-state set by script',
  },
  { id: 'with-title', cell: [400, 112], find: { example: 'With Title', sel: 'label[data-slot=field-label]', nth: 0 } },
  { id: 'with-title-disabled', cell: [400, 112], find: { example: 'With Title', sel: 'label[data-slot=field-label]', nth: 1 } },
  { id: 'group', cell: [400, 180], find: field('Group') },
];

const sw = (example, nth = 0) => ({ example, sel: 'button[data-slot=switch]', nth });
const switchCases = [
  { id: 'basic', cell: [400, 64], find: field('Basic') },
  { id: 'checked', cell: [64, 48], find: sw('With Label') },
  { id: 'sm', cell: [64, 48], find: sw('Sizes', 0) },
  { id: 'default', cell: [64, 48], find: sw('Sizes', 1) },
  { id: 'disabled', cell: [64, 48], find: sw('Disabled', 0) },
  { id: 'disabled-checked', cell: [64, 48], find: sw('Disabled', 1) },
  { id: 'focus', cell: [64, 48], find: sw('Basic'), steps: [{ focus: true }] },
  { id: 'checked-focus', cell: [64, 48], find: sw('With Label'), steps: [{ focus: true }] },
  { id: 'invalid', cell: [64, 48], find: sw('Basic'), steps: [{ attr: ['aria-invalid', 'true'] }], forced: 'aria-invalid set by script' },
  { id: 'with-description', cell: [400, 112], find: { example: 'With Description', sel: 'label[data-slot=field-label]' } },
];

const group = (example) => ({ example, sel: '[data-slot=radio-group]' });
const radioCases = [
  { id: 'basic', cell: [400, 112], find: group('Basic') },
  { id: 'with-descriptions', cell: [400, 240], find: group('With Descriptions') },
  { id: 'fieldset', cell: [400, 200], find: { example: 'With FieldSet', sel: '[data-slot=field-set]' } },
  { id: 'disabled', cell: [400, 112], find: group('Disabled') },
  { id: 'invalid', cell: [400, 200], find: { example: 'Invalid', sel: '[data-slot=field-set]' } },
  { id: 'focus', cell: [64, 64], find: { example: 'Basic', sel: 'button[data-slot=radio-group-item]', nth: 1 }, steps: [{ focus: true }] },
];

const sl = (example, nth = 0) => ({ example, sel: '[data-slot=slider]', nth });
const sliderCases = [
  { id: 'basic', cell: [400, 48], find: sl('Basic') },
  { id: 'range', cell: [400, 48], find: sl('Range') },
  { id: 'vertical', cell: [64, 200], find: sl('Vertical', 0) },
  { id: 'disabled', cell: [400, 48], find: sl('Disabled') },
  { id: 'focus', cell: [400, 48], find: sl('Basic'), steps: [{ focus: { example: 'Basic', sel: '[data-slot=slider-thumb]' } }] },
  { id: 'hover', cell: [400, 48], find: sl('Basic'), steps: [{ hover: { example: 'Basic', sel: '[data-slot=slider-thumb]' } }] },
];

const fieldCases = [
  { id: 'input', cell: [400, 96], find: field('Input Fields', 0) },
  { id: 'description', cell: [400, 128], find: field('Input Fields', 1) },
  { id: 'description-first', cell: [400, 128], find: field('Input Fields', 2) },
  { id: 'invalid', cell: [400, 128], find: field('Input Fields', 6) },
  { id: 'checkbox-right', cell: [400, 64], find: field('Checkbox Fields', 1) },
  { id: 'legend-label', cell: [400, 200], find: { example: 'Checkbox Fields', sel: '[data-slot=field-set]' } },
  { id: 'horizontal-switch', cell: [400, 96], find: field('Horizontal Fields', 2) },
];

const ig = (example, nth = 0) => ({ example, sel: '[data-slot=input-group]', nth });
const inputGroupCases = [
  { id: 'basic', cell: [400, 64], find: ig('Basic', 0) },
  { id: 'disabled', cell: [400, 64], find: ig('Basic', 1) },
  { id: 'invalid', cell: [400, 64], find: ig('Basic', 2) },
  { id: 'focus', cell: [400, 64], find: ig('Basic', 0), steps: [{ focus: { example: 'Basic', sel: '[data-slot=input-group-control]', nth: 0 } }, { eval: "document.documentElement.style.caretColor = 'transparent'" }] },
  { id: 'inline-start', cell: [400, 64], find: ig('With Addons', 0) },
  { id: 'inline-end', cell: [400, 64], find: ig('With Addons', 1) },
  { id: 'block-start', cell: [400, 96], find: ig('With Addons', 3) },
  { id: 'block-end', cell: [400, 96], find: ig('With Addons', 4) },
  { id: 'text-end', cell: [400, 64], find: ig('With Addons', 8) },
  { id: 'button', cell: [400, 64], find: ig('With Buttons', 0) },
  { id: 'button-outline', cell: [400, 64], find: ig('With Buttons', 1) },
  { id: 'button-end', cell: [400, 64], find: ig('With Buttons', 3) },
  { id: 'button-icon', cell: [400, 64], find: ig('With Buttons', 4) },
  { id: 'button-icon-secondary', cell: [400, 64], find: ig('With Buttons', 5) },
  { id: 'textarea', cell: [400, 112], find: ig('Textarea', 0) },
  { id: 'textarea-invalid', cell: [400, 112], find: ig('Textarea', 1) },
  { id: 'textarea-block-start', cell: [400, 128], find: ig('Textarea', 3) },
  { id: 'textarea-block-end', cell: [400, 128], find: ig('Textarea', 4) },
];

const otp = (example) => ({ example, sel: 'div:has(> [data-slot=input-otp-group])' });
const otpCases = [
  { id: 'simple', cell: [400, 64], find: otp('Simple') },
  { id: 'separators', cell: [400, 64], find: otp('With Separator') },
  { id: 'disabled', cell: [400, 64], find: otp('Disabled') },
  { id: 'four', cell: [400, 64], find: otp('4 Digits') },
  { id: 'invalid', cell: [400, 64], find: otp('Invalid State') },
  {
    // The keys in it: the first slot active; its caret blinks, so the picture is taken while it shows (forced).
    id: 'focus', cell: [400, 64], find: otp('Simple'),
    steps: [{ focus: { example: 'Simple', sel: 'input[data-slot=input-otp]' } }, { eval: "document.querySelectorAll('[data-slot=input-otp-slot] .cn-input-otp-caret-line').forEach((e) => { e.style.animation = 'none'; })" }],
    forced: 'caret held visible',
  },
  { id: 'typed', cell: [400, 64], find: otp('Simple'), steps: [{ focus: { example: 'Simple', sel: 'input[data-slot=input-otp]' } }, { type: '12' }] },
];

const ns = (example, nth = 0) => ({ example, sel: '[data-slot=native-select-wrapper]', nth });
const nativeCases = [
  { id: 'basic', cell: [240, 64], find: ns('Basic') },
  { id: 'groups', cell: [240, 64], find: ns('With Groups') },
  { id: 'sm', cell: [240, 64], find: ns('Sizes', 0) },
  { id: 'disabled', cell: [240, 64], find: ns('Disabled') },
  { id: 'invalid', cell: [240, 64], find: ns('Invalid') },
  { id: 'focus', cell: [240, 64], find: ns('Basic'), steps: [{ focus: { example: 'Basic', sel: 'select[data-slot=native-select]' } }] },
];

const qn = (example) => ({ example, sel: '[data-slot=questionnaire]' });
const questionnaireCases = [
  { id: 'standalone', cell: [560, 460], find: qn('Standalone') },
  {
    id: 'selected',
    cell: [560, 460],
    find: qn('Standalone'),
    steps: [{ click: { example: 'Standalone', sel: '[data-slot=questionnaire-choice]', text: 'Sub-agent delegation' } }],
  },
  {
    id: 'error',
    cell: [560, 480],
    find: qn('Standalone'),
    steps: [{ click: { example: 'Standalone', sel: '[data-slot=questionnaire-next]' } }],
  },
  {
    id: 'multiple',
    cell: [560, 340],
    find: qn('Standalone'),
    steps: [
      { click: { example: 'Standalone', sel: '[data-slot=questionnaire-choice]', text: 'Sub-agent delegation' } },
      { click: { example: 'Standalone', sel: '[data-slot=questionnaire-next]' } },
      { click: { example: 'Standalone', sel: '[data-slot=questionnaire-choice]', text: 'Progress' } },
    ],
  },
  { id: 'no-description', cell: [560, 340], find: qn('No description') },
  { id: 'disabled', cell: [560, 400], find: qn('Disabled') },
];

const formCases = [
  { id: 'basic', cell: [400, 96], find: field('Input Fields', 0) },
  { id: 'description', cell: [400, 128], find: field('Input Fields', 1) },
  { id: 'invalid', cell: [400, 128], find: field('Input Fields', 6) },
  { id: 'disabled', cell: [400, 128], find: field('Input Fields', 7) },
  {
    id: 'focus', cell: [400, 96], find: field('Input Fields', 0),
    steps: [{ focus: { example: 'Input Fields', sel: 'input[data-slot=input]', nth: 0 } }, { eval: "document.documentElement.style.caretColor = 'transparent'" }],
  },
];

export const CASES = {
  input: {
    example: 'input-example',
    docs: {
      order: [
        'input-demo', 'input-basic', 'input-field', 'input-fieldgroup', 'input-disabled',
        'input-invalid', 'input-file', 'input-inline', 'input-grid', 'input-required',
        'input-badge', 'input-input-group', 'input-button-group', 'input-form', 'input-rtl',
      ],
      skip: ['input-file', 'input-rtl'],
    },
    cases: inputCases,
  },
  select: {
    example: 'select-example',
    docs: {
      order: ['select-demo', 'select-align-item', 'select-groups', 'select-scrollable', 'select-disabled', 'select-invalid', 'select-rtl'],
      skip: ['select-rtl'],
    },
    cases: selectCases,
  },
  label: { example: 'label-example', docs: { order: ['label-demo', 'field-demo', 'label-rtl'], skip: ['label-rtl'] }, cases: labelCases },
  textarea: {
    example: 'textarea-example',
    docs: { order: ['textarea-demo', 'textarea-field', 'textarea-disabled', 'textarea-invalid', 'textarea-button', 'textarea-rtl'], skip: ['textarea-rtl'] },
    cases: textareaCases,
  },
  checkbox: {
    example: 'checkbox-example',
    docs: {
      order: ['checkbox-demo', 'checkbox-invalid', 'checkbox-basic', 'checkbox-description', 'checkbox-disabled', 'checkbox-group', 'checkbox-table', 'checkbox-rtl'],
      skip: ['checkbox-rtl'],
    },
    cases: checkboxCases,
  },
  switch: {
    example: 'switch-example',
    docs: {
      order: ['switch-demo', 'switch-description', 'switch-choice-card', 'switch-disabled', 'switch-invalid', 'switch-sizes', 'switch-rtl'],
      skip: ['switch-rtl'],
    },
    cases: switchCases,
  },
  'radio-group': {
    example: 'radio-group-example',
    docs: {
      order: ['radio-group-demo', 'radio-group-description', 'radio-group-choice-card', 'radio-group-fieldset', 'radio-group-disabled', 'radio-group-invalid', 'radio-group-rtl'],
      skip: ['radio-group-rtl'],
    },
    cases: radioCases,
  },
  slider: {
    example: 'slider-example',
    docs: {
      order: ['slider-demo', 'slider-range', 'slider-multiple', 'slider-vertical', 'slider-controlled', 'slider-disabled', 'slider-rtl'],
      skip: ['slider-multiple', 'slider-rtl'],
    },
    cases: sliderCases,
  },
  field: {
    example: 'field-example',
    docs: {
      order: [
        'field-demo', 'field-input', 'field-textarea', 'field-select', 'field-slider',
        'field-fieldset', 'field-checkbox', 'field-radio', 'field-switch',
        'field-choice-card', 'field-group', 'field-rtl', 'field-responsive',
      ],
      skip: ['field-rtl'],
    },
    cases: fieldCases,
  },
  form: {
    example: 'field-example',
    docs: {
      url: 'https://ui.shadcn.com/docs/forms/react-hook-form',
      order: [
        'form-rhf-demo',
        'form-rhf-input',
        'form-rhf-textarea',
        'form-rhf-select',
        'form-rhf-checkbox',
        'form-rhf-radiogroup',
        'form-rhf-switch',
        'form-rhf-complex',
        'form-rhf-array',
      ],
      skip: [
        'form-rhf-input',
        'form-rhf-textarea',
        'form-rhf-select',
        'form-rhf-checkbox',
        'form-rhf-radiogroup',
        'form-rhf-switch',
        'form-rhf-complex',
        'form-rhf-array',
      ],
    },
    cases: formCases,
  },
  'input-group': {
    example: 'input-group-example',
    docs: {
      order: [
        'input-group-demo', 'input-group-inline-start', 'input-group-inline-end',
        'input-group-block-start', 'input-group-block-end', 'input-group-icon',
        'input-group-text', 'input-group-button', 'input-group-kbd', 'input-group-dropdown',
        'input-group-spinner', 'input-group-textarea', 'input-group-custom', 'input-group-rtl',
      ],
      skip: ['input-group-rtl'],
    },
    cases: inputGroupCases,
  },
  'input-otp': {
    example: 'input-otp-example',
    docs: {
      order: [
        'input-otp-demo', 'input-otp-pattern', 'input-otp-separator', 'input-otp-disabled',
        'input-otp-controlled', 'input-otp-invalid', 'input-otp-four-digits', 'input-otp-alphanumeric',
        'input-otp-form', 'input-otp-rtl',
      ],
      skip: ['input-otp-rtl'],
    },
    cases: otpCases,
  },
  'native-select': {
    example: 'native-select-example',
    docs: { order: ['native-select-demo', 'native-select-groups', 'native-select-disabled', 'native-select-invalid', 'native-select-rtl'], skip: ['native-select-rtl'] },
    cases: nativeCases,
  },
  questionnaire: {
    example: 'questionnaire-example',
    docs: {
      order: [
        'questionnaire-demo',
        'questionnaire-multiple',
        'questionnaire-freeform',
        'questionnaire-skip',
        'questionnaire-shortcuts',
        'questionnaire-validation',
        'questionnaire-controlled',
        'questionnaire-resume',
        'questionnaire-conditional',
        'questionnaire-navigation-state',
        'questionnaire-progress',
        'questionnaire-animated',
        'questionnaire-card',
        'questionnaire-dialog',
      ],
      skip: [
        'questionnaire-multiple',
        'questionnaire-freeform',
        'questionnaire-skip',
        'questionnaire-shortcuts',
        'questionnaire-validation',
        'questionnaire-controlled',
        'questionnaire-resume',
        'questionnaire-conditional',
        'questionnaire-navigation-state',
        'questionnaire-progress',
        'questionnaire-animated',
        'questionnaire-card',
        'questionnaire-dialog',
      ],
    },
    cases: questionnaireCases,
  },
};

// This category's components by wave (JSON: scripts/parity_report.py reads it): a wave's report and its
// docs/parity/<wave>.md take them in.
export const WAVES = {"w0": ["input", "select"], "forms": ["label", "textarea", "checkbox", "switch", "radio-group", "slider", "field", "form", "input-group", "input-otp", "native-select", "questionnaire"]};
