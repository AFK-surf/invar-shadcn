#!/usr/bin/env python3
"""Generate packages/shadcn_tokens/src/palette_gen.pion from shadcn/ui's theme CSS variables.

The inputs are scripts/upstream/<base>.css: the `:root` and `.dark` blocks shadcn/ui (MIT) writes into an app's
globals.css for a base colour, taken verbatim from upstream's `apps/v4/registry/themes.ts`. Colours are converted
from OKLCH to sRGB 0xRRGGBBAA once, here (each channel clipped to sRGB as a browser draws an out-of-gamut colour), so
the Pion package carries plain constants and pays no colour maths at runtime.

  python3 scripts/gen_tokens.py                      # rewrite the generated Pion file
  python3 scripts/gen_tokens.py --check              # fail when it is stale
  python3 scripts/gen_tokens.py --sync <themes.ts> --rev <sha>
                                                     # refresh scripts/upstream/*.css from an upstream checkout

Adding a base colour (stone, zinc, ...) is adding its name to BASE_COLORS and running --sync then the generator.
"""
import math
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UPSTREAM = os.path.join(ROOT, "scripts", "upstream")
OUT = os.path.join(ROOT, "packages", "shadcn_tokens", "src", "palette_gen.pion")

# The base colours carried (shadcn's `baseColor`), in the order of the Pion enum.
BASE_COLORS = ["neutral"]

# Every CSS variable of a theme, in the order of the Pion struct. `radius` is a length, the rest colours.
COLOURS = [
    "background", "foreground", "card", "card-foreground", "popover", "popover-foreground", "primary",
    "primary-foreground", "secondary", "secondary-foreground", "muted", "muted-foreground", "accent",
    "accent-foreground", "destructive", "border", "input", "ring", "chart-1", "chart-2", "chart-3", "chart-4",
    "chart-5", "sidebar", "sidebar-foreground", "sidebar-primary", "sidebar-primary-foreground", "sidebar-accent",
    "sidebar-accent-foreground", "sidebar-border", "sidebar-ring",
]

# ---------------------------------------------------------------- colour maths


def _oklab_to_linear(l, a, b):
    l_ = l + 0.3963377774 * a + 0.2158037573 * b
    m_ = l - 0.1055613458 * a - 0.0638541728 * b
    s_ = l - 0.0894841775 * a - 1.2914855480 * b
    l3, m3, s3 = l_ ** 3, m_ ** 3, s_ ** 3
    return (
        4.0767416621 * l3 - 3.3077115913 * m3 + 0.2309699292 * s3,
        -1.2684380046 * l3 + 2.6097574011 * m3 - 0.3413193965 * s3,
        -0.0041960863 * l3 - 0.7034186147 * m3 + 1.7076147010 * s3,
    )


def _enc(v):
    v = min(1.0, max(0.0, v))
    e = 12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055
    return int(round(e * 255.0)) & 0xFF


def oklch(l, c, h, alpha=1.0):
    """OKLCH -> 0xRRGGBBAA, each sRGB channel clipped (as Chrome draws an out-of-gamut colour)."""
    rad = math.radians(h)
    r, g, b = _oklab_to_linear(l, c * math.cos(rad), c * math.sin(rad))
    a = int(round(min(1.0, max(0.0, alpha)) * 255.0))
    return (_enc(r) << 24) | (_enc(g) << 16) | (_enc(b) << 8) | a


def parse_colour(s):
    m = re.fullmatch(r"oklch\(\s*([0-9.]+)(%?)\s+([0-9.]+)\s+([0-9.]+)\s*(?:/\s*([0-9.]+)(%?))?\s*\)", s.strip())
    if not m:
        raise ValueError(f"not an oklch() colour: {s}")
    l = float(m.group(1)) / (100.0 if m.group(2) else 1.0)
    c, h = float(m.group(3)), float(m.group(4))
    a = 1.0
    if m.group(5) is not None:
        a = float(m.group(5)) / (100.0 if m.group(6) else 1.0)
    return oklch(l, c, h, a)


def parse_length(s):
    m = re.fullmatch(r"([0-9.]+)(rem|px)", s.strip())
    if not m:
        raise ValueError(f"not a length: {s}")
    return float(m.group(1)) * (16.0 if m.group(2) == "rem" else 1.0)

# ---------------------------------------------------------------- upstream CSS


