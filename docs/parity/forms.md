# Forms parity: Label, Textarea, Checkbox, Switch, RadioGroup, Slider, Field, Form, InputGroup, InputOTP, NativeSelect, Questionnaire

Every case below is the same control in the same state drawn twice: by ui.shadcn.com in Chrome and by Invar's native
renderer, both at 3x, both set in Geist, compared pixel for pixel. Every difference left is listed with its measured
size and why it stays.

## Method

As in [`w0.md`](w0.md): `node scripts/capture_ref.mjs --slug <slug>` takes each case of `scripts/cases/forms.mjs` from
`https://ui.shadcn.com/preview/radix/<slug>-example` (Nova, neutral, Geist, 1280 x 900 at 3x; upstream shadcn/ui
`c666d3c`), `SHADCN_SHOTS_OUT=<dir> $PIONC run packages/shadcn_shots` draws its twin of
`packages/shadcn_twins/src/parity_forms.pion` with Apple Metal on macOS (Geist 400 / 500 / 600 from the reference's own
files, lines set as a browser sets them), each twin's top left where the reference's control is in its cell
(across where its words are laid out, `laidAt`'s x, and down where its box is drawn, `controlAt`'s y; where it has no
words, where its box is drawn: `case_place`), and `python3 scripts/parity_report.py --wave forms --cand <dir>` compares them
(RMSE, the share of pixels changed by more than 16 of 255, the pixels changed outside the reference's word and icon
boxes grown by 2 pt, and the ink and ink colour of each word and icon box). Pictures are not committed:
`shots/parity/forms/<slug>-<theme>.png` (reference | Invar | heat map) and `--overview`
(`shots/parity/forms-overview-<slug>-<theme>.png`).

States come from the page (hover, keyboard focus after a Shift press, keys, typing) or, where the page cannot reach
them, are set by script and marked `forced`: a textarea's value (`filled`), a checkbox told `data-state="indeterminate"`
(Radix keeps its indicator then), a switch told `aria-invalid` (none in its example), and the one-time code input's
fake caret held still (its blink would put it in the picture or not by chance).

184 cells: Label 4, Textarea 7, Checkbox 10, Switch 10, RadioGroup 6, Slider 6, Field 7, Form 5, InputGroup 18, InputOTP 7,
NativeSelect 6, Questionnaire 6, each light and dark.

## Results

| Component | Cells | Median RMSE | Cells with any change outside words and icons | Largest such change |
| --- | ---: | ---: | ---: | --- |
| label | 8 | 3.0 | 7 | `with-input` dark 556 px |
| textarea | 14 | 3.6 | 6 | `with-label` dark 1 296 px |
| checkbox | 20 | 7.2 | 10 | `with-title-disabled` dark 4 195 px |
| switch | 20 | 8.4 | 4 | `with-description` dark 2 335 px |
| radio-group | 12 | 6.1 | 3 | `with-descriptions` dark 10 995 px |
| slider | 12 | 0.1 | 0 | none |
| field | 14 | 33.0 | 14 | `invalid` light 51,478 px |
| form | 10 | 4.2 | 10 | `invalid` light 1,365 px |
| input-group | 36 | 2.3 | 24 | `textarea-block-end` dark 1 215 px |
| input-otp | 14 | 5.6 | 7 | `focus` dark 642 px |
| native-select | 12 | 6.2 | 12 | `invalid` light 1 367 px |
| questionnaire | 12 | 9.2 | 12 | `error` light 40,739 px |

The Field gallery has the label height difference recorded below. The ground, edge and ink colours sampled in each control (`pixel_compare.py`'s `colours`) are equal to
the reference's in every cell read where the sampler lands on the same part (where an edge sample falls on a border in one
picture and beside it in the other, the edge is within one device pixel, read in the sheets). For the dark InputOTP `disabled` cell, summed over each slot's 32 x 32 point box the ink is
0.96-1.00 of the reference's in all seven boxes, and the sampled ink colour is `#828282` in both. Words are set as Chrome sets them: in Geist at 14 pt, `Accept terms and conditions` (500) is 187.50 pt wide in
Chrome's span, Core Text's line and `ui::measure_text_width` alike (187.516, 187.502, 187.502), and the switch card's
description 443.18 pt (443.188, 443.184, 443.184); all three kern. Their ink spans the same 560 device pixels in both
pictures, and the description breaks after "turns off" in both (the line 285.45 pt in a 290 pt column). The pixels left
round words in the switch `with-description` card are its edges one device pixel apart (a card 85.25 pt high), the
placement row below. What remains is listed under the kept differences.

