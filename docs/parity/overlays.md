# Overlays parity: Popover, Tooltip, HoverCard, DropdownMenu, ContextMenu, Menubar, AlertDialog, Sheet, Drawer, Command, Combobox, Sonner

Every case below is the same control in the same state drawn twice: by ui.shadcn.com in Chrome and by Invar's native
renderer, both at 3x, both on macOS, both set in Geist, compared pixel for pixel. Every difference left is listed with
its measured size and why it stays. (Dialog, the category's first component, is in [`w0.md`](w0.md).)

## Method

As in [`w0.md`](w0.md#method), with this category's cases (`scripts/cases/overlays.mjs`, wave `overlays`) and twins
(`packages/shadcn_twins/src/parity_overlays.pion`):

- **Reference.** `node scripts/capture_ref.mjs --slug <slug>` for each slug of the wave. A case is an overlay opened
  as a person opens it on the example page (a click, the pointer resting on a trigger, a right click, keys), measured
  once it is at rest; what the page keeps of it (Radix's popper wrapper, the dialog's or sheet's overlay, sonner's
  toaster) is kept in the picture. A palette's or a field's caret is hidden (it blinks). Sheets and drawers take the
  whole 1280 × 900 page (their overlay in the union): they are as tall or as wide as the window.
- **Invar.** `SHADCN_SHOTS_OUT=<dir> $PIONC run packages/shadcn_shots` (Apple Metal, Geist from the reference's
  `fonts`, web lines). An overlay opens by itself (`default_open`) or by the twin's script (`tap`, `hover`,
  `rightclick`); one the window places (a dialog, a sheet, a drawer, a palette's dialog) is drawn in a window as large
  as the reference's cell (`centred`), a toast at the cell's corner as far in as the reference's.
- **Compare.** `python3 scripts/parity_report.py --wave overlays --cand <dir>`; the people's sheets with `--overview`
  (`overlays-overview-<slug>-<theme>.png`, the reference above Invar, at most 5000 px wide).

## Hover Card previews

The opening example and Basic both use the same “Hover Here” trigger. Capture them separately as
`docs-hover-card-demo` and `docs-hover-card-demo-2` so that a missing copy fails the comparison.
At 638 × 320 pt, each closed preview has RMSE 1.75 light and 1.50 dark, with 0.038% of pixels differing
by more than 16 in each theme. The four open cases exercise the sides separately.

## Behaviour (unit tests, `packages/shadcn_overlays/src/*_test.pion`)

Each component is opened, moved through and closed the ways its Radix, cmdk, vaul or sonner original is: by the
pointer, by the keys, through its controlled `open`, and disabled where it can be; each settled state passes
`shadcn_parts::assert_craft`, light and dark; each one's way in and out is run frame by frame (`motion_test.pion`: no
frame jumps, each way has frames part of the way, reduced motion keeps the fade alone); each is made and let go inside
a `ui::Show`; every part that tells its owner it is there (a submenu's panel kept as the menu's, a palette's choices
and groups) has a test where it is hidden and shown again with its owner living on.

Where motion is reduced, the shadcn overlays keep their fade and drop their movement; Sonner's toasts follow sonner
instead (`dist/styles.css`: `@media (prefers-reduced-motion) { [data-sonner-toast] … { transition: none; animation:
none } }`): they come, go and move along the stack at once (`sonner_motion_in_and_out_frame_by_frame`).

A trigger said `as_child` (`DialogTrigger`, `PopoverTrigger`, ...) makes no control: the leaf in it (a Button, a
Toggle, a link) is the control, takes the trigger's slot and keeps its role; a leaf that comes and goes leaves one key
stop and one control read out, and the trigger opens its overlay each time (`*_trigger_whose_leaf_comes_and_goes`), a
Tooltip round another trigger's leaf included (`nested_test.pion`). `ContextMenuTrigger` is, as Radix's, an area and
no control unless said `as_child`: a right click anywhere in it asks for the menu, what it holds presses on its own
(`a_context_menus_area_asks_for_it_whatever_it_holds_now`).

Where the focus goes back as an overlay closes is the framework's: what had it as the overlay opened, else what the
person pressed to open it. A dialog, an alert dialog, a sheet or a drawer opened again on its way out gives it back to
what opened it then, to nothing where its caller opened it with nothing focused (`opener_test.pion`); a popover, a
dropdown menu and a command dialog pressed open give it back to what was pressed, a combobox keeps it in its field
(`focus_back_test.pion`). A context menu opened by a right press gives it back to the button pressed, as Radix does
(invar `d612a83`).

Icons are children (`<DropdownMenuItem text="Profile"><lucide::User /><Span text="Profile" /></DropdownMenuItem>`).
Every part that holds them sizes one given no size as Nova's `[&_svg:not([class*='size-'])]:size-4` does (menu items,
check and radio items, submenu triggers, Command and Combobox items; the alert's media `size-6`), and its own icons
(a check, a chevron, the search glass, a toast's status) are 16 across (`icon_size_test.pion`).

`assert_craft`'s `first_line` is off in one test alone: `sonner_kinds_carry_their_icons_and_actions_run`, whose toasts
have a title and a description beside their kind's icon. Sonner centres the icon on the title and description
together (`align-items: center`), as the reference draws it; the first-line rule is not this look's.

## Kept on purpose

- **Command's empty part** shows while something is written and nothing is left. cmdk shows it too for a palette with
  no choices at all and nothing written; here such a palette shows nothing, since as a palette is made its choices
  say themselves after its empty part, which would otherwise show for a frame.
- **AlertDialog's description** wraps greedily where the browser's `text-wrap: pretty` (`md:text-pretty`) keeps a short
  word from a line of its own: the basic alert's last line is "servers." where the reference's is "our servers."
  (`docs/invar-gaps.md`).
- **Combobox's highlight and placement** go to the first match as something is written, as base-ui's `autoHighlight`
  does (`headless::Selector` has no switch for it yet, `docs/invar-gaps.md`: `INK COLOUR light combobox/basic-open`,
  `INK COLOUR dark combobox/basic-open`), and `combobox/groups-open` opens below its trigger on the parity stage where
  the live preview viewport flipped the popup above it (`INK light combobox/groups-open`,
  `INK COLOUR light combobox/groups-open`, `INK dark combobox/groups-open`, `INK COLOUR dark combobox/groups-open`).
- **Command's inline empty state** (`INK light command/inline-empty`, 0.53×): sub-pixel glyph antialiasing on the
  muted `"No results found."` copy in light mode (dark passes with 0 alarms).
- **A chip taken out** from among others: the chips after it move along at once, as the browser moves them (the
  value's `each` is `at_once`). Invar's steadiness check does not yet mark an `at_once` change along a row as at once
  (an upstream ticket; `docs/invar-gaps.md`), so the test takes out the last chip (its ✕) and uses Backspace until that
  is fixed; then it takes one out from among the others.

## Interactive documentation previews

The 3× Metal run compares the live documentation stage with the matching example on the Nova stage.
Each column gives RGB RMSE, the percentage of pixels differing by more than 16, and the count and
percentage over that threshold outside text and icon boxes. The interaction tests exercise states
that the opening screenshot cannot show.

| Example | Light | Dark | Observations |
| --- | --- | --- | --- |
| `popover-demo` | 1.55 / 0.06% / 0 (0.000%) | 1.40 / 0.06% / 0 (0.000%) | Both captures show the trigger. Tests open and edit all four dimensions. |
| `sheet-side` | 3.02 / 0.14% / 0 (0.000%) | 2.75 / 0.15% / 0 (0.000%) | The four triggers share a row. Tests open each side, scroll the ten paragraphs and close with Cancel. |
| `drawer-demo` | 1.87 / 0.06% / 0 (0.000%) | 1.69 / 0.06% / 0 (0.000%) | The preview shows the trigger. Tests open the chart and step to both disabled limits. |
| `context-menu-demo` | 2.23 / 0.29% / 3837 (0.232%) | 2.11 / 0.29% / 3815 (0.231%) | The Nova trigger uses a continuous border. The browser uses dashes. Tests open More Tools and select a nested item. |
| `alert-dialog-destructive` | 1.31 / 0.05% / 0 (0.000%) | 0.93 / 0.06% / 0 (0.000%) | Both previews center the destructive trigger on a 224 pt stage. Tests open the prompt, find its Settings link and exercise both actions. |
| `dialog-close-button` | 3.12 / 0.10% / 0 (0.000%) | 2.84 / 0.11% / 0 (0.000%) | The Dialog capture shows Share. The interaction test opens it, reads the direct page URL and attempts to edit the read-only field. |
| `dropdown-menu-demo` | 0.63 / 0.03% / 0 (0.000%) | 0.63 / 0.03% / 0 (0.000%) | The capture shows Open. The test opens the team and support groups, checks the disabled API item and opens Invite users to reach More. |
| `hover-card-demo` | 1.75 / 0.04% / 0 (0.000%) | 1.50 / 0.04% / 0 (0.000%) | The hero and Basic triggers have the same measurements. The test checks visibility during the 10 ms open and 100 ms close sequence and reads the join date. |
