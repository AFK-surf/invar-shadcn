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
- **Reuse before writing.** Behaviour comes from `invar/headless` (`headless::button`, `TextField`, `dialog`,
  `selector`, `overlay`, ...), placement from `View::beside`, motion from `invar/motion`. Parts two or more packages
  share (the focus ring, Lucide icons, words, the press nudge, overlay presence, the floating layer, the craft gate,
  test probes) live in `packages/shadcn_parts` and nowhere else. Missing framework primitives and behaviour bugs go
  upstream into `AFK-surf/invar` first, never as a workaround here.
- **Two entry points.** A `*_node(parent, ...) -> view::View` builder taking getters (`() -> T`) and a PascalCase
  Pion-JSX tag whose props use `into x~ : view::Live[T]` + `x_by? : () -> T` and leading-dot enums. Run
  `python3 scripts/gen_facade.py` so the `shadcn` facade carries the tag.
- **A style is data.** Every measure that changes with the style (heights, paddings, radius steps, type, gaps,
  shadows, durations) is a field of `shadcn_tokens::ShadcnScale`, read through `shadcn_tokens::tokens(v)` inside
  bindings or `tokens_now(v)` at creation; colours come from the theme's palette. A component holds no literal of its
  own: another style is another `ShadcnScale` value, never a change to a component (`button_measures_are_the_styles_data`).
- **Corners are shadcn's.** The concentric-corner rule belongs to Apple-style UIs; it does not apply here.
- **Room and focus.** Visuals keep shadcn's sizes; a press reaches a small control from round it (Invar's press reach).
  Keyboard focus draws the ring (`shadcn_parts::focus_ring`, `focus-visible` only: never on a pointer press, always on
  a text input that has the keys).
- **Motion.** Overlays come and go as shadcn's `animate-in` / `animate-out` do (their duration, CSS's `ease`, fade and
  zoom from 95 %, the side's slide); reduced motion (`tokens.reduced_motion`) keeps the fade and drops the movement.

## 2. Gates (all must pass before a PR)

- Unit tests with `ui::Tester` for every component: pointer, keyboard and state transitions, disabled paths, and
  `shadcn_parts::assert_craft(t, label)` in each state that settles, light and dark. It is the only craft entry point;
  never `Tester::audit` / `light_audit` / `assert_clean`. Anything that moves runs open and close frame by frame
  (`t.frame(ms=16.0)`) and asserts no single-frame jump.
- `pionc fmt --check`, `pionc check`, `pionc test` on the workspace; iterate on one package
  (`pionc test --package <pkg>`) and run the whole workspace once before pushing.
- Generated files are current: `python3 scripts/gen_tokens.py --check`, `gen_lucide.py --check`,
  `gen_facade.py --check`; `python3 scripts/check_hygiene.py`.
- **Pixel parity with the live reference.** Every difference from ui.shadcn.com is one kept on purpose, never one
  missed.
  1. Add the cases to `scripts/shadcn_cases.mjs` (each control in each state) and take the reference once:
     `node scripts/capture_ref.mjs --slug <slug>` (local Chrome over the DevTools protocol, no npm packages; never
     `playwright install` on a shared machine). A state the page cannot reach is set by script and marked `forced`.
  2. Add the twin of every case to `packages/shadcn_shots/src/parity.pion` (same words, icon, variant, size, state)
     and draw them: `SHADCN_SHOTS_OUT=<dir> $PIONC run packages/shadcn_shots`.
  3. Compare: `python3 scripts/parity_report.py --wave <wave> --cand <dir>`; it writes `shots/parity/` sheets
     (reference | Invar | heat map) and per-case metrics; `scripts/pixel_compare.py` compares any two pictures.
  4. Read every row yourself. Fix each miss in the component (height, padding, radius, edge, ground, ink, type size and
     weight, icon size and stroke, gap, shadow, disabled look, focus ring) with a unit test pinning the value.
  5. Write `docs/parity/<wave>.md`: method, metrics, what was fixed, and every difference kept with its measured size
     and why. Never commit `shots/` pictures (regenerated from the commands; `.gitignore` keeps them out).
- One set of parity tools: give the shared scripts a case or a flag, never add a wave's own script.

## 3. Repository rules

- Public MIT repository: no machine names, private paths, internal product names, tool or model names or personal
  data in code, comments, commits or PRs (`python3 scripts/check_hygiene.py` catches the mechanical cases).
- `AFK-surf/invar` is pinned to one revision in `pion.toml` (`[workspace.dependencies]`) and
  `packages/shadcn_shots/pion.toml`; bump both together and keep `PION_SHA` in CI on the Pion revision that invar
  revision's own CI uses.
- CI: one job per OS, `timeout-minutes: 3`, aiming at 60 s; never split jobs or shard to dodge the limit. Only `main`
  saves caches (pull requests restore them) and `main` runs are never cancelled; the `ci-policy` job runs the org's
  pinned CI policy linter over `.github/workflows` on every push.
- Generated files: `packages/shadcn_tokens/src/palette_gen.pion` (`scripts/gen_tokens.py` from
  `scripts/upstream/*.css`), `packages/shadcn_parts/src/lucide_gen.pion` (`scripts/gen_lucide.py` from
  `scripts/upstream/lucide.json`), `packages/shadcn/src/shadcn.pion` (`scripts/gen_facade.py`). Edit the inputs, never
  the outputs.
- One complete feature a pull request, its tests with it; run every local gate before pushing.
