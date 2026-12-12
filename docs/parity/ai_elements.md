# AI Elements preview comparison

The source is shadcn/ui at `c666d3cf`. The reference is the live documentation in Chrome.
Capture each route with `node scripts/capture_ref.mjs --slug <route>`, draw the stages with
`SHADCN_SHOTS_ONLY=ai-elements/ $PIONC run packages/shadcn_shots`, then run
`python3 scripts/parity_report.py --wave ai_elements --cand shots/cells`. Both sides use macOS at 3×.

## Measurements

All 64 cells have the reference dimensions. Each number is the percentage of pixels where at least one channel
differs by more than 16 out of 255. The last two columns exclude the reference text and icon boxes with a two-point margin.

| Preview | Light | Dark | Outside glyphs, light | Outside glyphs, dark |
| --- | ---: | ---: | ---: | ---: |
| `chain-of-thought-demo` | 3.041% | 3.527% | 0.003% | 0.003% |
| `chat-demo` | 1.608% | 2.234% | 0.032% | 0.380% |
| `checkpoint-demo` | 3.201% | 4.771% | 0.186% | 0.343% |
| `confirmation-demo` | 0.284% | 0.275% | 0.000% | 0.000% |
| `context-demo` | 0.369% | 0.379% | 0.000% | 0.000% |
| `file-tree-demo` | 1.405% | 4.724% | 0.000% | 0.000% |
| `inline-citation-demo` | 6.408% | 7.945% | 0.000% | 0.132% |
| `message-pattern` | 4.084% | 16.737% | 0.208% | 10.039% |
| `model-selector-demo` | 1.574% | 6.240% | 0.880% | 1.338% |
| `plan-demo` | 3.622% | 4.128% | 0.243% | 0.249% |
| `plan-description` | 6.017% | 6.058% | 0.129% | 0.131% |
| `prompt-input-demo` | 1.574% | 6.240% | 0.880% | 1.338% |
| `queue-demo` | 3.685% | 4.127% | 0.241% | 0.248% |
| `queue-descriptions` | 0.484% | 0.515% | 0.000% | 0.000% |
| `reasoning-demo` | 5.770% | 6.153% | 0.486% | 0.487% |
| `reasoning-duration` | 0.124% | 0.144% | 0.000% | 0.000% |
| `sources-demo` | 3.671% | 4.189% | 1.118% | 1.131% |
| `stack-trace-demo` | 4.773% | 5.108% | 1.088% | 1.100% |
| `stack-trace-frames` | 2.173% | 2.191% | 0.000% | 0.000% |
| `subagent-demo` | 6.088% | 6.514% | 1.241% | 1.259% |
| `subagent-running` | 1.522% | 1.578% | 0.001% | 0.001% |
| `subagent-details` | 4.711% | 5.546% | 0.107% | 0.108% |
| `suggestion-demo` | 2.712% | 6.491% | 0.977% | 4.644% |
| `task-demo` | 3.444% | 4.024% | 0.006% | 0.006% |
| `terminal-demo` | 3.474% | 24.082% | 0.115% | 3.242% |
| `terminal-error` | 3.640% | 36.665% | 0.150% | 3.630% |
| `test-results-demo` | 3.980% | 12.175% | 2.116% | 10.104% |
| `test-results-suites` | 1.636% | 1.642% | 0.757% | 0.765% |
| `tool-demo` | 2.820% | 8.986% | 0.171% | 3.141% |
| `tool-states` | 0.396% | 0.395% | 0.000% | 0.000% |
| `tool-sheet` | 0.344% | 0.322% | 0.000% | 0.000% |
| `tool-approval` | 0.284% | 0.274% | 0.000% | 0.000% |

## Visual review

The stage centres each preview at its source width. Chat uses the full 800-point stage without extra padding.
The file tree adds 16 points on the left per level. Every row ends at the same right edge, including the
selected file two levels down. During a reasoning replay, a manual expansion or collapse takes precedence
over the automatic close at completion. Citation triggers flow with the three paragraphs.
The message example includes the code header, line number and copy action.

The live page uses the Rhea style. The library uses the Nova components described in [Chat](chat.md).
Bubble padding, corner curves, the outlined controls and the dark code surface differ. The largest change is the
dark terminal error block. Its lighter Nova ground covers the output area, and the wrapped lines start at Nova’s
inset. Running text is static until a text shimmer primitive is available. The scripted conversation, selection
menus and agent detail use fictional data. In particular the shorter agent label moves the second badge.

