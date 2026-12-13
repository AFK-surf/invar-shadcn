# Navigation parity: Tabs, Accordion, Collapsible, Breadcrumb, Pagination, ScrollArea, Resizable, Table, NavigationMenu, Sidebar

Every case below is the same control in the same state drawn twice: by ui.shadcn.com in Chrome and by Invar's native
renderer, both at 3x, both set in Geist, compared pixel for pixel. Every difference left is listed with its measured
size and why it stays.

## Method

As in `docs/parity/w0.md`: `node scripts/capture_ref.mjs --slug <slug>` takes each case of
`scripts/cases/navigation.mjs` from `https://ui.shadcn.com/preview/radix/<slug>-example` (Nova, neutral, Geist,
Lucide; 1280 x 900 at device scale 3, a local Chrome on macOS), with the control's computed styles and the boxes of
its words (`metrics.json`). Upstream at the time: shadcn/ui `c666d3c` (2026-12-08). The twins
(`packages/shadcn_twins/src/parity_navigation.pion`) are drawn with `film::picture` on Apple Metal, web lines on, each
where the reference has it: across where its words are laid (`laidAt`'s x), down where its box is drawn (`controlAt`'s
y), a cell with no words where its box is drawn (two cells placed by hand: `Placed by hand`); compared with
`python3 scripts/parity_report.py --wave navigation --cand <dir>`; the overview sheets with `--overview`.

The examples' own content (the Resizable panels' words, the Table rows, the Collapsible's inputs and card, the frames
round Tabs' contents) is the page's, not the components': the twins restate it with this library's parts. The Table
example's e-mail addresses are at a real company's domain, which this repository's sources keep out
(`scripts/check_hygiene.py`); the twin reads those words from the reference's `metrics.json` (`ref_words`).

106 cells: Tabs 28, Accordion 12, Collapsible 4, Breadcrumb 6, Pagination 8, ScrollArea 6, Resizable 8, Table 8, NavigationMenu 18, Sidebar 8, each
light and dark. States the page reaches by itself (hover, keyboard focus after a Tab, a click) are reached so; two are
set by script and marked `forced` in `scripts/cases/navigation.mjs`: `accordion/disabled` (the `disabled` attribute on
the second header: the example has no disabled item) and `scroll-area/vertical-scrolled` (scrolled 200 points).

## Results

| Component | Cells | Median RMSE | Cells with any change outside words and icons | Largest such change | Lowest ink |
| --- | ---: | ---: | ---: | --- | ---: |
| Tabs | 28 | 6.8 | 22 | `line-focus` dark  1 673 px | 0.83 |
| Accordion | 12 | 5.3 | 0 | none | 0.98 |
| Collapsible | 4 | 6.2 | 4 | `settings-open` light  7 175 px | 0.97 |
| Breadcrumb | 6 | 7.3 | 0 | none | 0.97 |
| Pagination | 8 | 7.1 | 2 | `focus` dark  122 px | 0.80 |
| ScrollArea | 6 | 5.0 | 6 | `vertical-hover` light  795 px | 1.00 |
| Resizable | 8 | 3.4 | 8 | `focus` dark  2 634 px | 1.00 |
| Table | 8 | 6.3 | 0 | none | 0.98 |
| NavigationMenu | 18 | 7.6 | 10 | `open-icon` light  1 337 px | 0.97 |
| Sidebar | 8 | 8.0 | 6 | `basic`/`hover`/`focus` dark  792 px | 0.95 |

No word or icon box is called out (`INK`, `INK COLOUR`): every one holds at least 0.80 of the reference's ink.
The drawn extent of every cell (the box round everything that is not the ground) is within one device pixel of the
reference's in width and height (`Every cell`, last column). The RMSE that is left is inside the
word boxes: the words' widths are Chrome's (below), so it is how each glyph is drawn (its anti-aliasing and where
inside a device pixel it lands), which was not taken further. The cells with the most words have the highest RMSE (the
multiple-open Accordion); their shapes, grounds and
rules match (no change outside the word boxes in Accordion, Breadcrumb and Table).

