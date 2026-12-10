// The overlays' parity cases (Dialog): see scripts/shadcn_cases.mjs for what a case says. Their Invar twins are in
// packages/shadcn_shots/src/parity_overlays.pion.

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

export const CASES = {
  dialog: { example: 'dialog-example', cases: dialogCases },
};

// This category's components by wave (JSON: scripts/parity_report.py reads it): a wave's report and its
// docs/parity/<wave>.md take them in.
export const WAVES = {"w0": ["dialog"]};
