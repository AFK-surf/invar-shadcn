#!/usr/bin/env python3
"""Compare a reference picture with a candidate pixel for pixel. Standard library only.

  python3 scripts/pixel_compare.py --ref shadcn.png --cand invar.png [--out-sbs triple.png] [--json]
                                   [--box X,Y,W,H] [--threshold 2] [--loose 16]

Both pictures are composited onto opaque black-free ground (alpha over the reference's corner colour) and compared
on the same canvas: a smaller one is centred on the larger one's size, padded with its own corner colour.

Metrics (JSON): rmse (0..255 over RGB), max_delta, changed_pct at the strict threshold (2: any visible change) and
the loose one (16: what survives font antialiasing), the bounding box of the loose changes, and sampled colours of
the background (corner), the control's fill, its edge and its ink in both pictures with their per-channel delta.
`--glyphs` lists where words and icons are drawn: changes outside them are counted apart (`outside_glyphs`), what
shapes, colours and geometry alone leave once type and icon drawing are set aside. `--box` is the control's box in
reference pixels (the sampler looks there); without it the box is found as the
region that differs from the background.

The triple picture: the reference | the candidate | a heat map of the difference over a dimmed reference, deltas
amplified x4 (red: loose changes, amber: strict-only changes).
"""
import argparse
import json
import struct
import sys
import zlib

# ---------------------------------------------------------------- PNG

def decode_png(path):
    """(w, h, rgba bytearray) for 8-bit greyscale, grey+alpha, RGB, RGBA or palette PNGs."""
    with open(path, "rb") as f:
        data = f.read()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"{path}: not a PNG")
    pos = 8
    w = h = depth = ctype = interlace = None
    idat = bytearray()
    palette = None
    trns = None
    while pos < len(data):
        (length,) = struct.unpack(">I", data[pos:pos + 4])
        kind = data[pos + 4:pos + 8]
        body = data[pos + 8:pos + 8 + length]
        pos += 12 + length
        if kind == b"IHDR":
            w, h, depth, ctype, _, _, interlace = struct.unpack(">IIBBBBB", body)
        elif kind == b"PLTE":
            palette = body
        elif kind == b"tRNS":
            trns = body
        elif kind == b"IDAT":
            idat += body
        elif kind == b"IEND":
            break
    if depth != 8 or interlace != 0:
        raise ValueError(f"{path}: only 8-bit non-interlaced PNGs are supported")
    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ctype]
    raw = zlib.decompress(bytes(idat))
    stride = w * channels
    out = bytearray(w * h * 4)
    prev = bytearray(stride)
    i = 0
    for y in range(h):
        ft = raw[i]
        i += 1
        line = bytearray(raw[i:i + stride])
        i += stride
        if ft == 1:
            for x in range(channels, stride):
                line[x] = (line[x] + line[x - channels]) & 0xFF
        elif ft == 2:
            for x in range(stride):
                line[x] = (line[x] + prev[x]) & 0xFF
        elif ft == 3:
            for x in range(stride):
                left = line[x - channels] if x >= channels else 0
                line[x] = (line[x] + ((left + prev[x]) >> 1)) & 0xFF
        elif ft == 4:
            for x in range(stride):
                a = line[x - channels] if x >= channels else 0
                b = prev[x]
                c = prev[x - channels] if x >= channels else 0
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[x] = (line[x] + pr) & 0xFF
        o = y * w * 4
        if ctype == 6:
            out[o:o + w * 4] = line
        elif ctype == 2:
            for x in range(w):
                out[o + x * 4:o + x * 4 + 3] = line[x * 3:x * 3 + 3]
                out[o + x * 4 + 3] = 255
        elif ctype == 0:
            for x in range(w):
                v = line[x]
                out[o + x * 4:o + x * 4 + 4] = bytes((v, v, v, 255))
        elif ctype == 4:
            for x in range(w):
                v = line[x * 2]
                out[o + x * 4:o + x * 4 + 4] = bytes((v, v, v, line[x * 2 + 1]))
        elif ctype == 3:
            for x in range(w):
                k = line[x]
                a = trns[k] if trns is not None and k < len(trns) else 255
                out[o + x * 4:o + x * 4 + 4] = bytes((palette[k * 3], palette[k * 3 + 1], palette[k * 3 + 2], a))
        prev = line
    return w, h, out


def encode_png(path, w, h, rgb):
    """Write an 8-bit RGB PNG from `rgb` (w*h*3 bytes)."""
    raw = bytearray()
    stride = w * 3
    for y in range(h):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]

    def chunk(kind, body):
        c = struct.pack(">I", len(body)) + kind + body
        return c + struct.pack(">I", zlib.crc32(kind + body) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 6)) + chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)

