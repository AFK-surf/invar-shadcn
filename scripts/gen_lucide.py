#!/usr/bin/env python3
"""Generate packages/shadcn_parts/src/lucide_gen.pion from scripts/upstream/lucide.json. Standard library only.

lucide.json holds the Lucide (ISC) icons shadcn/ui draws here, as lucide-static's `icon-nodes.json` gives them (each
icon a list of SVG elements on a 24-unit grid, stroked 2 units wide, round caps and joins). Every element becomes one
or more contours (curves and arcs flattened to within 0.02 units), drawn as invar `paint` strokes.

  python3 scripts/gen_lucide.py          # rewrite the generated file
  python3 scripts/gen_lucide.py --check  # fail when it is stale
  python3 scripts/gen_lucide.py --add <icon-nodes.json> <name>...   # copy more icons in from a lucide-static release
"""
import json
import math
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "scripts", "upstream", "lucide.json")
OUT = os.path.join(ROOT, "packages", "shadcn_parts", "src", "lucide_gen.pion")
TOL = 0.02


def flat_cubic(p0, p1, p2, p3, out):
    def dist(p, a, b):
        ax, ay = a
        bx, by = b
        px, py = p
        dx, dy = bx - ax, by - ay
        n = dx * dx + dy * dy
        if n == 0:
            return math.hypot(px - ax, py - ay)
        t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / n))
        return math.hypot(px - (ax + t * dx), py - (ay + t * dy))

    def rec(a, b, c, d, depth):
        if depth > 12 or max(dist(b, a, d), dist(c, a, d)) <= TOL:
            out.append(d)
            return
        ab = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        bc = ((b[0] + c[0]) / 2, (b[1] + c[1]) / 2)
        cd = ((c[0] + d[0]) / 2, (c[1] + d[1]) / 2)
        abc = ((ab[0] + bc[0]) / 2, (ab[1] + bc[1]) / 2)
        bcd = ((bc[0] + cd[0]) / 2, (bc[1] + cd[1]) / 2)
        m = ((abc[0] + bcd[0]) / 2, (abc[1] + bcd[1]) / 2)
        rec(a, ab, abc, m, depth + 1)
        rec(m, bcd, cd, d, depth + 1)

    rec(p0, p1, p2, p3, 0)


def arc_to_cubics(x1, y1, rx, ry, phi, fa, fs, x2, y2):
    """SVG elliptical arc (endpoint form) as cubic Béziers."""
    if rx == 0 or ry == 0:
        return [((x1, y1), (x2, y2), (x2, y2), (x2, y2))]
    rx, ry = abs(rx), abs(ry)
    cp, sp = math.cos(math.radians(phi)), math.sin(math.radians(phi))
    dx, dy = (x1 - x2) / 2, (y1 - y2) / 2
    x1p, y1p = cp * dx + sp * dy, -sp * dx + cp * dy
    lam = (x1p * x1p) / (rx * rx) + (y1p * y1p) / (ry * ry)
    if lam > 1:
        rx, ry = rx * math.sqrt(lam), ry * math.sqrt(lam)
    num = rx * rx * ry * ry - rx * rx * y1p * y1p - ry * ry * x1p * x1p
    den = rx * rx * y1p * y1p + ry * ry * x1p * x1p
    co = math.sqrt(max(0.0, num / den)) if den else 0.0
    if fa == fs:
        co = -co
    cxp, cyp = co * rx * y1p / ry, -co * ry * x1p / rx
    cx = cp * cxp - sp * cyp + (x1 + x2) / 2
    cy = sp * cxp + cp * cyp + (y1 + y2) / 2

    def ang(ux, uy, vx, vy):
        a = math.atan2(ux * vy - uy * vx, ux * vx + uy * vy)
        return a

    t1 = ang(1, 0, (x1p - cxp) / rx, (y1p - cyp) / ry)
    dt = ang((x1p - cxp) / rx, (y1p - cyp) / ry, (-x1p - cxp) / rx, (-y1p - cyp) / ry)
    if not fs and dt > 0:
        dt -= 2 * math.pi
    elif fs and dt < 0:
        dt += 2 * math.pi
    n = max(1, int(math.ceil(abs(dt) / (math.pi / 2))))
    seg = dt / n
    k = 4 / 3 * math.tan(seg / 4)
    out = []
    t = t1

    def pt(a):
        x, y = rx * math.cos(a), ry * math.sin(a)
        return (cp * x - sp * y + cx, sp * x + cp * y + cy)

    def dv(a):
        x, y = -rx * math.sin(a), ry * math.cos(a)
        return (cp * x - sp * y, sp * x + cp * y)

    for _ in range(n):
        p0, p3 = pt(t), pt(t + seg)
        d0, d3 = dv(t), dv(t + seg)
        out.append((p0, (p0[0] + k * d0[0], p0[1] + k * d0[1]), (p3[0] - k * d3[0], p3[1] - k * d3[1]), p3))
        t += seg
    return out


