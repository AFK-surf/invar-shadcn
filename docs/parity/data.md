# Data parity: Carousel, Calendar, Chart, DataTable

Every case below is the same part in the same state drawn twice: by ui.shadcn.com in Chrome and by Invar's native
renderer, both at 3x, both set in Geist, compared pixel for pixel. Every difference left is listed with its measured
size and why it stays.

## Method

As in [`w0.md`](w0.md): `node scripts/capture_ref.mjs --slug <slug>` takes each case of `scripts/cases/data.mjs` from
the Nova registry examples (`/preview/radix/carousel-example`, `/preview/radix/calendar-example`,
`/preview/radix/chart-example`, and the live preview on `/docs/components/radix/data-table`);
`SHADCN_SHOTS_OUT=<dir> $PIONC run packages/shadcn_shots` draws the twins of
`packages/shadcn_twins/src/parity_data.pion`; `python3 scripts/parity_report.py --wave data --cand <dir>` compares them.

42 cells:
- **Carousel** (12 cells): 6 states (`basic`, `basic-next`, `basic-next-hover`, `basic-next-focus`, `multiple`,
  `with-gap`), light and dark.
- **Calendar** (16 cells): 8 states (`in-card`, `single-dropdown`, `range-two-months`, `week-numbers`, `custom-days`,
  `day-hover`, `day-focus`, `nav-next-hover`), light and dark, captured with a frozen UTC clock (`--clock
  2026-06-12T12:00:00Z --timezone UTC`, a Friday in row 2 so today, outside days, cross-month ranges, week numbers and
  custom day buttons are all deterministic and visible). Date Picker is a composition of `Popover`, `Button` and
  `Calendar` (no separate root component; covered by `date_picker_popover_calendar_composition_light_and_dark`).
- **Chart** (6 cells): 3 states (`bar` resting 6-month grouped `BarChart` with `CartesianGrid` and `XAxis`, `bar-hover`
  with `ChartTooltipContent indicator="dashed"` on February, `bar-card` full `Bar Chart - Multiple` `Card`), light and
  dark.
- **DataTable** (8 cells): 3 states (`basic` 5-row payment table, `selected` first row checked with indeterminate header
  checkbox and muted row wash, `empty` `No results.` `h-24` row) plus the live documentation preview (`docs-data-table-demo`),
  light and dark.

## Results

| Component | Cells | Median RMSE | Alarms (`INK` / `INK COLOUR`) | Largest change outside words and icons (3x) |
| --- | ---: | ---: | ---: | --- |
| carousel | 12 | 0.29 | 0 | `multiple` light 5 584 px (0.497 %) |
| calendar | 16 | 15.65 | 0 | `day-focus` dark 158 px (0.023 %) |
| chart | 6 | 12.50 | 0 | `bar-card` dark 6 397 px (0.386 %) |
| data-table | 8 | 10.90 | 0 | `selected` dark 9 306 px (0.505 %) |

All 8 `data-table` cells (`basic`, `selected`, `empty`, `docs-data-table-demo`, light and dark; median RMSE 10.90, 6-cell core median 7.43) pass with 0 `INK` / `INK COLOUR` alarms.

## Differences kept

