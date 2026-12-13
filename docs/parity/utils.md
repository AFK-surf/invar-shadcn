# Scroll Fade & Shimmer preview comparison

The source is shadcn/ui at `c666d3cf`. The reference is the live documentation in Chrome.
Capture each route with `node scripts/capture_ref.mjs --slug <route>`, draw the stages with
`SHADCN_SHOTS_ONLY=utils/ $PIONC run packages/shadcn_shots`, then run
`python3 scripts/parity_report.py --wave utils --cand shots/cells`. Both sides use macOS at 3×.

## Scroll Fade measurements

All 14 cells (including `scroll-fade-rtl`) have the reference dimensions. Each number is the percentage of pixels where
at least one channel differs by more than 16 out of 255. The last two columns exclude the reference text and icon boxes
with a two-point margin.

| Preview | Light | Dark | Outside glyphs, light | Outside glyphs, dark |
| --- | ---: | ---: | ---: | ---: |
| `scroll-fade-demo` | 0.150% | 0.217% | 0.033% | 0.032% |
| `scroll-fade-overflow` | 0.522% | 0.983% | 0.338% | 0.335% |
| `scroll-fade-horizontal` | 0.187% | 0.276% | 0.048% | 0.047% |
| `scroll-fade-edge` | 1.413% | 2.519% | 0.201% | 0.254% |
| `scroll-fade-size` | 0.557% | 0.939% | 0.092% | 0.091% |
| `scroll-fade-none` | 1.058% | 11.282% | 0.715% | 10.453% |
| `scroll-fade-rtl` | 0.440% | 0.530% | 0.044% | 0.043% |

## Shimmer measurements

All 18 cells (9 previews, light and dark) have the reference dimensions and match text placement (`outside-glyphs t16`
is `0.000%` on 16/18 cells and `0.096%` on `shimmer-marker`).

| Preview | Light | Dark | Outside glyphs, light | Outside glyphs, dark |
| --- | ---: | ---: | ---: | ---: |
| `shimmer-demo` | 0.20% | 0.23% | 0.000% | 0.000% |
| `shimmer-marker` | 0.38% | 0.30% | 0.096% | 0.096% |
| `shimmer-color` | 0.32% | 0.34% | 0.000% | 0.000% |
| `shimmer-duration` | 0.40% | 0.37% | 0.000% | 0.000% |
| `shimmer-spread` | 0.69% | 0.70% | 0.000% | 0.000% |
| `shimmer-angle` | 0.27% | 0.18% | 0.000% | 0.000% |
| `shimmer-once` | 0.48% | 0.49% | 0.000% | 0.000% |
| `shimmer-none` | 0.09% | 0.10% | 0.000% | 0.000% |
| `shimmer-rtl` | 0.46% | 0.44% | 0.000% | 0.000% |

## Visual review

Each of the Scroll Fade frames uses the current theme’s border colour around the masked viewport. A one-point
inset separates the 16-point outer radius from the 15-point inner radius. Switching themes updates both
layers in place. Item gaps and padding are six points.
The demo fades only at the end on its first frame, the overflow example shows all three items, and the
disabled viewport keeps the final visible row sharp. The four edge previews follow physical edges in LTR, and
`scroll-fade-rtl` mirrors the horizontal scroll fade in RTL with zero alarms.

Two live Scroll Fade examples differ from the checked source. The edge tag rows use the source’s `rounded-xl px-4`
(16 points per side), placing later labels farther right than the live preview. The disabled example uses
`w-full max-w-xs` (320 points) like the size example. The captured page shrinks it to the caption width
(about 202 points). The label positions account for the Scroll Fade ink warnings. The remaining edge pixels include
Invar’s smooth corners and the native mask.

All nine Shimmer previews (`demo`, `marker`, `color`, `duration`, `spread`, `angle`, `once`, `none`, `rtl`) render at
the reference geometry and ink density (`ink 0.885..1.144`). Because Shimmer animates a moving highlight band across
the text, the instant captured in Chrome and the offscreen Metal frame sit at different sweep phases, which accounts
for the six `INK COLOUR` alarms below (`shimmer-none` and `shimmer-angle` have 0 colour delta).

| Warning | Measurement | Reason |
| --- | ---: | --- |
| `INK light utils/scroll-fade/docs-scroll-fade-edge` | 0.471× | Wider tag padding in the selected source revision. |
| `INK COLOUR light utils/scroll-fade/docs-scroll-fade-edge` | 107.7/255 | Wider tag padding in the selected source revision. |
| `INK light utils/scroll-fade/docs-scroll-fade-none` | 0.000× | Full-width frame in the selected source revision. |
| `INK COLOUR dark utils/scroll-fade/docs-scroll-fade-edge` | 29.8/255 | Wider tag padding in the selected source revision. |
| `INK COLOUR dark utils/scroll-fade/docs-scroll-fade-none` | 99.0/255 | Full-width frame in the selected source revision. |
| `INK COLOUR light utils/shimmer/docs-shimmer-marker` | 74.0/255 | Animated shimmer highlight sweep phase differs between live Chrome capture and offscreen frame. |
| `INK COLOUR light utils/shimmer/docs-shimmer-color` | 29.0/255 | Animated shimmer highlight sweep phase differs between live Chrome capture and offscreen frame. |
| `INK COLOUR light utils/shimmer/docs-shimmer-spread` | 49.4/255 | Animated shimmer highlight sweep phase differs between live Chrome capture and offscreen frame. |
| `INK COLOUR dark utils/shimmer/docs-shimmer-demo` | 48.5/255 | Animated shimmer highlight sweep phase differs between live Chrome capture and offscreen frame. |
| `INK COLOUR dark utils/shimmer/docs-shimmer-spread` | 74.1/255 | Animated shimmer highlight sweep phase differs between live Chrome capture and offscreen frame. |
| `INK COLOUR dark utils/shimmer/docs-shimmer-once` | 75.1/255 | Animated shimmer highlight sweep phase differs between live Chrome capture and offscreen frame. |