def parse_path(d):
    toks = re.findall(r"[A-Za-z]|-?(?:\d+\.?\d*|\.\d+)(?:e-?\d+)?", d)
    i = 0
    contours = []
    pts = []
    cur = (0.0, 0.0)
    start = cur
    cmd = None
    last_ctrl = None

    def num():
        nonlocal i
        v = float(toks[i])
        i += 1
        return v

    def flag():
        # arc flags may be packed ("01")
        nonlocal i
        t = toks[i]
        if len(t) > 1 and t[0] in "01" and not t.startswith("0."):
            toks[i] = t[1:]
            return int(t[0])
        i += 1
        return int(float(t))

    def finish(closed):
        nonlocal pts
        if len(pts) >= 2:
            if closed and pts[-1] == pts[0]:
                pts.pop()
            contours.append((pts, closed))
        pts = []

    while i < len(toks):
        if re.fullmatch(r"[A-Za-z]", toks[i]):
            cmd = toks[i]
            i += 1
            if cmd in "Zz":
                finish(True)
                cur = start
                last_ctrl = None
                continue
        rel = cmd.islower()
        c = cmd.upper()
        ox, oy = cur if rel else (0.0, 0.0)
        if c == "M":
            finish(False)
            cur = (ox + num(), oy + num())
            start = cur
            pts = [cur]
            cmd = "l" if rel else "L"
            last_ctrl = None
        elif c == "L":
            cur = (ox + num(), oy + num())
            pts.append(cur)
            last_ctrl = None
        elif c == "H":
            cur = ((cur[0] if rel else 0.0) + num(), cur[1])
            pts.append(cur)
            last_ctrl = None
        elif c == "V":
            cur = (cur[0], (cur[1] if rel else 0.0) + num())
            pts.append(cur)
            last_ctrl = None
        elif c in "CS":
            if c == "C":
                p1 = (ox + num(), oy + num())
            else:
                p1 = (2 * cur[0] - last_ctrl[0], 2 * cur[1] - last_ctrl[1]) if last_ctrl else cur
            p2 = (ox + num(), oy + num())
            p3 = (ox + num(), oy + num())
            flat_cubic(cur, p1, p2, p3, pts)
            last_ctrl = p2
            cur = p3
        elif c == "Q":
            q = (ox + num(), oy + num())
            p3 = (ox + num(), oy + num())
            p1 = (cur[0] + 2 / 3 * (q[0] - cur[0]), cur[1] + 2 / 3 * (q[1] - cur[1]))
            p2 = (p3[0] + 2 / 3 * (q[0] - p3[0]), p3[1] + 2 / 3 * (q[1] - p3[1]))
            flat_cubic(cur, p1, p2, p3, pts)
            last_ctrl = None
            cur = p3
        elif c == "A":
            rx, ry, phi = num(), num(), num()
            fa, fs = flag(), flag()
            p = (ox + num(), oy + num())
            for a, b, cc, dd in arc_to_cubics(cur[0], cur[1], rx, ry, phi, fa, fs, p[0], p[1]):
                flat_cubic(a, b, cc, dd, pts)
            cur = p
            last_ctrl = None
        else:
            raise ValueError(f"unsupported path command {cmd} in {d}")
    finish(False)
    return contours