The table records every ink warning from the two runs. Ratios are the least ink in any reference glyph box.
Colour is the largest mean channel difference on a 0–255 scale.

| Warning | Measurement | Reason |
| --- | ---: | --- |
| `INK light ai-elements/inline-citation/docs-inline-citation-demo` | 0.108× | Native word wrapping and inline hover triggers shift the citation labels. |
| `INK light ai-elements/message/docs-message-pattern` | 0.365× | Nova code padding and native syntax colours. |
| `INK COLOUR light ai-elements/message/docs-message-pattern` | 134.0/255 | Nova code padding and native syntax colours. |
| `INK light ai-elements/plan/docs-plan-description` | 0.572× | The description wraps above the plan rows. |
| `INK light ai-elements/reasoning/docs-reasoning-demo` | 0.209× | Trace body wraps at different glyph advances, shifting the reply. |
| `INK COLOUR light ai-elements/reasoning/docs-reasoning-demo` | 168.5/255 | Trace body wraps at different glyph advances, shifting the reply. |
| `INK light ai-elements/subagent/docs-subagent-details` | 0.000× | Fictional model name shortens the first badge. |
| `INK COLOUR dark ai-elements/chain-of-thought/docs-chain-of-thought-demo` | 35.6/255 | Nova bubble and trace spacing move the reference glyph boxes. |
| `INK COLOUR dark ai-elements/checkpoint/docs-checkpoint-demo` | 57.7/255 | Nova bubble padding shifts the marker and restore button. |
| `INK COLOUR dark ai-elements/file-tree/docs-file-tree-demo` | 34.3/255 | Nova selected-file ground and disclosure icons. |
| `INK dark ai-elements/inline-citation/docs-inline-citation-demo` | 0.331× | Native word wrapping and inline hover triggers shift the citation labels. |
| `INK COLOUR dark ai-elements/inline-citation/docs-inline-citation-demo` | 93.5/255 | Native word wrapping and inline hover triggers shift the citation labels. |
| `INK dark ai-elements/message/docs-message-pattern` | 0.365× | Nova code padding and native syntax colours. |
| `INK COLOUR dark ai-elements/message/docs-message-pattern` | 106.4/255 | Nova code padding and native syntax colours. |
| `INK COLOUR dark ai-elements/plan/docs-plan-demo` | 28.7/255 | Nova bubble and trace spacing move the reference glyph boxes. |
| `INK dark ai-elements/plan/docs-plan-description` | 0.585× | The description wraps above the plan rows. |
| `INK COLOUR dark ai-elements/queue/docs-queue-demo` | 32.7/255 | Nova bubble and trace spacing move the reference glyph boxes. |
| `INK dark ai-elements/reasoning/docs-reasoning-demo` | 0.223× | Trace body wraps at different glyph advances, shifting the reply. |
| `INK COLOUR dark ai-elements/reasoning/docs-reasoning-demo` | 152.7/255 | Trace body wraps at different glyph advances, shifting the reply. |
| `INK COLOUR dark ai-elements/sources/docs-sources-demo` | 36.3/255 | Nova bubble and trace spacing move the reference glyph boxes. |
| `INK COLOUR dark ai-elements/stack-trace/docs-stack-trace-demo` | 32.2/255 | Nova bubble and trace spacing move the reference glyph boxes. |
| `INK dark ai-elements/subagent/docs-subagent-details` | 0.000× | Fictional model name shortens the first badge. |
| `INK COLOUR dark ai-elements/subagent/docs-subagent-details` | 43.4/255 | Fictional model name shortens the first badge. |
| `INK COLOUR dark ai-elements/task/docs-task-demo` | 26.8/255 | Nova bubble and trace spacing move the reference glyph boxes. |
| `INK COLOUR dark ai-elements/terminal/docs-terminal-demo` | 36.5/255 | Nova code surface, padding and line placement. |
| `INK dark ai-elements/terminal/docs-terminal-error` | 0.248× | Nova code surface and error output wrapping. |
| `INK COLOUR dark ai-elements/terminal/docs-terminal-error` | 66.5/255 | Nova code surface and error output wrapping. |
| `INK COLOUR dark ai-elements/test-results/docs-test-results-demo` | 41.1/255 | Nova code surface, padding and line placement. |
| `INK COLOUR dark ai-elements/tool/docs-tool-demo` | 28.8/255 | Nova code surface, padding and line placement. |
