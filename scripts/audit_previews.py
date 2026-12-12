#!/usr/bin/env python3
"""Machine-generated 68-component preview parity audit against a pinned shadcn/ui git checkout.

  python3 scripts/audit_previews.py --upstream <path-to-shadcn-ui-git> [--ref HEAD] [--md <out.md>]

For each of the 68 entries in catalog/components.json, compares the `<ComponentPreview name="...">`
list from upstream `apps/v4/content/docs/components/radix/<slug>.mdx` (and `react-hook-form.mdx` for
`form`) against the examples marked in `packages/shadcn_examples/src/*.pion`, the pages in
`packages/shadcn_showcase/src/docs_*.pion`, and explicit dependencies listed below.
A reference capture skip alone says nothing about whether a preview can be implemented.
Standard library only.
"""
import argparse
from collections import Counter
import json
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATALOG_SRC = os.path.join(ROOT, "catalog", "components.json")
EXAMPLES_DIR = os.path.join(ROOT, "packages", "shadcn_examples", "src")
SHOWCASE_DIR = os.path.join(ROOT, "packages", "shadcn_showcase", "src")

PREVIEW_RE = re.compile(r"<ComponentPreview\b([^>]*)/?>", re.S)
NAME_RE = re.compile(r'\bname="([a-z0-9-]+)"')
EXAMPLE_MARK_RE = re.compile(r"^// @example ([a-z0-9-]+)$", re.M)

# Only dependencies documented on the corresponding pages.
BLOCKED = {
    "chart-tooltip": (
        "The static anatomy diagram needs SVG callouts in the example layer "
        "(c666d3cf apps/v4/examples/radix/chart-tooltip.tsx lines 13–32, 46–65 and 96–115). "
        "The four samples use a local div renderer (lines 121–213)."
    ),
    "calendar-hijri": "Calendar needs a non-Gregorian calendar system.",
    "date-picker-natural-language": "Date Picker needs a natural-language date parser.",
    "input-file": "Input needs a native file picker.",
    "slider-multiple": "The range slider supports only two thumbs.",
}


def classify(previews, shown, marked):
    available = Counter(name for name in shown if name in marked)
    impl, rtl, blocked, remaining = [], [], [], []
    for name in previews:
        if available[name]:
            available[name] -= 1
            impl.append(name)
        elif name.endswith("-rtl"):
            rtl.append(name)
        elif name in BLOCKED:
            blocked.append(name)
        else:
            remaining.append(name)
    return impl, rtl, blocked, remaining


def read_upstream_mdx(upstream_repo, ref, slug):
    rel = (
        "apps/v4/content/docs/forms/react-hook-form.mdx"
        if slug == "form"
        else f"apps/v4/content/docs/components/radix/{slug}.mdx"
    )
    res = subprocess.run(
        ["git", "-C", upstream_repo, "show", f"{ref}:{rel}"],
        capture_output=True,
        text=True,
    )
    if res.returncode != 0:
        err = res.stderr.strip() or f"git show exited {res.returncode}"
        raise SystemExit(f"audit_previews: failed to read {ref}:{rel} from {upstream_repo}: {err}")
    return res.stdout, rel


def self_test():
    with tempfile.TemporaryDirectory() as td:
        subprocess.run(["git", "init", "-q", td], check=True)
        subprocess.run(["git", "-C", td, "config", "user.email", "test@example.com"], check=True)
        subprocess.run(["git", "-C", td, "config", "user.name", "Test"], check=True)
        radix_dir = os.path.join(td, "apps", "v4", "content", "docs", "components", "radix")
        os.makedirs(radix_dir, exist_ok=True)
        with open(os.path.join(radix_dir, "toast.mdx"), "w", encoding="utf-8") as f:
            f.write("---\ntitle: Toast\n---\nDeprecated. Use Sonner.\n")
        with open(os.path.join(radix_dir, "demo.mdx"), "w", encoding="utf-8") as f:
            f.write('<ComponentPreview name="demo-a" />\n<ComponentPreview name="demo-b" />\n')
        subprocess.run(["git", "-C", td, "add", "."], check=True)
        subprocess.run(["git", "-C", td, "commit", "-q", "-m", "init"], check=True)

        # 1. Real 0-preview page returns [].
        toast_mdx, _ = read_upstream_mdx(td, "HEAD", "toast")
        assert extract_upstream_previews(toast_mdx) == [], "expected 0 previews for toast.mdx"

        # 2. Normal page returns its previews in order.
        demo_mdx, _ = read_upstream_mdx(td, "HEAD", "demo")
        assert extract_upstream_previews(demo_mdx) == ["demo-a", "demo-b"], "expected demo previews"

        # 3. Missing MDX file fails closed with ref and path.
        failed = False
        try:
            read_upstream_mdx(td, "HEAD", "missing")
        except SystemExit as e:
            msg = str(e)
            assert "HEAD:apps/v4/content/docs/components/radix/missing.mdx" in msg, f"unexpected msg: {msg}"
            failed = True
        assert failed, "missing MDX must fail closed"

        # 4. Invalid repo fails closed.
        failed_repo = False
        try:
            read_upstream_mdx(os.path.join(td, "no-such-repo"), "HEAD", "toast")
        except SystemExit as e:
            msg = str(e)
            assert "HEAD:apps/v4/content/docs/components/radix/toast.mdx" in msg, f"unexpected msg: {msg}"
            failed_repo = True
        assert failed_repo, "invalid upstream repo must fail closed"

    demo = "hover-card-demo"
    assert classify([demo, demo], [demo], {demo}) == ([demo], [], [], [demo])
    assert classify([demo, demo], [demo, demo], {demo}) == ([demo, demo], [], [], [])
    assert classify(["chart-tooltip"], [], set()) == ([], [], ["chart-tooltip"], [])
    # A skip for capture (card-spacing) and an unskipped, unmarked example both remain.
    assert classify(["card-spacing", "new", "input-file", "card-rtl"], ["new"], set()) == (
        [], ["card-rtl"], ["input-file"], ["card-spacing", "new"])
    print("audit_previews self-test ok")