# ---------------------------------------------------------------- canvas


class Img:
    """An opaque RGB picture."""

    def __init__(self, w, h, rgb=None, fill=(255, 255, 255)):
        self.w, self.h = w, h
        self.px = rgb if rgb is not None else bytearray(bytes(fill) * (w * h))

    @staticmethod
    def load(path, ground=None):
        w, h, rgba = decode_png(path)
        if ground is None:
            ground = tuple(rgba[0:3]) if rgba[3] == 255 else (255, 255, 255)
        rgb = bytearray(w * h * 3)
        for i in range(w * h):
            a = rgba[i * 4 + 3]
            for c in range(3):
                v = rgba[i * 4 + c]
                rgb[i * 3 + c] = v if a == 255 else (v * a + ground[c] * (255 - a) + 127) // 255
        return Img(w, h, rgb)

    def get(self, x, y):
        o = (y * self.w + x) * 3
        return (self.px[o], self.px[o + 1], self.px[o + 2])

    def put(self, x, y, c):
        o = (y * self.w + x) * 3
        self.px[o], self.px[o + 1], self.px[o + 2] = c

    def corner(self):
        return self.get(1, 1)

    def centred(self, w, h):
        """This picture centred on a w x h canvas of its corner colour."""
        if (w, h) == (self.w, self.h):
            return self
        out = Img(w, h, fill=self.corner())
        ox, oy = (w - self.w) // 2, (h - self.h) // 2
        out.blit(self, ox, oy)
        return out

    def blit(self, src, ox, oy):
        for y in range(src.h):
            ty = oy + y
            if 0 <= ty < self.h:
                x0 = max(0, -ox)
                x1 = min(src.w, self.w - ox)
                if x1 > x0:
                    d = (ty * self.w + ox + x0) * 3
                    s = (y * src.w + x0) * 3
                    self.px[d:d + (x1 - x0) * 3] = src.px[s:s + (x1 - x0) * 3]

    def save(self, path):
        encode_png(path, self.w, self.h, self.px)

    def fill_rect(self, x, y, w, h, c):
        row = bytes(c) * max(0, min(w, self.w - x))
        for yy in range(max(0, y), min(self.h, y + h)):
            o = (yy * self.w + max(0, x)) * 3
            self.px[o:o + len(row)] = row

# ---------------------------------------------------------------- metrics


def delta(a, b):
    return max(abs(a[0] - b[0]), abs(a[1] - b[1]), abs(a[2] - b[2]))


def mode_colour(img, pts):
    counts = {}
    for x, y in pts:
        if 0 <= x < img.w and 0 <= y < img.h:
            c = img.get(x, y)
            counts[c] = counts.get(c, 0) + 1
    if not counts:
        return None
    return max(counts.items(), key=lambda kv: kv[1])[0]


def find_box(img, bg, tol=6):
    xs, ys = [], []
    for y in range(img.h):
        for x in range(img.w):
            if delta(img.get(x, y), bg) > tol:
                xs.append(x)
                ys.append(y)
    if not xs:
        return None
    return (min(xs), min(ys), max(xs) - min(xs) + 1, max(ys) - min(ys) + 1)


