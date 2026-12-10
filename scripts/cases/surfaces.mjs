// The surfaces' parity cases (Card): see scripts/shadcn_cases.mjs for what a case says. Their Invar twins are in
// packages/shadcn_shots/src/parity_surfaces.pion.

const CARD_CELL = [432, 300];
const cardCases = [
  { id: 'default', cell: CARD_CELL, find: { example: 'Default Size', sel: '[data-slot=card]' } },
  { id: 'small', cell: CARD_CELL, find: { example: 'Small Size', sel: '[data-slot=card]' } },
  { id: 'header-border', cell: CARD_CELL, find: { example: 'Header with Border', sel: '[data-slot=card]' } },
  { id: 'footer-border', cell: CARD_CELL, find: { example: 'Footer with Border', sel: '[data-slot=card]' } },
  { id: 'header-action', cell: [432, 96], find: { example: 'Meeting Notes', sel: '[data-slot=card-header]' } },
];

export const CASES = {
  card: { example: 'card-example', cases: cardCases },
};

// This category's components by wave (JSON: scripts/parity_report.py reads it): a wave's report and its
// docs/parity/<wave>.md take them in.
export const WAVES = {"w0": ["card"]};
