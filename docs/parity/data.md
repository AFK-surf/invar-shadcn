# Data parity: Carousel, Calendar

Every case below is the same part in the same state drawn twice: by ui.shadcn.com in Chrome and by Invar's native
renderer, both at 3x, both set in Geist, compared pixel for pixel. Every difference left is listed with its measured
size and why it stays.

## Method

As in [`w0.md`](w0.md): `node scripts/capture_ref.mjs --slug <slug>` takes each case of `scripts/cases/data.mjs` from
the Nova registry examples (`/preview/radix/carousel-example`, `/preview/radix/calendar-example`);
`SHADCN_SHOTS_OUT=<dir> $PIONC run packages/shadcn_shots` draws the twins of `packages/shadcn_twins/src/parity_data.pion`;
`python3 scripts/parity_report.py --wave data --cand <dir>` compares them.

- **Carousel** (12 cells): 6 states (`basic`, `basic-next`, `basic-next-hover`, `basic-next-focus`, `multiple`,
  `with-gap`), light and dark.
- **Calendar** (16 cells): 8 states (`in-card`, `single-dropdown`, `range-two-months`, `week-numbers`, `custom-days`,
  `day-hover`, `day-focus`, `nav-next-hover`), light and dark, captured with a frozen UTC clock (`--clock
  2026-06-12T12:00:00Z --timezone UTC`, a Friday in row 2 so today, outside days, cross-month ranges, week numbers and
  custom day buttons are all deterministic and visible). Date Picker is a composition of `Popover`, `Button` and
  `Calendar` (no separate root component; covered by `date_picker_popover_calendar_composition_light_and_dark`).

## Results

| Component | Cells | Median RMSE | Alarms (`INK` / `INK COLOUR`) | Largest change outside words and icons (3x) |
| --- | ---: | ---: | ---: | --- |
| carousel | 12 | 0.29 | 0 | `multiple` light 5 584 px (0.497 %) |
| calendar | 16 | 15.65 | 0 | `day-focus` dark 158 px (0.023 %) |

All 28 cells across `carousel` (12) and `calendar` (16) pass `parity_report.py` with 0 missing, 0 unkept alarms and
0 stale entries.

## Differences kept

| What | Measured | Why it stays |
| --- | --- | --- |
| A round corner's curve | Carousel `basic*`: 108 to 292 px > 16 at 3x (0.005–0.014 %), lying on the card's `rounded-xl` corners and the circular navigation buttons; Calendar `day-focus`: 155 light / 158 dark px > 16 at 3x (0.023 %) on the 3 pt focus ring | Kept on purpose: this library draws its round corners as Invar does, smooth (`paint/src/smooth.pion`), not as CSS's circular arc. |
| A box at a fraction of a point | Carousel `multiple` (`basis-1/3`, card width 109.33 pt, height 141.33 pt: 2 979 dark / 5 584 light px > 16, RMSE 4.31 / 4.75) and `with-gap` (width 368.17 pt, `basis-1/2`, card width 174.08 pt: 349 dark / 545 light px > 16, RMSE 1.09 / 1.23): Chrome rounds card edges to whole CSS pixels while Invar draws at 3x device pixels, shifting the 1 px outer card rings and centred digits by 1 device pixel (0.33 pt) | `docs/invar-gaps.md`, "A box's painted edges are where it is laid out". |
| Caption dropdown popup | Calendar `captionLayout="dropdown"` opens shadcn's floating `Select` listbox rather than the browser's native `<select>` menu | Kept on purpose: native OS `<select>` menus do not exist in a pure-GPU UI tree; the trigger box matches `.cn-calendar-dropdown-root` + `.cn-calendar-caption-label` (0 px outside glyphs). |
| Day-cell glyph sub-pixel seating | Calendar 16 cells: 0 px outside glyphs on 14/16 cells, ink ratio 0.84–1.11, colour delta 0.0–3.7 (12.6–12.8 on `day-focus` ring); RMSE 15.17–25.11 is concentrated inside the 35–70 small day/weekday/price glyph boxes where CoreText and Blink sub-pixel horizontal centring differ by ~0.3 pt | Platform glyph rasterisation difference; 0 `INK` / `INK COLOUR` alarms. |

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
| `calendar/in-card` | dark | 15.19 | 1.59 % | 0 |
| `calendar/in-card` | light | 15.47 | 1.57 % | 0 |
| `calendar/single-dropdown` | dark | 16.04 | 2.35 % | 0 |
| `calendar/single-dropdown` | light | 16.34 | 2.26 % | 0 |
| `calendar/range-two-months` | dark | 15.17 | 2.12 % | 0 |
| `calendar/range-two-months` | light | 15.94 | 1.74 % | 0 |
| `calendar/week-numbers` | dark | 21.29 | 1.83 % | 0 |
| `calendar/week-numbers` | light | 21.80 | 1.83 % | 0 |
| `calendar/custom-days` | dark | 24.03 | 4.17 % | 0 |
| `calendar/custom-days` | light | 25.11 | 3.92 % | 0 |
| `calendar/day-hover` | dark | 15.17 | 1.59 % | 0 |
| `calendar/day-hover` | light | 15.46 | 1.57 % | 0 |
| `calendar/day-focus` | dark | 15.55 | 1.83 % | 158 |
| `calendar/day-focus` | light | 15.75 | 1.80 % | 155 |
| `calendar/nav-next-hover` | dark | 15.20 | 1.59 % | 0 |
| `calendar/nav-next-hover` | light | 15.48 | 1.57 % | 0 |