| What | Measured | Why it stays |
| --- | --- | --- |
| A round corner's curve | Carousel `basic*`: 108 to 292 px > 16 at 3x (0.005–0.014 %), lying on the card's `rounded-xl` corners and the circular navigation buttons; Calendar `day-focus`: 155 light / 158 dark px > 16 at 3x (0.023 %) on the 3 pt focus ring; Chart `bar*`: smooth bar corners | Kept on purpose: this library draws its round corners as Invar does, smooth (`paint/src/smooth.pion`), not as CSS's circular arc. |
| A box at a fraction of a point | Carousel `multiple` (`basis-1/3`, card width 109.33 pt, height 141.33 pt: 2 979 dark / 5 584 light px > 16, RMSE 4.31 / 4.75) and `with-gap` (width 368.17 pt, `basis-1/2`, card width 174.08 pt: 349 dark / 545 light px > 16, RMSE 1.09 / 1.23): Chrome rounds card edges to whole CSS pixels while Invar draws at 3x device pixels, shifting the 1 px outer card rings and centred digits by 1 device pixel (0.33 pt) | `docs/invar-gaps.md`, "A box's painted edges are where it is laid out". |
| Caption dropdown popup | Calendar `captionLayout="dropdown"` opens shadcn's floating `Select` listbox rather than the browser's native `<select>` menu | Kept on purpose: native OS `<select>` menus do not exist in a pure-GPU UI tree; the trigger box matches `.cn-calendar-dropdown-root` + `.cn-calendar-caption-label` (0 px outside glyphs). |
| Day-cell glyph sub-pixel seating | Calendar 16 cells: 0 px outside glyphs on 14/16 cells, ink ratio 0.84–1.11, colour delta 0.0–3.7 (12.6–12.8 on `day-focus` ring); RMSE 15.17–25.11 is concentrated inside the 35–70 small day/weekday/price glyph boxes where CoreText and Blink sub-pixel horizontal centring differ by ~0.3 pt | Platform glyph rasterisation difference; 0 `INK` / `INK COLOUR` alarms. |
| Chart XAxis SVG baseline & implicit Y tick thinning | `chart/bar`: RMSE 7.16 dark / 8.03 light (0.50–0.60 % > 16, 0 px outside glyphs); all 12 bar rects match Recharts 3.8.0 geometry bit for bit; XAxis tick labels sit ~2 pt lower than Chrome's SVG `<text dy="0.71em">` baseline and all 5 nice Y gridlines (`0, 80, 160, 240, 320`) are drawn whereas Recharts thins the `240` line at 140 pt plot height | Kept, measured: bar positions and heights match Recharts 3.8.0 exactly via `headless_core::nice_tick_values` and `bar_positions`; SVG `dy="0.71em"` baseline offset is a minor sub-line-box difference. |
| Chart tooltip hover anchor | `chart/bar-hover`: RMSE 17.48 dark / 17.55 light (1.56–1.59 % > 16, 0 px outside glyphs): the floating `ChartTooltipContent` anchors to the active category band (`plot_y`, `band_mid_x + 10`) while Chrome's hover step anchors to the pointer's exact bar hit point (~6 pt higher and slightly left), plus `shadow-xl` renders the larger of its two shadows (`docs/invar-gaps.md`) | Kept, measured: indicator geometry (`Dashed` vertical dashes via `headless_core::dashes`), typography, and padding match `chart.tsx` and Nova's `cn-chart-tooltip`. |
| Chart card footer spacing | `chart/bar-card`: RMSE 11.79 dark / 13.21 light (5 598–6 397 px > 16 outside glyphs, 0.338–0.386 %, `ink 0.989..1.037`): inherits the XAxis baseline offset above plus ~2 pt difference in `CardFooter` `leading-none` block height | Kept, measured. |
| DataTable glyph antialiasing & dark selection wash | `data-table/basic` (RMSE 6.99 dark / 7.43 light, 39–149 px > 16 outside glyphs, 0.002–0.008 %), `selected` (RMSE 7.15 dark / 7.43 light; dark muted row wash mixes at 0.505 % / 9 306 px > 16), `empty` (RMSE 14.36 dark / 14.98 light, 18–35 px > 16), `docs-data-table-demo` (RMSE 17.86 dark / 18.98 light, 615–801 px > 16, 0.024–0.031 %); `[&:has([role=checkbox])]:pr-0`, vertical row centring and 1 pt frame border inset align every column and hairline with Chrome | Platform glyph rasterisation and smooth-corner curve; 0 `INK` / `INK COLOUR` alarms across all 8 cells. |
| Promoted data docs previews (`calendar`, `chart`, `date-picker`) | `calendar` 34 cells (0 alarms on `docs-calendar-basic`, `docs-calendar-booked-dates`, `docs-calendar-week-numbers`; kept glyph/tint/responsive-cell alarms: `INK COLOUR light calendar/docs-calendar-caption`, `INK COLOUR dark calendar/docs-calendar-caption`, `INK light calendar/docs-calendar-presets`, `INK dark calendar/docs-calendar-presets`, `INK COLOUR light calendar/docs-calendar-time`, `INK COLOUR dark calendar/docs-calendar-time`, `INK light calendar/docs-calendar-custom-days`, `INK COLOUR light calendar/docs-calendar-custom-days`, `INK dark calendar/docs-calendar-custom-days`, `INK COLOUR dark calendar/docs-calendar-custom-days`); `chart` 18 cells (0 alarms on all 5 promoted `docs-chart-example*`, 0 px outside glyphs); `date-picker` 12 cells (0 alarms on all 5 promoted `docs-date-picker-{basic,range,dob,input,time}`). | Kept, measured: CoreText vs Blink sub-pixel glyph boxes, `Select` dropdown caption icon vs native `<select>`, `CardFooter` muted tint & `InputGroup` clock icon seating, and `docs-calendar-custom-days` responsive 40 pt cell width at `< 768 pt` (638 pt parity stage) vs Chrome's desktop `md` 48 pt viewport. |

