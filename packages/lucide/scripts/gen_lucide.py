#!/usr/bin/env python3
"""Lucide's icons for Invar: every icon of one `lucide-react` release, as the release draws it.

  python3 packages/lucide/scripts/gen_lucide.py --take <lucide-react-X.tgz>   # take the release in (its sha512 held)
  python3 packages/lucide/scripts/gen_lucide.py                                # write src/icons_gen.pion
  python3 packages/lucide/scripts/gen_lucide.py --check                        # the written file is current

`upstream/icons.json` keeps what was taken: each icon's SVG elements (`dist/esm/icons/<name>.js`'s `__iconNode`) and
every name the release exports an icon by (`ArrowUp`, `ArrowUpIcon`, the names an icon had before). The generated file
has, for each icon, its path data (`arrow_up_paths`) and its tag (`ArrowUp`: `lucide-react`'s `ArrowUpIcon`; the six
whose names Pion keeps for itself, `Box`, `Import`, `Map`, `Option`, `Type`, `View`, by their `...Icon` name), a tag for
each name an icon had before (`AlertCircle`, calling `CircleAlert`), and `paths_by_name` to look one up by its kebab
name (it brings every icon into a binary that calls it).
"""
import base64
import hashlib
import io
import json
import os
import re
import sys
import tarfile

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(PKG, "upstream", "icons.json")
OUT = os.path.join(PKG, "src", "icons_gen.pion")
# The `lucide-react` release ui.shadcn.com draws with (shadcn/ui's apps/v4/package.json), and its npm `dist.integrity`.
VERSION = "0.474.0"
INTEGRITY = "sha512-CmghgHkh0OJNmxGKWc0qfPJCYHASPMVSyGY8fj3xgk4v84ItqDg64JNKFZn5hC6E0vHi6gxnbCgwhyVB09wQtA=="
SOURCE = f"lucide-react {VERSION} dist/esm (ISC)"
# Names Pion keeps for itself (a type, a constructor): their icons go by their `...Icon` name alone.
RESERVED = {"Box", "Import", "Map", "Option", "Type", "View"}


def num(v):
    return fmt(float(v))


def fmt(v):
    s = f"{round(v, 4):.4f}".rstrip("0").rstrip(".")
    return "0" if s in ("", "-0") else s


def element(kind, a):
    """SVG element `kind` with attributes `a` as path data (what `pixels::svg_path` reads)."""
    f = lambda k, dflt=0.0: float(a.get(k, dflt))
    if kind == "path":
        return a["d"]
    if kind == "circle":
        cx, cy, r = f("cx"), f("cy"), f("r")
        return f"M{fmt(cx - r)} {fmt(cy)}a{fmt(r)} {fmt(r)} 0 1 0 {fmt(2 * r)} 0a{fmt(r)} {fmt(r)} 0 1 0 {fmt(-2 * r)} 0Z"
    if kind == "ellipse":
        cx, cy, rx, ry = f("cx"), f("cy"), f("rx"), f("ry")
        return (f"M{fmt(cx - rx)} {fmt(cy)}a{fmt(rx)} {fmt(ry)} 0 1 0 {fmt(2 * rx)} 0"
                f"a{fmt(rx)} {fmt(ry)} 0 1 0 {fmt(-2 * rx)} 0Z")
    if kind == "line":
        return f"M{num(a['x1'])} {num(a['y1'])}L{num(a['x2'])} {num(a['y2'])}"
    if kind == "rect":
        x, y, w, h = f("x"), f("y"), f("width"), f("height")
        rx = f("rx", a.get("ry", 0.0))
        ry = f("ry", rx)
        if rx <= 0:
            return f"M{fmt(x)} {fmt(y)}h{fmt(w)}v{fmt(h)}h{fmt(-w)}Z"
        return (f"M{fmt(x + rx)} {fmt(y)}H{fmt(x + w - rx)}A{fmt(rx)} {fmt(ry)} 0 0 1 {fmt(x + w)} {fmt(y + ry)}"
                f"V{fmt(y + h - ry)}A{fmt(rx)} {fmt(ry)} 0 0 1 {fmt(x + w - rx)} {fmt(y + h)}H{fmt(x + rx)}"
                f"A{fmt(rx)} {fmt(ry)} 0 0 1 {fmt(x)} {fmt(y + h - ry)}V{fmt(y + ry)}A{fmt(rx)} {fmt(ry)} 0 0 1 {fmt(x + rx)} {fmt(y)}Z")
    if kind in ("polyline", "polygon"):
        v = [fmt(float(t)) for t in re.findall(r"-?\d*\.?\d+", a["points"])]
        d = "M" + " L".join(f"{x} {y}" for x, y in zip(v[0::2], v[1::2]))
        return d + ("Z" if kind == "polygon" else "")
    raise ValueError(f"unsupported element {kind}")


def pascal(name):
    return "".join(p[:1].upper() + p[1:] for p in name.split("-"))


def snake(name):
    return name.replace("-", "_")