Outside the Field label differences, changes include edges and words standing up to one device pixel
apart where a box sits at a fraction of a point (a card 64.25 or 85.25 points high, a control at `.33` / `.58` / `.83`
of a point: Chrome snaps the box's edges, Invar draws them where they fall); the corners of the 3 point `aria-invalid`
ring, whose outer radius Chrome draws at 13.2 points round a 10 point corner and Invar at 12.8 (some 40 device pixels a
corner); and the textarea's resize grip (kept, below). Field placeholders also move with the input below a label.

## Fixed during the wave

- `peer-disabled:opacity-50` dimmed every label of a disabled control. It reads a sibling before the label: a label
  beside a disabled checkbox, switch or radio is dimmed, one round its control (a choice card) or beside a disabled
  input (no `peer`) is not.
- A choice card (a field label holding a field) drew its border inside its padding: the border takes its own room, as
  CSS's `border` does.
- `disabled:opacity-50` faded each part on its own (`View::alpha`): a disabled checked switch's white thumb turned grey
  over the half-faded track. Every whole-element opacity is now one group (`View::group_alpha`).
- The textarea took `rows` as a least height: shadcn's `field-sizing-content` makes a browser ignore it (the `rows={6}`
  examples are 64 points high), so there is no `rows`.
- A fieldset's legend was a flex item and took the set's gap after it: a rendered legend is laid apart, so only its
  `mb-1.5` follows it. A description second to last takes `nth-last-2:-mt-1` even after a legend (the utility comes
  after the style's `[[data-variant=legend]+&]:-mt-1.5`).
- An input over or under a block addon was 32 points high: a browser keeps `line-height: normal` (18 points of Geist at
  `text-sm`) inside its `pt-3` / `pb-3`, so it grows to 34.
- A ghost or outline `InputGroupButton` drew its words in the foreground: they set no ink but on a hover
  (`hover:text-foreground`), so they take the addon's muted one.
- A native select was a fraction of a point narrower: Chrome rounds a menu list's widest option up to a whole point.
- A one-time code input's hidden field drew over its slots; it is drawn not at all (it keeps the keys and the input
  method).
- A one-time code input's slots each drew their ground and four edges, a slot's left edge over its neighbour's right
  one: in dark, where both are see-through, the shared edges came out twice as strong (78 against 56 of 255) and the
  outer edges over no ground (47). The group draws the ground and the outer edge once (a browser paints `bg-input/30`
  under the border); a slot draws its `border-r` over it, and its own edge only while it has the keys or is invalid.
- A disabled `InputGroupInput` / `InputGroupTextarea` faded once, with its group: the control keeps its own
  `disabled:opacity-50` under the group's `has-disabled:opacity-50`, so its words are at a quarter.
- An invalid input group's edge was the destructive at half in dark: the group's own
  `has-[[aria-invalid=true]]:border-destructive` has no dark `/50`.