def samples(img, box):
    """Background, fill, edge and ink of the control in `box` (x, y, w, h in pixels)."""
    bg = img.corner()
    if box is None:
        return {"background": bg}
    x, y, w, h = box
    inset = max(2, min(w, h) // 6)
    # Fill: the commonest colour in the box's inner ring (away from the label, which sits in the middle).
    inner = [(xx, yy) for yy in range(y + inset, y + h - inset) for xx in (x + inset, x + inset + 1, x + w - inset - 2, x + w - inset - 1)]
    fill = mode_colour(img, inner)
    # Edge: the commonest colour on the box's own straight sides (corners skipped).
    edge_pts = [(xx, yy) for xx in range(x + h // 2, x + w - h // 2) for yy in (y, y + 1, y + h - 2, y + h - 1)]
    edge = mode_colour(img, edge_pts)
    # Ink: the colour in the middle band furthest from the fill (the label's and icons' darkest/lightest pixels).
    ink = None
    if fill is not None:
        best = -1
        counts = {}
        for yy in range(y + h // 4, y + h - h // 4):
            for xx in range(x + inset, x + w - inset):
                c = img.get(xx, yy)
                d = delta(c, fill)
                if d > 24:
                    counts[c] = counts.get(c, 0) + 1
        # The commonest strongly contrasting colour (solid glyph stems), not an antialiased one.
        if counts:
            top = sorted(counts.items(), key=lambda kv: (-kv[1]))[:12]
            for c, n in top:
                d = delta(c, fill)
                if d > best:
                    best, ink = d, c
    return {"background": bg, "fill": fill, "edge": edge, "ink": ink}


def compare(ref, cand, box=None, threshold=2, loose=16, heat=None, glyphs=None):
    """`glyphs`: rectangles (x, y, w, h, reference pixels) where words and icons are drawn; changes outside them are
    counted on their own (`outside_glyphs`), what the shapes, colours and geometry alone leave."""
    w, h = max(ref.w, cand.w), max(ref.h, cand.h)
    a, b = ref.centred(w, h), cand.centred(w, h)
    n = w * h
    masked = None
    if glyphs:
        masked = bytearray(n)
        ox, oy = (w - ref.w) // 2, (h - ref.h) // 2
        for gx, gy, gw, gh in glyphs:
            for yy in range(max(0, gy + oy), min(h, gy + oy + gh)):
                row = yy * w
                for xx in range(max(0, gx + ox), min(w, gx + ox + gw)):
                    masked[row + xx] = 1
    out_strict = out_loose = 0
    ox0, oy0, ox1, oy1 = w, h, -1, -1
    sq = 0
    max_d = 0
    strict_n = loose_n = 0
    lx0, ly0, lx1, ly1 = w, h, -1, -1
    for i in range(n):
        o = i * 3
        dr = a.px[o] - b.px[o]
        dg = a.px[o + 1] - b.px[o + 1]
        db = a.px[o + 2] - b.px[o + 2]
        sq += dr * dr + dg * dg + db * db
        d = max(abs(dr), abs(dg), abs(db))
        if d > max_d:
            max_d = d
        if d > threshold:
            strict_n += 1
            if masked is not None and not masked[i]:
                out_strict += 1
        if d > loose:
            loose_n += 1
            x, y = i % w, i // w
            lx0, ly0, lx1, ly1 = min(lx0, x), min(ly0, y), max(lx1, x), max(ly1, y)
            if masked is not None and not masked[i]:
                out_loose += 1
                ox0, oy0, ox1, oy1 = min(ox0, x), min(oy0, y), max(ox1, x), max(oy1, y)
        if heat is not None:
            g = (a.px[o] * 3 + a.px[o + 1] * 6 + a.px[o + 2]) // 10
            base = 200 + g * 55 // 255  # dimmed reference
            if d > loose:
                k = min(255, d * 4)
                heat.px[o:o + 3] = bytes((255, max(0, 230 - k), max(0, 230 - k)))
            elif d > threshold:
                k = min(255, d * 4)
                heat.px[o:o + 3] = bytes((255, 236 - k // 4, 200 - k // 2))
            else:
                heat.px[o:o + 3] = bytes((base, base, base))
    if box is None:
        box = find_box(a, a.corner())
    else:
        box = (box[0] + (w - ref.w) // 2, box[1] + (h - ref.h) // 2, box[2], box[3])
    cbox = find_box(b, b.corner())
    sa, sb = samples(a, box), samples(b, box)
    colours = {}
    for k in sa:
        ra, cb = sa.get(k), sb.get(k)
        colours[k] = {
            "ref": "#%02x%02x%02x" % ra if ra else None,
            "cand": "#%02x%02x%02x" % cb if cb else None,
            "delta": [cb[i] - ra[i] for i in range(3)] if ra and cb else None,
        }
    res_glyph = None
    if masked is not None:
        res_glyph = {
            f"t{threshold}": round(100.0 * out_strict / n, 3),
            f"t{loose}": round(100.0 * out_loose / n, 3),
            "pixels": out_loose,
            "bbox": [ox0, oy0, ox1 - ox0 + 1, oy1 - oy0 + 1] if ox1 >= 0 else None,
        }
    return {
        "size": [w, h],
        "outside_glyphs": res_glyph,
        "glyph_ink": glyph_ink(a, b, glyphs, (w - ref.w) // 2, (h - ref.h) // 2, loose) if glyphs else None,
        "ref_size": [ref.w, ref.h],
        "cand_size": [cand.w, cand.h],
        "rmse": round((sq / (n * 3)) ** 0.5, 3),
        "max_delta": max_d,
        "changed_pct": {f"t{threshold}": round(100.0 * strict_n / n, 3), f"t{loose}": round(100.0 * loose_n / n, 3)},
        "loose_bbox": [lx0, ly0, lx1 - lx0 + 1, ly1 - ly0 + 1] if lx1 >= 0 else None,
        "ref_box": list(box) if box else None,
        "cand_box": list(cbox) if cbox else None,
        "colours": colours,
    }, a, b


def glyph_ink(a, b, glyphs, ox, oy, loose):
    """Each word and icon box's ink in the candidate against the reference's: pixels further than `loose` from the box's
    most common colour (its ground). `min` / `max`: the candidate's count over the reference's, the lowest and highest
    of the boxes (1: as much; far below 1: words or an icon missing). `colour`: the most the mean colour
    of a box's ink cores (its quarter furthest from the ground) differs, in any channel, 0-255 (words drawn paler or in
    another colour, as much of them as the reference's: white words under a half-faded ground)."""
    ratios, colours = [], []
    for gx, gy, gw, gh in glyphs:
        pts = [(x, y) for y in range(max(0, gy + oy), min(a.h, gy + oy + gh)) for x in range(max(0, gx + ox), min(a.w, gx + ox + gw))]
        if not pts:
            continue
        counts, means = [], []
        for img in (a, b):
            m = mode_colour(img, pts)
            inked = [img.get(x, y) for x, y in pts if delta(img.get(x, y), m) > loose]
            counts.append(len(inked))
            # The ink's own colour: the quarter of its pixels furthest from the ground (the strokes' cores, not the
            # antialiased edges, whose share changes with a stroke's place within a device pixel).
            core = sorted(inked, key=lambda c: -delta(c, m))[:max(1, len(inked) // 4)]
            means.append(tuple(sum(c[i] for c in core) / len(core) for i in range(3)) if inked else None)
        if counts[0] > 0:
            ratios.append(counts[1] / counts[0])
        if means[0] and means[1]:
            colours.append(max(abs(means[0][i] - means[1][i]) for i in range(3)))
    if not ratios:
        return None
    return {"min": round(min(ratios), 3), "max": round(max(ratios), 3), "colour": round(max(colours), 1) if colours else None}


def triple(a, b, heat, gap=8, ground=(128, 128, 128)):
    w, h = a.w, a.h
    out = Img(w * 3 + gap * 2, h, fill=ground)
    out.blit(a, 0, 0)
    out.blit(b, w + gap, 0)
    out.blit(heat, 2 * (w + gap), 0)
    return out


def run(ref_path, cand_path, sbs=None, box=None, threshold=2, loose=16, glyphs=None):
    ref = Img.load(ref_path)
    cand = Img.load(cand_path, ground=ref.corner())
    w, h = max(ref.w, cand.w), max(ref.h, cand.h)
    heat = Img(w, h) if sbs else None
    res, a, b = compare(ref, cand, box=box, threshold=threshold, loose=loose, heat=heat, glyphs=glyphs)
    if sbs:
        triple(a, b, heat).save(sbs)
        res["sbs"] = sbs
    res["ref"] = ref_path
    res["cand"] = cand_path
    return res


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--ref", required=True)
    ap.add_argument("--cand", required=True)
    ap.add_argument("--out-sbs", dest="sbs")
    ap.add_argument("--box", help="X,Y,W,H of the control in reference pixels")
    ap.add_argument("--threshold", type=int, default=2)
    ap.add_argument("--loose", type=int, default=16)
    ap.add_argument("--glyphs", help="X,Y,W,H[;X,Y,W,H...]: where words and icons are drawn (reference pixels)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    box = tuple(int(round(float(v))) for v in a.box.split(",")) if a.box else None
    try:
        glyphs = [tuple(int(round(float(v))) for v in r.split(",")) for r in a.glyphs.split(";")] if a.glyphs else None
        res = run(a.ref, a.cand, a.sbs, box, a.threshold, a.loose, glyphs)
    except Exception as e:  # noqa: BLE001 - reported as JSON
        print(json.dumps({"ok": False, "error": str(e)}))
        return 1
    res["ok"] = True
    if a.json:
        print(json.dumps(res, indent=2))
    else:
        c = res["changed_pct"]
        print(f"rmse {res['rmse']}  max {res['max_delta']}  changed {c}  size {res['size']}")
        if res.get("outside_glyphs"):
            print(f"  outside words and icons: {res['outside_glyphs']}")
        for k, v in res["colours"].items():
            print(f"  {k:<10} ref {v['ref']}  cand {v['cand']}  delta {v['delta']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
