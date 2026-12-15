# Working on `invar-shadcn` (for agents)

Invar shadcn rebuilds [shadcn/ui](https://ui.shadcn.com)'s components in pure Pion on Invar, in the look ui.shadcn.com
shows by default (the Nova style on the Radix base, neutral). Read this before adding or changing a component.

## 1. What a component is

- **shadcn's names, one to one.** Component and part names, and the values of `variant` / `size`, are shadcn's
  (`Button` with `.Default` / `.Destructive` / `.Outline` / `.Secondary` / `.Ghost` / `.Link` by `.Xs` / `.Sm` /
  `.Default` / `.Lg` / `.Icon*`; `Card`, `CardHeader`, `CardTitle`, ...): people and agents who know shadcn already know
  this library. Sizes and density are shadcn's own (desktop and web), never enlarged for touch.
- **Read the source for the measures.** The class lists of `apps/v4/registry/bases/radix/ui/*.tsx` and the style's
  `apps/v4/registry/styles/style-<style>.css` (MIT) give every height, padding, radius, colour and duration; restate
  them, never guess. Note the source in `THIRD_PARTY_NOTICES.md`.
- **Icons are Lucide's tags.** An icon is a child, as shadcn's examples write it: `<lucide::ArrowUp />` for
  `lucide-react`'s `<ArrowUpIcon />`, from `packages/lucide` (Invar alone, every icon of the `lucide-react` release
  ui.shadcn.com draws with: `packages/lucide/scripts/gen_lucide.py`, shadcn's `apps/v4/package.json`; an icon a program
  does not draw is not in it). No component takes an icon by its name (`icon="..."`): a part that holds icons says how
  big they are where they say no size (`lucide::provide_size`, shadcn's `[&_svg:not([class*='size-'])]:size-4`), and a
  part's own fixed icon (a select's chevron) is its tag, `lucide::ChevronDown(v, size=..)`.
- **`opacity-*` is a group.** CSS's `opacity` on an element (`disabled:opacity-50`, an overlay's `fade-in`) fades it
  and all it holds once, as one picture: `View::group_alpha`, never `View::alpha` (that fades each part on its own,
  so white words on a half-faded ground turn grey). Tests read it with `shadcn_parts::group_layers`.
