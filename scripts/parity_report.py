#!/usr/bin/env python3
"""Compare a wave's parity cells with the live ui.shadcn.com reference and build the evidence. Standard library only.

  python3 scripts/parity_report.py --wave w0 --cand <shadcn_shots parity dir> [--ref ~/.cache/invar-shadcn-ref]
                                   [--out shots/parity] [--json <file>] [--slugs button,input] [--overview]

A wave's components are declared by their categories, in scripts/cases/<category>.mjs: `export const WAVES =
{"<wave>": ["<slug>", ...]};` (JSON, one line or many). `--overview` writes one sheet a component and theme,
<out>/<wave>-overview-<slug>-<theme>.png: every case's reference cell above its Invar twin, in rows at most 5000
pixels wide, for people to look at.

For every component of the wave, theme (light, dark) and case: scripts/pixel_compare.py's metrics (the control box
from the reference's metrics.json), a triple picture under <out>/<wave>/<slug>-<theme>.png (one row per case:
reference | Invar | heat map), and one sheet per theme, <out>/<wave>-parity-<theme>.png. The JSON summary holds every
case's metrics and the reference's measured geometry beside it. Pictures are 3x.

Draw the cells first:  SHADCN_SHOTS_OUT=<dir> $PIONC run packages/shadcn_shots
Take the reference:    node scripts/capture_ref.mjs --slug <slug>   (once; it is cached)

It never succeeds on less than the wave: the cases it expects are those scripts/cases/<category>.mjs defines (read with
node), in each theme asked; one the reference does not hold, one it failed, and one the candidate did not draw are
MISSING, and so is a component of the wave with no case. An `INK` / `INK COLOUR` alarm fails the run unless the
wave's doc (docs/parity/<wave>.md) keeps it: its line written in backticks there, `INK COLOUR light empty/basic`,
beside the row of its kept difference; a kept alarm that no longer goes off is STALE and fails too, so the list stays
true. Exit 0 only with every case compared and every alarm kept.

  python3 scripts/parity_report.py --self-test   # the four ways it must fail, and one it must pass, on made-up cells
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pixel_compare as pc  # noqa: E402

# Below this share of the reference's ink in a word or icon box, a case is called out (INK).
INK_LOW = 0.6
# Above this many of 255 (any channel) between the mean colours of a box's ink, a case is called out (INK COLOUR).
INK_COLOUR = 24

# Pictures are this many device pixels a point.
S = 3

# A 5x7 bitmap font for the sheet's captions (upper case, digits, a little punctuation).
GLYPHS = {
    "A": "01110100011000111111100011000110001", "B": "11110100011000111110100011000111110",
    "C": "01110100011000010000100001000101110", "D": "11110100011000110001100011000111110",
    "E": "11111100001000011110100001000011111", "F": "11111100001000011110100001000010000",
    "G": "01110100011000010111100011000101111", "H": "10001100011000111111100011000110001",
    "I": "01110001000010000100001000010001110", "J": "00111000100001000010000101001001100",
    "K": "10001100101010011000101001001010001", "L": "10000100001000010000100001000011111",
    "M": "10001110111010110101100011000110001", "N": "10001100011100110101100111000110001",
    "O": "01110100011000110001100011000101110", "P": "11110100011000111110100001000010000",
    "Q": "01110100011000110001101011001001101", "R": "11110100011000111110101001001010001",
    "S": "01111100001000001110000010000111110", "T": "11111001000010000100001000010000100",
    "U": "10001100011000110001100011000101110", "V": "10001100011000110001100010101000100",
    "W": "10001100011000110101101011010101010", "X": "10001100010101000100010101000110001",
    "Y": "10001100010101000100001000010000100", "Z": "11111000010001000100010001000011111",
    "0": "01110100011001110101110011000101110", "1": "00100011000010000100001000010001110",
    "2": "01110100010000100010001000100011111", "3": "11111000100010000010000011000101110",
    "4": "00010001100101010010111110001000010", "5": "11111100001111000001000011000101110",
    "6": "00110010001000011110100011000101110", "7": "11111000010001000100010000100001000",
    "8": "01110100011000101110100011000101110", "9": "01110100011000101111000010001001100",
    "-": "00000000000000011111000000000000000", ".": "00000000000000000000000000110001100",
    "/": "00001000010001000100010001000010000", ":": "00000011000110000000011000110000000",
    "%": "11000110010001000100010001001100011", "=": "00000000001111100000111110000000000",
    "(": "00010001000100001000010000010000010", ")": "01000001000001000010000100010001000",
    "_": "00000000000000000000000000000011111", "+": "00000001000010011111001000010000000",
    ",": "00000000000000000000001100010001000", " ": "0" * 35,
}


def text(img, x, y, s, colour=(30, 30, 30), scale=2):
    for ch in s.upper():
        g = GLYPHS.get(ch, GLYPHS[" "])
        for i, bit in enumerate(g):
            if bit == "1":
                img.fill_rect(x + (i % 5) * scale, y + (i // 5) * scale, scale, scale, colour)
        x += 6 * scale
    return x


def caption(res, ref_case):
    c = res["changed_pct"]
    keys = list(c.keys())
    rw = ref_case.get("box", {}).get("w")
    rh = ref_case.get("box", {}).get("h")
    cb = res.get("cand_box")
    geo = ""
    if rw and cb:
        geo = f"  REF {rw:.1f}X{rh:.1f}  INVAR {cb[2] / S:.1f}X{cb[3] / S:.1f}"
    return f"RMSE {res['rmse']:.1f}  MAX {res['max_delta']}  CHANGED {c[keys[0]]:.2f}% / {c[keys[1]]:.2f}%{geo}"


# The overview sheets: one a component and theme, the reference's cells above Invar's in the same places, every case
# of the component in rows no wider than this many pixels.
OVERVIEW_W = 5000


def overview(ref_root, cand_root, out_dir, wave, slug, theme):
    meta = os.path.join(ref_root, slug, theme, "metrics.json")
    if not os.path.exists(meta):
        return None
    with open(meta) as f:
        ids = [cid for cid, rc in json.load(f)["cases"].items() if not rc.get("error")]
    cells = []
    for cid in ids:
        rp = os.path.join(ref_root, slug, theme, f"{cid}.png")
        cp = os.path.join(cand_root, slug, theme, f"{cid}.png")
        if os.path.exists(rp):
            ref = pc.Img.load(rp)
            cand = pc.Img.load(cp, ground=ref.corner()) if os.path.exists(cp) else None
            cells.append((cid, ref, cand))
    if not cells:
        return None
    ground = cells[0][1].corner()
    ink = (20, 20, 20) if sum(ground) > 384 else (235, 235, 235)
    faint = (110, 110, 110) if sum(ground) > 384 else (160, 160, 160)
    gap, label, pad, head = 24, 22, 48, 60
    # The cells' places, wrapped into rows: the same for both halves.
    places, rows_h, x, y, row_h = [], [], 0, 0, 0
    for cid, ref, _ in cells:
        w, h = ref.w, ref.h + label
        if x > 0 and x + w > OVERVIEW_W - 2 * pad:
            x, y = 0, y + row_h + gap
            row_h = 0
        places.append((x, y))
        x += w + gap
        row_h = max(row_h, h)
    half_w = max(px + ref.w for (px, _), (_, ref, _) in zip(places, cells))
    half_h = y + row_h
    W = half_w + 2 * pad
    H = 2 * (head + half_h) + 3 * pad
    img = pc.Img(W, H, fill=ground)
    for n, (title, pick) in enumerate((("UI.SHADCN.COM (NOVA, NEUTRAL)", 1), ("INVAR SHADCN", 2))):
        top = pad + n * (head + half_h + pad)
        if n:
            img.fill_rect(pad, top - pad // 2 - 1, half_w, 3, (128, 128, 128))
        text(img, pad, top, f"{slug.upper()}  {theme.upper()}  {title}", ink, 4)
        for (px, py), cell in zip(places, cells):
            text(img, pad + px, top + head + py, cell[0], faint, 2)
            if cell[pick] is not None:
                img.blit(cell[pick], pad + px, top + head + py + label)
    path = os.path.join(out_dir, f"{wave}-overview-{slug}-{theme}.png")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save(path)
    return path


def strips(src, out_dir):
    """shadcn_shots' motion frames (SHADCN_STRIPS: <what>-<open|close>-<k>.png) in rows, one picture a what and way,
    <out>/strip-<what>-<way>.png, each frame captioned with its number and time."""
    import glob
    made = []
    keys = sorted({os.path.basename(f).rsplit("-", 1)[0] for f in glob.glob(os.path.join(src, "*-*-*.png"))})
    for key in keys:
        frames = sorted(glob.glob(os.path.join(src, f"{key}-*.png")), key=lambda f: int(f.rsplit("-", 1)[1][:-4]))
        imgs = [pc.Img.load(f) for f in frames]
        gap, label = 12, 22
        per_row = max(1, min(len(imgs), OVERVIEW_W // (imgs[0].w + gap)))
        rows = (len(imgs) + per_row - 1) // per_row
        w = per_row * (imgs[0].w + gap) - gap
        h = rows * (imgs[0].h + label + gap)
        img = pc.Img(w, h, fill=(128, 128, 128))
        for i, im in enumerate(imgs):
            x = (i % per_row) * (im.w + gap)
            y = (i // per_row) * (im.h + label + gap)
            text(img, x + 4, y + 4, f"{key.upper()} {i}  {i * 1000 // 60} MS", (255, 255, 255), 2)
            img.blit(im, x, y + label)
        path = os.path.join(out_dir, f"strip-{key}.png")
        img.save(path)
        made.append(path)
    return made


# Each category file's WAVES, as Node reads the module (however it is written): a file that exports none is an error.
WAVES_JS = (
    "(async () => { const out = []; for (const u of process.argv.slice(1)) { const m = await import(u); "
    "if (!m.WAVES || typeof m.WAVES !== 'object') { console.error(u + ': no export WAVES'); process.exit(2); } "
    "out.push(m.WAVES); } process.stdout.write(JSON.stringify(out)); })()"
)


def waves(cases=None):
    """Each wave's components, as the categories declare them (`export const WAVES = {...}` in
    scripts/cases/<category>.mjs, imported as a module), a wave's components in the order the files and lists give
    them. A category file Node cannot read, or one with no WAVES, stops the report."""
    cases = cases or os.path.join(os.path.dirname(os.path.abspath(__file__)), "cases")
    urls = ["file://" + os.path.join(cases, n) for n in sorted(os.listdir(cases)) if n.endswith(".mjs")]
    run = subprocess.run(["node", "-e", WAVES_JS] + urls, capture_output=True, text=True)
    if run.returncode != 0:
        raise SystemExit(f"cannot read the waves with node: {run.stderr.strip()}")
    out = {}
    for decl in json.loads(run.stdout):
        for wave, slugs in decl.items():
            out.setdefault(wave, [])
            out[wave] += [s for s in slugs if s not in out[wave]]
    return out


HERE = os.path.dirname(os.path.abspath(__file__))

# The case ids each component defines, as capture_ref.mjs reads them.
CASE_IDS_JS = (
    "import(process.argv[1]).then((m) => { const o = {}; "
    "for (const [k, v] of Object.entries(m.CASES)) { const d = v.docs || { order: [], skip: [] }; "
    "o[k] = (v.cases || []).map((c) => c.id).concat(m.docsCases(d).map((x) => x.id)); } "
    "process.stdout.write(JSON.stringify(o)); })"
)


def defined_cases():
    """{slug: [case id]} as scripts/cases/<category>.mjs define them."""
    url = "file://" + os.path.join(HERE, "shadcn_cases.mjs")
    out = subprocess.run(["node", "-e", CASE_IDS_JS, url], capture_output=True, text=True)
    if out.returncode != 0:
        raise SystemExit(f"cannot read the cases with node: {out.stderr.strip()}")
    return json.loads(out.stdout)


ALARM = re.compile(r"`(INK(?: COLOUR)?) (light|dark) ([a-z0-9-]+(?:/[a-z0-9-]+)+)`")


def kept_alarms(doc):
    """The alarms the wave's doc keeps: {(kind, theme, slug/case)}."""
    if not os.path.exists(doc):
        return set()
    return set(ALARM.findall(open(doc, encoding="utf-8").read()))


