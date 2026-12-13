# Chat parity: Message, Bubble, Marker, Trace, Attachment, Code Block, Message Scroller

Every case below is the same part in the same state drawn twice: by ui.shadcn.com in Chrome and by Invar's native
renderer, both at 3x, both set in Geist (code in Geist Mono), compared pixel for pixel. Every difference left is listed with its measured
size and why it stays.

## Registry and documentation references

The Nova registry examples (`/preview/radix/<slug>-example`) provide the isolated states in the table below.
For each `docs-*` case, Chrome captures the corresponding preview on the documentation page.
Those pages use Rhea and a blue theme. Invar draws the same examples in Nova with a neutral palette.
The measured differences include the effects of those two styles on padding, corners and text wrapping.

## Method

As in [`w0.md`](w0.md): `node scripts/capture_ref.mjs --slug <slug>` takes each case of `scripts/cases/chat.mjs`;
`SHADCN_SHOTS_ONLY=<slug> SHADCN_SHOTS_OUT=<dir> $PIONC run packages/shadcn_shots` draws the twins of
`packages/shadcn_twins/src/parity_chat.pion`; `python3 scripts/parity_report.py --wave chat --cand <dir>` compares them.
A twin is its example's room (352 points across; a code block 832) with the part in it, so it stands where the
reference's part stands (`place`: the cell's `controlAt`).

