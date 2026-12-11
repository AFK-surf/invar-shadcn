# Surfaces parity: Alert, Badge, Avatar, Separator, Skeleton, Spinner, Kbd, Empty, Item, AspectRatio, Progress

Every case below is the same control in the same state drawn twice: by ui.shadcn.com in Chrome and by Invar's native
renderer, both at 3x, both on macOS, both set in Geist, compared pixel for pixel. Every difference left is listed with
its measured size and why it stays. (Card, the category's first component, is in [`w0.md`](w0.md).)

## Method

As in [`w0.md`](w0.md#method), with this category's cases (`scripts/cases/surfaces.mjs`, wave `surfaces`) and twins
(`packages/shadcn_shots/src/parity_surfaces.pion`):

- **Reference.** `node scripts/capture_ref.mjs --slug <slug>` for each of the eleven slugs (shadcn/ui `c666d3c`,
  2026-12-08). Each case is a control of its example page, or the row / column the example lays out (a twin is then
  that row, as wide as the reference's: 352 pt, the example's column; 512 the alerts' `max-w-lg`; 832 the one-column
  pages). What turns forever (the spinners, the skeletons' pulse) is stopped at its first frame by script (`forced`:
  `animation: none`); its twin is drawn at whole periods (3 s), where the spinner has not turned and the pulse is at
  full opacity. Every picture (`<img>`) is the browser's own copy (`ref_image`), its `grayscale` /
  `dark:brightness-20` in it.
- **Invar.** `SHADCN_SHOTS_OUT=<dir> $PIONC run packages/shadcn_shots` (Apple Metal, Geist from the reference's
  `fonts`, web lines), each twin placed as [`w0.md`](w0.md#method) says (across where its words are, down where its
  box is drawn; a bar or a rule where its box is drawn).
- **Compare.** `python3 scripts/parity_report.py --wave surfaces --cand <dir>`; the people's sheets with `--overview`
  (`surfaces-overview-<slug>-<theme>.png`, the reference above Invar, at most 5000 px wide).

374 cells (372 compared as the component; the alert list's 2 apart, below): Alert 14, Badge 40, Avatar 16, Separator 4, Skeleton 5, Spinner 4, Kbd 7, Empty 4, Item 82, AspectRatio 4,
Progress 7, each light and dark.

## Results

| Component | Cells | Median RMSE | Cells with any change outside words and icons | Largest such change |
| --- | ---: | ---: | ---: | --- |
| Alert | 26 (+2, below) | 7.0 | 26 (all ≤ 80 px: glyph edges at the words' boxes) | `title` dark, 80 px |
| Badge | 80 | 6.3 | 38 | `default-link-focus` dark, 1 438 px: the browser's own focus outline, below |
| Avatar | 32 | 2.1 | 16 | `in-empty` light, 7 160 px: the empty state's description wraps alike, set 1 px apart |
| Separator | 8 | 4.8 | 4 | `vertical-menu` light, 336 px: the rules on Chrome's rows, glyph edges beside them |
| Skeleton | 10 | 0.1 | 0 | none |
| Spinner | 6 (+2, below) | 4.6 | 0 | none (the `empty` cells set apart: its description breaks elsewhere, below) |
| Kbd | 14 | 4.0 | 2 | `samp` dark, 308 px: `<samp>`'s monospace, below |
| Empty | 2 (+6, below) | 9.0 | 1 | `muted` dark, 2 616 px: the link's colour (the example's class), below; `basic`, `in-card` and `icon` set apart: their descriptions break elsewhere, below |
| Item | 164 | 12.0 | 72 | `separator` light, 18 811 px: the words set 1 px lower down four items (W0's) |
| AspectRatio | 8 | 0.3 | 0 | none |
| Progress | 14 | 0.1 | 2 | `file-list` dark, 478 px: the example's own rows (its classes, below); every bar on Chrome's rows |

Measured on the shared-layer follow-up branch (`feat/parts-followups`), references taken again with `controlAt` and
`laidAt` (2026-12-10); all 374 cells' median RMSE 9.8 → 8.6. Against the numbers before it: Progress 38.5 → 0.1 and
Separator 19.6 → 4.8 (placed where Chrome draws them: 0 device pixels off, against 2); Badge 6.8 → 6.3. Five Item
cells came out 4-5 worse (`default-actions`, `default-sm-actions`, both themes, and `image-outline-xs`): Chrome rounds
each box inside an item to a whole CSS pixel on its own, so the words of one item sit 1 device pixel from where its
layout puts them and those of the next 2; a twin is placed as a whole, so whichever one offset it takes, some of its
parts are 1-2 device pixels off (`default-actions`: its words 1 px, its buttons 2 px lower than Chrome's; with the old
placement both happened to land on Chrome's rows). The rest within 0.6. Two reference cells came out wrong once and
were taken again (`badge/default-icon-end` dark: something of the page beside the badge in the cell, 28.3 → 7.4;
`badge/link-link-hover` light: two new takes alike, 33.2 → 22.0); `badge/link-link-hover` dark differs between takes
(the hovered link's state as Chrome holds it), kept as taken.

Sizes, paddings, radii, borders, grounds, inks, type sizes and weights, icons, gaps, rings and placement match: the
boxes `parity_report.py` measures (`ref_box` / `cand_box`) of every control with a drawn edge or ground are within 1
device pixel of the reference's, but where listed below. The skeletons and pictures are within RMSE 0.4.

## Fixed during the wave

- An alert with an icon and one part (a title alone) was 2 pt short: shadcn's alert is a grid whose icon spans two
  rows, so the empty second row still keeps its `gap-0.5`; the alert now counts its parts
  (`alert_parts_measure_and_paint_light_and_dark` pins it).
- The destructive badge's focus ring was drawn in `destructive/20`; ui.shadcn.com draws `ring-ring/50` for every
  variant (the base class wins over the variant's), measured light (208 of 255 over white) and dark (63 over 10).
- A link badge's words vanished while hovered: a words node that gains a child (the underline) is laid out at 0 × 0 in
  Invar; the underline is now the words' own (`hover:underline` as a run's underline, as Button's link), 8 device
  pixels (2.7 pt) higher than Chrome's `underline-offset-4`, where Invar puts an underline (an `invar` gap).
- An `ItemTitle` was cut to one line: its `line-clamp-1` is undone by its own `flex` in the browser, so the reference
  wraps it; it now wraps.
- The empty state's content stretched to the column's start instead of centring (`max-w-sm` with a stretch); the
  links in alerts, empty states and items were drawn in the theme's link blue (now the words' own colour, underlined);
  letter spacing said as `0 em` dropped the face's kerning (now said only where the style has some).
- Links in words are given as typed pieces (`text_piece` / `link_piece` in `pieces`): a part's `text` is never read
  for marks, and each link is a link of its own over its words (`headless::link`: focus, Enter, a press, read out as a
  link), pinned by `alert_links_are_links_and_plain_text_stays_plain`.
- Review: an `AvatarImage` made inside a `Show` panicked (it asked for its decode as it was made, and the host's ask
  reads a signal) and, let go of, left its fallback hidden; it is now drawn from the first (what draws it asks for
  the decode, the fallback over it till it is ready) and lets the fallback back as it goes. `AvatarBadge` is made on
  its avatar through the avatar's context, not two parents up (a `Show` round it put it inside the circle's cut). A
  `Badge` without words held an empty words box (8 pt between an icon and children instead of 4); children now take
  the words' place, as a Button's do. Pieces (`pieces_by`) are made again as they change. Labels and `ItemMedia`'s
  `src` take `x_by` getters beside their values. Each is pinned in `review_test.pion`, and every key look and
  behaviour of each component was broken once to see a test go red.
- The twins first drew without Geist (the tree read an empty environment for the font directory: fixed in
  `parity.pion` for every category) and without pictures (likewise; now `ref_image`).

## Boxes and words a fraction apart

Chrome rounds a box's x to a whole CSS pixel and not its words' ([`w0.md`](w0.md#method)); a twin with words goes where
its words are. 32 badge cells whose layout x has a fraction (`destructive`, `outline`, `ghost` and their icon, spinner and
link states) have their box's left and right edges 1 device pixel off Chrome's (the most measured; a fraction of up to half a CSS
pixel could make it 1.5), their words on Chrome's. Not
a difference of the component: Invar draws a box where it is laid out, Chrome on the nearest whole pixel (listed as an
`invar` gap, with the other categories' cases).

## Differences kept

| What | Measured | Why it stays |
| --- | --- | --- |
| Words sit lower | 1 device pixel in a `text-sm` line, as W0 measured | Invar centres glyphs on whole device pixels (W0). |
| Balanced lines break elsewhere (set apart: an Invar gap, not kept as matched) | `empty/basic`, `empty/in-card`, `spinner/empty` (plain words, `balance`): Chrome breaks "You haven't created any projects yet. / Get started by creating your first project.", Invar "…yet. Get / started…". Geist's advances at 14 pt make the two breaks' widest lines 259.22 pt and 259.57 pt, 0.35 pt apart; Invar's balance (`ui/src/layout.pion` `balanced`, 61-85) halves the width's range and stops once it is under 0.5 (line 81), then lays out at the range's top, which can be up to that much wider than the narrowest width: there "Get" still fits on the first line. The `muted` cell's two breaks are 23 pt apart, so it comes out as Chrome's. `empty/icon` holds a link (words in pieces) and is not balanced at all: "…Get started by creating / your first post." against Chrome's "…yet. Get / started by creating your first post." (`INK` 0.57) | Both balance (`WordsLook.balance`); Chrome evens the lines' lengths, Invar narrows to the least width that keeps the line count: an `invar` choice of algorithm (listed). Report alarms kept: `INK light empty/icon`, `INK dark empty/icon`. |
| Line clamps cut a word | `ItemDescription`'s `line-clamp-2`: Chrome ends "…improved user…", Invar "…improved user expe…" (+17 pt of ink in `header-footer-default`) | Chrome puts the ellipsis after the last whole word; Invar cuts at a character (`invar` gap, listed). |
| A group's gap shrinks for a small button | `group-muted`: Chrome's items are 10 pt apart, Invar's 16 pt (the group 35 px taller) | shadcn's `has-data-[size=sm]:gap-2.5` matches the small Buttons inside the items (`data-size="sm"`), not only small items; `ItemGroup` follows its items' sizes as the class means. Proposed: kept. Report alarms kept: `INK light item/group-muted`, `INK COLOUR light item/group-muted`, `INK dark item/group-muted`, `INK COLOUR dark item/group-muted`. |
| The focus outline of a link | link badges focused: Chrome adds a 1 pt band of the page's ground inside the 3 pt ring (white light, near-black dark) | The browser's own `outline: auto` on an `<a>` (the badge's classes do not reset it); not shadcn's style, and Invar draws no browser outline. |
| The destructive alert's list | `alert/destructive-list` (2 cells): the example's own `<p>` and `<ul class="list-inside list-disc">` inside the description, not a part of Alert; the twin writes each item as "•  " and its words: Chrome's disc is larger and its words start about 9 pt further in | An approximation of the example's content, not the component: these two cells are left out of the Alert row's figures above (with them: median RMSE 7.3). |
| Classes the examples add | the empty states' "Learn more" link is `text-muted-foreground` there (`INK COLOUR` 68-92 of 255); the file list's item is `px-0` with a `w-32` bar and a `w-16` time (drawn by the twin with plain rows); the badges' custom colours are not compared | An example's own `className`, not the component's; the library has no class names. Report alarms kept: `INK COLOUR light empty/basic`, `INK COLOUR light empty/muted`, `INK COLOUR light empty/in-card`, `INK COLOUR light spinner/empty`, `INK COLOUR dark empty/basic`, `INK COLOUR dark empty/muted`, `INK COLOUR dark empty/in-card`, `INK COLOUR dark spinner/empty`. |
| `<samp>` in a key | `kbd/samp`: Chrome sets "File" in the system monospace, 26-27 px narrower here | The element's own UA style, not the key's. |
| Arrows in keys | `kbd/arrows`: ↑ ↓ ← → are not in Geist; Chrome's fallback face and Core Text's differ, the row 3 px narrower | A fallback face per system. |
| Key widths | `kbd/basic`: the three keys together 3 px (1 pt) wider; each within 1 px of its own words | "⌘K" and "Ctrl + B" hold a symbol and spaces set by the fallback face (as above). |
| Fractional boxes | items 87.25 pt tall: Chrome paints the edges on whole device pixels, Invar antialiases them across one more row | Chrome snaps a box's painted edges to device pixels; Invar draws them where they are. Within 1 device pixel. |
| The avatar's hairline | Invar draws a translucent inner hairline over the picture and fallback (`foreground/10` in light mode, `border` in dark mode). On the light `#f5f5f5` muted fallback the result is about `#dcdcdc`, slightly darker than the reference's `#e5e5e5`. | Invar lacks the `mix-blend-darken` and `mix-blend-lighten` modes used by `after:border`. The translucent stroke avoids an opaque grey rim on dark pictures. |
| Showcase avatar placeholders | `docs-avatar-demo` and `docs-avatar-group-count` (light): the `+3` `AvatarGroupCount` 32×32 box's mean ink colour differs by 39.6/255 from Chrome's live `github.com/evilrabbit.png` | Showcase docs examples bundle local placeholder portraits (`assets/avatar-*.png`) instead of fetching live GitHub URLs; the 3rd avatar's 8 pt overlap into the `+3` box shifts the box's sampled dark-pixel mean (`group-count-md`, using the same component with the shared fixture image, measures `colour 0.0`). Report alarms kept: `INK COLOUR light avatar/docs-avatar-demo`, `INK COLOUR light avatar/docs-avatar-group-count`. |

## `invar` gaps found

- **A words node that gains a child collapses.** `View::words` on a node, then a child shown in it (`View::show`), lays
  the words out at 0 × 0. Reproduced with `ui` and `view` alone (a row, a words node, an over child under a
  `signals::signal`): its width goes from 24 to 0 once the child shows.
- **No `align-self`.** A child cannot stand at its own width in a column that stretches (CSS `w-fit` / `self-start`):
  `Badge` and `Kbd` stretch in a stretching column; `ItemMedia`'s `self-start` is drawn by a slot that spans the row.
- **Text: balance and clamp.** `text-wrap: balance` picks Chrome's other break; `line-clamp` cuts within a word.
- **No blend modes** (`mix-blend-*`).
- **`View::image_ask` while a node is made.** Outside a change, the ask goes to the host at once, whose own ask reads
  which decodes are ready (a signal): made inside a `Show`, it fails `[STRICT_READ_UNTRACKED]`. `AvatarImage` no longer
  asks.

## Every cell

| Case | Theme | RMSE | Changed > 16 | Outside words and icons (px > 16, 3x) |
| --- | --- | ---: | ---: | ---: |
| `alert/action-badge` | dark | 12.3 | 2.07 % | 80 |
| `alert/action-badge` | light | 13.0 | 2.08 % | 48 |
| `alert/action-button` | dark | 6.8 | 0.84 % | 80 |
| `alert/action-button` | light | 7.4 | 0.85 % | 48 |
| `alert/description` | dark | 2.6 | 0.36 % | 80 |
| `alert/description` | light | 2.6 | 0.35 % | 48 |
| `alert/destructive` | dark | 4.2 | 0.77 % | 80 |
| `alert/destructive` | light | 5.8 | 0.79 % | 48 |
| `alert/destructive-list` | dark | 14.8 | 2.18 % | 80 |
| `alert/destructive-list` | light | 20.4 | 2.19 % | 48 |
| `alert/icon-description-links` | dark | 11.5 | 1.24 % | 80 |
| `alert/icon-description-links` | light | 11.7 | 1.23 % | 48 |
| `alert/icon-long-both` | dark | 18.8 | 4.35 % | 80 |
| `alert/icon-long-both` | light | 19.4 | 4.37 % | 48 |
| `alert/icon-long-description` | dark | 6.1 | 1.54 % | 80 |
| `alert/icon-long-description` | light | 6.2 | 1.54 % | 48 |
| `alert/icon-long-title` | dark | 14.4 | 2.61 % | 80 |
| `alert/icon-long-title` | light | 15.5 | 2.63 % | 48 |
| `alert/icon-title-description` | dark | 5.5 | 0.80 % | 80 |
| `alert/icon-title-description` | light | 5.9 | 0.81 % | 48 |
| `alert/icon-title-link` | dark | 8.2 | 0.56 % | 80 |
| `alert/icon-title-link` | light | 8.8 | 0.56 % | 48 |
| `alert/in-card` | dark | 7.1 | 0.96 % | 80 |
| `alert/in-card` | light | 7.6 | 0.96 % | 48 |
| `alert/title` | dark | 4.8 | 0.42 % | 80 |
| `alert/title` | light | 5.1 | 0.42 % | 48 |
| `alert/title-description` | dark | 5.4 | 0.72 % | 80 |
| `alert/title-description` | light | 5.8 | 0.72 % | 48 |
| `badge/default` | dark | 7.1 | 0.98 % | 86 |
| `badge/default` | light | 7.8 | 1.00 % | 86 |
| `badge/default-icon-end` | dark | 7.4 | 1.09 % | 106 |
| `badge/default-icon-end` | light | 8.1 | 1.11 % | 106 |
| `badge/default-icon-start` | dark | 7.3 | 1.15 % | 112 |
| `badge/default-icon-start` | light | 8.0 | 1.20 % | 128 |
| `badge/default-link` | dark | 4.8 | 0.38 % | 86 |
| `badge/default-link` | light | 5.3 | 0.39 % | 88 |
| `badge/default-link-focus` | dark | 8.3 | 2.73 % | 1438 |
| `badge/default-link-focus` | light | 8.5 | 2.71 % | 1430 |
| `badge/default-link-hover` | dark | 3.8 | 0.34 % | 80 |
| `badge/default-link-hover` | light | 4.2 | 0.35 % | 84 |
| `badge/default-spinner` | dark | 7.5 | 1.14 % | 112 |
| `badge/default-spinner` | light | 8.2 | 1.19 % | 128 |
| `badge/destructive` | dark | 3.3 | 1.28 % | 178 |
| `badge/destructive` | light | 4.4 | 1.12 % | 86 |
| `badge/destructive-icon-end` | dark | 4.7 | 1.48 % | 186 |
| `badge/destructive-icon-end` | light | 6.6 | 1.33 % | 86 |
| `badge/destructive-icon-start` | dark | 5.8 | 1.81 % | 186 |
| `badge/destructive-icon-start` | light | 8.1 | 1.65 % | 80 |
| `badge/destructive-link` | dark | 3.9 | 0.71 % | 0 |
| `badge/destructive-link` | light | 5.6 | 0.72 % | 0 |
| `badge/destructive-link-focus` | dark | 8.0 | 3.19 % | 1412 |
| `badge/destructive-link-focus` | light | 8.9 | 3.18 % | 1402 |
| `badge/destructive-link-hover` | dark | 3.9 | 0.71 % | 0 |
| `badge/destructive-link-hover` | light | 5.0 | 0.72 % | 0 |
| `badge/destructive-spinner` | dark | 5.1 | 1.61 % | 188 |
| `badge/destructive-spinner` | light | 7.2 | 1.45 % | 80 |
| `badge/ghost` | dark | 5.4 | 0.36 % | 0 |
| `badge/ghost` | light | 5.6 | 0.36 % | 0 |
| `badge/ghost-icon-end` | dark | 5.9 | 0.48 % | 0 |
| `badge/ghost-icon-end` | light | 6.0 | 0.48 % | 0 |
| `badge/ghost-icon-start` | dark | 10.5 | 0.90 % | 0 |
| `badge/ghost-icon-start` | light | 10.7 | 0.90 % | 0 |
| `badge/ghost-link` | dark | 9.8 | 0.73 % | 0 |
| `badge/ghost-link` | light | 10.0 | 0.73 % | 0 |
| `badge/ghost-link-hover` | dark | 5.6 | 0.68 % | 0 |
| `badge/ghost-link-hover` | light | 5.3 | 0.67 % | 0 |
| `badge/ghost-spinner` | dark | 9.0 | 0.69 % | 0 |
| `badge/ghost-spinner` | light | 9.2 | 0.69 % | 0 |
| `badge/link` | dark | 5.5 | 0.51 % | 0 |
| `badge/link` | light | 5.8 | 0.51 % | 0 |
| `badge/link-icon-end` | dark | 5.7 | 0.63 % | 0 |
| `badge/link-icon-end` | light | 6.1 | 0.64 % | 0 |
| `badge/link-icon-start` | dark | 5.7 | 0.68 % | 0 |
| `badge/link-icon-start` | light | 6.1 | 0.68 % | 0 |
| `badge/link-link` | dark | 8.5 | 0.72 % | 0 |
| `badge/link-link` | light | 9.0 | 0.73 % | 0 |
| `badge/link-link-hover` | dark | 20.7 | 1.48 % | 0 |
| `badge/link-link-hover` | light | 22.0 | 1.48 % | 0 |
| `badge/link-spinner` | dark | 6.1 | 0.67 % | 0 |
| `badge/link-spinner` | light | 6.4 | 0.68 % | 0 |
| `badge/long-text` | dark | 9.2 | 1.56 % | 0 |
| `badge/long-text` | light | 9.7 | 1.59 % | 0 |
| `badge/outline` | dark | 4.2 | 0.64 % | 130 |
| `badge/outline` | light | 4.3 | 0.66 % | 140 |
| `badge/outline-icon-end` | dark | 7.5 | 0.84 % | 128 |
| `badge/outline-icon-end` | light | 7.7 | 0.87 % | 145 |
| `badge/outline-icon-start` | dark | 9.9 | 1.17 % | 128 |
| `badge/outline-icon-start` | light | 10.1 | 1.20 % | 145 |
| `badge/outline-link` | dark | 8.7 | 0.74 % | 0 |
| `badge/outline-link` | light | 8.9 | 0.74 % | 0 |
| `badge/outline-link-focus` | dark | 11.1 | 3.24 % | 1420 |
| `badge/outline-link-focus` | light | 11.3 | 3.21 % | 1402 |
| `badge/outline-link-hover` | dark | 4.5 | 0.63 % | 0 |
| `badge/outline-link-hover` | light | 4.7 | 0.64 % | 0 |
| `badge/outline-spinner` | dark | 8.4 | 0.96 % | 128 |
| `badge/outline-spinner` | light | 8.5 | 0.99 % | 145 |
| `badge/secondary` | dark | 5.4 | 1.04 % | 34 |
| `badge/secondary` | light | 5.6 | 0.99 % | 0 |
| `badge/secondary-icon-end` | dark | 6.8 | 1.21 % | 34 |
| `badge/secondary-icon-end` | light | 7.1 | 1.16 % | 0 |
| `badge/secondary-icon-start` | dark | 5.6 | 1.22 % | 34 |
| `badge/secondary-icon-start` | light | 5.8 | 1.16 % | 0 |
| `badge/secondary-link` | dark | 5.8 | 0.54 % | 0 |
| `badge/secondary-link` | light | 6.1 | 0.54 % | 0 |
| `badge/secondary-link-hover` | dark | 6.0 | 0.54 % | 0 |
| `badge/secondary-link-hover` | light | 6.2 | 0.54 % | 0 |
| `badge/secondary-spinner` | dark | 5.9 | 1.21 % | 34 |
| `badge/secondary-spinner` | light | 6.1 | 1.16 % | 0 |
| `avatar/badge-fallback` | dark | 1.3 | 0.09 % | 0 |
| `avatar/badge-fallback` | light | 1.4 | 0.10 % | 0 |
| `avatar/badge-icon-fallback` | dark | 2.2 | 0.25 % | 0 |
| `avatar/badge-icon-fallback` | light | 2.3 | 0.25 % | 0 |
| `avatar/badge-icon-image` | dark | 2.0 | 0.31 % | 562 |
| `avatar/badge-icon-image` | light | 8.9 | 1.17 % | 2540 |
| `avatar/badge-image` | dark | 1.7 | 0.28 % | 0 |
| `avatar/badge-image` | light | 10.7 | 1.30 % | 0 |
| `avatar/group-count-lg` | dark | 2.0 | 0.19 % | 437 |
| `avatar/group-count-lg` | light | 16.4 | 1.40 % | 3033 |
| `avatar/group-count-md` | dark | 1.7 | 0.15 % | 343 |
| `avatar/group-count-md` | light | 14.3 | 1.05 % | 2253 |
| `avatar/group-count-sm` | dark | 1.4 | 0.10 % | 220 |
| `avatar/group-count-sm` | light | 11.8 | 0.71 % | 1518 |
| `avatar/group-icon-count-lg` | dark | 1.8 | 0.15 % | 336 |
| `avatar/group-icon-count-lg` | light | 16.8 | 1.30 % | 2993 |
| `avatar/group-icon-count-md` | dark | 1.7 | 0.15 % | 345 |
| `avatar/group-icon-count-md` | light | 14.3 | 1.05 % | 2421 |
| `avatar/group-icon-count-sm` | dark | 1.4 | 0.11 % | 240 |
| `avatar/group-icon-count-sm` | light | 11.8 | 0.71 % | 1643 |
| `avatar/group-lg` | dark | 1.9 | 0.19 % | 0 |
| `avatar/group-lg` | light | 17.9 | 1.52 % | 0 |
| `avatar/group-md` | dark | 1.7 | 0.15 % | 0 |
| `avatar/group-md` | light | 15.8 | 1.16 % | 0 |
| `avatar/group-sm` | dark | 1.4 | 0.10 % | 0 |
| `avatar/group-sm` | light | 13.4 | 0.82 % | 0 |
| `avatar/in-empty` | dark | 12.2 | 1.30 % | 4447 |
| `avatar/in-empty` | light | 15.2 | 1.52 % | 7160 |
| `avatar/sizes-fallback` | dark | 0.3 | 0.00 % | 0 |
| `avatar/sizes-fallback` | light | 0.2 | 0.00 % | 0 |
| `avatar/sizes-image` | dark | 1.6 | 0.25 % | 0 |
| `avatar/sizes-image` | light | 12.6 | 1.38 % | 0 |
| `separator/horizontal` | dark | 8.2 | 1.40 % | 0 |
| `separator/horizontal` | light | 8.2 | 1.38 % | 0 |
| `separator/in-list` | dark | 3.8 | 0.41 % | 0 |
| `separator/in-list` | light | 3.8 | 0.40 % | 0 |
| `separator/vertical` | dark | 4.0 | 0.47 % | 120 |
| `separator/vertical` | light | 4.1 | 0.47 % | 120 |
| `separator/vertical-menu` | dark | 5.6 | 0.98 % | 336 |
| `separator/vertical-menu` | light | 5.5 | 0.96 % | 336 |
| `skeleton/avatar` | dark | 0.1 | 0.00 % | 0 |
| `skeleton/avatar` | light | 0.0 | 0.00 % | 0 |
| `skeleton/card` | dark | 0.2 | 0.01 % | 0 |
| `skeleton/card` | light | 0.3 | 0.01 % | 0 |
| `skeleton/form` | dark | 0.2 | 0.01 % | 0 |
| `skeleton/form` | light | 0.1 | 0.00 % | 0 |
| `skeleton/table` | dark | 0.2 | 0.00 % | 0 |
| `skeleton/table` | light | 0.1 | 0.00 % | 0 |
| `skeleton/text` | dark | 0.1 | 0.00 % | 0 |
| `skeleton/text` | light | 0.0 | 0.00 % | 0 |
| `spinner/badges` | dark | 4.7 | 0.71 % | 0 |
| `spinner/badges` | light | 5.2 | 0.73 % | 0 |
| `spinner/basic` | dark | 3.3 | 0.14 % | 0 |
| `spinner/basic` | light | 3.4 | 0.14 % | 0 |
| `spinner/buttons` | dark | 4.5 | 0.44 % | 0 |
| `spinner/buttons` | light | 4.8 | 0.46 % | 0 |
| `spinner/empty` | dark | 13.9 | 1.32 % | 142 |
| `spinner/empty` | light | 13.6 | 1.30 % | 0 |
| `kbd/arrows` | dark | 6.2 | 0.65 % | 0 |
| `kbd/arrows` | light | 6.4 | 0.36 % | 0 |
| `kbd/basic` | dark | 9.9 | 1.51 % | 0 |
| `kbd/basic` | light | 10.3 | 1.19 % | 0 |
| `kbd/group` | dark | 2.2 | 0.25 % | 0 |
| `kbd/group` | light | 2.2 | 0.21 % | 0 |
| `kbd/icons` | dark | 0.7 | 0.04 % | 6 |
| `kbd/icons` | light | 0.7 | 0.05 % | 0 |
| `kbd/icons-text` | dark | 3.9 | 0.59 % | 0 |
| `kbd/icons-text` | light | 4.0 | 0.50 % | 0 |
| `kbd/modifier` | dark | 2.8 | 0.17 % | 0 |
| `kbd/modifier` | light | 2.9 | 0.18 % | 0 |
| `kbd/samp` | dark | 7.3 | 1.29 % | 308 |
| `kbd/samp` | light | 7.0 | 0.47 % | 0 |
| `empty/basic` | dark | 14.7 | 1.50 % | 0 |
| `empty/basic` | light | 14.3 | 1.45 % | 0 |
| `empty/icon` | dark | 13.6 | 1.59 % | 7810 |
| `empty/icon` | light | 12.8 | 1.56 % | 7864 |
| `empty/in-card` | dark | 14.7 | 1.50 % | 44 |
| `empty/in-card` | light | 14.3 | 1.46 % | 0 |
| `empty/muted` | dark | 8.5 | 0.75 % | 2616 |
| `empty/muted` | light | 9.5 | 0.65 % | 0 |
| `item/default-actions` | dark | 17.4 | 3.39 % | 0 |
| `item/default-actions` | light | 17.6 | 3.29 % | 0 |
| `item/default-all` | dark | 17.8 | 2.66 % | 0 |
| `item/default-all` | light | 17.6 | 2.60 % | 0 |
| `item/default-button` | dark | 13.0 | 0.81 % | 0 |
| `item/default-button` | light | 13.3 | 0.79 % | 0 |
| `item/default-description` | dark | 17.0 | 2.94 % | 0 |
| `item/default-description` | light | 15.9 | 2.88 % | 0 |
| `item/default-link` | dark | 11.7 | 2.27 % | 0 |
| `item/default-link` | light | 11.1 | 2.22 % | 0 |
| `item/default-link-focus` | dark | 12.8 | 3.30 % | 3536 |
| `item/default-link-focus` | light | 12.0 | 3.23 % | 3506 |
| `item/default-link-hover` | dark | 9.8 | 2.46 % | 1074 |
| `item/default-link-hover` | light | 10.4 | 2.19 % | 0 |
| `item/default-media` | dark | 8.5 | 0.34 % | 0 |
| `item/default-media` | light | 8.7 | 0.35 % | 0 |
| `item/default-sm-actions` | dark | 17.4 | 3.39 % | 0 |
| `item/default-sm-actions` | light | 17.6 | 3.29 % | 0 |
| `item/default-sm-all` | dark | 17.8 | 2.66 % | 0 |
| `item/default-sm-all` | light | 17.6 | 2.60 % | 0 |
| `item/default-sm-button` | dark | 13.1 | 0.81 % | 0 |
| `item/default-sm-button` | light | 13.3 | 0.81 % | 0 |
| `item/default-sm-description` | dark | 17.0 | 2.94 % | 0 |
| `item/default-sm-description` | light | 15.9 | 2.88 % | 0 |
| `item/default-sm-media` | dark | 8.5 | 0.34 % | 0 |
| `item/default-sm-media` | light | 8.7 | 0.35 % | 0 |
| `item/default-sm-title` | dark | 3.1 | 0.13 % | 0 |
| `item/default-sm-title` | light | 3.1 | 0.14 % | 0 |
| `item/default-title` | dark | 3.1 | 0.13 % | 0 |
| `item/default-title` | light | 3.1 | 0.14 % | 0 |
| `item/default-xs-actions` | dark | 10.4 | 1.02 % | 0 |
| `item/default-xs-actions` | light | 10.7 | 1.01 % | 0 |
| `item/default-xs-all` | dark | 12.2 | 1.10 % | 0 |
| `item/default-xs-all` | light | 12.5 | 1.11 % | 0 |
| `item/default-xs-button` | dark | 13.1 | 0.81 % | 0 |
| `item/default-xs-button` | light | 13.3 | 0.81 % | 0 |
| `item/default-xs-description` | dark | 4.0 | 0.31 % | 0 |
| `item/default-xs-description` | light | 4.1 | 0.31 % | 0 |
| `item/default-xs-media` | dark | 8.5 | 0.34 % | 0 |
| `item/default-xs-media` | light | 8.7 | 0.35 % | 0 |
| `item/default-xs-title` | dark | 3.1 | 0.13 % | 0 |
| `item/default-xs-title` | light | 3.1 | 0.14 % | 0 |
| `item/footer-default` | dark | 12.8 | 2.52 % | 0 |
| `item/footer-default` | light | 12.0 | 2.46 % | 0 |
| `item/footer-muted` | dark | 10.3 | 1.89 % | 0 |
| `item/footer-muted` | light | 10.2 | 1.88 % | 0 |
| `item/footer-outline` | dark | 19.6 | 4.45 % | 4138 |
| `item/footer-outline` | light | 18.2 | 4.38 % | 4142 |
| `item/group` | dark | 11.5 | 1.29 % | 0 |
| `item/group` | light | 11.1 | 1.26 % | 0 |
| `item/group-muted` | dark | 27.1 | 4.10 % | 3727 |
| `item/group-muted` | light | 27.9 | 4.07 % | 3614 |
| `item/group-outline` | dark | 12.8 | 2.81 % | 14619 |
| `item/group-outline` | light | 12.7 | 2.78 % | 14643 |
| `item/header-default` | dark | 11.8 | 2.26 % | 0 |
| `item/header-default` | light | 11.1 | 2.19 % | 0 |
| `item/header-footer-default` | dark | 13.6 | 2.65 % | 0 |
| `item/header-footer-default` | light | 12.8 | 2.58 % | 0 |
| `item/header-footer-muted` | dark | 17.8 | 3.78 % | 0 |
| `item/header-footer-muted` | light | 17.6 | 3.78 % | 0 |
| `item/header-footer-outline` | dark | 12.1 | 2.65 % | 2092 |
| `item/header-footer-outline` | light | 11.4 | 2.59 % | 2100 |
| `item/header-muted` | dark | 10.3 | 2.07 % | 0 |
| `item/header-muted` | light | 10.3 | 2.07 % | 0 |
| `item/header-outline` | dark | 16.9 | 3.47 % | 4138 |
| `item/header-outline` | light | 15.8 | 3.43 % | 4142 |
| `item/image` | dark | 11.4 | 2.08 % | 153 |
| `item/image` | light | 10.9 | 2.04 % | 196 |
| `item/image-action` | dark | 15.7 | 2.88 % | 16 |
| `item/image-action` | light | 15.8 | 2.85 % | 116 |
| `item/image-muted` | dark | 10.3 | 1.98 % | 47 |
| `item/image-muted` | light | 10.3 | 2.00 % | 102 |
| `item/image-outline` | dark | 11.5 | 2.69 % | 2245 |
| `item/image-outline` | light | 11.0 | 2.64 % | 2296 |
| `item/image-outline-sm` | dark | 16.4 | 3.90 % | 4265 |
| `item/image-outline-sm` | light | 15.6 | 3.87 % | 4308 |
| `item/image-outline-xs` | dark | 16.4 | 1.10 % | 151 |
| `item/image-outline-xs` | light | 16.8 | 1.12 % | 196 |
| `item/muted-actions` | dark | 16.2 | 3.29 % | 0 |
| `item/muted-actions` | light | 17.3 | 3.27 % | 0 |
| `item/muted-all` | dark | 16.5 | 2.58 % | 0 |
| `item/muted-all` | light | 17.1 | 2.59 % | 0 |
| `item/muted-button` | dark | 12.3 | 0.81 % | 0 |
| `item/muted-button` | light | 13.1 | 0.79 % | 0 |
| `item/muted-description` | dark | 15.5 | 2.86 % | 0 |
| `item/muted-description` | light | 15.3 | 2.85 % | 0 |
| `item/muted-link` | dark | 10.7 | 2.20 % | 0 |
| `item/muted-link` | light | 10.7 | 2.20 % | 0 |
| `item/muted-link-focus` | dark | 11.7 | 3.22 % | 3526 |
| `item/muted-link-focus` | light | 11.7 | 3.22 % | 3506 |
| `item/muted-link-hover` | dark | 9.8 | 2.46 % | 1074 |
| `item/muted-link-hover` | light | 10.4 | 2.19 % | 0 |
| `item/muted-media` | dark | 8.0 | 0.34 % | 0 |
| `item/muted-media` | light | 8.5 | 0.34 % | 0 |
| `item/muted-sm-actions` | dark | 16.2 | 3.29 % | 0 |
| `item/muted-sm-actions` | light | 17.3 | 3.27 % | 0 |
| `item/muted-sm-all` | dark | 16.5 | 2.58 % | 0 |
| `item/muted-sm-all` | light | 17.1 | 2.59 % | 0 |
| `item/muted-sm-button` | dark | 12.3 | 0.81 % | 0 |
| `item/muted-sm-button` | light | 13.1 | 0.80 % | 0 |
| `item/muted-sm-description` | dark | 15.5 | 2.86 % | 0 |
| `item/muted-sm-description` | light | 15.3 | 2.85 % | 0 |
| `item/muted-sm-media` | dark | 8.0 | 0.34 % | 0 |
| `item/muted-sm-media` | light | 8.5 | 0.34 % | 0 |
| `item/muted-sm-title` | dark | 3.0 | 0.13 % | 0 |
| `item/muted-sm-title` | light | 3.1 | 0.13 % | 0 |
| `item/muted-title` | dark | 3.0 | 0.13 % | 0 |
| `item/muted-title` | light | 3.1 | 0.13 % | 0 |
| `item/muted-xs-actions` | dark | 9.9 | 1.01 % | 0 |
| `item/muted-xs-actions` | light | 10.5 | 1.00 % | 0 |
| `item/muted-xs-all` | dark | 11.5 | 1.10 % | 0 |
| `item/muted-xs-all` | light | 12.2 | 1.11 % | 0 |
| `item/muted-xs-button` | dark | 12.3 | 0.81 % | 0 |
| `item/muted-xs-button` | light | 13.1 | 0.80 % | 0 |
| `item/muted-xs-description` | dark | 4.0 | 0.30 % | 0 |
| `item/muted-xs-description` | light | 4.1 | 0.31 % | 0 |
| `item/muted-xs-media` | dark | 8.0 | 0.34 % | 0 |
| `item/muted-xs-media` | light | 8.5 | 0.34 % | 0 |
| `item/muted-xs-title` | dark | 3.0 | 0.13 % | 0 |
| `item/muted-xs-title` | light | 3.1 | 0.13 % | 0 |
| `item/outline-actions` | dark | 17.4 | 3.99 % | 2094 |
| `item/outline-actions` | light | 17.7 | 3.90 % | 2100 |
| `item/outline-all` | dark | 17.9 | 3.11 % | 2091 |
| `item/outline-all` | light | 17.7 | 3.06 % | 2099 |
| `item/outline-button` | dark | 13.0 | 0.83 % | 48 |
| `item/outline-button` | light | 13.3 | 0.80 % | 48 |
| `item/outline-description` | dark | 17.2 | 4.14 % | 4138 |
| `item/outline-description` | light | 16.1 | 4.08 % | 4142 |
| `item/outline-link` | dark | 11.8 | 2.88 % | 2094 |
| `item/outline-link` | light | 11.2 | 2.83 % | 2102 |
| `item/outline-link-focus` | dark | 12.8 | 3.30 % | 3536 |
| `item/outline-link-focus` | light | 12.0 | 3.23 % | 3506 |
| `item/outline-link-hover` | dark | 10.0 | 2.49 % | 1184 |
| `item/outline-link-hover` | light | 10.4 | 2.49 % | 1058 |
| `item/outline-media` | dark | 8.6 | 0.95 % | 2095 |
| `item/outline-media` | light | 8.8 | 0.95 % | 2101 |
| `item/outline-sm-actions` | dark | 17.4 | 3.99 % | 2094 |
| `item/outline-sm-actions` | light | 17.7 | 3.90 % | 2100 |
| `item/outline-sm-all` | dark | 17.9 | 3.11 % | 2091 |
| `item/outline-sm-all` | light | 17.7 | 3.06 % | 2099 |
| `item/outline-sm-button` | dark | 13.1 | 0.83 % | 48 |
| `item/outline-sm-button` | light | 13.3 | 0.82 % | 48 |
| `item/outline-sm-description` | dark | 17.2 | 4.14 % | 4138 |
| `item/outline-sm-description` | light | 16.1 | 4.08 % | 4142 |
| `item/outline-sm-media` | dark | 8.6 | 0.95 % | 2095 |
| `item/outline-sm-media` | light | 8.8 | 0.95 % | 2101 |
| `item/outline-sm-title` | dark | 3.4 | 0.74 % | 2094 |
| `item/outline-sm-title` | light | 3.5 | 0.74 % | 2100 |
| `item/outline-title` | dark | 3.4 | 0.74 % | 2094 |
| `item/outline-title` | light | 3.5 | 0.74 % | 2100 |
| `item/outline-xs-actions` | dark | 10.4 | 1.03 % | 48 |
| `item/outline-xs-actions` | light | 10.8 | 1.02 % | 48 |
| `item/outline-xs-all` | dark | 12.2 | 1.12 % | 51 |
| `item/outline-xs-all` | light | 12.5 | 1.12 % | 51 |
| `item/outline-xs-button` | dark | 13.1 | 0.83 % | 48 |
| `item/outline-xs-button` | light | 13.3 | 0.82 % | 48 |
| `item/outline-xs-description` | dark | 4.9 | 1.50 % | 4138 |
| `item/outline-xs-description` | light | 5.0 | 1.51 % | 4142 |
| `item/outline-xs-media` | dark | 8.6 | 0.95 % | 2097 |
| `item/outline-xs-media` | light | 8.8 | 0.95 % | 2103 |
| `item/outline-xs-title` | dark | 3.4 | 0.74 % | 2094 |
| `item/outline-xs-title` | light | 3.5 | 0.74 % | 2100 |
| `item/separator` | dark | 9.6 | 2.15 % | 18780 |
| `item/separator` | light | 9.4 | 2.13 % | 18811 |
| `aspect-ratio/16x9` | dark | 0.2 | 0.01 % | 0 |
| `aspect-ratio/16x9` | light | 0.4 | 0.01 % | 0 |
| `aspect-ratio/1x1` | dark | 0.2 | 0.00 % | 0 |
| `aspect-ratio/1x1` | light | 0.3 | 0.01 % | 0 |
| `aspect-ratio/21x9` | dark | 1.2 | 0.13 % | 0 |
| `aspect-ratio/21x9` | light | 2.2 | 0.24 % | 0 |
| `aspect-ratio/9x16` | dark | 0.2 | 0.00 % | 0 |
| `aspect-ratio/9x16` | light | 0.3 | 0.00 % | 0 |
| `progress/file-list` | dark | 34.6 | 4.06 % | 478 |
| `progress/file-list` | light | 35.0 | 4.04 % | 402 |
| `progress/value-0` | dark | 0.0 | 0.00 % | 0 |
| `progress/value-0` | light | 0.0 | 0.00 % | 0 |
| `progress/value-100` | dark | 0.1 | 0.00 % | 0 |
| `progress/value-100` | light | 0.1 | 0.00 % | 0 |
| `progress/value-25` | dark | 0.1 | 0.00 % | 0 |
| `progress/value-25` | light | 0.1 | 0.00 % | 0 |
| `progress/value-50` | dark | 0.1 | 0.00 % | 0 |
| `progress/value-50` | light | 0.1 | 0.00 % | 0 |
| `progress/value-75` | dark | 0.1 | 0.00 % | 0 |
| `progress/value-75` | light | 0.1 | 0.00 % | 0 |
| `progress/values` | dark | 0.1 | 0.00 % | 0 |
| `progress/values` | light | 0.1 | 0.00 % | 0 |

## The documentation pages' examples

Each surfaces page's previews (`/docs/components/radix/<slug>`) are the main reference, as the Button page's are
([`w0.md`](w0.md)): every example a page shows, written once in `packages/shadcn_examples/src/surfaces.pion` tag for
tag as `apps/v4/examples/radix/<name>.tsx` writes it, drawn on the preview's stage (638 pt wide, the stage's height)
beside the page's stage as the browser draws it (`docs-<name>` cases), in the site's own theme
(`shadcn_examples::docs_tokens`). `parity_report.py` compares them with the gallery's cells: the wave is every case
`scripts/cases/surfaces.mjs` defines and every example its pages draw (`docs.order` less `docs.skip`). Not drawn, each
said on its page where it stands: the right-to-left examples (no right-to-left layout yet) and `spinner-custom` (a
spinner drawn by another icon, a class name).

| Case | RMSE light | RMSE dark | Changed > 16 (light) |
| --- | ---: | ---: | ---: |
| `alert/docs-alert-demo` | 4.8 | 4.4 | 0.59 % |
| `alert/docs-alert-basic` | 4.0 | 3.7 | 0.38 % |
| `alert/docs-alert-destructive` | 3.5 | 2.6 | 0.37 % |
| `alert/docs-alert-action` | 3.6 | 3.2 | 0.26 % |
| `alert/docs-alert-colors` | 8.7 | 8.9 | 1.28 % |
| `badge/docs-badge-demo` | 2.3 | 2.0 | 0.14 % |
| `badge/docs-badge-variants` | 7.5 | 6.6 | 0.41 % |
| `badge/docs-badge-icon` | 3.8 | 3.6 | 0.11 % |
| `badge/docs-badge-spinner` | 2.9 | 2.5 | 0.11 % |
| `badge/docs-badge-link` | 2.8 | 2.4 | 0.04 % |
| `badge/docs-badge-colors` | 35.3 | 27.8 | 2.27 % |
| `avatar/docs-avatar-demo` | 8.9 | 5.7 | 1.21 % |
| `avatar/docs-avatar-basic` | 4.3 | 3.2 | 0.43 % |
| `avatar/docs-avatar-badge` | 3.8 | 4.4 | 0.25 % |
| `avatar/docs-avatar-badge-icon` | 3.0 | 2.6 | 0.30 % |
| `avatar/docs-avatar-group` | 6.8 | 4.1 | 0.74 % |
| `avatar/docs-avatar-group-count` | 6.4 | 4.2 | 0.74 % |
| `avatar/docs-avatar-group-count-icon` | 6.4 | 4.1 | 0.73 % |
| `avatar/docs-avatar-size` | 7.9 | 6.8 | 1.37 % |
| `avatar/docs-avatar-dropdown` | 3.2 | 2.3 | 0.22 % |
| `separator/docs-separator-demo` | 11.9 | 11.4 | 1.20 % |
| `separator/docs-separator-vertical` | 5.0 | 4.7 | 0.17 % |
| `separator/docs-separator-menu` | 7.0 | 7.0 | 0.54 % |
| `separator/docs-separator-list` | 5.9 | 5.7 | 0.58 % |
| `skeleton/docs-skeleton-demo` | 0.7 | 0.1 | 0.00 % |
| `skeleton/docs-skeleton-avatar` | 0.4 | 1.2 | 0.00 % |
| `skeleton/docs-skeleton-card` | 1.0 | 1.8 | 0.01 % |
| `skeleton/docs-skeleton-text` | 0.4 | 1.4 | 0.00 % |
| `skeleton/docs-skeleton-form` | 1.0 | 1.4 | 0.00 % |
| `skeleton/docs-skeleton-table` | 0.7 | 2.1 | 0.00 % |
| `spinner/docs-spinner-demo` | 5.9 | 5.2 | 0.20 % |
| `spinner/docs-spinner-size` | 7.2 | 7.1 | 0.17 % |
| `spinner/docs-spinner-button` | 1.8 | 2.2 | 0.12 % |
| `spinner/docs-spinner-badge` | 7.8 | 7.0 | 0.37 % |
| `spinner/docs-spinner-input-group` | 2.9 | 3.3 | 0.32 % |
| `spinner/docs-spinner-empty` | 8.4 | 8.0 | 0.68 % |
| `kbd/docs-kbd-demo` | 4.4 | 4.4 | 0.17 % |
| `kbd/docs-kbd-group` | 7.3 | 7.8 | 0.52 % |
| `kbd/docs-kbd-button` | 3.8 | 3.5 | 0.16 % |
| `kbd/docs-kbd-tooltip` | 1.9 | 1.7 | 0.06 % |
| `kbd/docs-kbd-input-group` | 3.6 | 3.8 | 0.37 % |
| `empty/docs-empty-demo` | 14.5 | 14.6 | 1.48 % |
| `empty/docs-empty-outline` | 6.4 | 6.1 | 1.17 % |
| `empty/docs-empty-background` | 21.6 | 22.0 | 1.79 % |
| `empty/docs-empty-avatar` | 32.6 | 28.9 | 3.44 % |
| `empty/docs-empty-avatar-group` | 39.5 | 32.7 | 4.24 % |
| `empty/docs-empty-input-group` | 10.5 | 11.0 | 1.20 % |
| `item/docs-item-demo` | 7.0 | 6.6 | 0.46 % |
| `item/docs-item-variant` | 8.7 | 8.6 | 1.00 % |
| `item/docs-item-size` | 8.2 | 8.0 | 1.14 % |
| `item/docs-item-icon` | 6.9 | 6.8 | 0.71 % |
| `item/docs-item-avatar` | 30.9 | 25.3 | 4.12 % |
| `item/docs-item-image` | 18.2 | 18.4 | 4.70 % |
| `item/docs-item-group` | 32.1 | 27.4 | 4.48 % |
| `item/docs-item-header` | 104.7 | 24.2 | 26.82 % |
| `item/docs-item-link` | 9.1 | 8.9 | 0.96 % |
| `item/docs-item-dropdown` | 7.2 | 6.5 | 0.23 % |
| `aspect-ratio/docs-aspect-ratio-demo` | 51.8 | 90.4 | 45.14 % |
| `aspect-ratio/docs-aspect-ratio-square` | 36.1 | 61.1 | 20.06 % |
| `aspect-ratio/docs-aspect-ratio-portrait` | 33.3 | 58.0 | 18.59 % |
| `progress/docs-progress-demo` | 13.9 | 11.8 | 0.30 % |
| `progress/docs-progress-label` | 23.1 | 20.8 | 0.99 % |
| `progress/docs-progress-controlled` | 9.5 | 8.2 | 0.15 % |
| `typography/docs-typography-demo` | 41.7 | 39.8 | 4.79 % |
| `typography/docs-typography-h1` | 46.7 | 44.6 | 4.04 % |
| `typography/docs-typography-h2` | 12.1 | 11.5 | 0.74 % |
| `typography/docs-typography-h3` | 5.1 | 4.9 | 0.15 % |
| `typography/docs-typography-h4` | 6.5 | 6.2 | 0.31 % |
| `typography/docs-typography-p` | 31.4 | 30.0 | 2.28 % |
| `typography/docs-typography-blockquote` | 31.9 | 30.4 | 2.35 % |
| `typography/docs-typography-table` | 34.0 | 33.6 | 3.96 % |
| `typography/docs-typography-list` | 32.7 | 31.1 | 2.33 % |
| `typography/docs-typography-inline-code` | 0.7 | 0.9 | 0.02 % |
| `typography/docs-typography-lead` | 4.1 | 4.5 | 0.48 % |
| `typography/docs-typography-large` | 3.4 | 3.2 | 0.12 % |
| `typography/docs-typography-small` | 1.2 | 1.2 | 0.04 % |
| `typography/docs-typography-muted` | 1.1 | 1.2 | 0.06 % |

Fixed by these cells: a `Spinner` in a `Badge` was 16 pt, its own `size-4`; the badge's `[&>svg]:size-3!` wins over it
(an `!` rule on direct children, where a button's `[&_svg:not([class*='size-'])]:size-4` passes it by), so a direct child
spinner in a badge is 12 pt now (even when given an explicit `size`, while a nested spinner keeps its own size): the
spinner asks, as it is made, whether its parent is a badge (`child_of_slot(parent, slot_badge)`), pinned by
`spinner_in_a_button_takes_its_ink_and_tightens_its_padding` and `spinner_size_in_badge_is_direct_child_only` (red with
the badge's slot taken out). `badge-spinner` and `spinner-badge` were 6-19 px wider each.

Differences kept, all of them an example's own class names (`className`) on components that do not take `cls` yet
(`Alert`, `Span`, `Button`, and `Skeleton` examples now apply their `cls`): the example is drawn as the components draw
it (AGENTS.md, section 4) until those components take `cls`.

| What | Cells | Measured | The class |
| --- | --- | --- | --- |
| Custom colours | `badge-colors`, `avatar-demo` (the badge's green) | `INK COLOUR` 123-255 of 255; the grounds blue, green, sky, purple, red here neutral | `bg-blue-50 text-blue-700 ...`, `bg-green-600` on `Badge` / `AvatarBadge`. Report alarms kept: `INK COLOUR light badge/docs-badge-colors`, `INK COLOUR dark badge/docs-badge-colors`. |
| Pictures in grey | every avatar, item and aspect-ratio picture (`avatar-*`, `empty-avatar*`, `item-avatar`, `item-group`, `item-image`, `aspect-ratio-demo`, `aspect-ratio-square`, `aspect-ratio-portrait`) | RMSE up to 9 on avatars/items, 33-90 on aspect-ratio (full-colour gradient filling its ratio box vs greyscale / `dark:brightness-20`) | `grayscale` (`dark:brightness-20 rounded-lg` on aspect-ratio) on `Avatar` / `AvatarImage` / `AvatarGroup` / `img`. |
| Sizes and widths | `empty-avatar` and `empty-avatar-group` (`size-12` avatars, here `size-8`: RMSE 33-40), `item-avatar` (`size-10` avatar, `-space-x-2` group), `progress-label` (`max-w-sm` field and the value's `ml-auto`: here the stage's width, the value beside its label, `INK` 0.00), `empty-background` (`bg-muted/30` ground, `max-w-xs` description: one line here, `INK` 0.39-0.47), `empty-input-group` (`sm:w-3/4` input group, here the content's width: `INK` 0.00 as its words sit elsewhere), `item-group` (`max-w-sm` group, here the stage's width: `INK` 0.00 likewise), `item-header` (`grid grid-cols-3` and `aspect-square w-full` pictures: a row of 128×128 pictures here, `INK` 0.00 and `INK COLOUR` 83-217 where the shifted pictures cross the reference's word boxes) | as said | The example's own layout classes on a component. Report alarms kept: `INK light empty/docs-empty-background`, `INK dark empty/docs-empty-background`, `INK COLOUR dark empty/docs-empty-background`, `INK light empty/docs-empty-input-group`, `INK dark empty/docs-empty-input-group`, `INK light item/docs-item-group`, `INK dark item/docs-item-group`, `INK light item/docs-item-header`, `INK dark item/docs-item-header`, `INK COLOUR light item/docs-item-header`, `INK COLOUR dark item/docs-item-header`, `INK light progress/docs-progress-label`, `INK dark progress/docs-progress-label`. |
| Addresses | `item-group` | `example.com` addresses against upstream's `vercel.com` ones (each of three) | The repository holds no real address (`check_hygiene.py`): the example's are written on `example.com`. |
| Spinners' angle | `spinner-*`, `badge-spinner` | the arc's start | Each spinner turns; the two pictures are taken at different moments (as `button-spinner`). |
| Balanced lines | `empty-demo`, `empty-outline` | "…yet. / Get started…" against "…yet. Get / started…" | Invar's balance, above. |
| Typography table borders & zebra | `typography-table`, `typography-demo` (all 28 Typography cells captured at 638 × 288 pt / 1914 × 864 px 3x from `ui.shadcn.com/view/new-york-v4/<name>`, with `typography-demo` at natural `h-auto` height matching `[&_.preview]:h-auto!` and `apps/v4/examples/radix/*.tsx`) | `INK` 0.08–0.20, `INK COLOUR` 48–131 of 255 | Both examples use `shadcn::Table` (horizontal row dividers, no per-cell vertical `border` or `even:bg-muted` zebra ground) instead of raw HTML `<table>`. Report alarms kept: `INK light typography/docs-typography-table`, `INK COLOUR light typography/docs-typography-table`, `INK dark typography/docs-typography-table`, `INK COLOUR dark typography/docs-typography-table`, `INK light typography/docs-typography-demo`, `INK COLOUR light typography/docs-typography-demo`, `INK dark typography/docs-typography-demo`, `INK COLOUR dark typography/docs-typography-demo`. |
