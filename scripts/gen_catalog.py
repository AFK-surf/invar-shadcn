#!/usr/bin/env python3
"""Generate catalog.json, llms.txt and the showcase's index from catalog/components.json. Standard library only.

  python3 scripts/gen_catalog.py          # rewrite the generated files
  python3 scripts/gen_catalog.py --check  # validate the source and fail when a generated file is stale

Validation (both modes): every documentation example is written as AGENTS.md section 4 says (Pion-JSX tags only,
`in={...}` only on an example or render callback root, no statement before it but its state, no loop, no closing `()`); every slug is unique, every category is one of the library's, a status is "done" or
"planned", and a "done" entry names a package whose sources export its PascalCase tag (`pub fn <Tag>(`) and whose
tests render it (`<Tag`): a component is never marked done on paper only.

What it writes, and nothing else (README.md's table of packages and tags is gen_facade.py's):
  catalog.json                                  the whole catalogue with its counts
  llms.txt                                      what an agent needs to use the library, a line a component
  packages/shadcn_showcase/src/catalog_gen.pion the showcase's index, its dispatch to the categories' pages
                                                (`pages_<category>()` of each `docs_<category>.pion` there), and
                                                each example's source: the body of the function between
                                                `// @example <name>` and `// @end` in
                                                packages/shadcn_examples/src/<category>.pion, as written
  packages/shadcn_showcase/src/blocks_code_gen.pion
                                                the Blocks gallery's Code view: each block category's files (its
                                                entry, the blocks_<entry>_*.pion split from it, the blocks_* and
                                                charts_* files defining what it calls) and their sources, as written
"""
import json
from collections import Counter
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "catalog", "components.json")
# ui.shadcn.com's component entries at a fixed revision, and where those that lead elsewhere land.
UPSTREAM = os.path.join(ROOT, "scripts", "upstream", "components-meta.json")
CATALOG = os.path.join(ROOT, "catalog.json")
LLMS = os.path.join(ROOT, "llms.txt")
SHOWCASE_SRC = os.path.join(ROOT, "packages", "shadcn_showcase", "src")
SHOWCASE = os.path.join(SHOWCASE_SRC, "catalog_gen.pion")
SHOTS_SRC = os.path.join(ROOT, "packages", "shadcn_twins", "src")
# The documentation's examples, written once: a file a category (packages/shadcn_examples/src/<category>.pion).
EXAMPLES_SRC = os.path.join(ROOT, "packages", "shadcn_examples", "src")
# The examples by name, each its function and its source, made from their marks: what the pages and the parity twins
# take an example by (they name it; they never name its function).
EXAMPLES_GEN = os.path.join(EXAMPLES_SRC, "examples_gen.pion")
# The Blocks gallery's Code view: each block category's files and their sources, as the repository holds them.
BLOCKS_CODE_GEN = os.path.join(SHOWCASE_SRC, "blocks_code_gen.pion")
# A category's entry file, the one its block is drawn from. The files it calls into (blocks_* and charts_*), and those
# split off from it (blocks_<entry>_*.pion), follow it in the Code view.
BLOCK_ENTRIES = {
    "login": "blocks_auth.pion",
    "signup": "blocks_auth.pion",
    "sidebar": "blocks_sidebar.pion",
    "dashboard": "blocks_dashboard.pion",
    "preview": "blocks_preview.pion",
}
# The gallery's own viewer, never a block's source.
BLOCK_VIEWER_FILES = {"blocks_page.pion", "blocks_code.pion"}
# The categories, in the showcase's navigation order (each a package `shadcn_<category>`).
CATEGORIES = ["actions", "forms", "surfaces", "overlays", "navigation", "chat", "data"]
DOC_GROUPS = ["ai_elements", "utils"]
DOC_CATEGORIES = CATEGORIES + DOC_GROUPS
TITLES = {
    "actions": "Actions",
    "forms": "Forms",
    "surfaces": "Surfaces",
    "overlays": "Overlays",
    "navigation": "Navigation",
    "chat": "Chat",
    "data": "Data",
}


def package_sources(pkg):
    src = os.path.join(ROOT, "packages", pkg, "src")
    out = {}
    if not os.path.isdir(src):
        return out
    for name in sorted(os.listdir(src)):
        if name.endswith(".pion"):
            with open(os.path.join(src, name), encoding="utf-8") as f:
                out[name] = f.read()
    return out


def all_component_packages():
    pkgs_dir = os.path.join(ROOT, "packages")
    if not os.path.isdir(pkgs_dir):
        return []
    return sorted(
        d
        for d in os.listdir(pkgs_dir)
        if d.startswith("shadcn_") and os.path.isdir(os.path.join(pkgs_dir, d, "src"))
    )


def exports_tag(files, tag):
    pat = re.compile(r"^pub fn " + re.escape(tag) + r"(\[[^\]]*\])?\(", re.M)
    return any(not n.endswith("_test.pion") and pat.search(s) for n, s in files.items())


def strip_comments_and_strings(s):
    return re.sub(r'//[^\n]*|"(?:\\.|[^"\\])*"', lambda m: "" if m[0].startswith("//") else '""', s)


def tests_render_tag(files, tag):
    jsx_pat = re.compile(r"<" + re.escape(tag) + r"\b")
    call_pat = re.compile(r"(?<!fn )\b" + re.escape(tag) + r"\(")
    for n, s in files.items():
        if not n.endswith("_test.pion"):
            continue
        code = strip_comments_and_strings(s)
        if jsx_pat.search(code) or call_pat.search(code):
            return True
    return False


def validate(items, pkg_sources=None, written_pages=None):
    errors = []
    seen = set()
    cache = {}
    written = pages_written() if written_pages is None else set(written_pages)
    all_pkgs = sorted(pkg_sources.keys()) if pkg_sources is not None else all_component_packages()

    def get_files(pkg):
        if pkg_sources is not None:
            return pkg_sources.get(pkg, {})
        return cache.setdefault(pkg, package_sources(pkg))

    for e in items:
        slug = e.get("slug", "")
        if not slug or slug in seen:
            errors.append(f"missing or duplicate slug: {slug!r}")
        seen.add(slug)
        for key in ("name", "category", "reference", "status", "description"):
            if not e.get(key):
                errors.append(f"{slug}: missing {key}")
        if "lands" in e and not (isinstance(e["lands"], str) and e["lands"].startswith("https://")):
            errors.append(f"{slug}: `lands` is where its entry leads upstream, a full URL")
        if e.get("category") not in CATEGORIES:
            errors.append(f"{slug}: category {e.get('category')!r} is not one of {CATEGORIES}")
        status = e.get("status")
        if status not in ("done", "planned"):
            errors.append(f"{slug}: status must be done or planned, not {status!r}")
        if e.get("docs_only"):
            if e.get("package") or e.get("tag"):
                errors.append(f"{slug}: a docs_only entry must leave package and tag empty")
        if status == "done":
            if e.get("docs_only"):
                if slug not in written:
                    errors.append(f"{slug}: a done docs_only entry must have a written showcase page")
                continue
            pkg, tag = e.get("package"), e.get("tag")
            if not pkg or not tag:
                errors.append(f"{slug}: a done component names its package and tag")
                continue
            files = get_files(pkg)
            if not files:
                errors.append(f"{slug}: package {pkg} has no sources")
                continue
            exported = exports_tag(files, tag)
            tested = tests_render_tag(files, tag)
            if not exported:
                other = [p for p in all_pkgs if p != pkg and exports_tag(get_files(p), tag)]
                if other:
                    errors.append(f"{slug}: {pkg} does not export pub fn {tag}( (exported in {', '.join(other)})")
                else:
                    errors.append(f"{slug}: {pkg} does not export pub fn {tag}(")
            if not tested:
                errors.append(f"{slug}: no test in {pkg} renders <{tag}> or calls {tag}(")
        elif status == "planned":
            if slug in written:
                errors.append(f"{slug}: status is planned but showcase already has a written page")
            if e.get("docs_only"):
                continue
            pkg, tag = e.get("package"), e.get("tag")
            if not pkg or not tag:
                errors.append(f"{slug}: a planned component names its package and tag")
                continue
            pkgs_to_check = list(all_pkgs)
            if pkg not in pkgs_to_check:
                pkgs_to_check.append(pkg)
            exported_in = [p for p in pkgs_to_check if exports_tag(get_files(p), tag)]
            if exported_in:
                errors.append(
                    f"{slug}: status is planned but pub fn {tag}( is already exported in {', '.join(exported_in)}"
                )
    return errors