86 isolated cells: Message 2 states, Bubble 11 (its content a link and a button: at rest, hovered, with the keys' focus),
Marker 10 (a link at rest and hovered, a button), Trace 8 (a line that is a link hovered and with the keys' focus; the
collapsible closed, hovered and open), Attachment 6 (its trigger with the keys' focus: the card's ring), Code Block 6,
light and dark.
Message Scroller has eleven documentation previews in each theme. Its scripted conversations also run in the interaction tests.

## Results

| Component | Cells | Median RMSE | Cells with any change outside words and icons | Largest such change |
| --- | ---: | ---: | ---: | --- |
| message | 4 | 5.3 | 0 | none |
| bubble | 22 | 12.1 | 2 | `button-focus` dark 1 365 px |
| marker | 20 | 4.3 | 4 | `separator` light 1 382 px |
| trace | 16 | 4.7 | 4 | `read-focus` dark 5 118 px |
| attachment | 12 | 11.1 | 12 | `idle` light 1 116 px |
| code-block | 12 | 15.3 | 12 | `small` dark 9 916 px |

Median RMSE over the 86 cells: 7.7.

## Fixed during the wave

- An attachment with media took its words' `px-2.5 py-2`; Chrome draws it with the media's `p-2` (that rule is later in
  the stylesheet), 2 points in on each side.
- An attachment's description took the content's `leading-tight` (15 points at `text-xs`); its own `text-xs` sets its
  line on itself (16), so a small attachment with a description is 47 high, not 46 (`size-sm`: its media and words
  were 1 point higher than Chrome's).
- The twins' code was set in the system's monospaced face: the parity tools now fetch Geist Mono with Geist (the files
  Google Fonts serves, as the documentation site sets its code) and give it to the code's face. The code blocks' median
  RMSE went from 33.9 to 15.3, and a small block's lines, 20.5 points apart in the other face, are 19.5 apart as Chrome's.
- Message and Marker twins stand where the reference's metrics put the control; an earlier drawing had been made with
  no reference beside it, its twins put where a case without metrics goes, a device pixel off: drawn again with the
  reference, Message's median RMSE is 5.3 (was 8.1) and Marker's 4.3 (was 4.8).
- Trace `read-hover` and `collapsible-hover`, dark: the reference had been taken with the line's words still muted, the
  hover's colour not yet there (its metrics said the foreground); taken again, they are the foreground, as the twins.
- The trace's collapsible content opens and closes as an accordion's (`animate-accordion-down` / `-up`): the
  navigation category's Collapsible content takes `opens`, the Accordion's own height motion (`opening_room`), so the
  closing has its frames too, with nothing written twice.
- A message scroller whose `auto_scroll` is turned on while it is at its end follows what comes from then (it was
  placed near its end, not at it, and followed nothing).

## Differences kept

| What | Measured | Why it stays |
| --- | --- | --- |
| Glyphs Geist Mono lacks | Code Block `plain`, `header`: `▲` drawn by each host's fallback (Chrome's larger and wider, so the rest of its line stands further on), `✓` alike; the blocks' lines in Geist Mono in both, their geometry (edges, header, paddings, lines' pitch) the same | A glyph not in the face is the host's to find; nothing of the component. |
| A line's baseline at a fraction of a point | Code Block: some lines 1 device pixel off Chrome's (`leading-relaxed`, 22.75 or 19.5 points a line: Chrome rounds each line's baseline to a whole pixel) | As for a box at a fraction of a point. |
| A box at a fraction of a point | Drawn where it is laid out, where Chrome draws it on a whole point: Marker `separator`, `separator-icon`, each `h-px` hairline 9.5 points down its 20 point row (`items-center`), Chrome's at 10 (1.5 device pixels lower; 1 382 / 868 px outside words and icons); a code block 213.25 points high (`header`, its bottom edge at 226.58: 1 device pixel lower than Chrome's, 5 120 px), 180.5 (`small`, 9 916 px) or 41.5 (Trace `collapsible-open`, 3 828 px); the words alike in both | docs/invar-gaps.md, "A box's painted edges are where it is laid out". |
| A round corner's curve | Attachment `file`, `size-default`, `size-sm`, `size-xs`, `trigger-focus`: every change outside words and icons (83 to 379 px a cell) lies on the card's four `rounded-xl` corners (their edge, and its ring where it has the keys' focus), the curve 1 to 2 device pixels off Chrome's along it | Kept on purpose: this library draws its round corners as Invar does, smooth (a superellipse, `paint/src/smooth.pion`), not as CSS's circle's arc; the radius lays out as given, only the curve differs. |
| A dashed edge's dashes | Attachment `idle`: dashes 4 points long with 1 point gaps where Chrome's are 3 and 2 (the same pitch, 5 points), 1 116 / 1 055 px outside words and icons | Invar draws each dash a width past its ends (docs/invar-gaps.md). |
| Message Scroller's button, to its end | Not among the cases: it goes there at once where shadcn's scrolls smoothly | A list gliding to its end follows nothing from there (docs/invar-gaps.md); at once it does. The test that the newest is followed after the button pins that behaviour, not the gap: with the button gliding it passes too. |
| Syntax colours | The 13 docs previews that highlight syntax or ANSI SGR (`code_field` JSON, `highlight` CSS/Python/TS/Bash, `terminal::TerminalModel` ANSI vs Shiki's GitHub theme in Chrome, plus Rhea vs Nova layout offset): `INK light code-block/docs-code-block-demo`, `INK COLOUR light code-block/docs-code-block-demo`, `INK dark code-block/docs-code-block-demo`, `INK COLOUR dark code-block/docs-code-block-demo`, `INK light code-block/docs-code-block-start-line`, `INK COLOUR light code-block/docs-code-block-start-line`, `INK dark code-block/docs-code-block-start-line`, `INK COLOUR dark code-block/docs-code-block-start-line`, `INK light code-block/docs-code-block-show-more`, `INK COLOUR light code-block/docs-code-block-show-more`, `INK dark code-block/docs-code-block-show-more`, `INK COLOUR dark code-block/docs-code-block-show-more`, `INK light code-block/docs-code-block-show-more-scroll`, `INK COLOUR light code-block/docs-code-block-show-more-scroll`, `INK dark code-block/docs-code-block-show-more-scroll`, `INK COLOUR dark code-block/docs-code-block-show-more-scroll`, `INK COLOUR light code-block/docs-code-block-tabs`, `INK dark code-block/docs-code-block-tabs`, `INK COLOUR dark code-block/docs-code-block-tabs`, `INK light code-block/docs-code-block-chat`, `INK COLOUR light code-block/docs-code-block-chat`, `INK dark code-block/docs-code-block-chat`, `INK COLOUR dark code-block/docs-code-block-chat`, `INK light code-block/docs-code-block-typeset`, `INK COLOUR light code-block/docs-code-block-typeset`, `INK dark code-block/docs-code-block-typeset`, `INK COLOUR dark code-block/docs-code-block-typeset`, `INK light code-block/docs-code-block-highlighting`, `INK COLOUR light code-block/docs-code-block-highlighting`, `INK dark code-block/docs-code-block-highlighting`, `INK COLOUR dark code-block/docs-code-block-highlighting`, `INK light code-block/docs-code-block-languages`, `INK COLOUR light code-block/docs-code-block-languages`, `INK dark code-block/docs-code-block-languages`, `INK COLOUR dark code-block/docs-code-block-languages`, `INK COLOUR light code-block/docs-code-block-ansi`, `INK COLOUR dark code-block/docs-code-block-ansi`, `INK light code-block/docs-code-block-streaming`, `INK COLOUR light code-block/docs-code-block-streaming`, `INK dark code-block/docs-code-block-streaming`, `INK COLOUR dark code-block/docs-code-block-streaming`, `INK light code-block/docs-code-block-markdown`, `INK COLOUR light code-block/docs-code-block-markdown`, `INK dark code-block/docs-code-block-markdown`, `INK COLOUR dark code-block/docs-code-block-markdown`, `INK COLOUR light code-block/docs-code-block-rtl`, `INK COLOUR dark code-block/docs-code-block-rtl` | Kept on purpose: Invar highlights with `code_field` / `highlight` / `terminal` using `CodePalette` and theme-aware ANSI colours rather than Shiki's GitHub theme palette. |
| Documentation page previews in Rhea vs Nova | `/docs/components/radix/code-block` renders its previews in Rhea (`styleName="radix-rhea"`: `bg-muted/50`, `px-4 py-4`, `rounded-xl`) while Invar draws Nova (`px-3 py-3`, `rounded-lg`, `dark:bg-input/30`; all 12 Nova `/preview/` cells pass with zero alarms): `INK COLOUR light code-block/docs-code-block-actions`, `INK COLOUR dark code-block/docs-code-block-actions`, `INK light code-block/docs-code-block-highlighted-lines`, `INK COLOUR light code-block/docs-code-block-highlighted-lines`, `INK dark code-block/docs-code-block-highlighted-lines`, `INK COLOUR dark code-block/docs-code-block-highlighted-lines`, `INK light code-block/docs-code-block-size`, `INK dark code-block/docs-code-block-size`, `INK dark code-block/docs-code-block-header`, `INK COLOUR dark code-block/docs-code-block-header`, `INK dark code-block/docs-code-block-floating-actions`, `INK COLOUR dark code-block/docs-code-block-floating-actions`, `INK dark code-block/docs-code-block-wrap`, `INK dark code-block/docs-code-block-height`, `INK COLOUR dark code-block/docs-code-block-height` | Kept on purpose: this library targets Nova; the Rhea docs surface differs from Nova's tokens (section "The reference" above). |
| Words set `leading-tight` / `leading-relaxed` | Attachment, Bubble: the lines' glyphs up to 2 device pixels nearer the middle of their lines than Chrome's | Lines shorter or taller than the face's own: the line setting's seat of the glyphs. |
| The light sweeping across a running title (`shimmer`) | Trace `running`, `docs-trace-steps` and Marker `shimmer`, `docs-marker-shimmer`: animated shimmer sweep caught at different phases between Chrome and the offscreen Metal frame (`INK COLOUR dark trace/running`: 42/255; `INK COLOUR dark trace/docs-trace-steps`: 25/255; `INK COLOUR light marker/shimmer`: 33/255; `INK COLOUR dark marker/shimmer`: 42/255; `INK COLOUR dark marker/docs-marker-shimmer`: 29/255) | Animated highlight sweep phase differs between live Chrome capture and offscreen frame. |
| Message Scroller's anchor on send | Not among the cases | Waits for Invar's `ListPlace::follow_from` to wait for its key (docs/invar-gaps.md). |
| Where a twin stands | Bubble `button-focus`: the box 1 device pixel lower than Chrome's (its top at 39.5 points, a fraction Chrome rounds up) | A fraction of a point (docs/invar-gaps.md). |
| A line that is a link, with the keys' focus | Trace `read-focus`: Chrome draws no ring round the link in its picture, though in the page the link has the focus and matches `:focus-visible` (read there); the twin draws the stylesheet's `*:has-[>[data-slot=trace-line]]:focus-visible:ring-3 ring-ring/50` (`INK COLOUR light trace/read-focus`, `INK COLOUR dark trace/read-focus`: the ring in the twin's words' box, 25 and 27 of 255 off) | Drawn as the stylesheet says; the reference's picture is kept as taken, its cell's difference that ring. |
| An underline's place | Marker `link`, `link-hover`: the underline 1 to 2 device pixels higher than Chrome's `underline-offset-3` | Invar draws a run's underline where the face says (docs/invar-gaps.md). |
| An attachment's trigger, under the card's parts | Not seen in a cell: made first in the card (so drawn under its actions, which stay pressable over it), it is the first of the card's controls the keys reach, where Chrome's (`z-10`, written last) comes after the actions | No stacking among siblings in Invar (docs/invar-gaps.md): drawn under them, it comes before them in the tree. |
| A trigger said `as_child` round an attachment's trigger | Not among the cases: the card one gap (8 points) wider than Chrome's | The trigger's own box among the card's parts (docs/invar-gaps.md, the shared layer's). |
| Where the message scroller's turns are said | Upstream writes `scrollAnchor` on each `MessageScrollerItem`; here `anchor` on `MessageScrollerContent`, asked of each message | The rows are made only near what shows (windowed): which messages start a turn must be data, not read off rows that may not be made. |
| Docs previews drawn in `base-rhea` + `theme-blue` on ui.shadcn.com vs Nova + Neutral here | Upstream chat docs pages render in `rhea` (`rounded-3xl py-2.5` bubbles) and `theme-blue` (blue primary bubbles vs Neutral black/white), plus same-origin local `assets/` instead of external Unsplash/avatar URLs: `INK COLOUR light attachment/docs-attachment-image`, `INK COLOUR dark attachment/docs-attachment-image`, `INK light bubble/docs-bubble-group-demo`, `INK COLOUR light bubble/docs-bubble-group-demo`, `INK COLOUR light bubble/docs-bubble-link-button`, `INK light bubble/docs-bubble-reactions`, `INK COLOUR light bubble/docs-bubble-reactions`, `INK light bubble/docs-bubble-popover`, `INK COLOUR light bubble/docs-bubble-popover`, `INK COLOUR dark bubble/docs-bubble-alignment`, `INK COLOUR dark bubble/docs-bubble-group-demo`, `INK COLOUR dark bubble/docs-bubble-link-button`, `INK COLOUR dark bubble/docs-bubble-reactions`, `INK COLOUR dark bubble/docs-bubble-collapsible`, `INK COLOUR dark bubble/docs-bubble-tooltip`, `INK COLOUR dark bubble/docs-bubble-popover`, `INK light message/docs-message-actions`, `INK light message/docs-message-attachment`, `INK COLOUR dark message/docs-message-avatar`, `INK COLOUR dark message/docs-message-group`, `INK COLOUR dark message/docs-message-header-footer`, `INK dark message/docs-message-actions`, `INK COLOUR dark message/docs-message-actions`, `INK dark message/docs-message-attachment`, `INK COLOUR dark message/docs-message-attachment` | Reference style/theme (`rhea` + `theme-blue` vs Nova Neutral) and local same-origin assets; every component's Nova parity is pinned by its registry example cells above. |
| `trace` and `message-scroller` docs previews styled in `radix-rhea` + `theme-blue bg-surface` upstream | Upstream `/docs/components/radix/trace` and `/docs/components/radix/message-scroller` render in `styleName="radix-rhea"` (and `theme-blue bg-surface` on every `message-scroller` preview), whereas this library draws Nova Neutral (`INK light trace/docs-trace-turn`, `INK dark trace/docs-trace-turn`; `INK light message-scroller/docs-message-scroller-anchoring`, `INK COLOUR light message-scroller/docs-message-scroller-anchoring`, `INK dark message-scroller/docs-message-scroller-anchoring`, `INK COLOUR dark message-scroller/docs-message-scroller-anchoring`, `INK light message-scroller/docs-message-scroller-group-chat`, `INK COLOUR light message-scroller/docs-message-scroller-group-chat`, `INK dark message-scroller/docs-message-scroller-group-chat`, `INK COLOUR dark message-scroller/docs-message-scroller-group-chat`, `INK light message-scroller/docs-message-scroller-previous-context`, `INK COLOUR light message-scroller/docs-message-scroller-previous-context`, `INK dark message-scroller/docs-message-scroller-previous-context`, `INK COLOUR dark message-scroller/docs-message-scroller-previous-context`, `INK light message-scroller/docs-message-scroller-streaming`, `INK COLOUR light message-scroller/docs-message-scroller-streaming`, `INK dark message-scroller/docs-message-scroller-streaming`, `INK COLOUR dark message-scroller/docs-message-scroller-streaming`, `INK light message-scroller/docs-message-scroller-opening-position`, `INK COLOUR light message-scroller/docs-message-scroller-opening-position`, `INK dark message-scroller/docs-message-scroller-opening-position`, `INK COLOUR dark message-scroller/docs-message-scroller-opening-position`, `INK light message-scroller/docs-message-scroller-load-history`, `INK COLOUR light message-scroller/docs-message-scroller-load-history`, `INK dark message-scroller/docs-message-scroller-load-history`, `INK COLOUR dark message-scroller/docs-message-scroller-load-history`, `INK light message-scroller/docs-message-scroller-animation`, `INK COLOUR light message-scroller/docs-message-scroller-animation`, `INK dark message-scroller/docs-message-scroller-animation`, `INK COLOUR dark message-scroller/docs-message-scroller-animation`, `INK light message-scroller/docs-message-scroller-commands`, `INK COLOUR light message-scroller/docs-message-scroller-commands`, `INK dark message-scroller/docs-message-scroller-commands`, `INK COLOUR dark message-scroller/docs-message-scroller-commands`, `INK light message-scroller/docs-message-scroller-visibility`, `INK COLOUR light message-scroller/docs-message-scroller-visibility`, `INK dark message-scroller/docs-message-scroller-visibility`, `INK COLOUR dark message-scroller/docs-message-scroller-visibility`, `INK light message-scroller/docs-message-scroller-scrollable`, `INK COLOUR light message-scroller/docs-message-scroller-scrollable`, `INK dark message-scroller/docs-message-scroller-scrollable`, `INK COLOUR dark message-scroller/docs-message-scroller-scrollable`) | Theme/style difference (`radix-rhea` + `theme-blue` vs Nova Neutral), not a component gap. |

## Every cell

| Case | Theme | RMSE | Changed > 16 | Outside words and icons (px > 16, 3x) |
| --- | --- | ---: | ---: | ---: |
| `message/end` | dark | 7.1 | 0.50 % | 0 |
| `message/end` | light | 7.6 | 0.51 % | 0 |
| `message/start-muted` | dark | 3.3 | 0.26 % | 0 |
| `message/start-muted` | light | 3.6 | 0.16 % | 0 |
| `bubble/align-end` | dark | 8.3 | 0.73 % | 0 |
| `bubble/align-end` | light | 8.9 | 0.74 % | 0 |
| `bubble/button-focus` | dark | 6.3 | 1.25 % | 1365 |
| `bubble/button-focus` | light | 6.4 | 1.25 % | 1357 |
| `bubble/button-hover` | dark | 3.3 | 0.53 % | 0 |
| `bubble/button-hover` | light | 3.0 | 0.51 % | 0 |
| `bubble/default` | dark | 14.3 | 1.55 % | 0 |
| `bubble/default` | light | 15.5 | 1.57 % | 0 |
| `bubble/destructive` | dark | 5.7 | 1.40 % | 0 |
| `bubble/destructive` | light | 7.9 | 1.24 % | 0 |
| `bubble/link` | dark | 5.7 | 0.29 % | 0 |
| `bubble/link` | light | 6.1 | 0.29 % | 0 |
| `bubble/multiline-start` | dark | 19.7 | 3.02 % | 0 |
| `bubble/multiline-start` | light | 21.9 | 3.00 % | 0 |
| `bubble/muted` | dark | 14.9 | 2.06 % | 0 |
| `bubble/muted` | light | 16.5 | 1.89 % | 0 |
| `bubble/outline` | dark | 18.3 | 2.15 % | 0 |
| `bubble/outline` | light | 18.7 | 2.15 % | 0 |
| `bubble/secondary` | dark | 16.9 | 2.23 % | 0 |
| `bubble/secondary` | light | 17.7 | 2.05 % | 0 |
| `bubble/tinted-end` | dark | 11.7 | 1.82 % | 0 |
| `bubble/tinted-end` | light | 12.6 | 1.67 % | 0 |
| `marker/border` | dark | 3.9 | 0.65 % | 0 |
| `marker/border` | light | 3.6 | 0.62 % | 0 |
| `marker/button` | dark | 3.4 | 0.36 % | 0 |
| `marker/button` | light | 3.2 | 0.33 % | 0 |
| `marker/default` | dark | 4.1 | 0.42 % | 0 |
| `marker/default` | light | 3.8 | 0.39 % | 0 |
| `marker/icon` | dark | 3.9 | 0.42 % | 0 |
| `marker/icon` | light | 3.6 | 0.38 % | 0 |
| `marker/joined` | dark | 2.7 | 0.45 % | 0 |
| `marker/joined` | light | 2.5 | 0.39 % | 0 |
| `marker/link` | dark | 13.9 | 1.04 % | 0 |
| `marker/link` | light | 12.9 | 1.00 % | 0 |
| `marker/link-hover` | dark | 22.2 | 1.07 % | 0 |
| `marker/link-hover` | light | 22.6 | 1.07 % | 0 |
| `marker/separator` | dark | 4.7 | 1.03 % | 1382 |
| `marker/separator` | light | 4.5 | 1.01 % | 1382 |
| `marker/separator-icon` | dark | 5.3 | 1.16 % | 868 |
| `marker/separator-icon` | light | 5.0 | 1.11 % | 868 |
| `marker/spinner` | dark | 5.6 | 0.66 % | 0 |
| `marker/spinner` | light | 5.0 | 0.58 % | 0 |
| `trace/collapsible` | dark | 3.0 | 0.43 % | 0 |
| `trace/collapsible` | light | 2.8 | 0.39 % | 0 |
| `trace/collapsible-hover` | dark | 4.8 | 0.52 % | 0 |
| `trace/collapsible-hover` | light | 4.9 | 0.52 % | 0 |
| `trace/collapsible-open` | dark | 3.0 | 0.73 % | 3828 |
| `trace/collapsible-open` | light | 2.3 | 0.43 % | 1945 |
| `trace/read` | dark | 4.6 | 0.71 % | 0 |
| `trace/read` | light | 4.3 | 0.63 % | 0 |
| `trace/read-focus` | dark | 13.1 | 6.17 % | 5118 |
| `trace/read-focus` | light | 11.7 | 6.09 % | 5110 |
| `trace/read-hover` | dark | 7.3 | 0.83 % | 0 |
| `trace/read-hover` | light | 7.4 | 0.83 % | 0 |
| `trace/running` | dark | 6.1 | 1.06 % | 0 |
| `trace/running` | light | 7.2 | 1.08 % | 0 |
| `trace/searched` | dark | 4.6 | 0.74 % | 0 |
| `trace/searched` | light | 4.2 | 0.69 % | 0 |
| `attachment/file` | dark | 10.7 | 1.07 % | 249 |
| `attachment/file` | light | 11.5 | 1.05 % | 168 |
| `attachment/idle` | dark | 11.5 | 1.45 % | 1055 |
| `attachment/idle` | light | 12.1 | 1.47 % | 1116 |
| `attachment/size-default` | dark | 10.6 | 1.01 % | 249 |
| `attachment/size-default` | light | 11.3 | 1.00 % | 168 |
| `attachment/size-sm` | dark | 6.7 | 0.45 % | 245 |
| `attachment/size-sm` | light | 7.3 | 0.43 % | 167 |
| `attachment/size-xs` | dark | 10.0 | 0.69 % | 103 |
| `attachment/size-xs` | light | 10.8 | 0.69 % | 83 |
| `attachment/trigger-focus` | dark | 11.8 | 1.23 % | 335 |
| `attachment/trigger-focus` | light | 12.4 | 1.24 % | 379 |
| `code-block/destructive` | dark | 14.7 | 2.02 % | 273 |
| `code-block/destructive` | light | 18.8 | 2.03 % | 227 |
| `code-block/header` | dark | 14.8 | 1.40 % | 5120 |
| `code-block/header` | light | 15.7 | 1.40 % | 5019 |
| `code-block/plain` | dark | 19.1 | 1.23 % | 155 |
| `code-block/plain` | light | 20.4 | 1.24 % | 78 |
| `code-block/small` | dark | 10.1 | 1.25 % | 9916 |
| `code-block/small` | light | 10.6 | 0.97 % | 4991 |
| `code-block/small-destructive` | dark | 9.4 | 1.38 % | 273 |
| `code-block/small-destructive` | light | 12.0 | 1.39 % | 227 |
| `code-block/wrap` | dark | 19.9 | 2.15 % | 155 |
| `code-block/wrap` | light | 21.3 | 2.16 % | 83 |

## Interactive documentation previews

The 3× Metal run compares the live documentation stage with the matching example on the Nova stage.
Each column gives RGB RMSE, the percentage of pixels differing by more than 16, and the count and
percentage over that threshold outside text and icon boxes. The interaction tests exercise states
that the opening screenshot cannot show.
The site uses Rhea and blue for these previews. The Invar examples retain Nova and Neutral.

| Example | Light | Dark | Observations |
| --- | --- | --- | --- |
| `attachment-states` | 11.03 / 1.76% / 27485 (0.961%) | 8.73 / 1.79% / 30297 (1.060%) | The page behind the Nova cards and the idle dash pattern differ. The five rows include cancellation, removal and retry. |
| `bubble-demo` | 52.52 / 8.37% / 21007 (0.666%) | 46.99 / 13.78% / 75714 (2.400%) | Nova uses neutral primary fills and tighter padding. The grouped rows and reaction pills shift vertically with each line. `INK light bubble/docs-bubble-demo` `INK COLOUR light bubble/docs-bubble-demo` `INK COLOUR dark bubble/docs-bubble-demo` |
| `bubble-variants` | 44.86 / 10.82% / 89091 (1.597%) | 42.64 / 12.49% / 108910 (1.953%) | Nova uses a neutral tint. Its type metrics change wrapping in the ghost bubble and the vertical positions of both reactions. `INK light bubble/docs-bubble-variants` `INK COLOUR light bubble/docs-bubble-variants` `INK dark bubble/docs-bubble-variants` `INK COLOUR dark bubble/docs-bubble-variants` |
| `message-demo` | 44.72 / 7.45% / 44884 (1.422%) | 44.20 / 11.01% / 74975 (2.375%) | The Nova bubble padding changes row heights and moves the receipt, grouped reply, reaction and typing indicator. `INK light message/docs-message-demo` `INK dark message/docs-message-demo` `INK COLOUR dark message/docs-message-demo` |
| `trace-demo` | 39.27 / 4.80% / 4573 (0.154%) | 36.76 / 11.38% / 78958 (2.667%) | Nova uses an outlined code block and its own button corners. The diff starts open and Replay walks through the three commands and two sources. `INK COLOUR dark trace/docs-trace-demo` |
| `message-scroller-demo` | 26.01 / 2.98% / 39718 (0.961%) | 23.34 / 3.24% / 50504 (1.222%) | The neutral Nova card has a bordered composer and a muted footer. Its read-only queue streams four answers in the interaction test. `INK light message-scroller/docs-message-scroller-demo` `INK dark message-scroller/docs-message-scroller-demo` `INK COLOUR dark message-scroller/docs-message-scroller-demo` |
| `attachment-demo` | 27.80 / 11.02% / 291513 (10.411%) | 27.01 / 11.24% / 297810 (10.635%) | The three portrait slots reuse the bundled header artwork in place of external photos. These thumbnails dominate the difference. Tests cancel the 64% upload and remove the code file independently. |
| `marker-demo` | 2.65 / 0.28% / 1204 (0.060%) | 2.86 / 0.29% / 1204 (0.060%) | All four rows are present. Separator placement differs by a fraction of a point. The running row shows a spinner with static text. |