def incomplete(a, slugs, want):
    """What the wave lacks to be compared whole: a component with no case defined, a theme the reference was not taken
    in, a case it does not hold or failed, a cell not drawn."""
    out = [] if slugs else [f"wave {a.wave}: no component"]
    for slug in slugs:
        if not want.get(slug):
            out.append(f"{slug}: no case defined in scripts/cases")
    for theme in a.themes.split(","):
        for slug in slugs:
            mpath = os.path.join(a.ref, slug, theme, "metrics.json")
            if not os.path.exists(mpath):
                out.append(f"{slug} {theme}: no reference")
                continue
            with open(mpath) as f:
                meta = json.load(f)
            for cid in want.get(slug, []):
                rc = meta.get("cases", {}).get(cid)
                if rc is None or rc.get("error") or not os.path.exists(os.path.join(a.ref, slug, theme, f"{cid}.png")):
                    out.append(f"{slug}/{cid} {theme}: no reference picture")
                elif not os.path.exists(os.path.join(a.cand, slug, theme, f"{cid}.png")):
                    out.append(f"{slug}/{cid} {theme}: no Invar cell")
    return out


def main(argv=None, expected=None, doc=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    known = waves()
    ap.add_argument("--wave", default="w0", choices=sorted(known))
    ap.add_argument("--cand", default="", help="the shadcn_shots parity output directory")
    ap.add_argument("--ref", default=os.path.join(os.path.expanduser("~"), ".cache", "invar-shadcn-ref"))
    ap.add_argument("--slugs", help="only these components (comma-separated)")
    ap.add_argument("--out", default="shots/parity")
    ap.add_argument("--json", dest="json_out")
    ap.add_argument("--themes", default="light,dark")
    ap.add_argument("--overview", action="store_true",
                    help="write the overview sheets only (<wave>-overview-<slug>-<theme>.png: reference above, Invar below)")
    ap.add_argument("--strips", help="shadcn_shots' motion frames (SHADCN_STRIPS) to set in rows, one picture a way")
    ap.add_argument("--self-test", action="store_true", help="the ways it must fail and one it must pass")
    a = ap.parse_args(argv)
    if a.self_test:
        return self_test()
    if a.strips:
        os.makedirs(a.out, exist_ok=True)
        for path in strips(a.strips, a.out):
            print(path)
        return 0
    slugs = a.slugs.split(",") if a.slugs else known.get(a.wave, [])
    if a.overview:
        # Evidence pictures only of a whole wave: the same check as the report's first.
        gaps = incomplete(a, slugs, expected if expected is not None else defined_cases())
        if gaps:
            for m in gaps:
                print("MISSING", m)
            print(f"no overview drawn: {len(gaps)} missing")
            return 1
        os.makedirs(a.out, exist_ok=True)
        for theme in a.themes.split(","):
            for slug in slugs:
                print(overview(a.ref, a.cand, a.out, a.wave, slug, theme) or f"MISSING {slug} {theme}: no reference")
        return 0
    os.makedirs(os.path.join(a.out, a.wave), exist_ok=True)
    summary = {"wave": a.wave, "cases": []}
    missing = []
    want = expected if expected is not None else defined_cases()
    if not slugs:
        missing.append(f"wave {a.wave}: no component")
    for slug in slugs:
        if not want.get(slug):
            missing.append(f"{slug}: no case defined in scripts/cases")
    for theme in a.themes.split(","):
        sheet_rows = []
        for slug in slugs:
            ref_dir = os.path.join(a.ref, slug, theme)
            mpath = os.path.join(ref_dir, "metrics.json")
            if not os.path.exists(mpath):
                missing.append(f"{slug} {theme}: no reference (run capture_ref.mjs --slug {slug})")
                continue
            with open(mpath) as f:
                meta = json.load(f)
            rows = []
            for cid in want.get(slug, []):
                rc = meta.get("cases", {}).get(cid)
                if rc is None:
                    missing.append(f"{slug}/{cid} {theme}: not in the reference (run capture_ref.mjs --slug {slug} --force)")
                    continue
                rp = os.path.join(ref_dir, f"{cid}.png")
                cp = os.path.join(a.cand, slug, theme, f"{cid}.png")
                if rc.get("error") or not os.path.exists(rp):
                    missing.append(f"{slug}/{cid} {theme}: reference failed ({rc.get('error')})")
                    continue
                if not os.path.exists(cp):
                    missing.append(f"{slug}/{cid} {theme}: no Invar cell at {cp}")
                    continue
                at = rc["cell"]["controlAt"]
                box = (int(round(at["x"] * S)), int(round(at["y"] * S)), int(round(rc["box"]["w"] * S)), int(round(rc["box"]["h"] * S)))
                ref = pc.Img.load(rp)
                cand = pc.Img.load(cp, ground=ref.corner())
                w, h = max(ref.w, cand.w), max(ref.h, cand.h)
                heat = pc.Img(w, h)
                # Words and icons as the reference draws them: 2 pt of room round each for the candidate's own
                # advances and rasterisation.
                glyphs = []
                for part in rc.get("parts", []):
                    if part["kind"] in ("text", "icon"):
                        bx = part["box"]
                        glyphs.append((int((at["x"] + bx["x"] - 2) * S), int((at["y"] + bx["y"] - 2) * S), int((bx["w"] + 4) * S), int((bx["h"] + 4) * S)))
                res, ra, cb = pc.compare(ref, cand, box=box, heat=heat, glyphs=glyphs or None)
                res.update({"slug": slug, "case": cid, "theme": theme, "forced": rc.get("forced"), "note": rc.get("note")})
                res["ref_metrics"] = {k: rc.get(k) for k in ("box", "style", "parts", "iconTextGap")}
                summary["cases"].append(res)
                rows.append((f"{slug}/{cid}", res, rc, pc.triple(ra, cb, heat)))
            if not rows:
                continue
            # One picture per component: a caption bar above each triple.
            bar = 34
            W = max(r[3].w for r in rows)
            H = sum(r[3].h + bar for r in rows)
            img = pc.Img(W, H, fill=(250, 250, 250))
            y = 0
            for name, res, rc, tri in rows:
                img.fill_rect(0, y, W, bar, (236, 236, 236))
                x = text(img, 8, y + 10, name + ("  (FORCED)" if rc.get("forced") else ""), (20, 20, 20))
                text(img, max(x + 24, 700), y + 10, caption(res, rc), (90, 90, 90))
                img.blit(tri, 0, y + bar)
                y += tri.h + bar
            path = os.path.join(a.out, a.wave, f"{slug}-{theme}.png")
            os.makedirs(os.path.dirname(path), exist_ok=True)
            img.save(path)
            sheet_rows.append(img)
        if sheet_rows:
            W = max(r.w for r in sheet_rows)
            head = 44
            H = head + sum(r.h + 12 for r in sheet_rows)
            sheet = pc.Img(W, H, fill=(200, 200, 200))
            sheet.fill_rect(0, 0, W, head, (255, 255, 255))
            text(sheet, 10, 12, f"INVAR SHADCN {a.wave.upper()} PARITY  {theme.upper()}   UI.SHADCN.COM  |  INVAR METAL  |  DIFF X4 (RED >16, AMBER >2)", (20, 20, 20), 2)
            y = head
            for r in sheet_rows:
                sheet.blit(r, 0, y)
                y += r.h + 12
            sp = os.path.join(a.out, f"{a.wave}-parity-{theme}.png")
            sheet.save(sp)
            summary.setdefault("sheets", []).append(sp)
    summary["missing"] = missing
    if a.json_out:
        with open(a.json_out, "w") as f:
            json.dump(summary, f, indent=1)
    # A one-line-per-case table on stdout.
    for r in summary["cases"]:
        c = list(r["changed_pct"].values())
        og = r.get("outside_glyphs") or {}
        gi = r.get("glyph_ink") or {}
        print(f"{r['theme']:<5} {r['slug'] + '/' + r['case']:<40} rmse {r['rmse']:6.2f}  max {r['max_delta']:3d}  t2 {c[0]:6.2f}%  t16 {c[1]:6.2f}%  outside-glyphs t16 {og.get('t16', 0):6.3f}% ({og.get('pixels', 0)} px) {og.get('bbox')}  ink {gi.get('min', '-')}..{gi.get('max', '-')} colour {gi.get('colour', '-')}")
    # Words or an icon drawn with far less ink than the reference's (missing, or another glyph): the changes outside
    # the word and icon boxes cannot show it. Each fails the run unless the wave's doc keeps it.
    kept = kept_alarms(doc or os.path.join(os.path.dirname(HERE), "docs", "parity", f"{a.wave}.md"))
    fired = set()
    unkept = []
    for r in summary["cases"]:
        gi = r.get("glyph_ink")
        at = f"{r['slug']}/{r['case']}"
        said = []
        if gi and gi["min"] < INK_LOW:
            said.append(("INK", f"a word or icon box holds {gi['min']:.2f} of the reference's ink"))
        if gi and gi.get("colour") is not None and gi["colour"] > INK_COLOUR:
            said.append(("INK COLOUR", f"a word or icon box's ink is {gi['colour']:.0f} of 255 off the reference's in its mean colour"))
        for kind, why in said:
            key = (kind, r["theme"], at)
            fired.add(key)
            print(f"{kind} {r['theme']} {at}: {why}" + ("  (kept)" if key in kept else ""))
            if key not in kept:
                unkept.append(f"{kind} {r['theme']} {at}")
    compared = {(r["theme"], f"{r['slug']}/{r['case']}") for r in summary["cases"]}
    # Kept for a case of this run's components and themes that did not go off: compared and quiet, or no such case
    # (taken out of scripts/cases, or renamed) — either way the doc no longer says what is true.
    themes = set(a.themes.split(","))
    defined = {(t, f"{sl}/{c}") for sl in slugs for c in want.get(sl, []) for t in themes}
    # A whole wave's run also checks every kept alarm's component is one of the wave's (a component taken out or
    # renamed leaves its alarms behind); a run of some components (--slugs) looks at those alone.
    whole = not a.slugs
    stale = sorted(f"{k} {t} {c}" + ("" if (t, c) in defined else " (no such case)" if c.rsplit("/", 1)[0] in slugs else " (no such component in the wave)")
                   for k, t, c in kept
                   if t in themes and (k, t, c) not in fired
                   and (c.rsplit("/", 1)[0] in slugs or whole)
                   and ((t, c) in compared or (t, c) not in defined))
    for m in missing:
        print("MISSING", m)
    for u in unkept:
        print(f"UNKEPT {u}: fix it, or keep it in the wave's doc (`{u}` beside its kept difference)")
    for st in stale:
        print(f"STALE {st}: kept in the wave's doc, no longer goes off: take it out")
    print(f"{len(summary['cases'])} cases compared, {len(missing)} missing, {len(unkept)} alarms not kept, {len(stale)} stale")
    return 1 if missing or unkept or stale or not summary["cases"] else 0


def self_test():
    """Made-up cells in a scratch directory: a run with everything there and an alarm kept passes; an empty capture,
    a theme not taken, a cell not drawn and an alarm not kept each fail."""
    global waves
    root = tempfile.mkdtemp(prefix="parity-self-")
    try:
        ref, cand = os.path.join(root, "ref"), os.path.join(root, "cand")
        doc = os.path.join(root, "w.md")

        def cell(path, ink):
            os.makedirs(os.path.dirname(path), exist_ok=True)
            img = pc.Img(60, 30, fill=(255, 255, 255))
            if ink:
                img.fill_rect(15, 9, 30, 12, (20, 20, 20))
            img.save(path)

        def capture(themes, cases, ink_cand=True, drawn=True):
            shutil.rmtree(ref, ignore_errors=True)
            shutil.rmtree(cand, ignore_errors=True)
            for th in themes:
                meta = {"cases": {}}
                for cid in cases:
                    meta["cases"][cid] = {"cell": {"controlAt": {"x": 0, "y": 0}}, "box": {"w": 20, "h": 10},
                                          "parts": [{"kind": "text", "box": {"x": 5, "y": 3, "w": 10, "h": 4}}]}
                    cell(os.path.join(ref, "x", th, f"{cid}.png"), True)
                    if drawn:
                        cell(os.path.join(cand, "x", th, f"{cid}.png"), ink_cand)
                os.makedirs(os.path.join(ref, "x", th), exist_ok=True)
                with open(os.path.join(ref, "x", th, "metrics.json"), "w") as f:
                    json.dump(meta, f)

        known = sorted(waves())
        wave = known[0]
        args = ["--wave", wave, "--slugs", "x", "--ref", ref, "--cand", cand, "--out", os.path.join(root, "out")]
        want = {"x": ["a", "b"]}
        results = []

        def run(name, expect_fail, keep=""):
            with open(doc, "w") as f:
                f.write(keep)
            import contextlib
            import io
            with contextlib.redirect_stdout(io.StringIO()):
                rc = main(args, expected=want, doc=doc)
            ok = (rc != 0) == expect_fail
            results.append(f"{'ok  ' if ok else 'WRONG'} {name}: exit {rc}")
            return ok

        capture(["light", "dark"], ["a", "b"])
        good = run("every case there, no alarm", False)
        capture(["light", "dark"], [])
        r1 = run("an empty capture", True)
        capture(["light"], ["a", "b"])
        r2 = run("a theme not taken", True)
        capture(["light", "dark"], ["a", "b"], drawn=False)
        r3 = run("a cell not drawn", True)
        capture(["light", "dark"], ["a", "b"], ink_cand=False)
        r4 = run("an ink alarm not kept", True)
        keep = "".join(f"`INK {t} x/{c}`" for t in ("light", "dark") for c in ("a", "b"))
        r5 = run("the same alarms kept", False, keep=keep)
        capture(["light", "dark"], ["a", "b"])
        r6 = run("a kept alarm that no longer goes off", True, keep=keep)
        capture(["light", "dark"], ["a", "b"], drawn=False)
        args.append("--overview")
        r11 = run("an overview of a wave with a cell not drawn", True)
        args.pop()
        # A whole wave's run (no --slugs) with an alarm kept for a component the wave no longer has.
        capture(["light", "dark"], ["a", "b"])
        saved = list(args)
        i = args.index("--slugs")
        del args[i:i + 2]
        real = waves
        waves = lambda cases=None: {wave: ["x"]}
        try:
            r12 = run("an alarm kept for a component no longer in the wave", True, keep="`INK light removed/button`")
        finally:
            waves = real
            args[:] = saved
        capture(["light", "dark"], ["a", "b"], ink_cand=False)
        r8 = run("an alarm kept for a case no longer defined", True, keep=keep + "`INK light x/gone`")
        want = {"x": []}
        r7 = run("a component with no case defined", True)
        # The waves however a category writes them; a category with none stops the report.
        wd = os.path.join(root, "cases")
        os.makedirs(wd)
        with open(os.path.join(wd, "a.mjs"), "w") as f:
            f.write("const x = ['p'];\nexport const WAVES={\n  q: [...x, 'r'],\n};\n")
        w = waves(wd)
        results.append(f"{'ok  ' if w == {'q': ['p', 'r']} else 'WRONG'} waves written another way: {w}")
        r9 = w == {"q": ["p", "r"]}
        with open(os.path.join(wd, "b.mjs"), "w") as f:
            f.write("export const CASES = {};\n")
        try:
            waves(wd)
            r10 = False
        except SystemExit:
            r10 = True
        results.append(f"{'ok  ' if r10 else 'WRONG'} a category with no WAVES stops it")
        print("\n".join(results))
        return 0 if all([good, r1, r2, r3, r4, r5, r6, r7, r8, r9, r10, r11, r12]) else 1
    finally:
        shutil.rmtree(root, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
