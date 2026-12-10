// The actions' parity cases (Button): see scripts/shadcn_cases.mjs for what a case says. Their Invar twins are in
// packages/shadcn_shots/src/parity_actions.pion.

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

export const CASES = {
  button: {
    example: 'button-example',
    cases: buttonCases,
  },
};

// This category's components by wave (JSON: scripts/parity_report.py reads it): a wave's report and its
// docs/parity/<wave>.md take them in.
export const WAVES = {"w0": ["button"]};