def render_catalog(items):
    written = pages_written()
    cats = {c: {"done": 0, "planned": 0} for c in CATEGORIES}
    for e in items:
        cats[e["category"]][e["status"]] += 1
    done = sum(1 for e in items if e["status"] == "done")
    doc = {
        "name": "invar-shadcn",
        "total": len(items),
        "done": done,
        "planned": len(items) - done,
        "categories": cats,
        "components": [dict(e, docs=e["slug"] in written) for e in items],
    }
    return json.dumps(doc, indent=2, ensure_ascii=False) + "\n"


def render_llms(items):
    done = [e for e in items if e["status"] == "done"]
    planned = [e for e in items if e["status"] == "planned"]
    written = [e["name"] for e in items if e["slug"] in pages_written() and not e.get("deprecated")]
    written_words = (
        "Pages written with live examples and their code: " + ", ".join(written)
        if written
        else "No page is written with live examples yet"
    )
    out = [
        "# Invar shadcn",
        "",
        "> shadcn/ui's components for Invar, in pure Pion: shadcn's names, parts, variants and sizes, the look",
        "> ui.shadcn.com shows by default (the Nova style, the neutral theme), the behaviour of Invar's `headless`.",
        (f"> {len(done)} of {len(items)} components are implemented; the rest are listed as planned."
         if planned else f"> All {len(done)} components are implemented."),
        "",
        "## Using it",
        "",
        "- Import `shadcn` alone: it carries every tag (Pion-JSX, enum props as leading dots: `variant={.Outline}`).",
        "  Each category is also a package of its own (`shadcn_actions`, `shadcn_forms`, `shadcn_surfaces`,",
        "  `shadcn_overlays`, `shadcn_navigation`, `shadcn_chat`, `shadcn_data`), with the tags and, for most of them, a",
        "  `*_node(parent, ...)` builder taking getters (a part made only inside another, as `<CardAction>`, has its tag alone).",
        "- Call `ui::set_web_lines(true)` once as the app starts: shadcn's line heights are CSS's.",
        "- Theme a subtree with `<shadcn::ShadcnProvider in={root} mode={.Dark} ground>`: every tag reads the nearest",
        "  provider (light by default; `mode_by` to follow a signal, `reduced_motion_by` for reduced motion).",
        "- Words: `label=` on a control (also what a screen reader calls it), `text=` on content (a Badge, a Label, a",
        "  Kbd), `x_by=` to follow a signal; bare words among a part's children are `<shadcn::Span text=\"…\" />`.",
        "  Presses: `on_press=`; state the caller holds goes in by `x_by=` getters and out by `on_x_change=`",
        "  callbacks, as each component's doc comment says.",
        "- Icons are Lucide's tags, children of what holds them: `import \"lucide\"`, `<lucide::ChevronDown />`; an",
        "  icon at the start or end of a part's words says so with `ref_view={shadcn::inline_start}` /",
        "  `ref_view={shadcn::inline_end}`.",
        "- The documentation site (`$PIONC run packages/shadcn_showcase_app`, or `shadcn_showcase::showcase_page` to",
        "  embed) lists every component.",
        f"  {written_words};",
        "  every other entry has a page saying whether it is built, linking to its reference.",
        "- Each component's reference is its page on ui.shadcn.com.",
        "",
        "## Implemented",
        "",
    ]
    for e in done:
        if e.get("deprecated"):
            out.append(f"- {e['name']} (`{e['slug']}`): Deprecated; use `<Toaster>` (`sonner`) instead. Reference: {e['reference']}")
        elif e.get("tag"):
            parts = f" Parts: {', '.join('`<' + p + '>`' for p in e['parts'])}." if e.get("parts") else ""
            out.append(f"- `<{e['tag']}>` ({e['package']}): {e['name']}.{parts} Reference: {e['reference']}")
        else:
            out.append(f"- {e['name']} (`{e['slug']}`): {e['description']} Reference: {e['reference']}")
    if planned:
        out += ["", "## Planned", ""]
    for cat in CATEGORIES:
        rows = [e for e in planned if e["category"] == cat]
        if not rows:
            continue
        out.append(f"### {TITLES[cat]}")
        out.append("")
        for e in rows:
            note = f" ({e['note']})" if e.get("note") else ""
            out.append(f"- {e['name']} (`{e['slug']}`){note}: {e['reference']}")
        out.append("")
    return "\n".join(out).rstrip("\n") + "\n"


