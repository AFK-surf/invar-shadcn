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
  `fonts`, web lines), each twin's top left at the reference's `controlAt`.
- **Compare.** `python3 scripts/parity_report.py --wave surfaces --cand <dir>`; the people's sheets with `--overview`
  (`surfaces-overview-<slug>-<theme>.png`, the reference above Invar, at most 5000 px wide).

374 cells (372 compared as the component; the alert list's 2 apart, below): Alert 14, Badge 40, Avatar 16, Separator 4, Skeleton 5, Spinner 4, Kbd 7, Empty 4, Item 82, AspectRatio 4,
Progress 7, each light and dark.

## Results

| Component | Cells | Median RMSE | Cells with any change outside words and icons | Largest such change |
| --- | ---: | ---: | ---: | --- |
| Alert | 26 (+2, below) | 7.0 | 26 (all ≤ 80 px: glyph edges at the words' boxes) | `title` dark, 80 px |
| Badge | 80 | 6.8 | 38 | `default-link-focus` dark, 1 438 px: the browser's own focus outline, below |
| Avatar | 32 | 2.1 | 16 | `in-empty` light, 7 160 px: the empty state's description wraps alike, set 1 px apart |
| Separator | 8 | 19.6 | 8 | `in-list` light, 8 448 px: the cell 2 px off, from the comparison tool, below (not counted as matched) |
| Skeleton | 10 | 0.1 | 0 | none |
| Spinner | 6 (+2, below) | 4.6 | 0 | none (the `empty` cells set apart: its description breaks elsewhere, below) |
| Kbd | 14 | 4.0 | 2 | `samp` dark, 308 px: `<samp>`'s monospace, below |
| Empty | 2 (+6, below) | 7.6 | 2 | `muted` dark, 2 604 px: the link's colour (the example's class), below; `basic`, `in-card` and `icon` set apart: their descriptions break elsewhere, below |
| Item | 164 | 11.5 | 72 | `separator` light, 18 811 px: the words set 1 px lower down four items (W0's) |
| AspectRatio | 8 | 0.3 | 0 | none |
| Progress | 14 | 38.5 | 2 | the bars 2 px off, from the comparison tool, below (not counted as matched) |

Measured on `main` @ `61d2682` (the cells drawn on the commit before it, `066aff1`, whose drawing of this category is
the same).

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
  Invar (listed below as an `invar` gap); the words now sit in a box of their own beside the underline.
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

## Differences kept

| What | Measured | Why it stays |
| --- | --- | --- |
| Words sit lower | 1 device pixel in a `text-sm` line, as W0 measured | Invar centres glyphs on whole device pixels (W0). |
| Balanced lines break elsewhere (set apart: an Invar gap, not kept as matched) | `empty/basic`, `empty/in-card`, `spinner/empty` (plain words, `balance`): Chrome breaks "You haven't created any projects yet. / Get started by creating your first project.", Invar "…yet. Get / started…". Geist's advances at 14 pt make the two breaks' widest lines 259.22 pt and 259.57 pt, 0.35 pt apart; Invar's balance (`ui/src/layout.pion` `balanced`, 61-85) halves the width's range and stops once it is under 0.5 (line 81), then lays out at the range's top, which can be up to that much wider than the narrowest width: there "Get" still fits on the first line. The `muted` cell's two breaks are 23 pt apart, so it comes out as Chrome's. `empty/icon` holds a link (words in pieces) and is not balanced at all: "…Get started by creating / your first post." against Chrome's "…yet. Get / started by creating your first post." (`INK` 0.57) | Both balance (`WordsLook.balance`); Chrome evens the lines' lengths, Invar narrows to the least width that keeps the line count: an `invar` choice of algorithm (listed). |
| Line clamps cut a word | `ItemDescription`'s `line-clamp-2`: Chrome ends "…improved user…", Invar "…improved user expe…" (+17 pt of ink in `header-footer-default`) | Chrome puts the ellipsis after the last whole word; Invar cuts at a character (`invar` gap, listed). |
| A group's gap shrinks for a small button | `group-muted`: Chrome's items are 10 pt apart, Invar's 16 pt (the group 35 px taller) | shadcn's `has-data-[size=sm]:gap-2.5` matches the small Buttons inside the items (`data-size="sm"`), not only small items; `ItemGroup` follows its items' sizes as the class means. Proposed: kept. |
| The focus outline of a link | link badges focused: Chrome adds a 1 pt band of the page's ground inside the 3 pt ring (white light, near-black dark) | The browser's own `outline: auto` on an `<a>` (the badge's classes do not reset it); not shadcn's style, and Invar draws no browser outline. |
| The destructive alert's list | `alert/destructive-list` (2 cells): the example's own `<p>` and `<ul class="list-inside list-disc">` inside the description, not a part of Alert; the twin writes each item as "•  " and its words: Chrome's disc is larger and its words start about 9 pt further in | An approximation of the example's content, not the component: these two cells are left out of the Alert row's figures above (with them: median RMSE 7.3). |
| Classes the examples add | the empty states' "Learn more" link is `text-muted-foreground` there (`INK COLOUR` 68-92 of 255); the file list's item is `px-0` with a `w-32` bar and a `w-16` time (drawn by the twin with plain rows); the badges' custom colours are not compared | An example's own `className`, not the component's; the library has no class names. |
| `<samp>` in a key | `kbd/samp`: Chrome sets "File" in the system monospace, 26-27 px narrower here | The element's own UA style, not the key's. |
| Arrows in keys | `kbd/arrows`: ↑ ↓ ← → are not in Geist; Chrome's fallback face and Core Text's differ, the row 3 px narrower | A fallback face per system. |
| Key widths | `kbd/basic`: the three keys together 3 px (1 pt) wider; each within 1 px of its own words | "⌘K" and "Ctrl + B" hold a symbol and spaces set by the fallback face (as above). |
| Where Progress and Separator sit (not kept: waiting on the tool) | the reference's `controlAt` and its picture disagree: `progress/value-50` says y 9.83 pt (29.5 device px), its bar is drawn from row 31; the twin, placed at `controlAt` on whole device pixels, sits 2 px higher (Separator likewise, 1-2 px) | The comparison tool's (`capture_ref.mjs`'s cell origin and `controlAt`), not the components': their sizes match (bar 12 px, line 3 px). Measured again once the tool is fixed. |
| Fractional boxes | items 87.25 pt tall: Chrome paints the edges on whole device pixels, Invar antialiases them across one more row | Chrome snaps a box's painted edges to device pixels; Invar draws them where they are. Within 1 device pixel. |
| The avatar's hairline | `after:border` with `mix-blend-darken` (`lighten` dark): Invar draws the border colour over the picture | Invar has no blend modes; on the fallbacks the two are the same; on pictures they differ only in the hairline's own pixels at the circle's edge (avatar cells: median RMSE 2.1). |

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
| `badge/default-icon-start` | dark | 8.0 | 1.20 % | 112 |
| `badge/default-icon-start` | light | 8.8 | 1.25 % | 128 |
| `badge/default-link` | dark | 4.8 | 0.38 % | 86 |
| `badge/default-link` | light | 5.3 | 0.39 % | 88 |
| `badge/default-link-focus` | dark | 8.3 | 2.73 % | 1438 |
| `badge/default-link-focus` | light | 8.5 | 2.71 % | 1430 |
| `badge/default-link-hover` | dark | 3.8 | 0.34 % | 80 |
| `badge/default-link-hover` | light | 4.2 | 0.35 % | 84 |
| `badge/default-spinner` | dark | 7.5 | 1.14 % | 112 |
| `badge/default-spinner` | light | 8.2 | 1.19 % | 128 |
| `badge/destructive` | dark | 3.3 | 1.28 % | 180 |
| `badge/destructive` | light | 4.4 | 1.12 % | 86 |
| `badge/destructive-icon-end` | dark | 4.7 | 1.48 % | 188 |
| `badge/destructive-icon-end` | light | 6.6 | 1.33 % | 86 |
| `badge/destructive-icon-start` | dark | 5.9 | 1.83 % | 186 |
| `badge/destructive-icon-start` | light | 8.3 | 1.67 % | 80 |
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
| `badge/ghost-icon-start` | dark | 11.2 | 0.93 % | 0 |
| `badge/ghost-icon-start` | light | 11.4 | 0.94 % | 0 |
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
| `badge/link-icon-start` | dark | 6.8 | 0.73 % | 0 |
| `badge/link-icon-start` | light | 7.1 | 0.73 % | 0 |
| `badge/link-link` | dark | 8.5 | 0.72 % | 0 |
| `badge/link-link` | light | 9.0 | 0.73 % | 0 |
| `badge/link-link-hover` | dark | 17.6 | 1.23 % | 0 |
| `badge/link-link-hover` | light | 18.7 | 1.23 % | 0 |
| `badge/link-spinner` | dark | 6.1 | 0.67 % | 0 |
| `badge/link-spinner` | light | 6.4 | 0.68 % | 0 |
| `badge/long-text` | dark | 9.2 | 1.56 % | 0 |
| `badge/long-text` | light | 9.7 | 1.59 % | 0 |
| `badge/outline` | dark | 4.2 | 0.64 % | 130 |
| `badge/outline` | light | 4.3 | 0.66 % | 140 |
| `badge/outline-icon-end` | dark | 7.5 | 0.84 % | 128 |
| `badge/outline-icon-end` | light | 7.7 | 0.87 % | 145 |
| `badge/outline-icon-start` | dark | 10.6 | 1.21 % | 128 |
| `badge/outline-icon-start` | light | 10.9 | 1.24 % | 145 |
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
| `badge/secondary-icon-start` | dark | 6.5 | 1.26 % | 34 |
| `badge/secondary-icon-start` | light | 6.8 | 1.21 % | 0 |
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
| `separator/horizontal` | dark | 19.3 | 3.41 % | 2112 |
| `separator/horizontal` | light | 19.5 | 3.39 % | 2112 |
| `separator/in-list` | dark | 14.6 | 2.67 % | 8448 |
| `separator/in-list` | light | 14.5 | 2.66 % | 8448 |
| `separator/vertical` | dark | 19.7 | 1.50 % | 138 |
| `separator/vertical` | light | 20.1 | 1.50 % | 138 |
| `separator/vertical-menu` | dark | 23.4 | 3.57 % | 354 |
| `separator/vertical-menu` | light | 23.0 | 3.54 % | 354 |
| `skeleton/avatar` | dark | 0.1 | 0.00 % | 0 |
| `skeleton/avatar` | light | 0.0 | 0.00 % | 0 |
| `skeleton/card` | dark | 0.3 | 0.01 % | 0 |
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
| `spinner/empty` | dark | 13.6 | 1.30 % | 142 |
| `spinner/empty` | light | 13.2 | 1.28 % | 0 |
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
| `empty/basic` | dark | 14.4 | 1.48 % | 0 |
| `empty/basic` | light | 14.0 | 1.44 % | 0 |
| `empty/icon` | dark | 14.0 | 1.61 % | 9006 |
| `empty/icon` | light | 13.2 | 1.58 % | 8921 |
| `empty/in-card` | dark | 14.4 | 1.49 % | 44 |
| `empty/in-card` | light | 14.0 | 1.44 % | 0 |
| `empty/muted` | dark | 7.2 | 0.74 % | 2604 |
| `empty/muted` | light | 8.0 | 0.64 % | 0 |
| `item/default-actions` | dark | 13.2 | 2.07 % | 0 |
| `item/default-actions` | light | 13.5 | 1.98 % | 0 |
| `item/default-all` | dark | 17.5 | 2.36 % | 0 |
| `item/default-all` | light | 17.6 | 2.31 % | 0 |
| `item/default-button` | dark | 10.4 | 0.98 % | 0 |
| `item/default-button` | light | 10.7 | 0.96 % | 0 |
| `item/default-description` | dark | 14.9 | 2.61 % | 0 |
| `item/default-description` | light | 14.4 | 2.54 % | 0 |
| `item/default-link` | dark | 14.8 | 1.97 % | 0 |
| `item/default-link` | light | 15.0 | 1.92 % | 0 |
| `item/default-link-focus` | dark | 16.5 | 3.59 % | 5592 |
| `item/default-link-focus` | light | 16.4 | 3.53 % | 5560 |
| `item/default-link-hover` | dark | 13.1 | 2.17 % | 1087 |
| `item/default-link-hover` | light | 14.3 | 1.89 % | 0 |
| `item/default-media` | dark | 9.6 | 0.55 % | 0 |
| `item/default-media` | light | 9.8 | 0.55 % | 0 |
| `item/default-sm-actions` | dark | 13.2 | 2.07 % | 0 |
| `item/default-sm-actions` | light | 13.5 | 1.98 % | 0 |
| `item/default-sm-all` | dark | 17.5 | 2.36 % | 0 |
| `item/default-sm-all` | light | 17.6 | 2.31 % | 0 |
| `item/default-sm-button` | dark | 10.3 | 0.96 % | 0 |
| `item/default-sm-button` | light | 10.6 | 0.95 % | 0 |
| `item/default-sm-description` | dark | 14.9 | 2.61 % | 0 |
| `item/default-sm-description` | light | 14.4 | 2.54 % | 0 |
| `item/default-sm-media` | dark | 9.6 | 0.55 % | 0 |
| `item/default-sm-media` | light | 9.8 | 0.55 % | 0 |
| `item/default-sm-title` | dark | 3.1 | 0.13 % | 0 |
| `item/default-sm-title` | light | 3.1 | 0.14 % | 0 |
| `item/default-title` | dark | 3.1 | 0.13 % | 0 |
| `item/default-title` | light | 3.1 | 0.14 % | 0 |
| `item/default-xs-actions` | dark | 10.4 | 1.02 % | 0 |
| `item/default-xs-actions` | light | 10.7 | 1.01 % | 0 |
| `item/default-xs-all` | dark | 12.2 | 1.10 % | 0 |
| `item/default-xs-all` | light | 12.5 | 1.11 % | 0 |
| `item/default-xs-button` | dark | 10.3 | 0.96 % | 0 |
| `item/default-xs-button` | light | 10.6 | 0.95 % | 0 |
| `item/default-xs-description` | dark | 9.9 | 0.67 % | 0 |
| `item/default-xs-description` | light | 10.1 | 0.68 % | 0 |
| `item/default-xs-media` | dark | 9.6 | 0.55 % | 0 |
| `item/default-xs-media` | light | 9.8 | 0.55 % | 0 |
| `item/default-xs-title` | dark | 3.1 | 0.13 % | 0 |
| `item/default-xs-title` | light | 3.1 | 0.14 % | 0 |
| `item/footer-default` | dark | 12.8 | 2.52 % | 0 |
| `item/footer-default` | light | 12.0 | 2.46 % | 0 |
| `item/footer-muted` | dark | 8.7 | 1.18 % | 0 |
| `item/footer-muted` | light | 9.0 | 1.18 % | 0 |
| `item/footer-outline` | dark | 15.7 | 3.80 % | 4072 |
| `item/footer-outline` | light | 15.1 | 3.73 % | 4076 |
| `item/group` | dark | 7.5 | 0.78 % | 0 |
| `item/group` | light | 7.3 | 0.75 % | 0 |
| `item/group-muted` | dark | 27.1 | 4.10 % | 3727 |
| `item/group-muted` | light | 27.9 | 4.07 % | 3614 |
| `item/group-outline` | dark | 9.1 | 1.49 % | 6318 |
| `item/group-outline` | light | 9.1 | 1.46 % | 6334 |
| `item/header-default` | dark | 11.8 | 2.26 % | 0 |
| `item/header-default` | light | 11.1 | 2.19 % | 0 |
| `item/header-footer-default` | dark | 12.7 | 1.79 % | 0 |
| `item/header-footer-default` | light | 12.6 | 1.73 % | 0 |
| `item/header-footer-muted` | dark | 15.2 | 3.22 % | 0 |
| `item/header-footer-muted` | light | 15.4 | 3.21 % | 0 |
| `item/header-footer-outline` | dark | 12.1 | 2.65 % | 2092 |
| `item/header-footer-outline` | light | 11.4 | 2.59 % | 2100 |
| `item/header-muted` | dark | 10.7 | 1.51 % | 0 |
| `item/header-muted` | light | 11.2 | 1.51 % | 0 |
| `item/header-outline` | dark | 15.0 | 3.17 % | 4072 |
| `item/header-outline` | light | 14.6 | 3.13 % | 4076 |
| `item/image` | dark | 11.8 | 1.59 % | 197 |
| `item/image` | light | 12.2 | 1.56 % | 236 |
| `item/image-action` | dark | 15.7 | 2.88 % | 16 |
| `item/image-action` | light | 15.8 | 2.85 % | 116 |
| `item/image-muted` | dark | 10.3 | 1.98 % | 47 |
| `item/image-muted` | light | 10.3 | 2.00 % | 102 |
| `item/image-outline` | dark | 12.0 | 2.21 % | 2315 |
| `item/image-outline` | light | 12.4 | 2.17 % | 2356 |
| `item/image-outline-sm` | dark | 15.2 | 3.69 % | 4240 |
| `item/image-outline-sm` | light | 15.0 | 3.64 % | 4280 |
| `item/image-outline-xs` | dark | 11.2 | 2.02 % | 4282 |
| `item/image-outline-xs` | light | 11.6 | 2.03 % | 4320 |
| `item/muted-actions` | dark | 12.4 | 1.98 % | 0 |
| `item/muted-actions` | light | 13.2 | 1.96 % | 0 |
| `item/muted-all` | dark | 16.4 | 2.29 % | 0 |
| `item/muted-all` | light | 17.2 | 2.29 % | 0 |
| `item/muted-button` | dark | 9.8 | 0.97 % | 0 |
| `item/muted-button` | light | 10.5 | 0.95 % | 0 |
| `item/muted-description` | dark | 13.8 | 2.52 % | 0 |
| `item/muted-description` | light | 14.0 | 2.51 % | 0 |
| `item/muted-link` | dark | 13.9 | 1.90 % | 0 |
| `item/muted-link` | light | 14.6 | 1.91 % | 0 |
| `item/muted-link-focus` | dark | 15.5 | 3.52 % | 5588 |
| `item/muted-link-focus` | light | 16.0 | 3.51 % | 5558 |
| `item/muted-link-hover` | dark | 13.1 | 2.17 % | 1086 |
| `item/muted-link-hover` | light | 14.3 | 1.89 % | 0 |
| `item/muted-media` | dark | 9.1 | 0.54 % | 0 |
| `item/muted-media` | light | 9.6 | 0.55 % | 0 |
| `item/muted-sm-actions` | dark | 12.4 | 1.98 % | 0 |
| `item/muted-sm-actions` | light | 13.2 | 1.96 % | 0 |
| `item/muted-sm-all` | dark | 16.4 | 2.29 % | 0 |
| `item/muted-sm-all` | light | 17.2 | 2.29 % | 0 |
| `item/muted-sm-button` | dark | 9.8 | 0.95 % | 0 |
| `item/muted-sm-button` | light | 10.4 | 0.94 % | 0 |
| `item/muted-sm-description` | dark | 13.8 | 2.52 % | 0 |
| `item/muted-sm-description` | light | 14.0 | 2.51 % | 0 |
| `item/muted-sm-media` | dark | 9.1 | 0.54 % | 0 |
| `item/muted-sm-media` | light | 9.6 | 0.55 % | 0 |
| `item/muted-sm-title` | dark | 3.0 | 0.13 % | 0 |
| `item/muted-sm-title` | light | 3.1 | 0.13 % | 0 |
| `item/muted-title` | dark | 3.0 | 0.13 % | 0 |
| `item/muted-title` | light | 3.1 | 0.13 % | 0 |
| `item/muted-xs-actions` | dark | 9.9 | 1.01 % | 0 |
| `item/muted-xs-actions` | light | 10.5 | 1.00 % | 0 |
| `item/muted-xs-all` | dark | 11.5 | 1.10 % | 0 |
| `item/muted-xs-all` | light | 12.2 | 1.11 % | 0 |
| `item/muted-xs-button` | dark | 9.8 | 0.95 % | 0 |
| `item/muted-xs-button` | light | 10.4 | 0.94 % | 0 |
| `item/muted-xs-description` | dark | 9.4 | 0.67 % | 0 |
| `item/muted-xs-description` | light | 9.9 | 0.67 % | 0 |
| `item/muted-xs-media` | dark | 9.1 | 0.54 % | 0 |
| `item/muted-xs-media` | light | 9.6 | 0.55 % | 0 |
| `item/muted-xs-title` | dark | 3.0 | 0.13 % | 0 |
| `item/muted-xs-title` | light | 3.1 | 0.13 % | 0 |
| `item/outline-actions` | dark | 13.4 | 2.68 % | 2118 |
| `item/outline-actions` | light | 13.7 | 2.59 % | 2120 |
| `item/outline-all` | dark | 17.6 | 2.81 % | 2042 |
| `item/outline-all` | light | 17.7 | 2.75 % | 2048 |
| `item/outline-button` | dark | 10.7 | 2.18 % | 4138 |
| `item/outline-button` | light | 11.1 | 2.15 % | 4140 |
| `item/outline-description` | dark | 15.1 | 3.79 % | 4072 |
| `item/outline-description` | light | 14.7 | 3.72 % | 4076 |
| `item/outline-link` | dark | 14.9 | 2.59 % | 2120 |
| `item/outline-link` | light | 15.1 | 2.54 % | 2122 |
| `item/outline-link-focus` | dark | 16.5 | 3.59 % | 5592 |
| `item/outline-link-focus` | light | 16.4 | 3.53 % | 5560 |
| `item/outline-link-hover` | dark | 13.3 | 2.50 % | 2209 |
| `item/outline-link-hover` | light | 14.4 | 2.20 % | 1070 |
| `item/outline-media` | dark | 9.8 | 1.16 % | 2119 |
| `item/outline-media` | light | 10.0 | 1.16 % | 2121 |
| `item/outline-sm-actions` | dark | 13.4 | 2.68 % | 2118 |
| `item/outline-sm-actions` | light | 13.7 | 2.59 % | 2120 |
| `item/outline-sm-all` | dark | 17.6 | 2.81 % | 2042 |
| `item/outline-sm-all` | light | 17.7 | 2.75 % | 2048 |
| `item/outline-sm-button` | dark | 10.6 | 2.16 % | 4138 |
| `item/outline-sm-button` | light | 11.0 | 2.15 % | 4140 |
| `item/outline-sm-description` | dark | 15.1 | 3.79 % | 4072 |
| `item/outline-sm-description` | light | 14.7 | 3.72 % | 4076 |
| `item/outline-sm-media` | dark | 9.8 | 1.16 % | 2119 |
| `item/outline-sm-media` | light | 10.0 | 1.16 % | 2121 |
| `item/outline-sm-title` | dark | 3.4 | 0.74 % | 2094 |
| `item/outline-sm-title` | light | 3.5 | 0.74 % | 2100 |
| `item/outline-title` | dark | 3.4 | 0.74 % | 2094 |
| `item/outline-title` | light | 3.5 | 0.74 % | 2100 |
| `item/outline-xs-actions` | dark | 10.4 | 1.03 % | 48 |
| `item/outline-xs-actions` | light | 10.8 | 1.02 % | 48 |
| `item/outline-xs-all` | dark | 12.2 | 1.12 % | 51 |
| `item/outline-xs-all` | light | 12.5 | 1.12 % | 51 |
| `item/outline-xs-button` | dark | 10.6 | 2.16 % | 4138 |
| `item/outline-xs-button` | light | 11.0 | 2.15 % | 4140 |
| `item/outline-xs-description` | dark | 10.3 | 1.85 % | 4072 |
| `item/outline-xs-description` | light | 10.5 | 1.85 % | 4076 |
| `item/outline-xs-media` | dark | 9.8 | 1.16 % | 2121 |
| `item/outline-xs-media` | light | 10.0 | 1.16 % | 2123 |
| `item/outline-xs-title` | dark | 3.4 | 0.74 % | 2094 |
| `item/outline-xs-title` | light | 3.5 | 0.74 % | 2100 |
| `item/separator` | dark | 9.6 | 2.15 % | 18779 |
| `item/separator` | light | 9.4 | 2.13 % | 18811 |
| `aspect-ratio/16x9` | dark | 0.2 | 0.01 % | 0 |
| `aspect-ratio/16x9` | light | 0.4 | 0.01 % | 0 |
| `aspect-ratio/1x1` | dark | 0.2 | 0.00 % | 0 |
| `aspect-ratio/1x1` | light | 0.3 | 0.01 % | 0 |
| `aspect-ratio/21x9` | dark | 1.2 | 0.12 % | 0 |
| `aspect-ratio/21x9` | light | 2.1 | 0.23 % | 0 |
| `aspect-ratio/9x16` | dark | 0.2 | 0.00 % | 0 |
| `aspect-ratio/9x16` | light | 0.3 | 0.00 % | 0 |
| `progress/file-list` | dark | 38.4 | 4.87 % | 3454 |
| `progress/file-list` | light | 39.0 | 4.68 % | 2139 |
| `progress/value-0` | dark | 6.2 | 4.88 % | 0 |
| `progress/value-0` | light | 2.2 | 0.00 % | 0 |
| `progress/value-100` | dark | 48.4 | 4.92 % | 0 |
| `progress/value-100` | light | 51.2 | 4.92 % | 0 |
| `progress/value-25` | dark | 24.7 | 4.90 % | 0 |
| `progress/value-25` | light | 25.7 | 1.24 % | 0 |
| `progress/value-50` | dark | 34.5 | 4.90 % | 0 |
| `progress/value-50` | light | 36.3 | 2.46 % | 0 |
| `progress/value-75` | dark | 42.0 | 4.90 % | 0 |
| `progress/value-75` | light | 44.4 | 3.68 % | 0 |
| `progress/values` | dark | 38.5 | 6.13 % | 0 |
| `progress/values` | light | 40.5 | 3.08 % | 0 |