- An indeterminate checkbox drew its check in the foreground: it is `text-current`, the ink round it (an invalid
  field's destructive).
- `QuestionnaireChoice` drew its 1 pt border inside `px-3 py-2.5` (making a described choice 2 pt short); padding now
  adds the border width (`choice_pad + border`), bringing described choices to 62.5 pt.
- `QuestionnaireActions` had `min-h-8` (32 pt) instead of the `min-h-11` (44 pt) height the reference renders on the
  512 px preview stage.
- `QuestionnaireError` sits below `QuestionnaireChoices` inside `<fieldset class="flex flex-col gap-4">`, so its top
  margin is `item_gap + error_mt` (24 pt) rather than `mt-2` (8 pt) alone.
- Validation triggered by a pointer click on `Next` / `Submit` moves focus to the first invalid control without forcing
  `:focus-visible` (`visible=false`), keeping the destructive border visible as in Chrome while keyboard navigation keeps
  `visible=true`.
- `FieldLabel` used `Label`'s `leading-none` (14 pt) instead of `.cn-field-label`'s `leading-snug` (19.25 pt); updated
  to `leading-snug`, matching `ui.shadcn.com/docs/` (the main reference) and `shadcn add field` (`tailwind-merge`).
- `FieldGroup`'s nested tightening (`[&>[data-slot=field-group]]:gap-4`) inherited across `FieldSet`; restricted to
  direct-child `FieldGroup`s so groups inside a `FieldSet` keep `gap-5` (20 pt).
- `SelectTrigger` without an explicit `width` now fills a vertical `Field`'s width (`[&>*]:w-full`), matching
  `field-demo`'s equal-width Month / Year / CVV columns.

## Differences kept

| What | Measured | Why it stays |
| --- | --- | --- |
| The textarea's resize grip | Chrome draws its `<textarea>` grip in the bottom right corner (shadcn sets no `resize-none` on the bare textarea) | A browser's own widget, no part of shadcn's design; nothing to resize a box to in Invar's layout. |
| Where a twin stands | 2 twins placed by hand (`place`): see "Placed by hand" below | The reference's own snapping to whole device pixels, measured; no size or gap of a component is placed away. |
| A box at a fraction of a point | 36 cells whose control's layout box is a fraction of a point wide, high or across: the native selects (laid out at `x` 56.33, 55.33, 64.33), the radio `fieldset` (227.5 wide, at 86.33) and `invalid` (291.94 wide), the radio `with-descriptions` cards (64.25 points high at 0, 72.25 and 144.5: their top and bottom edges, each a whole row across, 1 device pixel off Chrome's, 10 995 px dark and 10 837 light outside words and icons, ten such rows; the radios beside them likewise), the switch 18.39 points high (`default`, `focus`, `invalid`, the `basic` field: placed by the rule, its top edge on the reference's row and its bottom edge 1 device pixel lower, Chrome putting that edge on a whole pixel), and the `questionnaire` described choice cards (62.5 pt = 187.5 px at 3x across 512 pt = 1 536 px: Chrome alternates 189 / 186 / 189 px while Invar draws 188 / 188 / 188 px, 1–2 device pixels on 1 536 px-wide horizontal edges, amplified in `error` by the high-contrast destructive border and `aria-invalid` ring), light and dark | The rendering layer's one difference, `docs/invar-gaps.md` ("A box's painted edges are where it is laid out"): their box edges 1–2 device pixels off Chrome's, their words on them. |
| NativeSelect's menu | No system `<select>`: pressed, it opens this library's `SelectContent` under it (`headless::selector`) | Invar has no native menu to open; listed as a proposal. The box itself is drawn as shadcn's `<select>`. |
| The one-time code caret | Held still in the reference (`forced`); Invar's blinks as `animate-caret-blink` does (shown but from 20 % to 50 % of each second), drawn at 100 ms in | Taken where both show it. |
| `FieldLabel` line-height on `/preview/` vs `/docs/` | 12 `/preview/` cells (`INK light checkbox/group`, `INK dark checkbox/group`, `INK light radio-group/basic`, `INK dark radio-group/basic`, `INK light radio-group/fieldset`, `INK dark radio-group/fieldset`, `INK light radio-group/disabled`, `INK dark radio-group/disabled`, `INK light radio-group/invalid`, `INK dark radio-group/invalid`, `INK light field/legend-label`, `INK dark field/legend-label`) reflect different label line heights (19.25 pt vs 14 pt, a 5.25 pt difference) | On `ui.shadcn.com/preview/`, Tailwind v4's `@apply` places `.cn-field-label`'s `leading-snug` before `Label`'s `leading-none` (14 pt), whereas `ui.shadcn.com/docs/` (the main reference) and `shadcn add field` (`tailwind-merge`) compute `leading-snug` (19.25 pt). Invar follows `/docs/` and `style-nova.css`, where these Field labels match the documentation. |
| `InputOTP` `gap-2` on `/preview/` vs `/docs/` | 11 `/docs/` alarms (`INK light input-otp/docs-input-otp-separator`, `INK dark input-otp/docs-input-otp-separator`, `INK dark input-otp/docs-input-otp-disabled`, `INK light input-otp/docs-input-otp-invalid`, `INK COLOUR light input-otp/docs-input-otp-invalid`, `INK dark input-otp/docs-input-otp-invalid`, `INK COLOUR dark input-otp/docs-input-otp-invalid`, `INK light input-otp/docs-input-otp-alphanumeric`, `INK dark input-otp/docs-input-otp-alphanumeric`, `INK light input-otp/docs-input-otp-form`, `INK dark input-otp/docs-input-otp-form`) are 16 pt (1 separator) or 32 pt (2 separators) wider than `/docs/` | `style-nova.css` defines `.cn-input-otp { @apply gap-2; }` (8 pt between groups and separators), which `ui.shadcn.com/preview/` applies (all 14 `/preview/` cells pass with 0 alarms and 0 px outside-glyphs on `separators` and `disabled`), whereas `ui.shadcn.com/docs/components/radix/input-otp` omits `gap-2` on `containerClassName` (`gap: 0px`). Invar follows `style-nova.css` and `/preview/`. |

## Placed by hand

Two twins stand where the reference draws its control, a device pixel from where the rule (`controlAt`'s y) puts them:
Chrome's drawn box is a third of a point below its `controlAt` in both. Measured in a column of device pixels just inside
the control's left edge (the rows of its top and bottom edges, 3x), light and dark alike.

| Case | Reference: laid out (`laidAt` y) / drawn (`controlAt` y) | Edges by the rule (Invar / reference) | Placed | Edges placed (Invar / reference) |
| --- | --- | --- | --- | --- |
| `switch/disabled-checked` | 14.76 / 14.33 | top 47 / 48, bottom 93 / 94: both 1 device pixel high | y 14.67 (+1 device pixel) | top 48 / 48, bottom 94 / 94 |
| `checkbox/with-title-disabled` | 13.25 / 13 | top 44 / 45, bottom 289 / 290: both 1 device pixel high | y 13.33 (+1 device pixel) | top 45 / 45, bottom 290 / 290 |

## Every cell

Median RMSE across the 184 gallery cells is 4.2.

| Case | Theme | RMSE | Changed > 16 | Outside words and icons (px > 16, 3x) |
| --- | --- | ---: | ---: | ---: |
| `label/disabled` | dark | 1.7 | 0.12 % | 44 |
| `label/disabled` | light | 1.6 | 0.11 % | 1 |
| `label/with-checkbox` | dark | 7.7 | 0.96 % | 8 |
| `label/with-checkbox` | light | 7.9 | 0.96 % | 0 |
| `label/with-input` | dark | 3.3 | 0.30 % | 556 |
| `label/with-input` | light | 3.3 | 0.27 % | 455 |
| `label/with-textarea` | dark | 2.5 | 0.20 % | 472 |
| `label/with-textarea` | light | 2.6 | 0.19 % | 410 |
| `textarea/disabled` | dark | 2.1 | 0.23 % | 584 |
| `textarea/disabled` | light | 2.1 | 0.22 % | 557 |
| `textarea/filled` | dark | 5.6 | 0.66 % | 0 |
| `textarea/filled` | light | 6.0 | 0.65 % | 0 |
| `textarea/focus` | dark | 3.7 | 0.38 % | 0 |
| `textarea/focus` | light | 3.8 | 0.38 % | 0 |
| `textarea/invalid` | dark | 3.7 | 0.42 % | 0 |
| `textarea/invalid` | light | 4.4 | 0.44 % | 0 |
| `textarea/placeholder` | dark | 3.6 | 0.32 % | 0 |
| `textarea/placeholder` | light | 3.7 | 0.31 % | 0 |
| `textarea/with-description` | dark | 3.6 | 0.42 % | 1296 |
| `textarea/with-description` | light | 3.5 | 0.40 % | 1240 |
| `textarea/with-label` | dark | 2.9 | 0.24 % | 1296 |
| `textarea/with-label` | light | 3.0 | 0.23 % | 1240 |
| `checkbox/basic` | dark | 7.7 | 0.96 % | 8 |
| `checkbox/basic` | light | 7.9 | 0.96 % | 0 |
| `checkbox/checked-focus` | dark | 1.7 | 0.29 % | 40 |
| `checkbox/checked-focus` | light | 1.8 | 0.29 % | 40 |
| `checkbox/disabled` | dark | 2.8 | 0.39 % | 0 |
| `checkbox/disabled` | light | 2.9 | 0.39 % | 0 |
| `checkbox/focus` | dark | 1.3 | 0.17 % | 0 |
| `checkbox/focus` | light | 1.2 | 0.17 % | 0 |
| `checkbox/group` | dark | 8.3 | 1.05 % | 32 |
| `checkbox/group` | light | 8.5 | 1.05 % | 0 |
| `checkbox/indeterminate` | dark | 1.2 | 0.15 % | 0 |
| `checkbox/indeterminate` | light | 1.2 | 0.13 % | 0 |
| `checkbox/invalid` | dark | 5.2 | 1.01 % | 108 |
| `checkbox/invalid` | light | 6.6 | 1.03 % | 130 |
| `checkbox/with-description` | dark | 8.5 | 1.79 % | 0 |
| `checkbox/with-description` | light | 8.3 | 1.70 % | 0 |
| `checkbox/with-title` | dark | 9.7 | 2.31 % | 2277 |
| `checkbox/with-title` | light | 10.2 | 2.32 % | 2333 |
| `checkbox/with-title-disabled` | dark | 11.5 | 3.13 % | 4195 |
| `checkbox/with-title-disabled` | light | 11.0 | 3.06 % | 4076 |
| `switch/basic` | dark | 10.9 | 0.89 % | 240 |
| `switch/basic` | light | 10.9 | 0.82 % | 74 |
| `switch/checked` | dark | 12.8 | 1.60 % | 0 |
| `switch/checked` | light | 13.8 | 1.63 % | 0 |
| `switch/checked-focus` | dark | 8.0 | 2.12 % | 0 |
| `switch/checked-focus` | light | 8.8 | 2.09 % | 0 |
| `switch/default` | dark | 6.3 | 0.87 % | 0 |
| `switch/default` | light | 1.5 | 0.27 % | 0 |
| `switch/disabled` | dark | 3.2 | 0.50 % | 0 |
| `switch/disabled` | light | 0.8 | 0.00 % | 0 |
| `switch/disabled-checked` | dark | 8.9 | 1.58 % | 0 |
| `switch/disabled-checked` | light | 9.7 | 1.60 % | 0 |
| `switch/focus` | dark | 7.4 | 1.84 % | 0 |
| `switch/focus` | light | 5.1 | 1.55 % | 0 |
| `switch/invalid` | dark | 7.3 | 2.51 % | 0 |
| `switch/invalid` | light | 12.7 | 2.42 % | 0 |
| `switch/sm` | dark | 0.2 | 0.00 % | 0 |
| `switch/sm` | light | 0.3 | 0.00 % | 0 |
| `switch/with-description` | dark | 12.1 | 2.92 % | 2335 |
| `switch/with-description` | light | 11.2 | 2.83 % | 2174 |
| `radio-group/basic` | dark | 6.3 | 0.50 % | 0 |
| `radio-group/basic` | light | 6.4 | 0.50 % | 0 |
| `radio-group/disabled` | dark | 2.0 | 0.15 % | 0 |
| `radio-group/disabled` | light | 2.0 | 0.19 % | 0 |
| `radio-group/fieldset` | dark | 5.9 | 0.56 % | 0 |
| `radio-group/fieldset` | light | 5.9 | 0.55 % | 0 |
| `radio-group/focus` | dark | 0.6 | 0.00 % | 0 |
| `radio-group/focus` | light | 0.5 | 0.00 % | 0 |
| `radio-group/invalid` | dark | 6.5 | 0.96 % | 580 |
| `radio-group/invalid` | light | 6.6 | 0.87 % | 0 |
| `radio-group/with-descriptions` | dark | 10.9 | 2.72 % | 10995 |
| `radio-group/with-descriptions` | light | 10.8 | 2.69 % | 10837 |
| `slider/basic` | dark | 0.1 | 0.00 % | 0 |
| `slider/basic` | light | 0.1 | 0.00 % | 0 |
| `slider/disabled` | dark | 0.0 | 0.00 % | 0 |
| `slider/disabled` | light | 0.0 | 0.00 % | 0 |
| `slider/focus` | dark | 0.2 | 0.00 % | 0 |
| `slider/focus` | light | 0.2 | 0.00 % | 0 |
| `slider/hover` | dark | 0.2 | 0.00 % | 0 |
| `slider/hover` | light | 0.2 | 0.00 % | 0 |
| `slider/range` | dark | 0.0 | 0.00 % | 0 |
| `slider/range` | light | 0.0 | 0.00 % | 0 |
| `slider/vertical` | dark | 0.1 | 0.00 % | 0 |
| `slider/vertical` | light | 0.1 | 0.00 % | 0 |
| `field/checkbox-right` | dark | 30.1 | 3.16 % | 622 |
| `field/checkbox-right` | light | 30.6 | 3.14 % | 573 |
| `field/description` | dark | 35.2 | 9.00 % | 21006 |
| `field/description` | light | 34.0 | 8.74 % | 19856 |
| `field/description-first` | dark | 33.6 | 8.68 % | 21694 |
| `field/description-first` | light | 32.3 | 8.41 % | 20554 |
| `field/horizontal-switch` | dark | 35.7 | 5.90 % | 319 |
| `field/horizontal-switch` | light | 34.8 | 5.83 % | 146 |
| `field/input` | dark | 23.7 | 5.99 % | 17366 |
| `field/input` | light | 23.2 | 5.65 % | 16217 |
| `field/invalid` | dark | 34.1 | 16.15 % | 51464 |
| `field/invalid` | light | 44.1 | 16.13 % | 51478 |
| `field/legend-label` | dark | 31.9 | 3.30 % | 5090 |
| `field/legend-label` | light | 32.5 | 3.24 % | 4779 |
| `form/basic` | dark | 4.0 | 0.39 % | 697 |
| `form/basic` | light | 4.0 | 0.37 % | 624 |
| `form/description` | dark | 6.0 | 0.97 % | 1213 |
| `form/description` | light | 6.0 | 0.95 % | 1144 |
| `form/disabled` | dark | 3.4 | 0.47 % | 265 |
| `form/disabled` | light | 3.2 | 0.43 % | 289 |
| `form/focus` | dark | 4.2 | 0.45 % | 918 |
| `form/focus` | light | 4.2 | 0.44 % | 889 |
| `form/invalid` | dark | 4.5 | 0.90 % | 1224 |
| `form/invalid` | light | 5.2 | 0.88 % | 1365 |
| `input-group/basic` | dark | 1.7 | 0.28 % | 0 |
| `input-group/basic` | light | 1.6 | 0.24 % | 0 |
| `input-group/block-end` | dark | 3.0 | 0.34 % | 148 |
| `input-group/block-end` | light | 2.9 | 0.31 % | 48 |
| `input-group/block-start` | dark | 2.0 | 0.21 % | 148 |
| `input-group/block-start` | light | 1.9 | 0.18 % | 48 |
| `input-group/button` | dark | 2.6 | 0.24 % | 96 |
| `input-group/button` | light | 2.5 | 0.19 % | 28 |
| `input-group/button-end` | dark | 2.6 | 0.26 % | 105 |
| `input-group/button-end` | light | 2.7 | 0.22 % | 30 |
| `input-group/button-icon` | dark | 2.4 | 0.16 % | 148 |
| `input-group/button-icon` | light | 2.3 | 0.12 % | 50 |
| `input-group/button-icon-secondary` | dark | 3.2 | 0.14 % | 148 |
| `input-group/button-icon-secondary` | light | 3.3 | 0.10 % | 50 |
| `input-group/button-outline` | dark | 1.4 | 0.19 % | 96 |
| `input-group/button-outline` | light | 1.3 | 0.14 % | 28 |
| `input-group/disabled` | dark | 0.9 | 0.02 % | 0 |
| `input-group/disabled` | light | 0.6 | 0.00 % | 0 |
| `input-group/focus` | dark | 2.2 | 0.39 % | 0 |
| `input-group/focus` | light | 2.1 | 0.38 % | 0 |
| `input-group/inline-end` | dark | 1.0 | 0.10 % | 148 |
| `input-group/inline-end` | light | 0.7 | 0.06 % | 50 |
| `input-group/inline-start` | dark | 0.8 | 0.06 % | 148 |
| `input-group/inline-start` | light | 0.5 | 0.02 % | 48 |
| `input-group/invalid` | dark | 3.8 | 0.73 % | 0 |
| `input-group/invalid` | light | 4.4 | 0.69 % | 0 |
| `input-group/text-end` | dark | 2.2 | 0.30 % | 148 |
| `input-group/text-end` | light | 2.2 | 0.26 % | 48 |
| `input-group/textarea` | dark | 3.3 | 0.30 % | 0 |
| `input-group/textarea` | light | 3.3 | 0.28 % | 0 |
| `input-group/textarea-block-end` | dark | 3.9 | 0.45 % | 1215 |
| `input-group/textarea-block-end` | light | 3.8 | 0.43 % | 1115 |
| `input-group/textarea-block-start` | dark | 2.2 | 0.20 % | 148 |
| `input-group/textarea-block-start` | light | 2.2 | 0.18 % | 48 |
| `input-group/textarea-invalid` | dark | 3.8 | 0.43 % | 0 |
| `input-group/textarea-invalid` | light | 4.1 | 0.41 % | 0 |
| `input-otp/disabled` | dark | 4.6 | 0.40 % | 0 |
| `input-otp/disabled` | light | 4.9 | 0.39 % | 0 |
| `input-otp/focus` | dark | 5.4 | 0.28 % | 642 |
| `input-otp/focus` | light | 5.7 | 0.21 % | 476 |
| `input-otp/four` | dark | 0.9 | 0.08 % | 0 |
| `input-otp/four` | light | 0.5 | 0.02 % | 0 |
| `input-otp/invalid` | dark | 10.0 | 1.27 % | 264 |
| `input-otp/invalid` | light | 11.2 | 1.17 % | 0 |
| `input-otp/separators` | dark | 8.1 | 0.55 % | 0 |
| `input-otp/separators` | light | 8.6 | 0.43 % | 0 |
| `input-otp/simple` | dark | 1.2 | 0.15 % | 336 |
| `input-otp/simple` | light | 0.7 | 0.05 % | 112 |
| `input-otp/typed` | dark | 7.0 | 0.67 % | 631 |
| `input-otp/typed` | light | 7.0 | 0.59 % | 515 |
| `native-select/basic` | dark | 6.1 | 0.74 % | 964 |
| `native-select/basic` | light | 6.4 | 0.68 % | 873 |
| `native-select/disabled` | dark | 1.5 | 0.24 % | 337 |
| `native-select/disabled` | light | 1.6 | 0.27 % | 374 |
| `native-select/focus` | dark | 6.4 | 0.91 % | 1200 |
| `native-select/focus` | light | 6.7 | 0.90 % | 1183 |
| `native-select/groups` | dark | 5.3 | 0.73 % | 953 |
| `native-select/groups` | light | 5.6 | 0.67 % | 866 |
| `native-select/invalid` | dark | 7.6 | 0.97 % | 1280 |
| `native-select/invalid` | light | 8.9 | 1.03 % | 1367 |
| `native-select/sm` | dark | 6.1 | 0.71 % | 924 |
| `native-select/sm` | light | 6.4 | 0.66 % | 855 |
| `questionnaire/disabled` | dark | 8.3 | 1.60 % | 15596 |
| `questionnaire/disabled` | light | 8.3 | 1.13 % | 6436 |
| `questionnaire/error` | dark | 15.3 | 2.95 % | 39294 |
| `questionnaire/error` | light | 20.4 | 2.99 % | 40739 |
| `questionnaire/multiple` | dark | 5.7 | 0.62 % | 601 |
| `questionnaire/multiple` | light | 5.8 | 0.59 % | 454 |
| `questionnaire/no-description` | dark | 5.6 | 0.51 % | 453 |
| `questionnaire/no-description` | light | 5.9 | 0.49 % | 249 |
| `questionnaire/selected` | dark | 10.6 | 2.65 % | 33669 |
| `questionnaire/selected` | light | 10.6 | 2.12 % | 21547 |
| `questionnaire/standalone` | dark | 10.3 | 2.65 % | 33475 |
| `questionnaire/standalone` | light | 10.0 | 1.99 % | 18330 |

## Field, Form and Questionnaire previews

On macOS at 3×, the three components cover 106 cells including gallery states and the live
documentation previews. Median RMSE is 10.87 across them (Field 23.16, Form 26.95,
Questionnaire 9.61). Run `scripts/parity_report.py --wave forms --slugs field,form,questionnaire`
with the reference and candidate directories above. The gallery-only table above uses the latest measurements for these three components.

The Field gallery uses 14 pt labels, while Nova on the documentation page uses 19.25 pt.
This offsets the input and description even when the label itself is in place. The gallery input
in the light theme has a 5.65% change above 16. The labelled progress example uses an explicit
width so the 384 pt cap respects the parent’s centring.

The questionnaire previews use a 448 pt maximum width centred on the bottom of the stage.
The host controls stay at the top for shortcuts and controlled navigation. Previous takes the leading
space, leaving the remaining actions at the end. The opening example now includes all three steps,
the freeform answer and the optional multiple selection. The 12 gallery cells still exercise the
standalone, selected, invalid, multiple, undescribed and disabled states independently.

| Case | RMSE light | RMSE dark | Changed > 16 (light) |
| --- | ---: | ---: | ---: |
| `field/docs-field-demo` | 23.9 | 23.2 | 3.55 % |
| `field/docs-field-input` | 6.2 | 6.3 | 0.75 % |
| `field/docs-field-textarea` | 6.7 | 6.8 | 0.59 % |
| `field/docs-field-select` | 8.7 | 9.1 | 0.94 % |
| `field/docs-field-slider` | 25.9 | 24.5 | 1.78 % |
| `field/docs-field-fieldset` | 21.1 | 20.8 | 3.04 % |
| `field/docs-field-checkbox` | 27.8 | 27.1 | 3.06 % |
| `field/docs-field-radio` | 10.9 | 10.3 | 0.73 % |
| `field/docs-field-switch` | 6.0 | 5.8 | 0.24 % |
| `field/docs-field-choice-card` | 16.5 | 16.1 | 2.28 % |
| `field/docs-field-group` | 12.2 | 12.5 | 1.53 % |
| `field/docs-field-responsive` | 11.5 | 11.3 | 1.03 % |
| `form/docs-form-rhf-demo` | 34.1 | 30.3 | 5.14 % |
| `form/docs-form-rhf-input` | 28.2 | 24.9 | 3.54 % |
| `form/docs-form-rhf-textarea` | 26.9 | 23.9 | 3.71 % |
| `form/docs-form-rhf-select` | 30.7 | 26.8 | 4.02 % |
| `form/docs-form-rhf-checkbox` | 30.5 | 27.0 | 4.16 % |
| `form/docs-form-rhf-radiogroup` | 37.4 | 33.5 | 6.09 % |
| `form/docs-form-rhf-switch` | 33.8 | 30.3 | 4.29 % |
| `form/docs-form-rhf-complex` | 49.0 | 42.7 | 6.99 % |
| `form/docs-form-rhf-array` | 30.8 | 27.3 | 4.67 % |
| `questionnaire/docs-questionnaire-demo` | 10.3 | 10.1 | 1.43 % |
| `questionnaire/docs-questionnaire-multiple` | 6.4 | 5.9 | 0.61 % |
| `questionnaire/docs-questionnaire-freeform` | 6.1 | 5.7 | 0.64 % |
| `questionnaire/docs-questionnaire-skip` | 4.0 | 3.7 | 0.23 % |
| `questionnaire/docs-questionnaire-shortcuts` | 5.5 | 5.1 | 0.44 % |
| `questionnaire/docs-questionnaire-validation` | 9.3 | 8.3 | 1.16 % |
| `questionnaire/docs-questionnaire-controlled` | 11.5 | 11.1 | 1.58 % |
| `questionnaire/docs-questionnaire-resume` | 13.1 | 12.1 | 1.58 % |
| `questionnaire/docs-questionnaire-conditional` | 9.8 | 9.2 | 0.97 % |
| `questionnaire/docs-questionnaire-navigation-state` | 10.2 | 10.0 | 1.37 % |
| `questionnaire/docs-questionnaire-progress` | 10.0 | 9.4 | 1.06 % |
| `questionnaire/docs-questionnaire-animated` | 10.5 | 10.0 | 1.25 % |
| `questionnaire/docs-questionnaire-card` | 10.9 | 9.9 | 1.51 % |
| `questionnaire/docs-questionnaire-dialog` | 4.9 | 4.5 | 0.24 % |

### React Hook Form differences kept

The examples in `apps/v4/registry/new-york-v4/examples/form-rhf-*.tsx` at `c666d3cf` supply the
fields, defaults and validation rules on `/docs/forms/react-hook-form`. That page uses 36 pt controls,
24 pt card insets and unshaded footers. The Invar page uses the same Nova components as the rest of
the site, with 32 pt default controls, 16 pt card insets and a bordered, muted footer. The complex
example also has a top border on its reference footer. The different heights and gaps shift the text
and buttons inside each centred card. A reference glyph box can therefore sample a control's ground
or the surrounding card. The table records the minimum ink ratio and maximum colour delta (out of 255)
in each theme, including the original demo.

| Form | Ink light / dark | Colour light / dark | Alarms kept |
| --- | ---: | ---: | --- |
| `demo` | 0.20 / 0.20 | 255.0 / 216.0 | `INK light form/docs-form-rhf-demo`, `INK COLOUR light form/docs-form-rhf-demo`, `INK dark form/docs-form-rhf-demo`, `INK COLOUR dark form/docs-form-rhf-demo` |
| `input` | 0.37 / 0.00 | 255.0 / 206.0 | `INK light form/docs-form-rhf-input`, `INK COLOUR light form/docs-form-rhf-input`, `INK dark form/docs-form-rhf-input`, `INK COLOUR dark form/docs-form-rhf-input` |
| `textarea` | 0.58 / 0.58 | 255.0 / 206.0 | `INK light form/docs-form-rhf-textarea`, `INK COLOUR light form/docs-form-rhf-textarea`, `INK dark form/docs-form-rhf-textarea`, `INK COLOUR dark form/docs-form-rhf-textarea` |
| `select` | 0.16 / 0.15 | 255.0 / 206.0 | `INK light form/docs-form-rhf-select`, `INK COLOUR light form/docs-form-rhf-select`, `INK dark form/docs-form-rhf-select`, `INK COLOUR dark form/docs-form-rhf-select` |
| `checkbox` | 0.00 / 0.00 | 255.0 / 206.0 | `INK light form/docs-form-rhf-checkbox`, `INK COLOUR light form/docs-form-rhf-checkbox`, `INK dark form/docs-form-rhf-checkbox`, `INK COLOUR dark form/docs-form-rhf-checkbox` |
| `radiogroup` | 0.11 / 0.11 | 255.0 / 216.0 | `INK light form/docs-form-rhf-radiogroup`, `INK COLOUR light form/docs-form-rhf-radiogroup`, `INK dark form/docs-form-rhf-radiogroup`, `INK COLOUR dark form/docs-form-rhf-radiogroup` |
| `switch` | 0.00 / 0.00 | 255.0 / 206.0 | `INK light form/docs-form-rhf-switch`, `INK COLOUR light form/docs-form-rhf-switch`, `INK dark form/docs-form-rhf-switch`, `INK COLOUR dark form/docs-form-rhf-switch` |
| `complex` | 0.00 / 0.00 | 229.0 / 203.0 | `INK light form/docs-form-rhf-complex`, `INK COLOUR light form/docs-form-rhf-complex`, `INK dark form/docs-form-rhf-complex`, `INK COLOUR dark form/docs-form-rhf-complex` |
| `array` | 0.29 / 0.29 | 255.0 / 216.0 | `INK light form/docs-form-rhf-array`, `INK COLOUR light form/docs-form-rhf-array`, `INK dark form/docs-form-rhf-array`, `INK COLOUR dark form/docs-form-rhf-array` |
