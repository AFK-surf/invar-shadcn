# Actions parity: Toggle, ToggleGroup, ButtonGroup

Every case below is the same control in the same state drawn twice: by ui.shadcn.com in Chrome and by Invar's native
renderer, both at 3x, both set in Geist, compared pixel for pixel. Every difference left is listed with its measured
size and why it stays.

## Method

As in [`w0.md`](w0.md): `node scripts/capture_ref.mjs --slug <slug>` takes each case of `scripts/cases/actions.mjs`
from `https://ui.shadcn.com/preview/radix/<slug>-example` (Nova, neutral, Geist, 1280 x 900 at 3x; upstream shadcn/ui
`c666d3c`); `SHADCN_SHOTS_ONLY=<slug> SHADCN_SHOTS_OUT=<dir> $PIONC run packages/shadcn_shots` draws the twins of
`packages/shadcn_shots/src/parity_actions.pion`, each placed where the reference lays its control out (`laidAt` where it
has words, `controlAt` where it has none); `python3 scripts/parity_report.py --wave actions --cand <dir>` compares them.

86 cells: Toggle 18 states (each variant off, on, hovered and with the keys' focus; the three sizes; words, an icon
beside words; disabled; invalid), ToggleGroup 9 (each example's group whole: spacing 1 and 2, outline, small, a column,
an item with the keys' focus), ButtonGroup 16 (buttons, a text, icons, a pagination, groups in a group, a column; the
keys' focus on the first, the middle and the last part; an input after a button and before one, an input with the
keys' focus, a text before an input, a select trigger, an input and a button in a field, a select trigger and an input,
an input group in a group in a group), light and dark. The reference's toggle-group examples have no group without
spacing: a joined group's ring is held by the unit tests and by the button group's cells, drawn by the same layer.

## Results

| Component | Cells | Median RMSE | Cells with any change outside words and icons | Largest such change |
| --- | ---: | ---: | ---: | --- |
| toggle | 36 | 5.6 | 27 | `icon-text-default` dark 558 px |
| toggle-group | 18 | 5.2 | 4 | `item-focus` dark 708 px |
| button-group | 32 | 5.6 | 26 | `input-focus` dark 1 521 px |