## Every cell

| Case | Theme | RMSE | Changed > 16 | Outside words and icons (px > 16, 3x) |
| --- | --- | ---: | ---: | ---: |
| `carousel/basic` | dark | 0.23 | 0.01 % | 110 |
| `carousel/basic` | light | 0.28 | 0.01 % | 211 |
| `carousel/basic-next` | dark | 0.25 | 0.01 % | 108 |
| `carousel/basic-next` | light | 0.29 | 0.01 % | 210 |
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
| `chart/bar` | dark | 7.16 | 0.60 % | 0 |
| `chart/bar` | light | 8.03 | 0.50 % | 0 |
| `chart/bar-hover` | dark | 17.48 | 1.59 % | 0 |
| `chart/bar-hover` | light | 17.55 | 1.56 % | 0 |
| `chart/bar-card` | dark | 11.79 | 1.01 % | 6 397 |
| `chart/bar-card` | light | 13.21 | 0.98 % | 5 598 |
| `data-table/basic` | dark | 6.99 | 0.69 % | 149 |
| `data-table/basic` | light | 7.43 | 0.70 % | 39 |
| `data-table/selected` | dark | 7.15 | 1.25 % | 9 306 |
| `data-table/selected` | light | 7.43 | 0.81 % | 39 |
| `data-table/empty` | dark | 14.36 | 1.48 % | 35 |
| `data-table/empty` | light | 14.98 | 1.48 % | 18 |
| `data-table/docs-data-table-demo` | dark | 17.86 | 1.61 % | 801 |
| `data-table/docs-data-table-demo` | light | 18.98 | 1.60 % | 615 |

## Chart walkthrough previews

The 3× Metal comparison for `--wave data --slugs chart` covers 18 cells with median RMSE 7.90.
The light legend was recaptured in the viewport after all twelve bars settled. The other cells reuse the complete
reference captures from the same documentation page and gallery. The five walkthrough
examples sit inside Steps. Their preview is 589 pt wide after the step indent and rule. With 40 pt
padding on each side, ChartContainer uses its 16:9 ratio at 509 pt wide with a 200 pt minimum height.
The opening card switches between Desktop and Mobile for 30 days in April. The legend text in
the walkthrough sits about 5 pt lower in Invar.

| Case | RMSE light | RMSE dark | Changed > 16 (light) |
| --- | ---: | ---: | ---: |
| `chart/docs-chart-demo` | 20.80 | 18.94 | 2.41 % |
| `chart/docs-chart-example` | 6.54 | 7.78 | 0.40 % |
| `chart/docs-chart-example-grid` | 3.55 | 4.04 | 0.20 % |
| `chart/docs-chart-example-axis` | 7.61 | 7.61 | 0.55 % |
| `chart/docs-chart-example-tooltip` | 6.56 | 5.93 | 0.41 % |
| `chart/docs-chart-example-legend` | 14.60 | 14.70 | 1.07 % |

The interactive `chart-example-tooltip` and the hovered bar are both measured. The separate
`chart-tooltip` illustration remains pending. In `apps/v4/examples/radix/chart-tooltip.tsx` at
`c666d3cf`, lines 13–32, 46–65 and 96–115 draw annotation arrows in SVG. Lines 121–213 lay out
static samples and labels. This illustration needs inline vector annotations and has no parity cell.

## Interactive documentation previews

The 3× Metal run compares the live documentation stage with the matching example on the Nova stage.
Each column gives RGB RMSE, the percentage of pixels differing by more than 16, and the count and
percentage over that threshold outside text and icon boxes. The interaction tests exercise states
that the opening screenshot cannot show.