def extract_upstream_previews(mdx_text):
    if not mdx_text:
        return []
    out = []
    for m in PREVIEW_RE.finditer(mdx_text):
        nm = NAME_RE.search(m.group(1))
        if nm:
            out.append(nm.group(1))
    return out


def read_local_examples():
    marked = set()
    for fn in sorted(os.listdir(EXAMPLES_DIR)):
        if fn.endswith(".pion") and fn != "examples_gen.pion" and not fn.endswith("_test.pion"):
            txt = open(os.path.join(EXAMPLES_DIR, fn), encoding="utf-8").read()
            marked |= set(EXAMPLE_MARK_RE.findall(txt))
    return marked


def read_page_shown_examples():
    by_slug = {}
    for fn in sorted(os.listdir(SHOWCASE_DIR)):
        if not (fn.startswith("docs_") and fn.endswith(".pion")):
            continue
        txt = open(os.path.join(SHOWCASE_DIR, fn), encoding="utf-8").read()
        parts = re.split(r"(?m)^(?:pub )?fn ", txt)
        for part in parts[1:]:
            slugs = re.findall(r'slug:\s*"([a-z0-9-]+)"', part)
            if len(slugs) == 1:
                by_slug[slugs[0]] = re.findall(r'example\(\s*"([a-z0-9-]+)"', part)
            elif len(slugs) > 1:
                for block in part.split("DocPage::{")[1:]:
                    sm = re.search(r'slug:\s*"([a-z0-9-]+)"', block)
                    if sm:
                        by_slug[sm.group(1)] = re.findall(r'example\(\s*"([a-z0-9-]+)"', block)
    return by_slug


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--upstream", default="", help="Path to pinned shadcn/ui git clone")
    ap.add_argument("--ref", default="HEAD", help="Git ref in upstream repo (default HEAD)")
    ap.add_argument("--md", default="", help="Optional path to write Markdown report")
    ap.add_argument("--self-test", action="store_true", help="Run built-in self-tests")
    args = ap.parse_args()

    if args.self_test:
        self_test()
        return

    if not args.upstream:
        raise SystemExit("audit_previews: --upstream is required (or pass --self-test)")

    items = json.load(open(CATALOG_SRC, encoding="utf-8"))["components"]
    local_marked = read_local_examples()
    page_shown = read_page_shown_examples()

    rev = subprocess.run(
        ["git", "-C", args.upstream, "rev-parse", "--short=8", args.ref],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()

    rows = []
    tot_up = 0
    tot_impl = 0
    tot_rtl = 0
    tot_blocked = 0
    tot_rem = 0

    for e in items:
        slug = e["slug"]
        cat = e["category"]
        mdx, _ = read_upstream_mdx(args.upstream, args.ref, slug)
        up_list = extract_upstream_previews(mdx)
        impl, rtl, blocked, rem = classify(up_list, page_shown.get(slug, []), local_marked)
        tot_up += len(up_list)
        tot_impl += len(impl)
        tot_rtl += len(rtl)
        tot_blocked += len(blocked)
        tot_rem += len(rem)
        rows.append((slug, cat, len(up_list), len(impl), len(rtl), blocked, rem))

    lines = [
        f"# Upstream Preview Audit ({len(rows)} components, upstream `{rev}`)",
        "",
        f"- Total upstream `<ComponentPreview>`: **{tot_up}**",
        f"- Implemented (live on page + marked in `shadcn_examples`): **{tot_impl}**",
        f"- RTL: **{tot_rtl}**",
        f"- Blocked by upstream dependencies: **{tot_blocked}**",
        f"- Remaining actionable previews: **{tot_rem}**",
        "",
        "| # | Slug | Category | Upstream | Implemented | RTL | Blocked | Remaining | Remaining List |",
        "|---:|---|---|---:|---:|---:|---:|---:|---|",
    ]
    for idx, (slug, cat, u, im, rtl, blocked, rem) in enumerate(rows, 1):
        names = ", ".join(f"`{x}`" for x in rem) or "—"
        lines.append(f"| {idx} | `{slug}` | `{cat}` | {u} | {im} | {rtl} | {len(blocked)} | {len(rem)} | {names} |")
    lines.append(f"| — | **TOTAL** | **{len(rows)}** | **{tot_up}** | **{tot_impl}** | **{tot_rtl}** | **{tot_blocked}** | **{tot_rem}** | |")
    for name in sorted({n for row in rows for n in row[5]}):
        lines.append(f"\n- `{name}` {BLOCKED[name]}")

    report = "\n".join(lines) + "\n"
    if args.md:
        with open(args.md, "w", encoding="utf-8") as f:
            f.write(report)
    sys.stdout.write(report)


if __name__ == "__main__":
    main()
