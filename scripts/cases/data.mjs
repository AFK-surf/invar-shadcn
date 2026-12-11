// The data components' parity cases (Carousel): see scripts/shadcn_cases.mjs for what a case says. Their Invar twins
// are in packages/shadcn_twins/src/parity_data.pion.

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

export const CASES = {
  carousel: { example: 'carousel-example', cases: carouselCases },
};

// This category's components by wave (JSON: scripts/parity_report.py reads it): a wave's report and its
// docs/parity/<wave>.md take them in.
export const WAVES = {"data": ["carousel"]};