| Example | Light | Dark | Observations |
| --- | --- | --- | --- |
| `chart-demo` | 20.80 / 2.41% / 28497 (1.136%) | 18.94 / 2.43% / 29245 (1.165%) | Daily bars use the configured Nova series. The card ring and text rasterization account for edge and label differences. |
| `calendar-demo` | 24.01 / 2.17% / 16775 (0.761%) | 22.56 / 2.21% / 17095 (0.775%) | The month and year controls draw their own Nova outlines and chevrons. The selected day stays June 12 in both captures. `INK COLOUR light calendar/docs-calendar-demo` `INK COLOUR dark calendar/docs-calendar-demo` |
| `calendar-range` | 15.61 / 1.50% / 2583 (0.117%) | 13.93 / 1.43% / 1274 (0.058%) | The two months share the card background. January 12 through February 11 is selected. The test navigates to June and checks that dates after June 12 are disabled. |
| `date-picker-demo` | 0.94 / 0.04% / 86 (0.005%) | 0.95 / 0.04% / 118 (0.007%) | The 212 pt trigger ends with a muted chevron. All six pickers use `PopoverContent cls={[tw::w_auto, tw::p(0.0)]}` for the open calendar, with no extra panel padding. The demo panel measures 212 pt. |

### Open calendars and selection

The live examples read the local date. Only the captures and tests pin the clock. In the June 12 captures the
demo selects today and Time selects the twelfth of the current month. The range calendar allows dates from
January 1, 1900 through today. The input starts at June 1, 2025 as in the reference.

The opening captures above show closed triggers. The interaction tests measure both month grids and both navigation
buttons against the dialog or preview bounds and the viewport. At 1280×1100 and 768×900 the Range Picker opens
424 pt wide. At 430×860 and 390×844 the 8 pt placement inset on each side leaves less than 424 pt, so it opens
212 pt wide with the months stacked. Invar's placement default adds this inset where Radix uses zero.
An unstyled 288 pt panel keeps 10 pt of padding per side and stacks the months even on a wide screen.
The range preview switches from 384 pt to 576 pt when the months stack. Its 638 pt comparison stage stays 384 pt tall.

The demo, Basic and Range stay open on selection. Birth date, Input and Time close. The tests select across months
and reopen each picker, checking both the month and the selection. A range reopens at its start or, once cleared,
at the current month. Extending the initial January range keeps January as the start, so the test clears it before
selecting June 10–15. Input uses the default label caption so a typed date can open a full month beyond the current
year. It retains its controlled month and end alignment with the reference offsets. Birth date, Input and Time omit
the reference's extra `overflow-hidden` class. The calendar already fits the panel without clipping.

## Chart gallery and standalone previews

The gallery follows the 70 registry entries at `c666d3cf`, including all 14 Radar entries.
The Area, Bar and Line interactive charts span the grid. Each compact example also has a
filter button to compare a shorter range or another reading without leaving the page.
The Shape example draws one full circular track and a progress arc with matching radii
(74 and 86 pt), including after a range change. No Label hides both the title and the
indicator, as in `chart-tooltip-label-none.tsx` at line 75 of the pinned registry.

The five extra Chart previews use the registry views named in `scripts/cases/data.mjs`.
They sit outside the eight previews on the upstream documentation page, so their registry
names do not shift the walkthrough's indexes. The reference places each view's chart without
its surrounding card in the same 638 × 320 pt stage as its twin, with 40 pt padding.

At 3× on macOS, `scripts/parity_report.py --wave data --slugs chart` compared 28 cells.
Each entry gives RGB RMSE and the share of pixels with a channel difference over 16.

| Example | Light | Dark | Visible differences |
| --- | ---: | ---: | --- |
| `chart-area-demo` | 6.16 / 0.38% | 5.53 / 0.49% | The ramp uses clipped horizontal bands. The tick baselines and the antialiasing of the curve differ. |
| `chart-line-demo` | 6.19 / 0.39% | 5.58 / 0.49% | The monotone paths follow the same samples. Stroke rasterization and tick placement differ. |
| `chart-pie-demo` | 24.20 / 2.20% | 24.07 / 2.21% | The token background draws the 5 pt separators from the example. The captured view has continuous sectors. The center text is aligned as a two-line block. |
| `chart-radar-demo` | 8.43 / 1.04% | 8.97 / 1.08% | The grid uses the theme border. The category text sits farther from the grid to leave room for formatted labels. |
| `chart-radial-demo` | 19.02 / 1.97% | 23.16 / 1.98% | The stack uses the actual share of each series and fills the specified 80–110 pt band. The center uses the same type scale as the donut. |

The separate native regression check compares the `chart/bar` cell with the same cell
on `f2b85838`. Both 1380 × 780 px images match their respective light and dark baselines
at threshold zero. Flipping one pixel at (1, 1) in the light candidate produced a 1 × 1
difference at that position.