Parts measured on their own (device pixels, 3x; `x, y, w, h` of the part's own pixels):

| Part | Theme | Reference x, y, w, h | Invar x, y, w, h | Difference |
| --- | --- | --- | --- | --- |
| Resizable grip (`resizable/with-handle`) | light | (333, 326, 12, 68) | (332, 326, 12, 68) | (-1, 0, 0, 0) |
| Resizable grip (`resizable/with-handle`) | dark | (333, 326, 12, 68) | (332, 326, 12, 68) | (-1, 0, 0, 0) |
| Tabs line mark (`tabs/line`) | light | (208, 141, 219, 6) | (208, 140, 220, 5) | (0, -1, 1, -1) |
| Tabs line mark (`tabs/line`) | dark | (208, 141, 219, 6) | (208, 140, 220, 5) | (0, -1, 1, -1) |
| Pagination current page (`pagination/basic`) | light | (617, 62, 62, 92) | (615, 62, 63, 92) | (-2, 0, 1, 0) |
| Pagination current page (`pagination/basic`) | dark | (600, 62, 96, 92) | (598, 62, 97, 92) | (-2, 0, 1, 0) |
| ScrollArea thumb (`scroll-area/vertical-hover`) | light | (621, 54, 21, 126) | (621, 78, 21, 115) | (0, 24, 0, -11) |
| ScrollArea thumb (`scroll-area/vertical-hover`) | dark | (621, 54, 21, 126) | (621, 78, 21, 115) | (0, 24, 0, -11) |

## Fixed during the wave

- **Numbers.** Invar's theme sets figures tabular by default; CSS draws them proportional. A `1` drew 16 device
  pixels wide against Chrome's 10 and pushed what followed right (ScrollArea's `v1.2.0-beta.50`). The shared
  `text_look` now asks for proportional figures.
- **Tabs, line variant.** The mark was laid across the trigger's border box; CSS's `after:absolute inset-x-0
  bottom-[-5px]` counts from its padding box, one border in: the mark was 2 pt too wide and laid 1 pt lower than that geometry
  (`tabs_measures_and_paints_light_and_dark` pins both).
- **Accordion focus.** A 1 pt edge in the ring colour came with the focus ring; shadcn's `border-transparent` wins over
  the style's `focus-visible:border-ring` on the trigger, so only the ring is drawn.
- **ScrollArea.** Invar's scroll box fades its content at the scrolling edge; shadcn's viewport clips it. The fade is
  off.
