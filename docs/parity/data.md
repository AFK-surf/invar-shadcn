# Data parity: Carousel

Every case below is the same part in the same state drawn twice: by ui.shadcn.com in Chrome and by Invar's native
renderer, both at 3x, both set in Geist, compared pixel for pixel. Every difference left is listed with its measured
size and why it stays.

## Method

As in [`w0.md`](w0.md): `node scripts/capture_ref.mjs --slug carousel` takes each case of `scripts/cases/data.mjs` from
the Nova registry example (`/preview/radix/carousel-example`); `SHADCN_SHOTS_ONLY=carousel SHADCN_SHOTS_OUT=<dir> $PIONC
run packages/shadcn_shots` draws the twins of `packages/shadcn_twins/src/parity_data.pion`; `python3
scripts/parity_report.py --wave data --cand <dir>` compares them.

12 cells: Carousel 6 states (`basic`, `basic-next` after pressing the next button, `basic-next-hover`,
`basic-next-focus`, `multiple` with `align="start"` and `share=1/3`, `with-gap` with `gap=4` and `share=1/2`), light and
dark.

## Results

| Component | Cells | Median RMSE | Alarms (`INK` / `INK COLOUR`) | Largest change outside words and icons (3x) |
| --- | ---: | ---: | ---: | --- |
| carousel | 12 | 0.29 | 0 | `multiple` light 5 584 px (0.497 %) |

Median RMSE over the 12 cells: 0.29. All 12 cells pass `parity_report.py --wave data` with 0 missing and 0 alarms.

## Differences kept

| What | Measured | Why it stays |
| --- | --- | --- |
| A round corner's curve | `basic`, `basic-next`, `basic-next-hover`, `basic-next-focus`: 108 to 292 px > 16 at 3x (0.005–0.014 %), lying on the card's `rounded-xl` corners and the circular navigation buttons | Kept on purpose: this library draws its round corners as Invar does, smooth (`paint/src/smooth.pion`), not as CSS's circular arc. |
| A box at a fraction of a point | `multiple` (`basis-1/3`, card width 109.33 pt, height 141.33 pt: 2 979 dark / 5 584 light px > 16, RMSE 4.31 / 4.75) and `with-gap` (width 368.17 pt, `basis-1/2`, card width 174.08 pt: 349 dark / 545 light px > 16, RMSE 1.09 / 1.23): Chrome rounds card edges to whole CSS pixels while Invar draws at 3x device pixels, shifting the 1 px outer card rings and centred digits by 1 device pixel (0.33 pt) | `docs/invar-gaps.md`, "A box's painted edges are where it is laid out". |

## Every cell

| Case | Theme | RMSE | Changed > 16 | Outside words and icons (px > 16, 3x) |
| --- | --- | ---: | ---: | ---: |
| `carousel/basic` | dark | 0.23 | 0.01 % | 110 |
| `carousel/basic` | light | 0.28 | 0.01 % | 211 |
| `carousel/basic-next` | dark | 0.25 | 0.01 % | 108 |
| `carousel/basic-next` | light | 0.29 | 0.01 % | 212 |
| `carousel/basic-next-hover` | dark | 0.23 | 0.01 % | 110 |
| `carousel/basic-next-hover` | light | 0.28 | 0.01 % | 211 |
| `carousel/basic-next-focus` | dark | 0.24 | 0.01 % | 110 |
| `carousel/basic-next-focus` | light | 0.34 | 0.01 % | 292 |
| `carousel/multiple` | dark | 4.31 | 0.38 % | 2 979 |
| `carousel/multiple` | light | 4.75 | 0.61 % | 5 584 |
| `carousel/with-gap` | dark | 1.09 | 0.06 % | 349 |
| `carousel/with-gap` | light | 1.23 | 0.07 % | 545 |