def circle(cx, cy, r):
    pts = []
    d = 0.0
    k = 4 / 3 * math.tan(math.pi / 8)
    quads = [((cx + r, cy), (cx + r, cy + k * r), (cx + k * r, cy + r), (cx, cy + r)),
             ((cx, cy + r), (cx - k * r, cy + r), (cx - r, cy + k * r), (cx - r, cy)),
             ((cx - r, cy), (cx - r, cy - k * r), (cx - k * r, cy - r), (cx, cy - r)),
             ((cx, cy - r), (cx + k * r, cy - r), (cx + r, cy - k * r), (cx + r, cy))]
    pts = [quads[0][0]]
    for q in quads:
        flat_cubic(*q, pts)
    pts.pop()
    return [(pts, True)]


def rect(x, y, w, h, rx, ry):
    if rx <= 0:
        return [([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], True)]
    d = f"M{x + rx} {y}H{x + w - rx}A{rx} {ry} 0 0 1 {x + w} {y + ry}V{y + h - ry}A{rx} {ry} 0 0 1 {x + w - rx} {y + h}H{x + rx}A{rx} {ry} 0 0 1 {x} {y + h - ry}V{y + ry}A{rx} {ry} 0 0 1 {x + rx} {y}Z"
    return parse_path(d)


def element(kind, a):
    f = lambda k, dflt=0.0: float(a.get(k, dflt))
    if kind == "path":
        return parse_path(a["d"])
    if kind == "circle":
        return circle(f("cx"), f("cy"), f("r"))
    if kind == "line":
        return [([(f("x1"), f("y1")), (f("x2"), f("y2"))], False)]
    if kind == "rect":
        rx = f("rx", a.get("ry", 0.0))
        return rect(f("x"), f("y"), f("width"), f("height"), rx, f("ry", rx))
    if kind in ("polyline", "polygon"):
        v = [float(t) for t in re.findall(r"-?\d*\.?\d+", a["points"])]
        return [(list(zip(v[0::2], v[1::2])), kind == "polygon")]
    raise ValueError(f"unsupported element {kind}")


def fmt(v):
    s = f"{round(v, 4):.4f}".rstrip("0")
    return s + "0" if s.endswith(".") else s


def render():
    data = json.load(open(SRC, encoding="utf-8"))
    icons = data["icons"]
    lines = [
        "// Generated by scripts/gen_lucide.py from scripts/upstream/lucide.json (" + data["source"] + ").",
        "// Do not edit by hand.",
        "",
        'import "paint"',
        "",
        "/// The Lucide icons carried here (their Lucide names).",
        "pub fn lucide_names() -> Array[String] {",
        "  [",
    ]
    lines += [f'    "{n}",' for n in sorted(icons)]
    lines += ["  ]", "}", "", "fn lucide_draw(name : String, scale : Double, ink : Int64, width : Double) -> Array[paint::Shape] {", "  match name {"]
    for name in sorted(icons):
        lines.append(f'    "{name}" => [')
        lines.append("      paint::shape_of([")
        for kind, attrs in icons[name]:
            for pts, closed in element(kind, attrs):
                vals = [fmt(c) for p in pts for c in p]
                lines.append("        (scaled([")
                for j in range(0, len(vals), 10):
                    lines.append("          " + ", ".join(vals[j:j + 10]) + ",")
                lines.append(f"        ], scale), {str(closed).lower()}),")
        lines.append("      ], stroke=ink, width=width),")
        lines.append("    ]")
    lines += ["    _ => []", "  }", "}", ""]
    return "\n".join(lines)


def main(argv):
    if "--add" in argv:
        i = argv.index("--add")
        nodes = json.load(open(argv[i + 1], encoding="utf-8"))
        data = json.load(open(SRC, encoding="utf-8"))
        for n in argv[i + 2:]:
            data["icons"][n] = nodes[n]
        json.dump(data, open(SRC, "w", encoding="utf-8"), indent=1)
        return 0
    text = render()
    if "--check" in argv:
        cur = open(OUT, encoding="utf-8").read() if os.path.exists(OUT) else ""
        if cur != text:
            print(f"{os.path.relpath(OUT, ROOT)} is stale: run python3 scripts/gen_lucide.py", file=sys.stderr)
            return 1
        print("lucide ok")
        return 0
    open(OUT, "w", encoding="utf-8").write(text)
    print(f"wrote {os.path.relpath(OUT, ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