def take(tgz):
    """The release in the tarball `tgz` (its sha512 held to INTEGRITY), written to `upstream/icons.json`."""
    raw = open(tgz, "rb").read()
    got = "sha512-" + base64.b64encode(hashlib.sha512(raw).digest()).decode()
    if got != INTEGRITY:
        raise SystemExit(f"{tgz}: {got}, not lucide-react {VERSION}'s {INTEGRITY}")
    tar = tarfile.open(fileobj=io.BytesIO(raw))
    read = lambda p: tar.extractfile("package/" + p).read().decode("utf-8")
    if json.loads(read("package.json"))["version"] != VERSION:
        raise SystemExit(f"{tgz} is not lucide-react {VERSION}")
    icons = {}
    for m in tar.getmembers():
        g = re.fullmatch(r"package/dist/esm/icons/([\w-]+)\.js", m.name)
        if not g:
            continue
        js = tar.extractfile(m).read().decode("utf-8")
        body = re.search(r"const __iconNode = \[(.*?)\];", js, re.S)
        if not body:
            continue
        nodes = []
        for kind, attrs in re.findall(r'\[\s*"(\w+)",\s*\{([^}]*)\}\s*\]', body.group(1)):
            nodes.append([kind, {k: v for k, v in re.findall(r'(\w+):\s*"([^"]*)"', attrs) if k != "key"}])
        if not nodes:
            raise SystemExit(f"no elements in {g.group(1)}")
        icons[g.group(1)] = nodes
    names = {}
    for block, f in re.findall(r"export \{([^}]*)\} from './icons/([\w-]+)\.js';", read("dist/esm/lucide-react.js")):
        for n in re.findall(r"default as (\w+)", block):
            if not n.startswith("Lucide") and f in icons:
                names[n] = f
    data = {"source": SOURCE, "integrity": INTEGRITY, "icons": icons, "names": dict(sorted(names.items()))}
    with open(SRC, "w", encoding="utf-8") as out:
        json.dump(data, out, indent=0, sort_keys=True)
        out.write("\n")
    print(f"took {len(icons)} icons, {len(names)} names")


def render():
    data = json.load(open(SRC, encoding="utf-8"))
    if data["source"] != SOURCE or data["integrity"] != INTEGRITY:
        raise SystemExit(f"{SRC} is {data['source']}, not {SOURCE}")
    icons, names = data["icons"], data["names"]
    lines = [
        f"// Generated by scripts/gen_lucide.py from upstream/icons.json ({SOURCE}, {len(icons)} icons).",
        "// Do not edit by hand.",
        "",
        "import \"view\"",
        "",
    ]
    for name in sorted(icons):
        lines.append(f"/// Lucide's `{name}`: its path data on its 24-unit grid, one path an element.")
        lines.append(f"pub fn {snake(name)}_paths() -> Array[String] {{")
        lines.append("  [")
        for kind, attrs in icons[name]:
            lines.append(f'    "{element(kind, attrs)}",')
        lines.append("  ]")
        lines.append("}")
        lines.append("")
    params = [
        "  parent : view::View,",
        "  size? : Double,",
        "  color? : Int64,",
        "  color_by? : () -> Int64,",
        "  fill_by? : () -> Int64,",
        "  stroke_width~ : Double = 2.0,",
        "  absolute_stroke_width~ : Bool = false,",
        "  ref_view? : (view::View) -> Unit,",
        "  loc~ : String = \"\",",
        ") -> view::View {",
    ]
    passed = ("size?=size, color?=color, color_by?=color_by, fill_by?=fill_by, stroke_width~, absolute_stroke_width~, "
              "ref_view?=ref_view, loc~")
    for name in sorted(icons):
        tag = pascal(name)
        own = tag if tag not in RESERVED else tag + "Icon"
        lines += [f"/// `<{own} />`: Lucide's `{name}` (`lucide-react`'s `{tag}Icon`)." , f"pub fn {own}("] + params + [
            f"  icon_node(parent, {snake(name)}_paths, {passed})", "}", ""]
    for tag, name in names.items():
        if tag.endswith("Icon") or tag == pascal(name):
            continue
        own = pascal(name) if pascal(name) not in RESERVED else pascal(name) + "Icon"
        lines += [f"/// `<{tag} />`: Lucide's former name for `{name}` (`<{own} />`).", f"pub fn {tag}("] + params + [
            f"  {own}(parent, {passed})", "}", ""]
    kebab = {}
    for tag, name in names.items():
        if tag.endswith("Icon") and tag[:-4] in names:
            continue
        k = re.sub(r"(?<!^)(?=[A-Z])|(?<=[A-Za-z])(?=[0-9])", "-", tag).lower()
        kebab.setdefault(k, name)
    for name in icons:
        kebab[name] = name
    lines += [
        "/// The path data of the icon Lucide calls `name` (`\"arrow-up\"`, or a name it had before), none for a name it",
        "/// has not: every icon is kept in a binary that calls this, where a tag or a `*_paths` brings its own alone.",
        "pub fn paths_by_name(name : String) -> Array[String] {",
        "  match name {",
    ]
    for k in sorted(kebab):
        lines.append(f'    "{k}" => {snake(kebab[k])}_paths()')
    lines += ["    _ => []", "  }", "}", ""]
    return "\n".join(lines)


def main(argv):
    if len(argv) >= 2 and argv[0] == "--take":
        take(argv[1])
    text = render()
    if "--check" in argv:
        if not os.path.exists(OUT) or open(OUT, encoding="utf-8").read() != text:
            raise SystemExit(f"{OUT} is not current: run python3 packages/lucide/scripts/gen_lucide.py")
        print("lucide ok")
        return
    with open(OUT, "w", encoding="utf-8") as out:
        out.write(text)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main(sys.argv[1:])