def pion_str(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'


def upstream_problems(items, upstream):
    """Every entry of ui.shadcn.com's component list (`upstream`'s pages, at its fixed revision) is in the catalogue,
    once, and none besides; an entry that leads elsewhere upstream says where (`lands`), and only such a one."""
    out = []
    slugs = [e["slug"] for e in items]
    for p in upstream["pages"]:
        if p not in slugs:
            out.append(f"upstream's entry {p} is not in the catalogue")
    for s in slugs:
        if s not in upstream["pages"]:
            out.append(f"{s} is no entry of upstream's list")
    for e in items:
        unlisted = e["slug"] in upstream.get("unlisted", [])
        if e.get("listed", True) == unlisted:
            out.append(f"{e['slug']}: upstream's lists {'leave it out' if unlisted else 'show it'}, the catalogue says otherwise (`listed`)")
        want = upstream["lands"].get(e["slug"], "")
        if e.get("lands", "") != want:
            out.append(f"{e['slug']}: lands at {want or 'its own page'} upstream, the catalogue says {e.get('lands') or 'its own page'}")
    return out


def pages_written():
    """The slugs whose documentation page the showcase has (a `DocPage` of a docs_<category>.pion file)."""
    out = set()
    for c in docs_present():
        text = open(os.path.join(SHOWCASE_SRC, f"docs_{c}.pion"), encoding="utf-8").read()
        out |= set(re.findall(r'slug: "([a-z0-9/-]+)"', text))
    return out


def docs_present():
    out = []
    for c in DOC_CATEGORIES:
        if os.path.exists(os.path.join(SHOWCASE_SRC, f"docs_{c}.pion")):
            out.append(c)
    return out


# What an example's source may not hold: it is Pion-JSX tag for tag as upstream writes it (AGENTS.md section 4), not
# a view built by hand.
BUILDER_CALL = re.compile(
    r"\.(box|row|col|gap|words|words_runs|ground|width|height|min_width|max_width|min_height|max_height|padding|"
    r"margin|center|says|fill|grow|shrink|basis|lines_up|fills_across|radius|edge|ink|over|clips|each|pick|show|"
    r"reacts|scroll_box|wraps|order|alpha|group_alpha)\("
    r"|\b[a-z][a-z0-9_]*_node\("
    r"|\b(?:shadcn|ui|lucide)::[A-Z]\w*\s*\("
)


# Example props are optional in this order. Each has a usable standalone default.
EXAMPLE_HEAD = re.compile(
    r"^pub fn [A-Z][A-Za-z0-9]*\(parent : view::View"
    r'(?:, (?P<language>language~ : \(\) -> String = fn\(\) -> String \{ "ar" \}))?'
    r"(?:, (?P<nav>on_navigate~ : \(String\) -> Unit = fn\(_[a-z_]* : String\) -> Unit \{ \(\) \}))?"
    r"\) -> view::View \{$", re.M
)


def example_prop(src, prop):
    head = EXAMPLE_HEAD.search(src)
    return head and head.group(prop)


# The statements an example may make before its root tag: its state, as upstream's `useState` / `useEffect` come
# before its `return` (a signal, a value derived from one, a timer or date on the tree's clock, or a single-line
# translation helper `let dir` / `let t`).
STATE_STATEMENT = re.compile(
    r"^(let [a-z_][a-z0-9_]* = shadcn::today_local\(\)(?:\.year)?$|"
    r'let dir = fn\(\) -> shadcn::Direction \{ if language(?:\(\)|\.get\(\)) == "" \{ \.Ltr \} else \{ \.Rtl \} \}$|'
    r'let t = fn\(en : String, ar : String, he : String\) -> String \{ if language(?:\(\)|\.get\(\)) == "" \{ en \} else if language(?:\(\)|\.get\(\)) == "" \{ he \} else \{ ar \} \}$|'
    r"let [a-z_][a-z0-9_]* : signals::Signal\[[\w:,\[\] ]+\] = signals::signal\(|"
    # a helper upstream's file keeps beside its component (`parseDate`, `formatDate`): a function, no loop in it; `t` and
    # `dir` only in the forms above
    r"let (?!t |dir )[a-z_][a-z0-9_]* = fn\(|"
    r"let [a-z_][a-z0-9_]* = (?:signals::(signal|computed)|shadcn::FormState::new|shadcn::ControlId::new|ui::Field::new)\(|let \([a-z_][a-z0-9_]*, [a-z_][a-z0-9_]*\) = shadcn::data_table_models\(|ui::(after|after_active)\(parent, )"
)

INLINE_LANG_BRANCH = re.compile(r"\b(?:match|if)\s+language(?:\(\)|\.get\(\))")


# Entering a prop expression suspends the surrounding tag. Only the first tag of a
# render function can supply its parent, never its children or an unrelated prop.
RENDER = re.compile(r"\bfn\s*\(\s*(\w+)\s*:\s*view::View\s*(?:,[^{}]*?)?\)\s*->\s*Unit\s*\{")
TAG_TOKEN = re.compile(r"<[A-Za-z]\w*(?:::\w+)?|\bin\s*=\s*(?=\{)|[{}]|(?<![=-])>")


def valid_parents(text):
    roots = {m.end() - 1: m[1] for m in RENDER.finditer(text)}
    outer = text.split("\n", 1)[0].rfind("{")
    roots[outer] = "parent"
    stack = []
    seen = set()
    for token in TAG_TOKEN.finditer(text):
        word = token[0]
        if word == "{":
            stack.append([token.start(), False, False])
        elif word == "}":
            if not stack:
                return False
            scope, has_tag, _ = stack.pop()
            if has_tag and scope in roots and scope not in seen:
                return False
        elif stack:
            frame = stack[-1]
            scope = frame[0]
            if word.startswith("<"):
                frame[2] = not frame[1]
                frame[1] = True
            elif word == ">":
                frame[2] = False
            elif (not frame[2] or scope not in roots or scope in seen
                  or not re.match(r"\{\s*" + roots[scope] + r"\s*\}", text[token.end():])):
                return False
            else:
                seen.add(scope)
    return not stack and outer in seen


def example_problems(name, block):
    """Why the example `name` (its function's lines) is not as AGENTS.md section 4 says an example is written."""
    out = []
    text = strip_comments_and_strings("\n".join(block))
    if not EXAMPLE_HEAD.match(block[0] if block else ""):
        out.append(f"{name}: not `pub fn <PascalCase>(parent : view::View) -> view::View {{`")
    for m in BUILDER_CALL.finditer(text):
        out.append(f"{name}: a view built by hand (`{m.group(0)}`): write it as tags")
    if not valid_parents(text):
        out.append(f"{name}: only a root tag takes in={{...}}, naming its own function's parent")
    if re.search(r"(^|\s)(for|while)\s", text):
        out.append(f"{name}: a loop: write each tag out, as upstream does")
    # its body at the function's own depth: state statements, then the root tag (its opening line, its closing one)
    text_lines = text.split("\n")
    tops = [l[2:] for l in text_lines[1:-1] if l.startswith("  ") and not l.startswith("   ") and l.strip()]
    root = next((i for i, t in enumerate(tops) if t.startswith("<")), None)
    if root is None or any(not t.startswith("</") for t in tops[root + 1 :]):
        out.append(f"{name}: its body does not end with its root tag")
    for t in tops[: root if root is not None else len(tops)]:
        if t.strip() in (")", "}"):
            continue
        if not STATE_STATEMENT.match(t):
            out.append(f"{name}: `{t.strip()[:40]}` before the root tag: only state (a signal, a timer, a date) comes before it")
    root_line = next((i for i, l in enumerate(text_lines[1:-1], 1) if l.startswith("  <")), None)
    if root_line is not None and INLINE_LANG_BRANCH.search("\n".join(text_lines[root_line:-1])):
        out.append(f"{name}: inline `match`/`if language()` branch in JSX body: hoist `let dir` / `let t` before the root tag")
    if any(l.strip() == "()" for l in block):
        out.append(f"{name}: a closing `()`: the function ends with its tag")
    return out


def parse_examples(text, where):
    """The examples of one examples file's `text`: [(name, the function's lines)], and what is wrong with how they are
    marked (an example with no `// @end`, a name told twice)."""
    lines = text.split("\n")
    out = []
    problems = []
    seen = set()
    i = 0
    while i < len(lines):
        m = re.match(r"^// @example ([a-z0-9-]+)$", lines[i])
        if not m:
            i += 1
            continue
        name = m.group(1)
        j = i + 1
        while j < len(lines) and lines[j] != "// @end" and not lines[j].startswith("// @example "):
            j += 1
        if j >= len(lines) or lines[j] != "// @end":
            problems.append(f"{where}: example {name} has no `// @end` before the next example or the file's end")
        if name in seen:
            problems.append(f"{where}: example {name} is marked twice")
        seen.add(name)
        block = lines[i + 1 : j]
        while block and not block[-1].strip():
            block = block[:-1]
        out.append((name, block))
        i = j + 1 if j < len(lines) and lines[j] == "// @end" else j
    return out, problems


def example_sources():
    """Each example's source as the Code part shows it: the imports its function uses, then the whole function, the
    lines between its `// @example <name>` and `// @end`. Problems with how an example is written, too."""
    out = []
    problems = []
    names = set()
    for c in DOC_CATEGORIES:
        path = os.path.join(EXAMPLES_SRC, f"{c}.pion")
        if not os.path.exists(path):
            continue
        text = open(path, encoding="utf-8").read()
        imports = [l for l in text.split("\n") if re.match(r'^import "[a-z_]+"$', l)]
        found, marks = parse_examples(text, os.path.relpath(path, ROOT))
        problems += marks
        for name, block in found:
            if name in names:
                problems.append(f"example {name} is marked in two files")
            names.add(name)
            problems += example_problems(name, block)
            body = "\n".join(block)
            used = [l for l in imports if (l.split('"')[1] + "::") in body]
            fn_name = re.match(r"^pub fn ([A-Z][A-Za-z0-9]*)\(", block[0]) if block else None
            out.append((name, "\n".join(used) + "\n\n" + body, fn_name.group(1) if fn_name else ""))
    return out, problems


PENDING = re.compile(r'Pending\s*\(\s*"((?:\\.|[^"\\])*)"\s*,\s*"((?:\\.|[^"\\])*)"\s*,?\s*\)')
EXAMPLE_REF = re.compile(r'example\(\s*"([a-z0-9-]+)"')
# An example's function named where it is shown or drawn, not its name: the one registry (examples_gen.pion) bypassed
EXAMPLE_FN = re.compile(r"shadcn_examples::([A-Z][A-Za-z0-9]*)\b")
# The examples a category's parity twins draw: the names its `<category>_docs()` lists
TWIN_NAMES = re.compile(r"fn [a-z_]+_docs\(\) -> Array\[[^\n]*\] \{(.*?)\n\}", re.S)


def binding_problems(where, text, examples, functions):
    """A page or a parity file that names an example's function (`shadcn_examples::ButtonGhost`) where it shows or
    draws an example: it takes the example by name from the registry, so what is shown, its Code and its twin are one."""
    out = []
    for f in EXAMPLE_FN.findall(text):
        if f in functions:
            out.append(f"{where}: names the example function {f}: take the example by its name (`example(\"...\")`)")
    for name in twin_names(text):
        if name not in examples:
            out.append(f"{where}: draws example {name}, which no examples file marks")
    return out


def twin_names(text):
    """The examples a parity file's `<category>_docs()` lists, in its order ([] where it has none)."""
    return [name for _, name in twin_pairs(text)]


def twin_pairs(text):
    """The `(component, example)` pairs a parity file's `<category>_docs()` lists, in its order ([] where it has none)."""
    m = TWIN_NAMES.search(text)
    if not m:
        return []
    pairs = re.findall(r'\(\s*"([a-z0-9/-]+)"\s*,\s*"([a-z0-9-]+)"\s*\)', m.group(1))
    if pairs:
        return pairs
    names = re.findall(r'"([a-z0-9-]+)"', m.group(1))
    if not names:
        return []
    slug_m = re.search(r'docs_case\(\s*"([a-z0-9-]+)"\s*,', text)
    slug = slug_m.group(1) if slug_m else ""
    return [(slug, n) for n in names]


def page_examples(text):
    """The `(slug, example)` pairs a `docs_<category>.pion` file shows, in page order."""
    out = []
    # Split into top-level function bodies so each `<slug>_page()` (or `pages_<cat>()`) pairs its own slug & examples.
    parts = re.split(r"(?m)^(?:pub )?fn ", text)
    for part in parts[1:]:
        slugs = re.findall(r'slug:\s*"([a-z0-9/-]+)"', part)
        if not slugs:
            continue
        if len(slugs) == 1:
            slug = slugs[0]
            for name in EXAMPLE_REF.findall(part):
                out.append((slug, name))
        else:
            for block in part.split("DocPage::{")[1:]:
                sm = re.search(r'slug:\s*"([a-z0-9/-]+)"', block)
                if not sm:
                    continue
                for name in EXAMPLE_REF.findall(block):
                    out.append((sm.group(1), name))
    return out


def twin_problems(where, shown, twins):
    """The parity twins of a category (`twins`, `(component, name)` pairs from `<category>_docs()`) against the examples
    its pages show (`shown`, `(slug, name)` pairs): one twin for each with the same component, in the pages' order, none
    missing or added, even when two previews have the same name."""
    out = []
    for slug, name in (Counter(shown) - Counter(twins)).elements():
        out.append(f"{where}: {slug}/{name} is shown on its page and has no matching twin")
    for slug, name in (Counter(twins) - Counter(shown)).elements():
        out.append(f"{where}: {slug}/{name} is drawn without a matching preview")
    if not out and twins != shown:
        out.append(f"{where}: the twins are not in the order the pages show them")
    return out


CASES_DOCS_JS = """
import(process.argv[1]).then((m) => {
  const out = {};
  for (const [slug, def] of Object.entries(m.CASES)) {
    if (def.docs) out[slug] = { order: def.docs.order || [], skip: def.docs.skip || [] };
  }
  process.stdout.write(JSON.stringify(out));
});
"""


def read_cases_docs():
    """{slug: {"order": [...], "skip": [...]}} as `scripts/cases/*.mjs` define them."""
    url = "file://" + os.path.join(ROOT, "scripts", "shadcn_cases.mjs")
    out = subprocess.run(["node", "-e", CASES_DOCS_JS, url], capture_output=True, text=True)
    if out.returncode != 0:
        raise SystemExit(f"catalog: cannot read scripts/cases with node: {out.stderr.strip()}")
    return json.loads(out.stdout)


def docs_cases_problems(where, shown_pairs, cases_docs):
    """Every example a page shows must be in its component's `docs.order` in `scripts/cases/*.mjs` and never in
    `docs.skip`, and each written page's drawn order must match `docs.order` less `docs.skip`."""
    out = []
    by_slug = {}
    for slug, name in shown_pairs:
        by_slug.setdefault(slug, []).append(name)
    for slug, shown in by_slug.items():
        d = cases_docs.get(slug)
        if not d:
            out.append(f"{where}: {slug} has no `docs` entry in scripts/cases")
            continue
        order = d.get("order") or []
        skip = set(d.get("skip") or [])
        for name in shown:
            if name in skip:
                out.append(f"{where}: {slug}/{name} is shown on its page and listed in scripts/cases `skip`")
            elif name not in order:
                out.append(f"{where}: {slug}/{name} is shown on its page and missing from scripts/cases `docs.order`")
        expected = [n for n in order if n not in skip]
        if not out and expected != shown:
            out.append(f"{where}: {slug}'s scripts/cases `docs` ({expected}) does not match the page ({shown})")
    return out


def page_problems(where, text, items, examples):
    """What a docs_<category>.pion file says that is not so: an example it shows that no examples file marks, a
    Pending block that waits for a component already built or one the catalogue does not list, or that names as not
    built a component that is."""
    out = []
    by_slug = {e["slug"]: e for e in items}
    by_name = {e["name"]: e for e in items}
    for name in EXAMPLE_REF.findall(text):
        if name not in examples:
            out.append(f"{where}: shows example {name}, which no examples file marks")
    pending = PENDING.findall(text)
    if len(pending) != len(re.findall(r"\bPending\s*\(", text)):
        out.append(f"{where}: Pending expects a literal reason and a literal component slug or empty string")
    for note, slug in pending:
        if slug:
            if slug not in by_slug:
                out.append(f"{where}: a Pending block waits for {slug}, which the catalogue does not list")
            elif by_slug[slug]["status"] == "done":
                out.append(f"{where}: a Pending block waits for {slug}, which is built")
        m = re.match(r"^(.+?) (?:is|are) not built in Invar shadcn", note)
        if m:
            named = [n.strip() for n in re.split(r",| and ", m.group(1)) if n.strip()]
            if named and all(n in by_name for n in named):
                for n in named:
                    if by_name[n]["status"] == "done":
                        out.append(f"{where}: a Pending block says {n} is not built; it is")
    return out


FACADE_SRC = os.path.join(ROOT, "packages", "shadcn", "src", "shadcn.pion")
LUCIDE_SRC = os.path.join(ROOT, "packages", "lucide", "src")


def api_names():
    """The names a program can write after `shadcn::` and after `lucide::`: what the facade and the lucide package
    make public."""
    facade = open(FACADE_SRC, encoding="utf-8").read()
    shadcn = set(re.findall(r"^pub fn ([A-Za-z_][A-Za-z0-9_]*)", facade, re.M))
    shadcn |= set(re.findall(r"^pub use [A-Za-z_:]+::([A-Za-z_][A-Za-z0-9_]*)", facade, re.M))
    shadcn |= set(re.findall(r"^pub (?:struct|enum|type|let) ([A-Za-z_][A-Za-z0-9_]*)", facade, re.M))
    lucide = set()
    for n in sorted(os.listdir(LUCIDE_SRC)):
        if n.endswith(".pion") and not n.endswith("_test.pion"):
            text = open(os.path.join(LUCIDE_SRC, n), encoding="utf-8").read()
            lucide |= set(re.findall(r"^pub (?:fn|struct|enum|let) ([A-Za-z_][A-Za-z0-9_]*)", text, re.M))
    return {"shadcn": shadcn, "lucide": lucide}


def stale_names(where, text, names):
    """Each `shadcn::X` / `lucide::X` in `text` that the library does not have (a page or llms.txt naming an API
    that is gone)."""
    out = []
    for pkg, name in sorted(set(re.findall(r"\b(shadcn|lucide)::([A-Za-z_][A-Za-z0-9_]*)", text))):
        if name not in names[pkg]:
            out.append(f"{where}: `{pkg}::{name}` is no part of the library")
    return out


def parts_problems(items, names):
    """A built component whose tag or parts the facade does not carry."""
    out = []
    for e in items:
        if e["status"] != "done":
            continue
        for t in [e.get("tag")] + list(e.get("parts") or []):
            if t and t not in names["shadcn"]:
                out.append(f"{e['slug']}: `<{t}>` is not in the shadcn facade")
    return out


def render_showcase(items):
    present = docs_present()
    out = [
        "// Generated by scripts/gen_catalog.py from catalog/components.json, the docs_<category>.pion files here and",
        "// packages/shadcn_examples: edit those and run the script.",
        "",
        "/// The categories, in the showcase's navigation order: (key, title).",
        "pub fn catalog_categories() -> Array[(String, String)] {",
        "  [" + ", ".join(f"({pion_str(c)}, {pion_str(TITLES[c])})" for c in CATEGORIES) + "]",
        "}",
        "",
        "/// Every component of the catalogue, in its order.",
        "pub fn catalog_entries() -> Array[ShowcaseEntry] {",
        "  [",
    ]
    for e in items:
        args = ", ".join(pion_str(e.get(k) or "") for k in ("slug", "name", "category", "package", "tag", "reference", "description", "lands"))
        args += ", " + ("true" if e.get("listed", True) else "false")
        out.append(f"    entry({args}, {'true' if e['status'] == 'done' else 'false'}),")
    out += [
        "  ]",
        "}",
        "",
        "/// The pages of `category`'s components (none where the category has no docs file yet).",
        "pub fn category_pages(category : String) -> Array[DocPage] {",
        "  match category {",
    ]
    for c in present:
        out.append(f"    {pion_str(c)} => pages_{c}()")
    out += ["    _ => []", "  }", "}", ""]
    return "\n".join(out)


def render_examples():
    found = example_sources()[0]
    out = [
        "// Generated by scripts/gen_catalog.py from the `// @example` marks of this package's sources: edit those and run",
        "// the script.",
        "",
        'import "view"',
        "",
        "/// Every example marked here, by its name (upstream's, `button-demo`), in the order they are marked.",
        "pub fn example_names() -> Array[String] {",
        "  [",
    ]
    for name, _, _ in found:
        out.append(f"    {pion_str(name)},")
    out += [
        "  ]",
        "}",
        "",
        "/// The function of example `name`, the one its marks hold (None: no example of that name).",
        "pub fn example_make(name : String) -> Option[(view::View) -> view::View] {",
        "  match name {",
    ]
    for name, src, fn_name in found:
        if example_prop(src, "language"):
            out.append(f'    {pion_str(name)} => example_make_language(name, fn() {{ "ar" }})')
        elif example_prop(src, "nav"):
            out.append(f"    {pion_str(name)} => Some(fn(p : view::View) -> view::View {{ {fn_name}(p) }})")
        else:
            out.append(f"    {pion_str(name)} => Some({fn_name})")
    out += [
        "    _ => None",
        "  }",
        "}",
        "",
        "/// The function of example `name`, passing `on_navigate` where the example accepts it.",
        "pub fn example_make_nav(name : String, on_navigate : (String) -> Unit) -> Option[(view::View) -> view::View] {",
        "  match name {",
    ]
    for name, src, fn_name in found:
        if example_prop(src, "nav") and example_prop(src, "language"):
            out.append(f'    {pion_str(name)} => example_make_language(name, fn() {{ "ar" }}, on_navigate=on_navigate)')
        elif example_prop(src, "nav"):
            out.append(
                f"    {pion_str(name)} => Some(fn(p : view::View) -> view::View {{ {fn_name}(p, on_navigate=on_navigate) }})"
            )
    out += [
        "    _ => example_make(name)",
        "  }",
        "}",
        "",
        "/// Bind a translated preview to its own language. None for previews without a selector.",
        "pub fn example_make_language(name : String, language : () -> String, on_navigate~ : (String) -> Unit = fn(_s : String) -> Unit { () }) -> Option[(view::View) -> view::View] {",
        "  match name {",
    ]
    for name, src, fn_name in found:
        if example_prop(src, "language"):
            nav = ", on_navigate=on_navigate" if example_prop(src, "nav") else ""
            out.append(
                f"    {pion_str(name)} => Some(fn(p : view::View) -> view::View {{ {fn_name}(language_parent(p, language), language=language{nav}) }})"
            )
    out += [
        "    _ => None",
        "  }",
        "}",
        "",
        "/// The source of example `name` as the Code part shows it: the imports its function uses, then the function whole",
        "/// (\"\" for none).",
        "pub fn example_source(name : String) -> String {",
        "  match name {",
    ]
    for name, src, _ in found:
        out.append(f"    {pion_str(name)} => {pion_str(src)}")
    out += ["    _ => \"\"", "  }", "}", ""]
    return "\n".join(out)


def block_candidates(files):
    """The files a block may show: blocks_* and charts_* sources, no tests, no generated files, not the viewer."""
    return sorted(
        f for f in files
        if f.endswith(".pion") and (f.startswith("blocks_") or f.startswith("charts_"))
        and not f.endswith("_test.pion") and not f.endswith("_gen.pion") and f not in BLOCK_VIEWER_FILES
    )


def block_files_of(entry, sources):
    """The files of the block drawn from `entry`: the entry first, then what was split off from it
    (blocks_<entry>_*.pion), then every candidate file defining a function it reaches, by name."""
    stem = entry[: -len(".pion")]
    split = sorted(f for f in sources if f.startswith(stem + "_"))
    defined = {}
    for f, text in sources.items():
        for m in re.finditer(r"^(?:pub )?fn ([a-z_][A-Za-z0-9_]*)\(", text, re.M):
            defined.setdefault(m.group(1), f)
    seen = [entry] + split
    todo = list(seen)
    while todo:
        text = strip_comments_and_strings(sources[todo.pop(0)])
        for name in re.findall(r"(?<![\w.:])([a-z_][A-Za-z0-9_]*)\(", text):
            f = defined.get(name)
            if f is not None and f not in seen:
                seen.append(f)
                todo.append(f)
    return [entry] + split + sorted(f for f in seen if f != entry and f not in split)


def block_sources_problems(entries, files):
    return [f"blocks: entry {e} of {c} is not among packages/shadcn_showcase/src's block files"
            for c, e in entries.items() if e not in files]


def render_block_sources(src_dir=SHOWCASE_SRC, entries=BLOCK_ENTRIES):
    names = block_candidates(os.listdir(src_dir))
    sources = {}
    for f in names:
        with open(os.path.join(src_dir, f), encoding="utf-8") as fh:
            sources[f] = fh.read()
    problems = block_sources_problems(entries, sources)
    if problems:
        return None, problems
    lists = {c: block_files_of(e, sources) for c, e in entries.items()}
    shown = sorted({f for fs in lists.values() for f in fs})
    out = [
        "// Generated by scripts/gen_catalog.py from the blocks_* and charts_* sources here: edit those and run the script.",
        "",
        "/// The files of a block category's Code view: its entry file first, then those it uses.",
        "fn block_files(category : String) -> Array[String] {",
        "  match category {",
    ]
    for c, fs in lists.items():
        out.append(f"    {pion_str(c)} => [" + ", ".join(pion_str(f) for f in fs) + "]")
    out += [
        "    _ => []",
        "  }",
        "}",
        "",
        "/// The source of `name` as the repository holds it (\"\" for a file no block shows).",
        "fn block_source(name : String) -> String {",
        "  match name {",
    ]
    for f in shown:
        out.append(f"    {pion_str(f)} => {pion_str(sources[f])}")
    out += ["    _ => \"\"", "  }", "}", ""]
    return "\n".join(out), []


def self_test():
    """The checks above, each shown a case it must refuse (and a well-formed one it must take): run in CI beside
    `--check`, so a check that stops refusing is seen."""
    failed = []

    def expect(what, problems, n=1):
        if len(problems) != n:
            failed.append(f"{what}: {len(problems)} problems, {n} expected: {problems}")

    good = [
        "pub fn Good(parent : view::View) -> view::View {",
        "  let n = signals::signal(1.0)",
        '  <ui::Row in={parent} gap={8.0}>',
        '    <shadcn::Button label="A" />',
        "  </ui::Row>",
        "}",
    ]
    expect("a well-formed example", example_problems("good", good), 0)
    lang = 'pub fn GoodRtl(parent : view::View, language~ : () -> String = fn() -> String { "ar" }) -> view::View {'
    dir_stmt = '  let dir = fn() -> shadcn::Direction { if language() == "en" { .Ltr } else { .Rtl } }'
    t_stmt = '  let t = fn(en : String, ar : String, he : String) -> String { if language() == "en" { en } else if language() == "he" { he } else { ar } }'
    dir_sig = dir_stmt.replace("language()", "language.get()")
    t_sig = t_stmt.replace("language()", "language.get()")
    expect("a translated example", example_problems("good-rtl", [lang, dir_stmt, t_stmt] + good[1:]), 0)
    expect("a standalone signal-translated example", example_problems("good-sig-rtl", [good[0], '  let language = signals::signal("ar")', dir_sig, t_sig] + good[2:]), 0)
    expect("a different default", example_problems("good-rtl", [lang.replace('"ar"', '"en"')] + good[1:]))
    expect("a translated example still needs tags", example_problems("good-rtl", [lang] + good[1:3] + ["    ui::Box(parent)"] + good[4:]))
    expect("inline if language() in JSX is refused", example_problems("bad-if", [lang] + good[1:3] + ['    <shadcn::Button label_by=>{ if language() == "en" { "A" } else { "B" } } />'] + good[4:]))
    expect("inline match language() in JSX is refused", example_problems("bad-match", [lang] + good[1:3] + ['    <shadcn::Button label_by=>{ match language() { "en" => "A", _ => "B" } } />'] + good[4:]))
    expect("inline if language.get() in JSX is refused", example_problems("bad-sig-if", [good[0], '  let language = signals::signal("ar")'] + good[2:3] + ['    <shadcn::Button label_by=>{ if language.get() == "en" { "A" } else { "B" } } />'] + good[4:]))
    expect("arbitrary helper fn before root is refused", example_problems("bad-helper", [lang, '  let t = fn(x : String) -> String { x }'] + good[1:]))
    helper = ["  let parse_date = fn(raw : String) -> Option[shadcn::CalDate] {", '    if raw == "" { None } else { None }', "  }"]
    expect("a helper beside the component", example_problems("helper", good[:1] + helper + good[1:]), 0)
    expect("a helper's loop is refused", example_problems("helper-loop", good[:1] + helper[:1] + ["    for c in raw.split(\"\") { () }"] + helper[1:] + good[1:]))
    expect("a helper named dir is refused", example_problems("bad-dir", [lang, '  let dir = fn(x : String) -> String { x }'] + good[1:]))
    expect("a value before root is refused", example_problems("bad-value", good[:1] + ['  let n = 3'] + good[1:]))
    both = lang.replace(" }) -> view", " }, on_navigate~ : (String) -> Unit = fn(_s : String) -> Unit { () }) -> view")
    expect("a translated route", example_problems("route-rtl", [both] + good[1:]), 0)
    if not example_prop('import "view"\n\n' + both, "nav") or not example_prop(both, "language") or example_prop(lang, "nav"):
        failed.append("a translated route must accept both callbacks")
    typed = "  let date : signals::Signal[Option[shadcn::CalDate]] = "
    expect("typed signal", example_problems("date", good[:1] + [typed + "signals::signal(None)"] + good[2:]), 0)
    expect("unrelated initializer", example_problems("date", good[:1] + [typed + "other(None)"] + good[2:]))
    for expr, faults in [("shadcn::today_local()", 0), ("shadcn::today_local().year", 0),
                         ("shadcn::today_local().other()", 1), ("other::today_local()", 1)]:
        expect(expr, example_problems("date", good[:1] + ["  let today = " + expr] + good[2:]), faults)
    for call in ("shadcn::Button", "ui::Col", "lucide::Plus"):
        expect("direct view call", example_problems("call", good[:3] + [f"    {call}(parent)"] + good[4:]))
    expect("quoted call", example_problems("quote", good[:3] + ['    <shadcn::Span text="ui::Col(" /> // ui::Box('] + good[4:]), 0)
    expect("quote in comment", example_problems("comment", good[:3] + ['    // "', '    ui::Box(parent) // "'] + good[4:]))
    render = "    <ui::Box children={fn(p : view::View, id : String) -> Unit { let _ = <ui::Col in={p}><ui::Box /></ui::Col> }} />"
    for case, line, faults in [
        ("render", render, 0),
        ("missing render parent", render.replace(" in={p}", ""), 1),
        ("wrong parent", render.replace("in={p}", "in={parent}"), 1),
        ("nested", render.replace("<ui::Box />", "<ui::Box in={p} />"), 1),
        ("not a renderer", render.replace("p : view::View", "p : String"), 1),
    ]:
        expect(case, example_problems(case, good[:3] + [line] + good[4:]), faults)
    expect("missing outer parent", example_problems("outer", good[:2] + ["  <ui::Row>", render] + good[4:]))
    nested = good[:3] + ['    shadcn::button_node(parent, fn() { "A" })'] + good[4:]
    expect("a builder called inside the root tag", example_problems("nested", nested))
    moved = good[:2] + ["  <ui::Row gap={8.0}>", '    <shadcn::Button in={parent} label="A" />'] + good[4:]
    expect("`in={parent}` on a tag inside the root", example_problems("moved", moved))
    inline = good[:2] + ['  <ui::Row gap={8.0}><shadcn::Button in={parent} label="A" /><shadcn::Button label="B" />'] + good[4:]
    expect("`in={parent}` on a tag inside the root, on the root's own line", example_problems("inline", inline))
    arrow = good[:2] + ['  <ui::Row in={parent} gap={8.0} on_tap=>{ 1 }>'] + good[3:]
    expect("a root whose props hold `=>`", example_problems("arrow", arrow), 0)
    before = good[:2] + ["  <ui::Show when=>{ true } in={parent}>", good[3], "  </ui::Show>", "}"]
    expect("arrow before the root parent", example_problems("before", before), 0)
    expect("child after an arrow", example_problems("child", before[:3] + ["    <ui::Box in={parent} />"] + before[4:]))
    expect("arrows are not tag ends", [m[0] for m in TAG_TOKEN.finditer("=> ->")], 0)
    minimum = good[:3] + ['    <shadcn::Slider min={0.0} />'] + good[4:]
    expect("a prop named like `in` (`min={...}`)", example_problems("min", minimum), 0)
    noted = good[:3] + ["    // (a word on it, for the reader)"] + good[3:]
    expect("a comment in an example", example_problems("noted", noted), 0)
    shown = [("button", "button-demo"), ("button", "button-outline"), ("button", "button-ghost")]
    expect("twins one to one with the page", twin_problems("t", shown, list(shown)), 0)
    expect("a twin drawn twice in place of another", twin_problems("t", shown, [("button", "button-demo"), ("button", "button-ghost"), ("button", "button-ghost")]), 2)
    expect("two occurrences with matching twins", twin_problems("t", shown * 2, shown * 2), 0)
    expect("a repeated preview missing its twin", twin_problems("t", shown + shown[:1], shown))
    expect("a twin missing", twin_problems("t", shown, shown[:2]))
    expect("a twin of an example no page shows", twin_problems("t", shown, shown + [("button", "button-link")]))
    expect("twins out of the page's order", twin_problems("t", shown, [shown[1], shown[0], shown[2]]))
    expect("a twin filed under another component", twin_problems("t", [("alert", "alert-demo")], [("badge", "alert-demo")]), 2)
    cases_ok = {"alert": {"order": ["alert-demo", "alert-rtl"], "skip": ["alert-rtl"]}}
    expect("cases docs match the page", docs_cases_problems("t", [("alert", "alert-demo")], cases_ok), 0)
    cases_skipped = {"alert": {"order": ["alert-demo", "alert-rtl"], "skip": ["alert-rtl", "alert-demo"]}}
    expect("a shown example put in scripts/cases skip", docs_cases_problems("t", [("alert", "alert-demo")], cases_skipped))
    funcs = {"ButtonOutline", "ButtonGhost"}
    expect("a page naming an example's function", binding_problems("t", 'Example(example("button-outline", shadcn_examples::ButtonGhost))', {"button-outline"}, funcs))
    expect("a page taking an example by its name", binding_problems("t", 'Example(example("button-outline"))', {"button-outline"}, funcs), 0)
    twins = 'fn actions_docs() -> Array[String] {\n  ["button-outline", "button-nope"]\n}'
    expect("a twin of an example none marks", binding_problems("t", twins, {"button-outline"}, funcs))
    pairs = 'fn surfaces_docs() -> Array[(String, String)] {\n  [("alert", "alert-demo"), ("alert", "alert-nope")]\n}'
    expect("a twin of an example none marks, listed with its component", binding_problems("t", pairs, {"alert-demo"}, funcs))
    expect("a twin drawing an example's function", binding_problems("t", 'docs_case("button", "button-outline", shadcn_examples::ButtonGhost)', {"button-outline"}, funcs))
    text = "\n".join(["// @example a", *good, "// @end", "// @example b", *good])
    expect("an example with no // @end", parse_examples(text, "t")[1])
    text = "\n".join(["// @example a", *good, "// @end", "// @example a", *good, "// @end"])
    expect("an example marked twice", parse_examples(text, "t")[1])
    items = [
        {"slug": "button", "name": "Button", "status": "done", "tag": "Button", "parts": ["ButtonPart"]},
        {"slug": "dropdown-menu", "name": "Dropdown Menu", "status": "planned"},
    ]
    expect("a page showing an example none marks", page_problems("t", 'example("nope", f)', items, {"a"}))
    expect("a Pending block waiting for a built component", page_problems("t", 'Pending("x", "button")', items, set()))
    expect("reversed Pending arguments", page_problems("t", 'Pending("calendar-hijri", "Waiting for calendar support.")', items, set()))
    expect("a Pending block waiting for no listed component", page_problems("t", 'Pending("x", "nope")', items, set()))
    expect(
        "a Pending block naming a built component as not built",
        page_problems("t", 'Pending("Button and Dropdown Menu are not built in Invar shadcn yet.", "")', items, set()),
    )
    expect("a well-formed Pending block", page_problems("t", 'Pending("Dropdown Menu is not built in Invar shadcn yet.", "dropdown-menu")', items, set()), 0)
    names = {"shadcn": {"Button", "Span"}, "lucide": {"ChevronDown"}}
    expect("a name the library does not have", stale_names("t", '<shadcn::Icon name="x" /> <lucide::ChevronDown />', names))
    expect("a part the facade does not carry", parts_problems(items, names))
    upstream = {"pages": ["button", "dropdown-menu", "form"], "lands": {"form": "https://x/docs/forms"}, "unlisted": ["form"]}
    form = {"slug": "form", "name": "Form", "status": "planned", "lands": "https://x/docs/forms", "listed": False}
    expect("the upstream entries all listed", upstream_problems(items + [form], upstream), 0)
    expect("an upstream entry left out", upstream_problems(items, upstream))
    expect("an entry upstream does not list", upstream_problems(items + [form, {"slug": "extra", "name": "X", "status": "planned"}], upstream))
    expect("an entry that leads elsewhere not saying so", upstream_problems(items + [dict(form, lands="")], upstream))
    expect("an entry upstream's lists leave out, listed", upstream_problems(items + [dict(form, listed=True)], upstream))
    expect(
        "a normal done component with empty package and tag is refused",
        validate([{"slug": "button", "name": "Button", "category": "actions", "package": "", "tag": "", "reference": "https://x", "status": "done", "description": "x"}]),
    )
    fake_pkgs = {
        "shadcn_actions": {
            "btn.pion": "pub fn FakeBtn(parent : view::View) -> view::View { parent }\n",
            "btn_test.pion": "test \"t\" { FakeBtn(root) }\n",
        },
        "shadcn_forms": {
            "other.pion": "pub fn Other(parent : view::View) -> view::View { parent }\n",
        },
        "shadcn_overlays": {
            "combo.pion": "pub fn FakeCombo(parent : view::View) -> view::View { parent }\n",
            "combo_test.pion": "test \"t\" { <FakeCombo /> }\n",
        },
    }
    expect(
        "a done component tested via direct Tag( call is accepted",
        validate(
            [{"slug": "fake-btn", "name": "FakeBtn", "category": "actions", "package": "shadcn_actions", "tag": "FakeBtn", "reference": "https://x", "status": "done", "description": "x"}],
            pkg_sources=fake_pkgs,
            written_pages=set(),
        ),
        0,
    )
    expect(
        "a planned component whose tag is already exported in its package is refused",
        validate(
            [{"slug": "fake-btn", "name": "FakeBtn", "category": "actions", "package": "shadcn_actions", "tag": "FakeBtn", "reference": "https://x", "status": "planned", "description": "x"}],
            pkg_sources=fake_pkgs,
            written_pages=set(),
        ),
    )
    expect(
        "a planned component whose tag is already exported in another shadcn_* package is refused",
        validate(
            [{"slug": "fake-combo", "name": "FakeCombo", "category": "forms", "package": "shadcn_forms", "tag": "FakeCombo", "reference": "https://x", "status": "planned", "description": "x"}],
            pkg_sources=fake_pkgs,
            written_pages=set(),
        ),
    )
    expect(
        "a planned component that already has a written showcase page is refused",
        validate(
            [{"slug": "fake-future", "name": "FakeFuture", "category": "data", "package": "shadcn_data", "tag": "FakeFuture", "reference": "https://x", "status": "planned", "description": "x"}],
            pkg_sources=fake_pkgs,
            written_pages={"fake-future"},
        ),
    )
    expect(
        "a done component whose package does not match the actual exporting package is refused",
        validate(
            [{"slug": "fake-combo", "name": "FakeCombo", "category": "forms", "package": "shadcn_forms", "tag": "FakeCombo", "reference": "https://x", "status": "done", "description": "x"}],
            pkg_sources=fake_pkgs,
            written_pages=set(),
        ),
        2,
    )
    expect(
        "a planned component with empty tag (attempting to bypass export check) is refused",
        validate(
            [{"slug": "fake-btn", "name": "FakeBtn", "category": "actions", "package": "shadcn_actions", "tag": "", "reference": "https://x", "status": "planned", "description": "x"}],
            pkg_sources=fake_pkgs,
            written_pages=set(),
        ),
    )
    fake_comment_only = {
        "shadcn_data": {
            "chart.pion": "pub fn FakeChart(parent : view::View) -> view::View { parent }\n",
            "chart_test.pion": 'test "FakeChart(root) <FakeChart />" {\n  // FakeChart(root) <FakeChart />\n}\n',
        },
    }
    expect(
        "a done component whose test only mentions Tag in strings or comments is refused",
        validate(
            [{"slug": "fake-chart", "name": "FakeChart", "category": "data", "package": "shadcn_data", "tag": "FakeChart", "reference": "https://x", "status": "done", "description": "x"}],
            pkg_sources=fake_comment_only,
            written_pages=set(),
        ),
    )
    expect(
        "a planned component marked docs_only with non-empty package/tag is refused",
        validate(
            [{"slug": "fake-chart", "name": "FakeChart", "category": "data", "package": "shadcn_data", "tag": "FakeChart", "reference": "https://x", "status": "planned", "docs_only": True, "description": "x"}],
            pkg_sources=fake_comment_only,
            written_pages=set(),
        ),
    )
    expect(
        "a done component tested via JSX <Tag /> is accepted",
        validate(
            [{"slug": "fake-combo", "name": "FakeCombo", "category": "overlays", "package": "shadcn_overlays", "tag": "FakeCombo", "reference": "https://x", "status": "done", "description": "x"}],
            pkg_sources=fake_pkgs,
            written_pages=set(),
        ),
        0,
    )
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        files = {
            "blocks_dashboard.pion": "fn dashboard(p : view::View) -> Unit {\n  chart_card(p)\n  // helper(p)\n  say(\"tool(\")\n  p.other_tool()\n}\n",
            "blocks_dashboard_table.pion": "fn dashboard_table() -> Unit {\n}\n",
            "blocks_preview.pion": "fn preview_block() -> Unit {\n}\n",
            "blocks_preview_chat.pion": "fn preview_chat() -> Unit {\n}\n",
            "charts_cards.pion": "pub fn chart_card(p : view::View) -> Unit {\n  deep()\n}\n",
            "charts_deep.pion": "fn deep() -> Unit {\n}\n",
            "blocks_tools.pion": "fn helper() -> Unit {\n}\nfn tool() -> Unit {\n}\nfn other_tool() -> Unit {\n}\n",
            "blocks_page.pion": "fn blocks_page() -> Unit {\n}\n",
            "blocks_dashboard_test.pion": "test \"x\" {\n}\n",
            "blocks_code_gen.pion": "fn block_files() -> Unit {\n}\n",
            "page.pion": "fn say() -> Unit {\n}\n",
        }
        for name, text in files.items():
            with open(os.path.join(tmp, name), "w", encoding="utf-8") as f:
                f.write(text)
        entries = {"dashboard": "blocks_dashboard.pion", "preview": "blocks_preview.pion"}
        text, problems = render_block_sources(tmp, entries)
        expect("block sources from well-formed files", problems, 0)
        text = text or ""
        want = '"dashboard" => ["blocks_dashboard.pion", "blocks_dashboard_table.pion", "charts_cards.pion", "charts_deep.pion"]'
        if want not in text:
            failed.append("block files: the entry, its split files and what it calls, transitively, in that order")
        if '"preview" => ["blocks_preview.pion", "blocks_preview_chat.pion"]' not in text:
            failed.append("block files: a split chat file follows its preview without being called")
        for absent in ("blocks_tools.pion", "blocks_page.pion", "blocks_dashboard_test.pion", "blocks_code_gen.pion", "page.pion"):
            if f'"{absent}" =>' in text:
                failed.append(f"block sources: {absent} (a comment, a string, a method, a test, the viewer, a generated or shell file) is shown")
        if '"charts_deep.pion" => "fn deep() -> Unit {\\n}\\n"' not in text:
            failed.append("block sources: a file's source is held whole, escaped")
        with open(os.path.join(tmp, "blocks_dashboard_cards.pion"), "w", encoding="utf-8") as f:
            f.write("fn dashboard_cards() -> Unit {\n}\n")
        later, _ = render_block_sources(tmp, entries)
        if later == text or "blocks_dashboard_cards.pion" not in (later or ""):
            failed.append("block sources: a split file added later is not taken in, so --check would not see it stale")
        expect("a missing block entry", render_block_sources(tmp, {"login": "blocks_auth.pion"})[1])
    if failed:
        print("\n".join("catalog self-test: " + f for f in failed), file=sys.stderr)
        return 1
    print("catalog self-test ok")
    return 0


def check_snippets():
    """Verify each extracted example snippet compiles in complete isolation (no stage.pion, no helpers, no cross-snippet calls)."""
    pionc = os.environ.get("PIONC", "")
    if not pionc:
        print("catalog: --check-snippets requires PIONC", file=sys.stderr)
        return 1
    ws_toml = open(os.path.join(ROOT, "pion.toml"), encoding="utf-8").read()
    ws_deps = {}
    in_deps = False
    for line in ws_toml.splitlines():
        if line.strip() == "[workspace.dependencies]":
            in_deps = True
            continue
        if in_deps:
            if line.startswith("["):
                break
            m = re.match(r"^([a-z_]+)\s*=\s*(.+)$", line.strip())
            if m:
                ws_deps[m.group(1)] = m.group(2)
    found, errs = example_sources()
    if errs:
        for e in errs:
            print(f"catalog: {e}", file=sys.stderr)
        return 1
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        members = []
        pkg_deps = "\n".join([
            f'lucide = {{ path = "{os.path.join(ROOT, "packages", "lucide")}" }}',
            "motion = { workspace = true }",
            f'shadcn = {{ path = "{os.path.join(ROOT, "packages", "shadcn")}" }}',
            f'tw = {{ path = "{os.path.join(ROOT, "packages", "tw")}" }}',
            "signals = { workspace = true }",
            "view = { workspace = true }",
            "ui = { workspace = true }",
        ])
        for i, (name, src, _) in enumerate(found):
            pkg = f"s_{i}_{name.replace('-', '_')}"
            members.append(pkg)
            pdir = os.path.join(tmp, pkg)
            os.makedirs(os.path.join(pdir, "src"))
            with open(os.path.join(pdir, "pion.toml"), "w", encoding="utf-8") as f:
                f.write(f'[package]\nname = "{pkg}"\nversion = "0.1.0"\nlicense = "MIT"\n\n[dependencies]\n{pkg_deps}\n')
            with open(os.path.join(pdir, "src", "lib.pion"), "w", encoding="utf-8") as f:
                f.write(src + "\n")
        ws_lines = [
            "[workspace]",
            "members = [" + ", ".join(f'"{m}"' for m in members) + "]",
            "",
            "[workspace.dependencies]",
            f"motion = {ws_deps['motion']}",
            f"signals = {ws_deps['signals']}",
            f"view = {ws_deps['view']}",
            f"ui = {ws_deps['ui']}",
            "",
        ]
        with open(os.path.join(tmp, "pion.toml"), "w", encoding="utf-8") as f:
            f.write("\n".join(ws_lines))
        out = subprocess.run([pionc, "check", "--json"], cwd=tmp, capture_output=True, text=True)
        if out.returncode != 0 or '"ok":true' not in out.stdout:
            print(f"catalog: standalone snippet check failed:\n{out.stdout}\n{out.stderr}", file=sys.stderr)
            return 1
    print(f"snippets ok: {len(found)} isolated standalone examples")
    return 0


def main():
    if "--self-test" in sys.argv[1:]:
        return self_test()
    if "--check-snippets" in sys.argv[1:]:
        return check_snippets()
    with open(SOURCE, encoding="utf-8") as f:
        items = json.load(f)["components"]
    errors = validate(items) + example_sources()[1]
    errors += upstream_problems(items, json.load(open(UPSTREAM, encoding="utf-8")))
    names = api_names()
    errors += parts_problems(items, names)
    errors += stale_names("llms.txt", render_llms(items), names)
    examples = {n for n, _, _ in example_sources()[0]}
    functions = {f for _, _, f in example_sources()[0]}
    for c in docs_present():
        path = os.path.join(SHOWCASE_SRC, f"docs_{c}.pion")
        text = open(path, encoding="utf-8").read()
        errors += stale_names(os.path.relpath(path, ROOT), text, names)
        errors += page_problems(os.path.relpath(path, ROOT), text, items, examples)
        errors += binding_problems(os.path.relpath(path, ROOT), text, examples, functions)
    cases_docs = read_cases_docs()
    for c in DOC_CATEGORIES:
        path = os.path.join(SHOTS_SRC, f"parity_{c}.pion")
        twins = []
        if os.path.exists(path):
            text = open(path, encoding="utf-8").read()
            errors += binding_problems(os.path.relpath(path, ROOT), text, examples, functions)
            twins = twin_pairs(text)
        page = os.path.join(SHOWCASE_SRC, f"docs_{c}.pion")
        shown = page_examples(open(page, encoding="utf-8").read()) if os.path.exists(page) else []
        errors += twin_problems(os.path.relpath(path, ROOT), shown, twins)
        if shown:
            errors += docs_cases_problems(os.path.relpath(page, ROOT), shown, cases_docs)
    if errors:
        for e in errors:
            print(f"catalog: {e}", file=sys.stderr)
        return 1
    block_sources, block_errors = render_block_sources()
    if block_errors:
        for e in block_errors:
            print(f"catalog: {e}", file=sys.stderr)
        return 1
    outputs = {CATALOG: render_catalog(items), LLMS: render_llms(items), SHOWCASE: render_showcase(items), EXAMPLES_GEN: render_examples(),
               BLOCKS_CODE_GEN: block_sources}
    if "--check" in sys.argv[1:]:
        stale = []
        for path, text in outputs.items():
            cur = open(path, encoding="utf-8").read() if os.path.exists(path) else ""
            if cur != text:
                stale.append(os.path.relpath(path, ROOT))
        if stale:
            print("catalog: stale " + ", ".join(stale) + ": run python3 scripts/gen_catalog.py", file=sys.stderr)
            return 1
        done = sum(1 for e in items if e["status"] == "done")
        print(f"catalog ok: {done} done, {len(items) - done} planned, {len(items)} total")
        return 0
    os.makedirs(SHOWCASE_SRC, exist_ok=True)
    for path, text in outputs.items():
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"wrote {os.path.relpath(path, ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