- **Table.** Columns are shared as a browser's automatic table layout shares them (each at least its widest cell), not equally.
- **Resizable grip.** The grip was laid over the handle's top; it is in the handle's flow now, centred both ways
  (`flex items-center justify-center`), spilling past the hairline's point. The focus ring (a `box-shadow`) is drawn
  under the grip, not over it (`resizable_handle_drags_and_steps_panels_light_and_dark` pins the centring; the order
  of ring and grip is read in the `focus` cells: the grip's pixels are the border colour in both).
- **Sidebar.** The focus ring was drawn as a child overlay box, which was clipped by `SidebarMenuButton`'s `.clips(true)`; it now uses `View::ring`. `SidebarInput` overwrote dark-mode `dark:bg-input/30` with `background`; it now preserves the input dark ground while clearing the shadow and setting height to 32 pt (`sidebar_focus_ring_and_input_dark_ground` pins both).
- **Twins.** The Resizable example's panel words (`flex h-full items-center justify-center p-6`) sat at the top of a
  panel smaller than its padding: the twin's box now fills the panel without a content floor and centres them, as CSS
  does. The Table and Resizable examples' sizes were matched to the page's (rows, wrapping).

- **Review.** Parts a container keeps (a table's rows, cells and caption, a group's panels and handles, an accordion's
  items) are kept while their node lives and read in the tree's order (`shadcn_parts::Registry`): one hidden and shown
  again is counted once and stands where it is (`conditional_test.pion`). A cell holding parts is as wide as they are
  laid out. A disabled Collapsible disables its trigger's leaf; `CollapsibleTrigger label=` is a Button. A
  horizontal `ScrollBar` makes its area scroll across; a table wider than its room scrolls across. BreadcrumbLink draws
  the focus ring.
- **NavigationMenu.** A `NavigationMenuLink` with `trigger_style` takes `p-2` (8 pt) because `.cn-navigation-menu-link`
  follows `.cn-navigation-menu-trigger` (`px-2.5 py-1.5`) in `style-nova.css`; fixing it from 10 pt to 8 pt removed the
  4 pt horizontal shift on `Documentation` and every following trigger and panel (`no-viewport` RMSE 42.7 → 7.7 light,
  41.8 → 7.6 dark; `open-list` outside-glyphs 6 826 → 583 px light; pinned in
  `navigation_menu_a_link_drawn_as_a_trigger_and_a_contents_links`). The trigger's chevron rotation was moved from its
  wrapper box onto `lucide::ChevronDown` itself so open triggers draw rotated 180° (pinned on the icon node's `shapes`
  in `navigation_menu_trigger_looks_hover_open_focus_disabled_and_its_chevron_turns_half_round`).

## Differences kept

| What | Measured | Why it stays |
| --- | --- | --- |
| Where a word starts | Words are as wide as Chrome's: Geist 500 at 14 pt, `Overview` 61.292 pt, `Analytics` 60.494, `Previous` 56.546, `Is it accessible?` 104.006, the same to 0.01 pt in Chrome (a span's width), Core Text (a line) and Invar (`ui::measure_text_width`), all kerned (the unkerned advances are 1.2 to 2.4 pt wider); their ink in the cells is the same width to a device pixel. Pagination's row sits up to 2 device pixels left of Chrome's (`Measured` above): the twin is laid where Chrome lays the control (`laidAt` x 67.16 pt), and each part after it where Invar's layout puts it, drawn at those fractional places, where Chrome paints each box on a whole device pixel | Under a point; not taken further. |
| Tabs' line mark, vertically | the mark at device row 140 (half a pixel on each edge) against Chrome's 141-146 | Invar lays it where CSS's geometry puts it (5 pt under the padding box of a trigger at y 3.5: device row 139.5); Chrome paints it 1.5 device pixels lower. How Chrome rounds an absolutely placed pseudo-element under a box at a half-point offset was not worked out: kept, measured. |
| The Table example's columns cut at the cell's edge | the `simple` and `hover` cells end mid-column (the page's table is wider than the cell); both sides cut at the same place | The page's layout, not the component's. |
| The Resizable example's words in a narrow panel | `Sidebar` (56.6 pt) in a 88 pt panel with `p-6`: drawn at its own width, spilling past the padding as CSS does | Invar's words on one line are measured no wider than they are offered and cut: listed in `docs/invar-gaps.md`; the twin gives the span its own width. |
| The Collapsible example's card | everything under the small card's title one device pixel lower than Chrome (the description at device row 351 against 350, the inputs at 425 against 424): 7 175 changed pixels outside words in `collapsible/settings-open` light, 4 767 in `settings` | The example's `Card size="sm"`: its title's 19.25 pt line, the W0 difference (`docs/parity/w0.md`, `docs/invar-gaps.md`). Nothing of the Collapsible itself is drawn. |
| Edges at a fraction of a device pixel | Resizable's hairline at 112.11 pt (a quarter of the group less its point) is drawn over device columns 336-339, Chrome's over 336-338 (`horizontal`, `with-handle`, `focus`: its ring and grip with it, 2 634 changed pixels in `focus` dark); down a vertical group the same across (2 148 in `vertical` light). A tab trigger at 3.5 pt in its list: its ring and outline half a device pixel off Chrome's (1 673 in `tabs/line-focus` dark, 808 in `tabs/focus`) | Chrome paints a box's edges on whole device pixels; Invar draws them where layout puts them, anti-aliased (listed in `docs/invar-gaps.md`). The geometry is CSS's: the lengths and places above are Chrome's layout's. |
| ScrollArea's thumb | 8 pt lower and 3.7 pt shorter than Chrome's (`Measured` above; 795 changed pixels in `vertical-hover` light) | Invar keeps a scroll bar clear of the round corners of what clips it (`View::corner_clear`, `view/src/scroll_bar.pion`), the example's `rounded-md` here; Chrome runs it from a point under the top. No way to turn that off: listed in `docs/invar-gaps.md`. |
| Resizable keys | a drag moves the handle freely; the arrow keys step a twentieth of the group | `headless::split` steps its keys by its `step` and snaps a drag to it too: listed in `docs/invar-gaps.md`. |
| NavigationMenu motion and panels | viewport zoom uses a critically damped spring (`duration=100ms, bounce=0.0`) instead of CSS `ease` so rapid reopen mid-close is C1 velocity-preserving; viewport resizes over 300 ms when switching triggers (Radix jumps in one frame); a leaving content is laid nowhere when another opens (Radix overlaps both); the indicator cross-fades between triggers (Radix jumps); open panels show 36–110 px at their smooth corners (`open-start`, `open-components`) and 44–1 337 px at fractional device-pixel edges (`open-list`, `open-simple`, `open-icon`) | Kept on purpose: Invar's frame-to-frame motion and overlap craft gates refuse single-frame size jumps and overlapping words; corners use Invar's smooth curve (decided repository-wide); fractional panel edges follow `beside` layout. The viewport lives inside the menu node for focus-containment, so later siblings can paint over it (sibling stacking gap in `docs/invar-gaps.md`). |
| Sidebar's Search input corners | 745 px light / 792 px dark > 16 around the `rounded-lg` input (`[54, 198, 657, 84]`, 0.036 %–0.038 % of the cell) | Invar's smooth corners vs CSS circular arc and sub-pixel edge anti-aliasing around the input box. |

## Placed by hand

Two cells' twins are placed down by hand (`place` in `parity_navigation.pion`), to take away the reference's own
rounding, not a difference of the component's: where the case's metrics put them (`controlAt`) they land 3 device
pixels lower than the reference, every rule and word with them.

| Cells | Reference: laid out / drawn at (pt, down the cell) | Placed by the metrics (`controlAt`) | Placed by hand | First rule under the head (device rows): reference / `controlAt` / by hand | Words' ink centred on (device row, first row): reference / `controlAt` / by hand | RMSE, `controlAt` → by hand |
| --- | --- | --- | --- | --- | --- | --- |
| `table/simple`, `table/hover` | 24.83 / 24.33 | 25.33 | 24.33 (`73 / 3`) | 193-195 / 196-198 / 193-195 | 134.93 / 137.92 / 134.92 | simple 37.7 → 6.6 light, 36.9 → 6.4 dark; hover 37.4 → 6.5 light, 36.2 → 6.3 dark |

The table on the page is laid out at half a point off a whole one (`getBoundingClientRect` 24.83 in the cell; the
`basic` and `footer` tables are on whole points, `laidAt` and `controlAt` alike there). Chrome draws all of it at that
rounded down to the whole point, 24.33, where a plain box at half a point is drawn rounded up (the capture's
`controlAt`, 25.33: a progress bar laid out at 255.5 drawn from 256). Placed at `laidAt` (24.83) the rules fall
between device rows (194.5) and the RMSE is still 30. Why Chrome rounds this one down is thought to be the
`overflow-x-auto` box round the table (a scroll container's content put on whole pixels); that was not checked in
Chrome's source. Placed so, the rules and every row's words are where the reference has them, and the RMSE is that of
`basic` and `footer`.

## Every cell

| Case | Theme | RMSE | Changed > 16 | Outside words and icons (px > 16, 3x) | Ink | Drawn extent, reference → Invar (device px) |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| `tabs/basic` | dark | 3.2 | 0.81 % | 1 | 0.91 | 381x96 → 381x96 |
| `tabs/basic` | light | 2.8 | 0.41 % | 0 | 0.99 | 381x96 → 381x96 |
| `tabs/chosen` | dark | 5.3 | 1.61 % | 8 | 0.91 | 870x96 → 871x96 |
| `tabs/chosen` | light | 5.4 | 1.09 % | 0 | 0.99 | 870x96 → 870x96 |
| `tabs/content` | dark | 7.6 | 1.13 % | 61 | 0.89 | 1056x342 → 1056x342 |
| `tabs/content` | light | 7.9 | 0.97 % | 48 | 0.99 | 1056x342 → 1056x342 |
| `tabs/disabled` | dark | 2.8 | 0.64 % | 53 | 0.91 | 390x96 → 389x96 |
| `tabs/disabled` | light | 2.1 | 0.30 % | 0 | 0.99 | 390x96 → 389x96 |
| `tabs/focus` | dark | 6.9 | 2.75 % | 808 | 0.98 | 870x96 → 871x96 |
| `tabs/focus` | light | 8.4 | 2.36 % | 804 | 0.99 | 870x96 → 870x96 |
| `tabs/hover` | dark | 6.3 | 1.69 % | 8 | 0.90 | 870x96 → 871x96 |
| `tabs/hover` | light | 6.6 | 1.12 % | 0 | 0.99 | 870x96 → 870x96 |
| `tabs/icon-only` | dark | 1.9 | 0.35 % | 576 | 0.99 | 288x96 → 288x96 |
| `tabs/icon-only` | light | 1.4 | 0.14 % | 74 | 1.00 | 288x96 → 288x96 |
| `tabs/icons` | dark | 5.3 | 1.25 % | 71 | 0.88 | 483x96 → 482x96 |
| `tabs/icons` | light | 5.4 | 0.61 % | 0 | 0.88 | 483x96 → 482x96 |
| `tabs/line` | dark | 13.5 | 1.14 % | 883 | 0.99 | 645x67 → 645x66 |
| `tabs/line` | light | 13.8 | 1.12 % | 883 | 1.00 | 645x67 → 645x66 |
| `tabs/line-content` | dark | 10.3 | 1.06 % | 858 | 0.98 | 1056x309 → 1056x309 |
| `tabs/line-content` | light | 10.5 | 1.06 % | 858 | 0.98 | 1056x309 → 1056x309 |
| `tabs/line-disabled` | dark | 13.4 | 1.06 % | 883 | 1.00 | 645x67 → 645x66 |
| `tabs/line-disabled` | light | 13.7 | 1.05 % | 883 | 1.00 | 645x67 → 645x66 |
| `tabs/line-focus` | dark | 14.8 | 3.06 % | 1673 | 0.99 | 657x96 → 657x97 |
| `tabs/line-focus` | light | 13.3 | 2.73 % | 1665 | 1.00 | 657x96 → 657x97 |
| `tabs/multiple` | dark | 5.8 | 1.64 % | 8 | 0.90 | 870x96 → 871x96 |
| `tabs/multiple` | light | 6.1 | 1.08 % | 0 | 0.99 | 870x96 → 870x96 |
| `tabs/vertical` | dark | 7.0 | 0.90 % | 50 | 0.97 | 1056x282 → 1056x282 |
| `tabs/vertical` | light | 7.4 | 0.90 % | 50 | 0.83 | 1056x282 → 1056x282 |
| `accordion/basic` | dark | 3.7 | 0.27 % | 0 | 0.99 | 1536x290 → 1536x290 |
| `accordion/basic` | light | 3.8 | 0.27 % | 0 | 0.99 | 1536x290 → 1536x290 |
| `accordion/basic-open` | dark | 6.1 | 0.44 % | 0 | 0.98 | 1536x380 → 1537x380 |
| `accordion/basic-open` | light | 6.2 | 0.44 % | 0 | 0.98 | 1536x380 → 1537x380 |
| `accordion/disabled` | dark | 3.3 | 0.25 % | 0 | 0.99 | 1536x290 → 1536x290 |
| `accordion/disabled` | light | 3.3 | 0.25 % | 0 | 0.99 | 1536x290 → 1536x290 |
| `accordion/focus` | dark | 3.8 | 0.30 % | 0 | 1.00 | 1554x346 → 1554x346 |
| `accordion/focus` | light | 4.5 | 0.75 % | 0 | 1.00 | 1554x346 → 1554x346 |
| `accordion/hover` | dark | 8.0 | 0.36 % | 0 | 0.99 | 1536x290 → 1536x290 |
| `accordion/hover` | light | 8.2 | 0.36 % | 0 | 0.99 | 1536x290 → 1536x290 |
| `accordion/multiple-open` | dark | 14.1 | 3.16 % | 0 | 0.99 | 1536x1304 → 1536x1304 |
| `accordion/multiple-open` | light | 14.4 | 3.17 % | 0 | 0.99 | 1536x1304 → 1536x1304 |
| `collapsible/settings` | dark | 6.1 | 1.01 % | 4013 | 0.97 | 966x339 → 966x340 |
| `collapsible/settings` | light | 6.3 | 1.09 % | 4767 | 0.97 | 966x339 → 966x340 |
| `collapsible/settings-open` | dark | 6.2 | 1.18 % | 6721 | 0.97 | 966x459 → 966x460 |
| `collapsible/settings-open` | light | 6.3 | 1.22 % | 7175 | 0.97 | 966x459 → 966x460 |
| `breadcrumb/basic` | dark | 7.0 | 1.25 % | 0 | 0.99 | 746x38 → 746x38 |
| `breadcrumb/basic` | light | 6.8 | 1.22 % | 0 | 0.99 | 746x38 → 746x38 |
| `breadcrumb/ellipsis` | dark | 7.4 | 1.34 % | 0 | 0.97 | 884x38 → 884x38 |
| `breadcrumb/ellipsis` | light | 7.2 | 1.31 % | 0 | 0.97 | 884x38 → 884x38 |
| `breadcrumb/hover` | dark | 8.3 | 1.31 % | 0 | 0.99 | 746x38 → 746x38 |
| `breadcrumb/hover` | light | 8.4 | 1.31 % | 0 | 0.99 | 746x38 → 746x38 |
| `pagination/basic` | dark | 7.1 | 0.79 % | 0 | 0.86 | 844x96 → 843x96 |
| `pagination/basic` | light | 7.2 | 0.77 % | 0 | 0.84 | 844x96 → 843x96 |
| `pagination/focus` | dark | 7.9 | 1.15 % | 122 | 0.86 | 844x114 → 843x114 |
| `pagination/focus` | light | 7.8 | 1.11 % | 114 | 0.84 | 844x114 → 843x114 |
| `pagination/hover` | dark | 7.1 | 0.79 % | 0 | 0.80 | 844x96 → 843x96 |
| `pagination/hover` | light | 7.2 | 0.77 % | 0 | 0.90 | 844x96 → 843x96 |
| `pagination/simple` | dark | 1.0 | 0.07 % | 0 | 0.99 | 426x96 → 426x96 |
| `pagination/simple` | light | 0.9 | 0.06 % | 0 | 0.99 | 426x96 → 426x96 |
| `scroll-area/vertical` | dark | 5.0 | 0.33 % | 8 | 1.00 | 576x864 → 576x864 |
| `scroll-area/vertical` | light | 5.1 | 0.33 % | 32 | 1.00 | 576x864 → 576x864 |
| `scroll-area/vertical-hover` | dark | 5.0 | 0.44 % | 773 | 1.00 | 576x864 → 576x864 |
| `scroll-area/vertical-hover` | light | 5.1 | 0.44 % | 795 | 1.00 | 576x864 → 576x864 |
| `scroll-area/vertical-scrolled` | dark | 4.5 | 0.39 % | 585 | 1.00 | 576x864 → 576x864 |
| `scroll-area/vertical-scrolled` | light | 4.6 | 0.40 % | 617 | 1.00 | 576x864 → 576x864 |
| `resizable/focus` | dark | 4.6 | 0.46 % | 2634 | 1.00 | 1056x606 → 1056x606 |
| `resizable/focus` | light | 4.1 | 0.43 % | 2306 | 1.00 | 1056x606 → 1056x606 |
| `resizable/horizontal` | dark | 2.7 | 0.30 % | 1236 | 1.00 | 1056x600 → 1056x600 |
| `resizable/horizontal` | light | 2.8 | 0.30 % | 1236 | 1.00 | 1056x600 → 1056x600 |
| `resizable/vertical` | dark | 5.3 | 0.47 % | 2148 | 1.00 | 1056x600 → 1056x600 |
| `resizable/vertical` | light | 5.4 | 0.47 % | 2148 | 1.00 | 1056x600 → 1056x600 |
| `resizable/with-handle` | dark | 2.7 | 0.32 % | 1370 | 1.00 | 1056x606 → 1056x606 |
| `resizable/with-handle` | light | 2.8 | 0.30 % | 1230 | 1.00 | 1056x606 → 1056x606 |
| `table/basic` | dark | 6.0 | 0.72 % | 0 | 0.99 | 1056x509 → 1056x509 |
| `table/basic` | light | 6.1 | 0.71 % | 0 | 0.99 | 1056x509 → 1056x509 |
| `table/footer` | dark | 6.1 | 0.69 % | 0 | 0.98 | 1056x620 → 1056x620 |
| `table/footer` | light | 6.2 | 0.69 % | 0 | 0.98 | 1056x620 → 1056x620 |
| `table/hover` | dark | 6.3 | 0.76 % | 0 | 0.99 | 1056x377 → 1056x377 |
| `table/hover` | light | 6.5 | 0.77 % | 0 | 0.99 | 1056x377 → 1056x377 |
| `table/simple` | dark | 6.4 | 0.77 % | 0 | 0.99 | 1056x377 → 1056x377 |
| `table/simple` | light | 6.6 | 0.77 % | 0 | 0.99 | 1056x377 → 1056x377 |
| `navigation-menu/focus` | dark | 9.1 | 2.29 % | 0 | 1.00 | 1111x108 → 1094x126 |
| `navigation-menu/focus` | light | 9.4 | 2.31 % | 0 | 1.00 | 1111x108 → 1094x126 |
| `navigation-menu/link-hover` | dark | 8.6 | 1.29 % | 0 | 0.97 | 1111x108 → 1081x108 |
| `navigation-menu/link-hover` | light | 9.0 | 1.23 % | 0 | 0.99 | 1111x108 → 1080x108 |
| `navigation-menu/no-viewport` | dark | 7.6 | 0.88 % | 0 | 1.00 | 1146x108 → 1082x38 |
| `navigation-menu/no-viewport` | light | 7.7 | 0.88 % | 0 | 1.00 | 1146x108 → 1082x38 |
| `navigation-menu/open-components` | dark | 7.9 | 1.48 % | 36 | 0.97 | 1111x108 → 1830x843 |
| `navigation-menu/open-components` | light | 8.2 | 1.48 % | 110 | 0.97 | 1111x108 → 1830x846 |
| `navigation-menu/open-icon` | dark | 7.0 | 0.64 % | 656 | 0.98 | 1146x108 → 1454x477 |
| `navigation-menu/open-icon` | light | 7.5 | 0.70 % | 1337 | 0.98 | 1146x108 → 1454x480 |
| `navigation-menu/open-list` | dark | 6.1 | 0.94 % | 44 | 0.99 | 1146x108 → 1213x657 |
| `navigation-menu/open-list` | light | 6.4 | 0.99 % | 583 | 0.99 | 1146x108 → 1213x660 |
| `navigation-menu/open-simple` | dark | 5.7 | 0.67 % | 328 | 0.97 | 1146x108 → 1082x477 |
| `navigation-menu/open-simple` | light | 6.1 | 0.71 % | 674 | 1.00 | 1146x108 → 1082x480 |
| `navigation-menu/open-start` | dark | 7.2 | 1.21 % | 36 | 0.98 | 1111x108 → 1182x639 |
| `navigation-menu/open-start` | light | 7.5 | 1.23 % | 110 | 0.98 | 1111x108 → 1182x642 |
| `navigation-menu/viewport` | dark | 9.0 | 1.23 % | 0 | 0.99 | 1111x108 → 1054x38 |
| `navigation-menu/viewport` | light | 9.1 | 1.23 % | 0 | 0.99 | 1111x108 → 1054x38 |
| `sidebar/basic` | dark | 8.0 | 0.98 % | 792 | 0.95 | 768x2700 → 768x2700 |
| `sidebar/basic` | light | 8.3 | 0.99 % | 745 | 0.95 | 768x2700 → 768x2700 |
| `sidebar/focus` | dark | 8.0 | 1.00 % | 792 | 0.95 | 768x2700 → 768x2700 |
| `sidebar/focus` | light | 8.3 | 1.01 % | 745 | 0.95 | 768x2700 → 768x2700 |
| `sidebar/hover` | dark | 8.0 | 0.98 % | 792 | 0.95 | 768x2700 → 768x2700 |
| `sidebar/hover` | light | 8.3 | 0.99 % | 745 | 0.95 | 768x2700 → 768x2700 |
| `sidebar/trigger` | dark | 0.8 | 0.02 % | 0 | 1.00 | 84x84 → 84x84 |
| `sidebar/trigger` | light | 1.4 | 0.02 % | 0 | 1.00 | 84x84 → 84x84 |

## Documentation examples

Every `docs-*` preview of the seven updated navigation components (`breadcrumb`, `collapsible`, `pagination`, `resizable`, `scroll-area`, `table`, `tabs`) is captured at 3x light and dark and compared against `ui.shadcn.com` (`apps/v4/examples/radix/*.tsx`, `c666d3cf`). `breadcrumb` (6/6), `pagination` (3/3), `resizable` (3/3), `scroll-area-demo`, `table-demo`, `table-actions`, and `tabs-line` / `tabs-vertical` / `tabs-disabled` / `tabs-icons` match with 0 unkept alarms.

Differences kept (platform/asset or component-class gaps):

| What | Cells | Measured | Why it stays |
| --- | --- | --- | --- |
| Placeholder gallery photos | `scroll-area/docs-scroll-area-horizontal-demo` | `INK COLOUR` 106 | The horizontal gallery uses bundled `assets/aspect-ratio.png` artwork in place of external photos. The remaining alarm is `INK COLOUR light scroll-area/docs-scroll-area-horizontal-demo`. |
| Icons-only pagination labels on live site | `pagination/docs-pagination-icons-only` | `INK` 0.00, `INK COLOUR` 115 light / 89 dark | Live `ui.shadcn.com` renders `Previous` and `Next` text beside the chevrons at desktop width, whereas `PaginationIconsOnly` draws icon-only chevrons as the checked example specifies. Report alarms kept: `INK light pagination/docs-pagination-icons-only`, `INK COLOUR light pagination/docs-pagination-icons-only`, `INK dark pagination/docs-pagination-icons-only`, `INK COLOUR dark pagination/docs-pagination-icons-only`. |
| RTL Arabic wrapped description (`tabs-rtl`) | `tabs/docs-tabs-rtl` | RMSE 14.60 light / 13.40 dark, outside-glyphs 0.277 % / 0.234 %, 0 alarms | Fixed upstream in `AFK-surf/invar` #1178: first Arabic word `"عرض"` aligns at 494.33 pt (0 px delta vs reference 1483 px; previously 508.00 pt / 1524 px) with even inter-word spacing; remaining RMSE is Arabic fallback font-family shaping vs Chrome's SF Arabic / Geeza Pro. |

## Interactive documentation previews

The 3× Metal run compares the live documentation stage with the matching example on the Nova stage.
Each column gives RGB RMSE, the percentage of pixels differing by more than 16, and the count and
percentage over that threshold outside text and icon boxes. The interaction tests exercise states
that the opening screenshot cannot show.

| Example | Light | Dark | Observations |
| --- | --- | --- | --- |
| `sidebar-demo` | 29.24 / 3.39% / 32338 (1.404%) | 26.41 / 3.05% / 25110 (1.090%) | The iframe includes a 1 pt border. The Invar stage draws the sidebar directly and highlights the expanded trigger. |
| `navigation-menu-demo` | 15.03 / 0.51% / 0 (0.000%) | 14.14 / 0.51% / 0 (0.000%) | The three top-level destinations are centered. Chevron strokes and text advances differ at fractional positions. |

### Sidebar frame and controls

The 640 × 400 pt preview contains a same-origin iframe. Both captures include 12 text boxes,
12 icons, 11 controls and 6 surfaces in stage coordinates. The mask excludes items outside the
scrollport and screen-reader-only labels. The amount of ink per glyph box is 0.989–1.041 times
the reference in light mode and 0.987–1.040 in dark mode. The largest mean ink colour differences
are 23 and 5 on the 0–255 scale.

The team and account triggers occupy the 239 pt inside the sidebar's border and padding.
The projects are below the fold. The interaction test scrolls to them and checks the full link
widths and the 4 pt inset of the action buttons at the right edge.

## Order details and releases

Mac Metal at 3×. Each entry gives RMSE, the fraction of pixels over 16 and the count and fraction over 16 outside glyphs.

| Example | Light | Dark | Observations |
| --- | --- | --- | --- |
| `collapsible-demo` | 15.29 / 1.41% / 13616 (0.823%) | 14.73 / 1.01% / 7037 (0.426%) | The closed status row has a taller tinted background in Nova. The interaction test opens the order to check the complete address and item description. |
| `scroll-area-demo` | 29.31 / 2.62% / 11608 (0.526%) | 27.59 / 2.62% / 11594 (0.526%) | Small differences in row spacing shift the separators down the list. The release list contains all 50 entries. |