Sizes, paddings, radii, edges, grounds, inks, type sizes and weights, icons, gaps, rings, disabled looks and placement
match. What is left is words and edges standing up to one device pixel apart where a box sits at a fraction of a point
(a toggle 71.97 points wide, a group's items summing their fractional widths), measured in every cell's last column.

## Fixed during the wave

- `aria-invalid` drew a toggle's destructive ring without the keys' focus: the toggle's ring is `focus-visible:ring-[3px]`
  alone, `aria-invalid:ring-destructive/20` only its colour.
- A pressed outline toggle drew its edge over the page: a toggle has no `bg-clip-padding`, its muted ground runs under
  its edge (in dark, the edge over the ground reads lighter).
- Parts set edge to edge (a button group, a toggle group with no spacing) drew the edge they share twice: in dark, where
  edges are see-through, twice as strong. The part before cuts its end edge under the part after it, which draws the one
  edge (`seam.pion`).
- A part with the keys' focus had its ring under the parts after it (Chrome raises it: `*:focus-visible:z-10`). The group
  draws the rings of its parts in a layer made after them: a box over each part that rings, its `ring-3` round the part's
  box, its `border-ring` on the part's other sides and cut at its start (`border-l-0`); the part's own edge stays at rest,
  so the edge it shares with the part before stays that part's, as in Chrome. The `focus`, `focus-first`,
  `focus-middle` and `input-focus` cells match column for column.
- Across a `ButtonGroupSeparator` the part after it drew its start edge over the separator (`my-px`): it now cuts its own
  start edge there, the separator showing alone between them.
- A `ButtonGroupText` drew its own box, not a seated part's: after a button it now reaches back over the button's edge
  and the button's end edge is cut under it.
- Groups in a group are laid 8 apart and none of their parts join across them.
- A toggle group with no spacing rounds its ends `rounded-lg` whatever its size (a small item's own corners are 8).
- An Input, a SelectTrigger and an InputGroup take their seat in a button group, drawn as its other parts are, their ring
  drawn by the group.

## How parts sit in a seam

What each part does by what is beside it, in a joined seam (a button group, a toggle group with no spacing). A seam whose
group holds a group (`has-[>[data-slot=button-group]]:gap-2`) joins nothing: each part keeps its own corners and edges.

| Part | Own part (`data-slot`) | Edge it may share | First | After a part with an edge | After a separator | Before a part with an edge | Before a separator | The keys' ring | Tests |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Button, Toggle | yes | yes | at its box, start corners round | box one edge narrower, drawn back over the shared edge | box one edge narrower, its start edge cut (nothing over the separator) | its end edge cut under the next part's | its end edge drawn | the group's layer | `button_group_seams_its_parts_and_passes_craft`, `a_button_groups_ring_is_drawn_over_its_parts` |
| ToggleGroupItem | yes | yes (outline) | as Button; the group's ends `rounded-lg` whatever its size | as Button | as Button | as Button | as Button | the group's layer | `toggle_group_lays_out_paints_and_passes_craft`, `a_joined_groups_ring_is_drawn_over_its_items`, `a_joined_rings_follow_its_item_as_one_before_it_comes_and_goes` |
| ButtonGroupText | no: the last own part before it still rounds the group's end | yes | as Button | as Button | as Button | as Button | as Button | none (it takes no focus) | `button_group_seams_its_parts_and_passes_craft` |
| ButtonGroupSeparator | yes | no | — | `w-px bg-input my-px` (`h-px mx-px` across a column) | — | the part after it does not reach back over it | — | none | `button_group_seams_its_parts_and_passes_craft` |
| ButtonGroup in a ButtonGroup | yes | no | the outer seam lays its parts 8 apart and joins none | — | — | — | — | each inner group's own layer | `button_group_seams_its_parts_and_passes_craft` |
| Input | yes | yes | as Button | as Button; its words `px-2.5` from its box | as Button | as Button | as Button | the group's layer | `inputs_select_triggers_and_input_groups_take_their_seats_in_a_button_group`, `a_seated_inputs_ring_is_drawn_by_the_group_and_follows_it` |
| SelectTrigger | yes | yes | as Button | as Button | as Button | as Button | as Button | the group's layer | `inputs_select_triggers_and_input_groups_take_their_seats_in_a_button_group` |
| InputGroup | yes | yes | as Button, drawn under what it holds | as Button | as Button | as Button | as Button | the group's layer | `inputs_select_triggers_and_input_groups_take_their_seats_in_a_button_group` |

Corners: the first part takes the group's start corners, the last part (or the last own part, Nova's
`[&>[data-slot]:not(:has(~[data-slot]))]:rounded-r-lg!`) its end corners, the rest are square; down a column the top and
bottom ones. Every place is read from the seam's parts in the tree's order now (`Registry::in_order`), so a part hidden
and shown again (`ui::Show`) sits where it is said (`a_button_groups_parts_follow_one_shown_and_hidden`,
`a_seams_ends_follow_its_items_shown`, and the input's own round in `a_seated_inputs_ring_is_drawn_by_the_group_and_follows_it`).

## Differences kept

| What | Measured | Why it stays |
| --- | --- | --- |
| A shared edge's own side | A part after the first draws its whole edge, reaching back over the edge before it, the one before cut at its end; Chrome's has no start edge at all (`border-l-0`) | Invar draws an edge on all four sides or none (`docs/invar-gaps.md`); drawn so, the shared edge is one edge as Chrome's is. |
| A text's words in dark | `text` dark, `text-input` dark (`INK COLOUR dark button-group/text`, `INK COLOUR dark button-group/text-input`): the report's mean ink of the words 42 and 29 of 255 off | Their colours are the reference's (`foreground` 250 on `muted` 38, read pixel by pixel); the words stand a fraction of a device pixel apart, so the antialiased edge pixels the mean is taken over differ. |
| Where a twin stands | Cells whose boxes sit at a fraction of a point (`outline-default` 69.98 points wide, a group's items summing such widths) | Words and edges up to one device pixel apart along the row; best whole-pixel shift of the toggle-group `sizes-default` cell takes its RMSE from 13.6 to 9.7. |

## Every cell

| Case | Theme | RMSE | Changed > 16 | Outside words and icons (px > 16, 3x) |
| --- | --- | ---: | ---: | ---: |
| `toggle/default-focus` | dark | 2.1 | 0.33 % | 268 |
| `toggle/default-focus` | light | 1.9 | 0.31 % | 252 |
| `toggle/default-hover` | dark | 0.6 | 0.06 % | 44 |
| `toggle/default-hover` | light | 0.3 | 0.00 % | 0 |
| `toggle/default-off` | dark | 0.2 | 0.00 % | 0 |
| `toggle/default-off` | light | 0.2 | 0.00 % | 0 |
| `toggle/default-on` | dark | 1.3 | 0.13 % | 44 |
| `toggle/default-on` | light | 1.3 | 0.07 % | 0 |
| `toggle/disabled` | dark | 1.8 | 0.29 % | 0 |
| `toggle/disabled` | light | 1.9 | 0.29 % | 0 |
| `toggle/disabled-outline` | dark | 3.9 | 1.02 % | 146 |
| `toggle/disabled-outline` | light | 3.9 | 0.84 % | 0 |
| `toggle/icon-text-default` | dark | 11.9 | 1.89 % | 558 |
| `toggle/icon-text-default` | light | 12.0 | 1.59 % | 312 |
| `toggle/outline-default` | dark | 6.3 | 1.13 % | 374 |
| `toggle/outline-default` | light | 6.2 | 1.05 % | 300 |
| `toggle/outline-focus` | dark | 6.3 | 1.05 % | 420 |
| `toggle/outline-focus` | light | 6.3 | 1.01 % | 384 |
| `toggle/outline-hover` | dark | 5.2 | 0.70 % | 154 |
| `toggle/outline-hover` | light | 5.6 | 0.56 % | 24 |
| `toggle/outline-invalid` | dark | 7.2 | 1.10 % | 460 |
| `toggle/outline-invalid` | light | 8.2 | 1.10 % | 460 |
| `toggle/outline-lg` | dark | 5.6 | 0.98 % | 346 |
| `toggle/outline-lg` | light | 5.5 | 0.88 % | 266 |
| `toggle/outline-off` | dark | 5.8 | 0.66 % | 108 |
| `toggle/outline-off` | light | 5.8 | 0.58 % | 44 |
| `toggle/outline-on` | dark | 5.2 | 0.70 % | 154 |
| `toggle/outline-on` | light | 5.6 | 0.56 % | 24 |
| `toggle/outline-sm` | dark | 6.6 | 0.80 % | 72 |
| `toggle/outline-sm` | light | 6.7 | 0.71 % | 0 |
| `toggle/text-sm` | dark | 9.1 | 0.89 % | 52 |
| `toggle/text-sm` | light | 9.3 | 0.85 % | 16 |
| `toggle/with-icon-on` | dark | 0.9 | 0.09 % | 44 |
| `toggle/with-icon-on` | light | 0.8 | 0.04 % | 0 |
| `toggle/with-icon-text` | dark | 8.0 | 1.38 % | 336 |
| `toggle/with-icon-text` | light | 8.1 | 1.28 % | 254 |
| `toggle-group/basic` | dark | 1.5 | 0.11 % | 0 |
| `toggle-group/basic` | light | 1.5 | 0.11 % | 0 |
| `toggle-group/item-focus` | dark | 4.9 | 0.87 % | 708 |
| `toggle-group/item-focus` | light | 5.2 | 0.86 % | 684 |
| `toggle-group/outline` | dark | 5.1 | 1.04 % | 0 |
| `toggle-group/outline` | light | 5.1 | 0.79 % | 0 |
| `toggle-group/outline-icons` | dark | 1.8 | 0.28 % | 204 |
| `toggle-group/outline-icons` | light | 1.6 | 0.19 % | 96 |
| `toggle-group/sizes-default` | dark | 13.4 | 2.59 % | 0 |
| `toggle-group/sizes-default` | light | 13.6 | 2.20 % | 0 |
| `toggle-group/sizes-sm` | dark | 12.6 | 2.22 % | 0 |
| `toggle-group/sizes-sm` | light | 12.8 | 1.91 % | 0 |
| `toggle-group/spacing` | dark | 12.2 | 1.41 % | 0 |
| `toggle-group/spacing` | light | 12.6 | 1.33 % | 0 |
| `toggle-group/vertical` | dark | 1.2 | 0.07 % | 0 |
| `toggle-group/vertical` | light | 1.2 | 0.07 % | 0 |
| `toggle-group/vertical-outline` | dark | 9.5 | 1.26 % | 0 |
| `toggle-group/vertical-outline` | light | 9.7 | 1.17 % | 0 |
| `button-group/basic` | dark | 5.0 | 0.90 % | 0 |
| `button-group/basic` | light | 5.3 | 0.87 % | 0 |
| `button-group/focus` | dark | 6.6 | 2.48 % | 24 |
| `button-group/focus` | light | 5.8 | 1.03 % | 22 |
| `button-group/focus-first` | dark | 6.2 | 2.01 % | 24 |
| `button-group/focus-first` | light | 6.2 | 1.21 % | 22 |
| `button-group/focus-middle` | dark | 9.7 | 1.65 % | 12 |
| `button-group/focus-middle` | light | 10.2 | 1.36 % | 12 |
| `button-group/icons` | dark | 1.3 | 0.25 % | 118 |
| `button-group/icons` | light | 1.2 | 0.23 % | 84 |
| `button-group/input-focus` | dark | 5.0 | 0.88 % | 1521 |
| `button-group/input-focus` | light | 5.1 | 0.88 % | 1516 |
| `button-group/nested` | dark | 2.1 | 0.31 % | 736 |
| `button-group/nested` | light | 1.6 | 0.27 % | 645 |
| `button-group/pagination` | dark | 9.6 | 1.23 % | 0 |
| `button-group/pagination` | light | 10.2 | 1.21 % | 0 |
| `button-group/pagination-split` | dark | 9.6 | 1.89 % | 547 |
| `button-group/pagination-split` | light | 10.1 | 1.85 % | 506 |
| `button-group/select` | dark | 9.3 | 0.84 % | 1493 |
| `button-group/select` | light | 9.7 | 0.78 % | 1356 |
| `button-group/select-input` | dark | 3.3 | 0.35 % | 388 |
| `button-group/select-input` | light | 3.1 | 0.32 % | 328 |
| `button-group/text` | dark | 7.6 | 1.81 % | 0 |
| `button-group/text` | light | 8.0 | 1.06 % | 0 |
| `button-group/text-input` | dark | 4.7 | 1.51 % | 1313 |
| `button-group/text-input` | light | 4.1 | 0.76 % | 1284 |
| `button-group/vertical` | dark | 6.4 | 0.66 % | 568 |
| `button-group/vertical` | light | 6.8 | 0.58 % | 477 |
| `button-group/with-input` | dark | 4.7 | 0.79 % | 1316 |
| `button-group/with-input` | light | 4.6 | 0.78 % | 1292 |
| `button-group/with-input-first` | dark | 4.3 | 0.60 % | 988 |
| `button-group/with-input-first` | light | 4.2 | 0.59 % | 974 |

Median RMSE over the 86 cells: 5.5.