- **`currentColor`, words and inline icons.** A part whose words have a colour (a Button, a Badge, an Alert, a menu
  item) gives it to what it holds with `shadcn_parts::provide_text_ink` (an icon, a spinner or a key made in it takes
  it: `shadcn_parts::text_ink`, `lucide::ink_ctx`), and its type with `shadcn_parts::provide_text_style`: bare words
  among a part's children are a `Span` (`<Span text="Generating" />`), set in that type and colour on one line, or,
  outside any part, the page's `text-sm` wrapping as a block. A part's children are all it holds, in the order written,
  and its `label` the shorthand for words alone (and what it is read out as; none said: the words it holds). A part that
  tightens its padding beside an icon (`has-data-[icon=inline-start]:pl-2`) counts them with
  `shadcn_parts::inline_icons`, and an icon made in it says it is one with `ref_view={shadcn::inline_start}` /
  `inline_end` (shadcn's `data-icon="inline-start"`; a Spinner or a Kbd by `data_icon`). A part that lays out by an icon
  made right in it (`has-[>svg]`: an Alert) is told of it by `lucide::watch`.
- **Parts that know of each other go through slots.** shadcn's `in-data-[slot=…]` and `has-data-[slot=…]` /
  `has-data-[icon=…]` / `has-data-[size=…]`: an ancestor says its slot (`shadcn_parts::slot`) or counts a name
  (`holds`, read with `Holds::any` / `count`, followed as parts come and go), a part asks (`in_slot`, read once as it
  is made: a part moved under other ancestors is not asked again) or says it is one (`mark`); the nearest ancestor of
  a name is the one. A name is a `shadcn_parts::SlotName`, `SlotName::slot("kbd")` (`data-slot`) or
  `SlotName::attr("size", "sm")` (any `data-<attr>`), made once as a constant: in `shadcn_parts` when two or more
  categories use it (`slot_kbd`, `icon_inline_start`, ...), else in the category's own package; components refer to
  the constant, never write the words again. No category makes a context of its own for this.
- **A part that tells an ancestor it is there goes with its node.** To be counted, `mark` / `holds`; to bring data
  (its value, words, size) or where it is, `shadcn_parts::Registry` (`add(owner, item)`: kept while `owner` lives, let
  go with it). Three rules follow, each with a test where the container lives on and one part, inside a `ui::Show`, is
  hidden and shown again:
  1. A part is made where it is said. It is not made in another host and kept alive there with `lives_with` where its
     order among others counts (shown again, it would be put last): a place first or last is the flex order
     (`order-first` / `order-last`: `View::order`; it moves the layout alone, what is drawn, pressed, read out and
     tabbed to keeping the tree's order, and once any node says an order every layout reads each box's kids once
     more). Only a part that is the one of its kind in its host may be drawn there, made at a mark where it is said
     and let go with it (`CardAction` in the header's action column, an avatar's badge, a floating layer).
  2. Where a part is among others (the n-th column, the first item, the last row, a panel's index) is read from
     `Registry::in_order` / `place_of`, the tree's order now: never from `kids()` indexes (a hidden `ui::Show` keeps a
     node there) nor from a count of what was made.
  3. "The one" (the control a label is for, a group's first control) is no first-come slot: every candidate
     registers, and the first of those there now, in the tree's order, is the one.
- **Reuse before writing.** Behaviour comes from `invar/headless` (`headless::button`, `TextField`, `dialog`,
  `selector`, `overlay`, ...), placement from `View::beside`, motion from `invar/motion`. Parts two or more packages
  share (the focus ring, words, the press nudge, overlay presence, the floating layer, the craft gate,
  test probes) live in `packages/shadcn_parts` and nowhere else. Missing framework primitives and behaviour bugs go
  upstream into `AFK-surf/invar` first, never as a workaround here.
- **Lines as a browser sets them.** An app of this library calls `ui::set_web_lines(true)` once as it starts: Invar's
  native line setting grows a line shorter than its face (`leading-none`) and seats its glyphs differently from CSS.
  The parity pictures are drawn so; a test that measures words of such a line gives its Tester the face's metrics
  (`Tester::tree(text=...)`) and `begun=fn() { ui::set_web_lines(true) }` (`dialog_lines_test.pion`).
- **Triggers and their leaf (`asChild`).** A component's `XxxTrigger` / `XxxClose` is `shadcn_parts::trigger_node` with
  a `TriggerSlot`, in one of two ways, as Radix's `asChild`: said `as_child` (`<DialogTrigger as_child><Button
  …/></DialogTrigger>`, where shadcn writes `asChild`), it makes no control and hands its slot to the one leaf made in
  it (none there: nothing to press; two: a fault); not said so (`<DialogTrigger>Open</DialogTrigger>`, a `label`
  shorthand where a label is said), it is its own control (a ContextMenuTrigger's own region) and what it holds is only
  drawn (a leaf there: a fault). The leaf is the control and keeps its role (a Button a button, a Link a link): triggers
  said `as_child` in one another hand it their slots as it is made, its own `on_press` first and then theirs from the
  innermost out, a key to its own handling and then their `on_key`, a context press to their `on_menu`, read out
  `expanded` / `controls` (a disclosure on a button, added with `View::says_over` on a link or toggle in place of
  `pressed`), `haspopup` (no press nudge), disabled as any slot says. One judgement decides
  whether the slots hold the leaf (`Leaf::live`: there, not on its way out, its chain clear of a second leaf): a press,
  a key, a context press, `disabled`, `expanded` and what is attached all go by it. An owner never touches the leaf: it
  says all of that on the slot and reads the leaf through it (`node()`: an anchor, read as it is used; `hovered()`,
  `pressed()`, `focus_shown()`), following them on a node of its own; `attach` hangs on the leaf only what a `headless`
  function asking for a node needs (`TooltipGroup::trigger`, disabled by the judgement it is given), never a key or
  context press handler. Where the focus goes back is the framework's (`headless::dialog`): what had it as the overlay
  opened, else what the person acted on to open it (the leaf pressed). Everything goes with the leaf. **Leaves** are
  every part a person can put in a trigger: Button, a Badge or an Item that presses (`shadcn_parts::pressable`),
  BreadcrumbLink and the links in words (`shadcn_parts::leaf`, `Leaf::made` and `Leaf::wire` round a `headless`
  control), Toggle and ToggleGroupItem (`toggle_leaf_test.pion`), and `Link` (HTML's `<a>`: no look of its own, the
  words of where it is). A part said `as_child` that is no trigger (`<Button as_child>`, `<Badge as_child>`, `<Item as_child>`: Radix's
  Slot, `shadcn_parts::look_child`) hands its leaf its look too, with its press and `disabled`: only a `Link` takes a
  look, from one part; `Leaf::made` is the one place a leaf is drawn, by the look handed to it or by its own
  (`as_child_look_test.pion`). Anything else under a trigger said `as_child` that can be pressed or take the focus (an
  Input, a Checkbox, a bare `headless` control) is a fault, found in the tree: no list of controls is kept. The faults
  are told by `assert_craft`; a slot's `on_press` cannot call off an outer one's (no `preventDefault`). Never give a
  component its own press-to-open wiring outside the slot. A trigger said `as_child` wraps its leaf in `View::contents`,
  so it introduces no layout box of its own.
  What a trigger or close tag makes of how it is written (the shorthand Button, nothing for an empty `as_child`, its
  own control named by `label` or by its words) is decided by `shadcn_parts::tag_made` alone, every tag going through it.
  `ContextMenuTrigger` is no trigger of this kind unless said `as_child`, as Radix's is an area
  and no control (no press, no key stop, not read out as a button): a box with `headless::context_menu` on it, what it
  holds pressing on its own; said `as_child`, its slot's `on_menu` goes to the leaf.
- **Two entry points.** A `*_node(parent, ...) -> view::View` builder taking getters (`() -> T`) and a PascalCase
  Pion-JSX tag with leading-dot enums. Run `python3 scripts/gen_facade.py` so the `shadcn` facade carries the tag, the
  package's types its signature names, and what the package marks `// @facade` on the line before it (doc lines and
  attributes may come between): a function that makes a prop's value (`text_piece(...)` for a `pieces` prop), a type
  an app names. An app imports `shadcn` alone. A tag's props, held by `gen_facade.py --check` (functions, `children`,
  `loc` and `parent` are no values and are held to nothing):
  1. JSX tags never declare `*_by` parameters: reactive props take a single-name `into x~ : view::Live[T] = .Is(dflt)`
     (or `into x? : view::Live[T]` when omission carries uncontrolled/inherited semantics, as `Dialog`'s `open`),
     accepting static values, signals, and `=>` getters under one name while `*_node` builders keep getter parameters.
     For enum `into ... : view::Live[E]` props, a bare leading-dot variant (`variant={.Outline}`), a signal, or a `=>`
     getter (`variant=>{ if dark { .Default } else { .Outline } }`, `variant=>{ match dark { true => .Default; false =>
     .Outline } }`) infers `E`. For a direct `if` value expression (`variant={if dark { ... }}`), qualify variants via
     the facade (`shadcn::ButtonVariant::Default` / `shadcn::ShadcnMode::Dark`) or use a `=>` getter; for a `match`
     expression, use a `=>` getter or bind a typed local (`let v : shadcn::ButtonVariant = match ...` then
     `variant={v}`);
  2. every non-exempt, non-function, non-fixed value prop is `into x : view::Live[T]`;
  3. a `disabled` the `*_node` takes, the tag takes too;
  4. a plain value (not `into ... : view::Live[...]`) is fixed as the part is made, and only by a choice written down: a name every
     category shares (the script's `FIXED_PROPS`: sizes, sides and their offsets, icon names, delays, `default_*`),
     or one the category says in its own `packages/shadcn_<category>/fixed_props` (`Tag.prop` or a name for all its
     tags, a line each, then `# why`); an item's identity (`value` on a tag that tells no `on_*change`) needs neither;
  5. a `cls` is `cls? : Array[tw::Style]`, on a tag whose part draws something, handed on to what makes it.
- **An instance's style (`cls`).** shadcn's `className` on one part is `cls={[tw::max_w_md, tw::bg(tw::amber_50)]}`:
  Tailwind's words as typed values (package `tw`, Invar alone, its theme's values generated from Tailwind's own
  `theme.css` by `packages/tw/scripts/gen_theme.py`), merged in the order written, the later word winning a field (a
  shorthand's sides each a field: `px(8), pl(2)` is left 2, right 8). A part that draws something takes `cls?` and
  reads it where it works out what it draws (`shadcn_parts::take_cls`, with the fields it reads; any other is a fault
  `assert_craft` tells): each property keeps one writer, the part's own recipe. A word said replaces the part's resting
  value; what changes with its state stays the part's (a hover's ground, the focus ring and edge, an invalid edge, the
  variant's rule for the dark theme over a colour said for both); an opacity multiplies its own (a disabled fade, a
  pulse), a move adds to its own (a press nudge); padding is each side over its own (an icon's or an action's room
  kept); size and radius go into its own derivation (a Button's frame, fill, ring and seat). A theme colour by name
  (`text_muted_foreground`) is resolved on the part's tokens and follows the theme; `dark(...)` says colours alone. No
  `cls`: nothing more is made or bound. Never read a node's value back to merge, keep a state's facts twice or add a box
  to take a `cls`. `tw` never holds (`gen_theme.py --check` holds its words' names): selectors of children or relations
  (`*:`, `[&>…]`, `group-*`, `has-*`: say `cls` on each part); CSS variables (a subtree's change is a `ShadcnProvider`'s
  local tokens); breakpoints (examples take the desktop's values and say so); a caller's state variants (`hover:`:
  where an upstream example sets a part's ground or edge under the pointer or the keys, `hover:bg-input/30`, the part
  takes a narrow style of that state, `Input`'s `hover_cls` / `focus_cls`, named in its category's `fixed_props` and
  read by `shadcn_parts::take_cls` with the fields that state may change: never a variant word in `tw`); a
  word for each palette colour and property (`bg(tw::amber_50)`, never `bg_amber_50`). A word is added only for an
  upstream example that writes it, onto a primitive that exists.
- **A style is data.** Every measure that changes with the style (heights, paddings, radius steps, type, gaps,
  shadows, durations, alphas of colour mixes) is a field of `shadcn_tokens::ShadcnScale`, read through
  `shadcn_tokens::tokens(v)` inside bindings or `tokens_now(v)` at creation; colours come from the theme's palette. A
  component holds no literal of its own: another style is another `ShadcnScale` value, never a change to a component
  (`button_measures_are_the_styles_data`).
- **One category, its own files.** Components are grouped as actions, forms, surfaces, overlays, navigation and data
  (packages `shadcn_<category>`). A new component touches only its category's files: its package, its scale in
  `shadcn_tokens/src/scale_<category>.pion` (a struct and a field of `<Category>Scale`), its parity cases in
  `scripts/cases/<category>.mjs` and their twins in `packages/shadcn_twins/src/parity_<category>.pion`, its section of
  its wave's `docs/parity/<wave>.md`; then it regenerates (`python3 scripts/gen_facade.py`: the facade and the README's
  table). A category's first component adds its package to the workspace's members, to `gen_facade.py`'s list, and to the
  `[dependencies]` of `packages/shadcn/pion.toml` and `packages/shadcn_twins/pion.toml` (`gen_facade.py` stops with
  what the facade's `pion.toml` lacks).
- **Corners are shadcn's.** The concentric-corner rule belongs to Apple-style UIs; it does not apply here. A radius
  is shadcn's value. Invar's smooth curve is the default. Set `circular_corners` on `ShadcnProvider` for CSS-style
  circular arcs. The default curve is an intentional difference in parity comparisons.
- **Room and focus.** Visuals keep shadcn's sizes; a press reaches a small control from round it (Invar's press reach).
  Keyboard focus draws the ring (`shadcn_parts::focus_ring`, `focus-visible` only: never on a pointer press, always on
  a text input that has the keys).
- **Motion.** Overlays come and go as shadcn's `animate-in` / `animate-out` do (their duration, CSS's `ease`, fade and
  zoom from 95 %, the side's slide); reduced motion (`tokens.reduced_motion`) keeps the fade and drops the movement.
  Sonner's toasts follow sonner instead: where motion is reduced they come, go and move along the stack at once (its
  `transition: none; animation: none`).
  Every overlay is shown with `shadcn_parts::overlay_show` (its changes told as `view::transition`s: a tree that moves
  only for a cause said, as `ui::run` and the Tester make it, lets a plain `View::show` go at once). What an open decides as
  it is taken (what the overlay goes beside, where the keys go first, where they go back to) is done in
  `shadcn_parts::each_open`, at each open it takes: as it is made and each time it is taken back on its way out. Tests take
  `ui::Tester::tree`'s defaults (never `transitions_only=false`, never `Tester::new`): a part shown or hidden at once is
  an `at_once` show, its change not wrapped in `view::transition`; a change wrapped in one says that what it moves
  makes its way there.

## 2. Gates (all must pass before a PR)

- Unit tests with `ui::Tester` for every component: pointer, keyboard and state transitions, disabled paths, and
  `shadcn_parts::assert_craft(t, label)` in each state that settles, light and dark. It is the only craft entry point;
  never `Tester::audit` / `light_audit` / `assert_clean`. Its one switch, `first_line=false` (an icon beside a block of
  lines sits on its first line), is on by default and off only where the reference itself centres its icon on the whole
  block (a toast's): the category's parity doc names those cases and why. No other rule of it is turned off. Anything that moves runs open and close frame by frame
  (`t.frame(ms=16.0)`) and asserts no single-frame jump, and that each way has frames part of the way (a fade read
  with `shadcn_parts::group_alpha_over`: a node's own `alpha` does not show a group's). A test given as evidence says
  whether it fails with the behaviour it pins taken out; take it out and run it once.
- Iterate on one package (`pionc test packages/<pkg>`); before pushing run `scripts/gates.sh` once: it is every gate
  CI runs and CI runs nothing else (the generators' `--check`, `packages/tw/scripts/gen_theme.py`'s among them; the hygiene gate over the files and over the branch's
  commits after `origin/main`; the org's CI policy linter over `.github/workflows`; the self-tests of the hygiene gate
  and the parity report; `fmt --check`, `check` and `test` of the workspace, the twins' tests among them; and the check
  and format of every package outside it, at any depth: `packages/shadcn_shots` and the showcase apps, which the
  workspace's own `check` never sees). A gate is added to that script, never to a workflow alone.
- **Pixel parity with the live reference.** Every difference from ui.shadcn.com is one kept on purpose, never one
  missed.
  1. Add the cases to `scripts/cases/<category>.mjs` (each control in each state), and the component to its wave in
     that file's `export const WAVES = {"<wave>": ["<slug>", ...]};` (read as a module, as the cases are; a category's own wave is named after it,
     `surfaces`, with its doc `docs/parity/surfaces.md`). Take the reference once: `node scripts/capture_ref.mjs --slug
     <slug>` (local Chrome over the DevTools protocol, no npm packages; never `playwright install` on a shared
     machine). A state the page cannot reach is set by script and marked `forced`. Every `<img>` in a case's element is
     kept as the browser drew it, alone, in `<slug>/<theme>/img/<case>-<n>.png` (its source, box and styles in
     `metrics.json`'s `images`); the twin shows that file (`ref_image(n)` in `packages/shadcn_twins`).
  2. Add the twin of every case to `packages/shadcn_twins/src/parity_<category>.pion` (same words, icon, variant, size, state;
     the twins are a workspace package with no host, built and checked on every OS by its tests: what a twin must draw
     is asserted there, before any picture)
     and draw them: `SHADCN_SHOTS_OUT=<dir> $PIONC run packages/shadcn_shots` (Geist and Geist Mono from
     `packages/shadcn_showcase/fonts`, the files the site carries, or `SHADCN_FONT_DIR`: without them nothing is drawn and
     the run fails). A twin's top left goes where the reference's
     control is in its cell: across where its words are (`laidAt`'s x) and down where its box is drawn (`controlAt`'s y), or where its box is drawn when it has no words (`case_place`); a body that is not the control measured says `centred=true` or `place`. A case placed so whose reference's metrics are not there is not drawn and fails the run (`place_of`): a twin put elsewhere would be a picture a device pixel off, said by nothing.
  3. Compare: `python3 scripts/parity_report.py --wave <wave> --cand <dir>`; it writes `shots/parity/` sheets
     (reference | Invar | heat map) and per-case metrics (an `INK` line where a word or icon box holds far less ink
     than the reference's, something not drawn; an `INK COLOUR` line where its ink's mean colour is off, words drawn
     paler or in another colour); `scripts/pixel_compare.py` compares any two pictures. The pictures
     for people: `--overview`, one sheet a component and theme (`<wave>-overview-<slug>-<theme>.png`, the reference's
     cells above Invar's, rows at most 5000 pixels wide).
  4. Read every row yourself. Fix each miss in the component (height, padding, radius, edge, ground, ink, type size and
     weight, icon size and stroke, gap, shadow, disabled look, focus ring) with a unit test pinning the value.
  5. Write `docs/parity/<wave>.md`: method, metrics, what was fixed, and every difference kept with its measured size
     and why. Never commit `shots/` pictures (regenerated from the commands; `.gitignore` keeps them out).
- One set of parity tools: give the shared scripts a case or a flag, never add a wave's own script. The report never
  passes on less than the wave (the cases `scripts/cases` defines, each theme), and an `INK` / `INK COLOUR` alarm
  fails it unless the wave's doc keeps it, its line in backticks beside the kept difference
  (`` `INK COLOUR light empty/basic` ``).
- Pictures compared as evidence ("unchanged", "the same as `main`") are compared by `scripts/parity_report.py` or
  `scripts/pixel_compare.py` (every channel), never by a script of one's own; a run that draws them prints the commit
  of the tree it drew, and the comparison's report starts with both sides' commits. "The same" counts only beside a
  control that shows the comparison can tell: one cell changed on purpose (a pixel of it) and reported as the one
  difference.
- "No worse than its base" is shown by one probe run on both commits: `python3 scripts/probe_compare.py --base
  origin/main --head HEAD --probe <test file printing PROBE lines> --package <pkg>` (a table, a row a measure).

## 3. Repository rules

- Write calls that return no `Result` as plain statements (`root.gap(8.0)`): no `|> ignore`, no `let _ =` (Invar's
  own rule).
- Reference and Invar pictures are both drawn on macOS, so the words are rasterised by the same system (the reference
  in a local Chrome, Invar with Apple Metal).
- Public MIT repository: no machine names, private paths, internal product names, tool or model names or personal
  data in code, comments, commits or PRs (`python3 scripts/check_hygiene.py` catches the mechanical cases; on a pull
  request CI also runs it over the branch's commits: their messages, trailers included, and every author and
  `Co-authored-by` one of the repository's people, by the GitHub noreply address listed in `PEOPLE` there: a name
  is never taken as evidence of who wrote a commit; an outside contributor's commits have their author rewritten by
  a maintainer before they merge, or the contributor is added to `PEOPLE` in that pull request).
- Pull requests merge by rebase, so the branch's commits land as they are, with their authors: squash the branch to
  one commit before it merges, its title the commit's title, its message with no tool or model trailer.
- `AFK-surf/invar` is pinned to one revision in the root `pion.toml` and the manifests in
  `packages/shadcn_parts/pion.toml`, `packages/shadcn_shots/pion.toml`, `packages/shadcn_showcase_app/pion.toml`
  and `packages/shadcn_showcase_web/pion.toml`. Update all five together with the root, shots and both showcase
  hosts' `pion.lock` files and keep `PION_SHA` in CI on the Pion revision that invar
  revision's own CI uses. The pull request that bumps it also clears what the new revision brings: each row of
  `docs/invar-gaps.md` and each test pinning a gap (`known_gap_*`, "waits for upstream") it fixes is turned round or
  taken out, with the upstream commit that fixed it (`check_hygiene.py` holds the gaps' rows to one each).
- CI: one job per OS, `timeout-minutes: 3`, aiming at 60 s; never split jobs or shard to dodge the limit. Only `main`
  saves caches (pull requests restore them) and `main` runs are never cancelled; the `ci-policy` job runs the org's
  pinned CI policy linter over `.github/workflows` on every push.
- Generated files: `packages/shadcn_tokens/src/palette_gen.pion` (`scripts/gen_tokens.py` from
  `scripts/upstream/*.css`), `packages/lucide/src/icons_gen.pion` (`packages/lucide/scripts/gen_lucide.py` from
  `packages/lucide/upstream/icons.json`, taken from the `lucide-react` tarball its sha512 holds),
  `packages/shadcn/src/shadcn.pion` and README.md's table of components (`scripts/gen_facade.py`). Edit the inputs,
  never the outputs.
- One complete feature a pull request, its tests with it; run every local gate before pushing (`scripts/gates.sh`).
- The root holds the repository's own files only (`check_hygiene.py`'s `ROOT_FILES`): a change's notes, ledgers,
  bundles and logs stay out of it.

## 4. The documentation site and its examples

- **Invar alone, never HTML.** The showcase (`packages/shadcn_showcase`) rebuilds ui.shadcn.com's component
  documentation one to one in Invar: its shell, every page's text and sections, its live examples with their code. No
  HTML, no web view, no `NativeView` (`site`, `page`): the web build (`packages/shadcn_showcase_web`) is the same app
  compiled to wasm32 and drawn on a canvas. The original's installation and CLI sections become this library's
  `pion.toml` and `import "shadcn"`; the Blocks and Charts galleries use the same shell and theme. Sponsors are left out.
- **An example is written once, in Pion-JSX, tag for tag as upstream writes it.** Every example a documentation page
  shows is a tag of its own, `pub fn ButtonDemo(parent : view::View) -> view::View { <ui::Row in={parent} ...>...
  </ui::Row> }` (upstream's `export function ButtonDemo()`), in `packages/shadcn_examples/src/<category>.pion` between
  `// @example <name>` and `// @end`. Its tags follow `apps/v4/examples/radix/<name>.tsx` one for one: a `div`'s
  flex classes are `ui::Row` / `ui::Col` props (`flex-wrap items-center gap-2`: `wrap align={.Middle} gap={8.0}`), bare
  text a `<shadcn::Span>`, an icon its `lucide` tag (`<ArrowUpIcon />`: `<lucide::ArrowUp />`), a part of words alone its shorthand throughout a page: `label="..."` on a control, which is also what a screen reader calls it (Button, Toggle, a trigger), `text="..."` on content that is no control (Badge, Label, Kbd, Span); either is only the shorthand for one piece of words, and given children, the children are all it holds. Its body is the root tag, after
  only the state it needs, as upstream's hooks come before its `return` (`let x = signals::signal(...)`, `signals::computed`,
  `ui::after(parent, ...)`), and the helpers upstream's file keeps beside it (`formatDate`, chrono-node's `parseDate`:
  `let parse_date = fn(raw : String) -> ... { ... }`, no loop): `gen_catalog.py` knows these and refuses any other statement. No view
  built by hand (`.box(fn`, `.row(`, `.gap(`), only the example root takes `in={parent}` and only the root of a
  `fn(p : view::View, ...) -> Unit` render callback takes `in={p}`, no loop (written out as upstream writes
  it), no closing `()`: `gen_catalog.py` refuses them. What the tags cannot say yet is not built by hand either: write
  the example as it should read and report the missing prop. The Code part shows the function whole with the imports
  it uses, as upstream's shows its file. The showcase shows it live (`example("button-demo")`) and the parity twins draw
  it beside the page's own preview, both taking it by its name from the one registry `gen_catalog.py` makes of the marks
  (`shadcn_examples::example_make` / `example_source`, `examples_gen.pion`): a page or a twin naming an example's
  function is refused, so what is shown, its Code and its twin cannot part. Dependencies
  go one way: `shadcn_showcase`, `shadcn_twins` and `shadcn_shots` depend on `shadcn_examples`, which depends on the `shadcn` facade,
  `tw` (an instance's `cls`) and `view` / `ui` only; no component package depends on any of them.
- **Translated previews.** The example takes `language~ : () -> String = fn() -> String { "ar" }`. Bind its root
  `DirectionProvider` with `dir` and each translated part through its live props. Keep state across changes. The
  preview gets its own language selector through `example_make_language`. A standalone example with its own selector
  keeps it inside the example. Run `python3 scripts/gen_catalog.py --check-snippets` with `PIONC` set to verify the
  complete source of each example in isolation.
- **The documentation page is the main reference.** A component's `docs` in `scripts/cases/<category>.mjs` names every
  example of its page in the page's order (`order`, as its `.mdx` lists them) and those not drawn here (`skip`);
  `capture_ref.mjs` takes each drawn preview's stage as case
  `docs-<name>`, and `parity_<category>.pion`'s `<category>_docs()` (the names: one for each example its pages show, in their order, held by `gen_catalog.py`) draws each on `shadcn_examples::stage`
  (`docs_case`). The preview pages' cases and the single-state cells (hover, focus, forced states) stay beside them, in
  the parity only.
- **What cannot be drawn yet is said so.** An example that needs a component not built yet, or a layout Invar
  cannot yet express, is a `Pending` block on its page with no parity cell; the PR of what it waits for adds both. An
  example that restyles a component by class names (`className="rounded-full"`) says it with the part's `cls`
  (`cls={[tw::rounded_full]}`); where the part takes no `cls` yet, it is drawn as the component draws it and the
  difference is written in the category's parity doc until it does.
- **How a category joins.** Its examples file in `packages/shadcn_examples/src/<category>.pion`; its pages in
  `packages/shadcn_showcase/src/docs_<category>.pion` (`pages_<category>()`: each page's title, description and
  sections from its `.mdx`, `Example(example("<name>"))` in the page's order); its components
  `done` in `catalog/components.json`; then `python3 scripts/gen_catalog.py` (the index, the dispatch to
  `pages_<category>()`, the examples' registry, `catalog.json`, `llms.txt`). Then its `docs` orders, its
  `<category>_docs()` twins, one capture and the parity report, as section 2 says. `gen_catalog.py --check` holds
  it all in CI.
- **The site's tests.** `showcase_test.pion` drives the site with `ui::Tester` (the overview, a planned page, a
  component's page and its code, the sidebar, the table of contents, the theme, the keyboard) and runs
  `shadcn_parts::assert_craft` light and dark; a new page adds its sections to them.