def read_blocks(path):
    """{selector: {var: value}} of a CSS file of `:root { --x: v; }` / `.dark { ... }` blocks."""
    text = open(path, encoding="utf-8").read()
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    out = {}
    for sel, body in re.findall(r"([^{}]+)\{([^{}]*)\}", text):
        decls = {}
        for k, v in re.findall(r"--([a-z0-9-]+)\s*:\s*([^;]+);", body):
            decls[k] = v.strip()
        out[sel.strip()] = decls
    return out


def sync(themes_ts, rev):
    src = open(themes_ts, encoding="utf-8").read()
    for base in BASE_COLORS:
        i = src.index(f'name: "{base}"')
        blocks = {}
        for mode in ("light", "dark"):
            j = src.index(f"{mode}: {{", i)
            k = src.index("}", j)
            pairs = re.findall(r'^\s*"?([a-z0-9-]+)"?\s*:\s*"([^"]+)"', src[j + len(mode) + 3:k], flags=re.M)
            blocks[mode] = pairs
        lines = [
            f"/* shadcn/ui (MIT) apps/v4/registry/themes.ts @ {rev}: base colour `{base}`, verbatim. */",
            "/* Regenerate: python3 scripts/gen_tokens.py --sync <themes.ts> --rev <sha>. */",
            ":root {",
        ]
        lines += [f"  --{k}: {v};" for k, v in blocks["light"]]
        lines += ["}", "", ".dark {"]
        lines += [f"  --{k}: {v};" for k, v in blocks["dark"]]
        lines += ["}", ""]
        with open(os.path.join(UPSTREAM, f"{base}.css"), "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        print(f"wrote scripts/upstream/{base}.css")

# ---------------------------------------------------------------- Pion


def field(name):
    return name.replace("-", "_")


def render():
    out = [
        "// Generated by scripts/gen_tokens.py from scripts/upstream/*.css (shadcn/ui, MIT). Do not edit by hand.",
        "// Every colour is sRGB 0xRRGGBBAA; the upstream OKLCH value is beside it.",
        "",
    ]
    radii = {}
    for base in BASE_COLORS:
        blocks = read_blocks(os.path.join(UPSTREAM, f"{base}.css"))
        light, dark = blocks[":root"], blocks[".dark"]
        radii[base] = parse_length(light["radius"])
        for mode, decls in (("light", light), ("dark", {**light, **dark})):
            out.append(f"fn palette_{mode}_{base}() -> ShadcnPalette {{")
            out.append("  ShadcnPalette::{")
            for name in COLOURS:
                if name not in decls:
                    raise SystemExit(f"{base} {mode}: --{name} missing upstream")
                out.append(f"    {field(name)}: 0x{parse_colour(decls[name]):08X}L, // {decls[name]}")
            out.append("  }")
            out.append("}")
            out.append("")
    out.append("/// The palette of `mode` on `base`.")
    out.append("pub fn palette_of(mode : ShadcnMode, base : ShadcnBaseColor) -> ShadcnPalette {")
    out.append("  match (mode, base) {")
    for base in BASE_COLORS:
        cap = base.capitalize()
        out.append(f"    (Light, {cap}) => palette_light_{base}()")
        out.append(f"    (Dark, {cap}) => palette_dark_{base}()")
    out.append("  }")
    out.append("}")
    out.append("")
    out.append("/// The theme's `--radius` of `base` in points (the step every `rounded-*` class is a multiple of).")
    out.append("pub fn radius_of(base : ShadcnBaseColor) -> Double {")
    out.append("  match base {")
    for base in BASE_COLORS:
        out.append(f"    {base.capitalize()} => {radii[base]!r}")
    out.append("  }")
    out.append("}")
    return "\n".join(out) + "\n"


def main(argv):
    if "--sync" in argv:
        i = argv.index("--sync")
        rev = argv[argv.index("--rev") + 1] if "--rev" in argv else "unknown"
        sync(argv[i + 1], rev)
    text = render()
    if "--check" in argv:
        cur = open(OUT, encoding="utf-8").read() if os.path.exists(OUT) else ""
        if cur != text:
            print(f"{os.path.relpath(OUT, ROOT)} is stale: run python3 scripts/gen_tokens.py", file=sys.stderr)
            return 1
        print("tokens ok")
        return 0
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"wrote {os.path.relpath(OUT, ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
