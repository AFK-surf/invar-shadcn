# lucide

[Lucide](https://lucide.dev)'s icons for [Invar](https://github.com/AFK-surf/invar), drawn as `lucide-react` draws
them. It depends on Invar alone (`view`, `ui`, `paint`, `pixels`), not on any component library.

```
import "lucide"

<lucide::ArrowUp />                          // 24 across, the words' colour where it is, stroked 2 of 24
<lucide::Search size={16.0} color={0xff737373L} />
<lucide::Loader stroke_width={1.5} absolute_stroke_width />
```

- **One tag an icon**, named as Lucide names it: `lucide-react`'s `<ArrowUpIcon />` is `<lucide::ArrowUp />`. Six names
  Pion keeps for itself go by their `...Icon` name alone: `BoxIcon`, `ImportIcon`, `MapIcon`, `OptionIcon`,
  `TypeIcon`, `ViewIcon`. A name an icon had before (`AlertCircle`) is a tag too, drawing the icon it became
  (`CircleAlert`).
- **Props as `lucide-react`'s**: `size` (24 unless what holds it says otherwise), `color` / `color_by` (the words' colour
  where it is: `currentColor`), `fill_by`, `stroke_width` (2), `absolute_stroke_width`, and `ref_view`, given the
  icon's node as it is made.
- **What holds an icon** may say its size and colour for all it holds: `provide_size(v, size)` (a button's
  `[&_svg]:size-4`), `provide_ink(v, ink)` (its words' colour). An icon's own `size` / `color` come first.
- **A part that lays out by the icons made in it** (CSS's `has-[>svg]`) is told of each as it is made: `watch(v, on_made)`.
- **Only the icons a program draws are in it**: each icon is a tag and a function of its own (`arrow_up_paths()`, its path
  data), and the linker leaves out what no one calls. `paths_by_name("arrow-up")` looks one up by its kebab name, and so
  keeps every icon in a program that calls it.

The icons come from one `lucide-react` release (0.474.0, the one ui.shadcn.com draws with), taken in by
`scripts/gen_lucide.py --take <lucide-react-0.474.0.tgz>`, its sha512 held to npm's record; `upstream/icons.json` keeps
each icon's SVG elements and every name the release exports, and `scripts/gen_lucide.py` writes `src/icons_gen.pion` from
it (`--check`: it is current).

Lucide is under the ISC license, parts of it derived from Feather (MIT): see `LICENSE`.
