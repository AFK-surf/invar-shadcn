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


def split_params(params):
    """Split a comma-separated parameter list at top-level depth, ignoring strings, char literals and line comments."""
    out, depth, cur = [], 0, []
    i, n = 0, len(params)
    while i < n:
        ch = params[i]
        if ch == "/" and i + 1 < n and params[i + 1] == "/":
            nl = params.find("\n", i + 2)
            i = n if nl < 0 else nl + 1
            continue
        if ch in ('"', "'"):
            q = ch
            cur.append(ch)
            i += 1
            while i < n:
                c = params[i]
                cur.append(c)
                if c == "\\" and i + 1 < n:
                    i += 1
                    cur.append(params[i])
                    i += 1
                    continue
                i += 1
                if c == q or (c == "\n" and q == "'"):
                    break
            continue
        if ch in "([{":
            depth += 1
            cur.append(ch)
        elif ch in ")]}":
            depth -= 1
            cur.append(ch)
        elif ch == "," and depth == 0:
            item = "".join(cur).strip()
            if item:
                out.append(item)
            cur = []
        else:
            cur.append(ch)
        i += 1
    item = "".join(cur).strip()
    if item:
        out.append(item)
    return out


def strip_line_comments(text):
    """Strip `//...` line comments while preserving string and char literals."""
    out = []
    i, n = 0, len(text)
    while i < n:
        ch = text[i]
        if ch == "/" and i + 1 < n and text[i + 1] == "/":
            nl = text.find("\n", i + 2)
            if nl < 0:
                break
            out.append("\n")
            i = nl + 1
            continue
        if ch in ('"', "'"):
            q = ch
            out.append(ch)
            i += 1
            while i < n:
                c = text[i]
                out.append(c)
                if c == "\\" and i + 1 < n:
                    i += 1
                    out.append(text[i])
                    i += 1
                    continue
                i += 1
                if c == q or (c == "\n" and q == "'"):
                    break
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def parse_facade_enums(facade_text):
    """Parse every `pub use <pkg>::<Enum>` exported by the facade into {EnumName: ['.Variant', ...]}."""
    enums = {}
    pkg_enums = {}
    enum_pat = re.compile(r"^pub enum ([A-Z]\w*)\s*\{(.*?)^\}", re.M | re.S)
    for pkg, name in re.findall(r"^pub use ([A-Za-z0-9_]+)::([A-Za-z0-9_]+)", facade_text, re.M):
        if pkg == "view" and name == "Direction":
            enums[name] = [".Ltr", ".Rtl"]
            continue
        if pkg not in pkg_enums:
            found = {}
            for fname, src in package_sources(pkg).items():
                if fname.endswith("_test.pion"):
                    continue
                for m in enum_pat.finditer(src):
                    variants = []
                    for line in m.group(2).splitlines():
                        line = re.sub(r"//.*", "", line).strip().rstrip(",")
                        if line:
                            variants.append("." + line)
                    if variants:
                        found[m.group(1)] = variants
            pkg_enums[pkg] = found
        if name in pkg_enums[pkg]:
            enums[name] = pkg_enums[pkg][name]
    return dict(sorted(enums.items()))


def parse_facade_tags(facade_text, enum_names, tag_origins=None):
    """Parse every PascalCase JSX tag in `shadcn.pion` into (tags, tag_pkg).

    Does not depend on `/// See ...` doc comments: matches `^pub fn <Tag>(...) -> view::View {` directly via
    `balanced_call_args`. Raises `ValueError` on any unparseable parameter instead of silently dropping it.
    `tags[name]` omits boilerplate `parent` and `loc`, marks required named params (`x~ : T` with no default) as
    `x!`, defaulted params as `x~`, optional params as `x?`, enum values as `:Enum`, and enum arrays as `:[Enum]`.
    """
    tags = {}
    tag_pkg = {}
    fn_pat = re.compile(r"^pub fn ([A-Z]\w*)(?:\[[^\]]*\])?\(", re.M)
    matches = list(fn_pat.finditer(facade_text))
    for idx, m in enumerate(matches):
        name = m.group(1)
        params = balanced_call_args(facade_text, m.end())
        after_close = m.end() + len(params) + 1
        rest_end = matches[idx + 1].start() if idx + 1 < len(matches) else len(facade_text)
        tail = facade_text[after_close:rest_end]
        ret_m = re.match(r"\s*->\s*view::View\s*\{", tail)
        if not ret_m:
            continue
        pkg = None
        if tag_origins and name in tag_origins:
            pkg = tag_origins[name][0]
        if not pkg:
            body_m = re.search(r"\b(shadcn_[a-z_]+)::[A-Z]\w*\(", tail[ret_m.end():])
            if body_m:
                pkg = body_m.group(1)
        if not pkg:
            raise ValueError(f"facade tag {name}: cannot determine owning package")
        tag_pkg[name] = pkg
        props = []
        for p in split_params(params):
            pm = re.match(r"(into )?(\w+)([~?]?) : (.*?)(?: = (.*))?$", p, re.S)
            if not pm:
                raise ValueError(f"facade tag {name}: cannot parse parameter {p!r}")
            _into, pn, mark, ty, dflt = pm.groups()
            if pn in ("parent", "loc"):
                continue
            sig_mark = "!" if (mark == "~" and dflt is None) else mark
            ty_clean = " ".join(ty.split())
            type_suffix = ""
            if not pn.endswith("_by") and "->" not in ty_clean:
                arr_m = re.search(r"\bArray\[(?:[a-z_]+::)?([A-Z]\w*)\]", ty_clean)
                if arr_m and arr_m.group(1) in enum_names:
                    type_suffix = f":[{arr_m.group(1)}]"
                else:
                    for cand in re.findall(r"(?:[a-z_]+::)?([A-Z]\w*)", ty_clean):
                        if cand in enum_names:
                            type_suffix = f":{cand}"
                            break
            props.append(f"{pn}{sig_mark}{type_suffix}")
        tags[name] = props
    return tags, tag_pkg


DEFAULT_REF_PREFIX = "https://ui.shadcn.com/docs/components/radix/"


def balanced_call_args(text, open_paren_idx):
    """Return the substring inside `(...)` starting at `open_paren_idx` (just past `(`), ignoring parens in strings,
    char literals and line comments."""
    depth, i, n = 1, open_paren_idx, len(text)
    while depth and i < n:
        ch = text[i]
        if ch == "/" and i + 1 < n and text[i + 1] == "/":
            nl = text.find("\n", i + 2)
            i = n if nl < 0 else nl + 1
            continue
        if ch in ('"', "'"):
            q = ch
            i += 1
            while i < n:
                c = text[i]
                if c == "\\" and i + 1 < n:
                    i += 2
                    continue
                if c == q:
                    i += 1
                    break
                if c == "\n" and q == "'":
                    break
                i += 1
            continue
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        i += 1
    return text[open_paren_idx : i - 1]


def parse_tag_origins(pkgs):
    """Map each exported PascalCase tag in `pkgs` to `(pkg, file_stem)`."""
    origins = {}
    pat = re.compile(r"^pub fn ([A-Z]\w*)(?:\[[^\]]*\])?\(", re.M)
    for pkg in sorted(pkgs):
        for fname, src in package_sources(pkg).items():
            if fname.endswith("_test.pion"):
                continue
            stem = fname[: -len(".pion")]
            for tag in pat.findall(src):
                origins.setdefault(tag, (pkg, stem))
    return origins


def resolve_component_parts(done_items, tags, tag_pkg, tag_origins):
    """Assign every exported facade tag belonging to a component in `done_items` in two strict passes:
      Pass 1 (all components): exact `stem == slug_stem` or `stem in known_stems`.
      Pass 2 (remaining unclaimed): same package, longest `slug_stem` where `stem.startswith(slug_stem + "_")`.
    """
    assigned = {}
    claimed = set()
    meta = []
    for e in done_items:
        t = e.get("tag")
        if not t:
            continue
        base = [t]
        for p in e.get("parts") or []:
            if p not in base:
                base.append(p)
        claimed.update(base)
        pkg = e["package"]
        slug_stem = e["slug"].replace("-", "_")
        known_stems = {
            tag_origins[x][1]
            for x in base
            if x in tag_origins and tag_origins[x][0] == pkg
        }
        assigned[e["slug"]] = list(base)
        meta.append((e["slug"], pkg, slug_stem, known_stems))

    # Pass 1: exact stem match or same source file as an explicit tag/part.
    for slug, pkg, slug_stem, known_stems in meta:
        for cand in tags:
            if cand in claimed or tag_pkg.get(cand) != pkg:
                continue
            origin = tag_origins.get(cand)
            if not origin or origin[0] != pkg:
                continue
            stem = origin[1]
            if stem == slug_stem or stem in known_stems:
                assigned[slug].append(cand)
                claimed.add(cand)

    # Pass 2: prefix match (`stem.startswith(slug_stem + "_")`) picking the longest matching `slug_stem`.
    for cand in tags:
        if cand in claimed:
            continue
        pkg = tag_pkg.get(cand)
        origin = tag_origins.get(cand)
        if not origin or origin[0] != pkg:
            continue
        stem = origin[1]
        best = None
        for slug, cpkg, slug_stem, _known in meta:
            if cpkg == pkg and stem.startswith(slug_stem + "_"):
                if best is None or len(slug_stem) > len(best[1]):
                    best = (slug, slug_stem)
        if best is not None:
            assigned[best[0]].append(cand)
            claimed.add(cand)
    return assigned, claimed


def _extract_lets(src, top_level_only=False):
    """Extract `let <name> ... = ...` bindings for `tw::Field` arrays and helper expressions."""
    lets = {}
    prefix = r"^" if top_level_only else r"^\s+"
    for m in re.finditer(
        prefix + r"let\s+([a-z_][a-z0-9_]*)\s*(?::\s*Array\[tw::Field\])?\s*=\s*(\[[^\]]*\])",
        src,
        re.M | re.S,
    ):
        lets[m.group(1)] = m.group(2)
    for m in re.finditer(
        prefix + r"let\s+([a-z_][a-z0-9_]*)\s*=\s*([^\n]+)",
        src,
        re.M,
    ):
        if m.group(1) not in lets and any(k in m.group(2) for k in ("takes", "colours", "tw::Field")):
            lets[m.group(1)] = m.group(2)
    return lets


def parse_take_cls_fields(tags, tag_pkg, pkg_files=None):
    """Resolve `shadcn_parts::take_cls(..., <param>, <takes>)` for `cls` and `*_cls` params to
    ({(TagName, param): [Field, ...]}, [conflict_msgs])."""
    pkg_lets = {}
    cls_by_tag = {}
    conflicts = []
    fn_cls = {}
    cls_calls = {}

    def resolve_fields(pkg, local_lets, expr, seen=None):
        if seen is None:
            seen = set()
        out = []
        for f in re.findall(r"\btw::Field::([A-Za-z0-9_]+)", expr):
            if f not in out:
                out.append(f)
        top_lets = pkg_lets.get(pkg, {})
        for ident in re.findall(r"\b([a-z_][a-z0-9_]*)\b", expr):
            if ident in seen:
                continue
            rhs = local_lets.get(ident) if ident in local_lets else top_lets.get(ident)
            if rhs is not None:
                for f in resolve_fields(pkg, local_lets, rhs, seen | {ident}):
                    if f not in out:
                        out.append(f)
        return out

    if pkg_files is None:
        pkgs = sorted(set(tag_pkg.values()))
        pkg_files = {pkg: package_sources(pkg) for pkg in pkgs}

    # First pass: collect top-level package `let` bindings (comments stripped).
    cleaned_files = {}
    for pkg, files in pkg_files.items():
        lets = {}
        cleaned_pkg = {}
        for fname, raw_src in files.items():
            if fname.endswith("_test.pion"):
                continue
            src = strip_line_comments(raw_src)
            cleaned_pkg[fname] = src
            lets.update(_extract_lets(src, top_level_only=True))
        pkg_lets[pkg] = lets
        cleaned_files[pkg] = cleaned_pkg

    # Second pass: scan top-level functions with function-local `let` scope for `take_cls` and `*_cls` forwarding.
    fn_pat = re.compile(r"^(?:pub )?fn ([A-Za-z_][A-Za-z0-9_]*)(?:\[[^\]]*\])?\(", re.M)
    cls_param_pat = re.compile(r"\b(?:cls|[a-z_][a-z0-9_]*_cls)\b")
    for pkg, files in cleaned_files.items():
        for fname, src in files.items():
            matches = list(fn_pat.finditer(src))
            for idx, m in enumerate(matches):
                fn_name = m.group(1)
                if fn_name == "take_cls":
                    continue
                end = matches[idx + 1].start() if idx + 1 < len(matches) else len(src)
                body = src[m.start() : end]
                cls_params = sorted(set(cls_param_pat.findall(body)))
                if not cls_params:
                    continue
                local_lets = _extract_lets(body, top_level_only=False)
                for cm in re.finditer(r"\btake_cls\(", body):
                    args = split_params(balanced_call_args(body, cm.end()))
                    if len(args) != 4:
                        continue
                    pname = args[2].strip()
                    if pname != "cls" and not pname.endswith("_cls"):
                        continue
                    fields = resolve_fields(pkg, local_lets, args[3])
                    if not fields:
                        continue
                    fn_key = (pkg, fn_name, pname)
                    prev_fn = fn_cls.get(fn_key)
                    if prev_fn is not None and prev_fn != fields:
                        conflicts.append(f"{pkg}::{fn_name} ({pname}) has conflicting take_cls fields: {prev_fn} vs {fields}")
                    else:
                        fn_cls[fn_key] = fields
                    for tag_lit in re.findall(r'"([A-Z][A-Za-z0-9]*)(?:\s+[a-z0-9_]+)?"', args[1]):
                        if tag_lit not in tags:
                            continue
                        tag_key = (tag_lit, pname)
                        prev_tag = cls_by_tag.get(tag_key)
                        if prev_tag is not None and prev_tag != fields:
                            conflicts.append(f"tag {tag_lit} ({pname}) has conflicting take_cls fields: {prev_tag} vs {fields}")
                        else:
                            cls_by_tag[tag_key] = fields
                # Record forwarding edges for `cls` and `*_cls` params (keyword or positional).
                for dm in re.finditer(r"(?:([a-z_][a-z0-9_]*)::)?([A-Za-z_][A-Za-z0-9_]*)\(", body):
                    callee_pkg = dm.group(1) or pkg
                    callee_fn = dm.group(2)
                    if callee_fn in ("take_cls", fn_name):
                        continue
                    call_args = balanced_call_args(body, dm.end())
                    arg_items = split_params(call_args)
                    for pname in cls_params:
                        if re.search(rf"\b{re.escape(pname)}\??=", call_args) or any(a.strip() == pname for a in arg_items):
                            edges = cls_calls.setdefault((pkg, fn_name, pname), [])
                            target = (callee_pkg, callee_fn, pname)
                            if target not in edges:
                                edges.append(target)

    # Third pass: resolve delegating tags for `cls` and `*_cls` props.
    for tag, props in tags.items():
        for prop in props:
            pname = prop.split(":", 1)[0].rstrip("?~!")
            if pname != "cls" and not pname.endswith("_cls"):
                continue
            if (tag, pname) in cls_by_tag:
                continue
            start = (tag_pkg.get(tag, ""), tag, pname)
            visited = {start}
            queue = [start]
            while queue:
                cur = queue.pop(0)
                if cur in fn_cls:
                    cls_by_tag[(tag, pname)] = fn_cls[cur]
                    break
                for nxt in cls_calls.get(cur, ()):
                    if nxt not in visited:
                        visited.add(nxt)
                        queue.append(nxt)
    return cls_by_tag, conflicts


def format_tag_sig(tag, tags, cls_by_tag):
    prop_list = tags.get(tag, [])
    props = ", ".join(prop_list)
    cls_parts = []
    for p in prop_list:
        pname = p.split(":", 1)[0].rstrip("?~!")
        if (pname == "cls" or pname.endswith("_cls")) and (tag, pname) in cls_by_tag:
            cls_parts.append(f"{pname}[{', '.join(cls_by_tag[(tag, pname)])}]")
    if cls_parts:
        cls_str = "; ".join(cls_parts)
        return f"{props}; {cls_str}" if props else cls_str
    return props


def render_llms(items):
    facade_text = open(FACADE_SRC, encoding="utf-8").read()
    enums = parse_facade_enums(facade_text)
    tags, tag_pkg = parse_facade_tags(facade_text, set(enums.keys()))
    cls_by_tag, _conflicts = parse_take_cls_fields(tags, tag_pkg)
    tag_origins = parse_tag_origins(set(tag_pkg.values()))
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
        "  All tags accept `in={parent}` (on the root tag) and `loc~` (omitted from signatures below). In prop lists,",
        "  `x!` is required, `x~` has a default, `x?` is optional, `x:Enum` takes leading-dot variants from `## Enums`,",
        "  and `x:[Enum]` takes an array of them.",
        "  Each category is also a package of its own (`shadcn_actions`, `shadcn_forms`, `shadcn_surfaces`,",
        "  `shadcn_overlays`, `shadcn_navigation`, `shadcn_chat`, `shadcn_data`), with the tags and, for most of them, a",
        "  `*_node(parent, ...)` builder taking getters (a part made only inside another, as `<CardAction>`, has its tag alone).",
        "- Call `ui::set_web_lines(true)` once as the app starts: shadcn's line heights are CSS's.",
        "- Theme a subtree with `<shadcn::ShadcnProvider in={root} style={.Desktop} mode={.Dark} ground fill>`: every tag",
        "  reads the nearest provider (light and `Nova` by default; `style={.Desktop}` selects the desktop preset: 6pt",
        "  circular corners, solid high-contrast destructive buttons, non-pill 5pt badges, 50% dialog overlay, no press",
        "  nudge; `mode=>{...}` / `style=>{...}` or `mode={sig}` follow signals). Wrap reactive theme switches in",
        "  `view::transition(within=root, fn() { ... })` so palette tokens transition together on one 150ms timeline;",
        "  non-palette changes (such as `style=>{...}`) apply immediately (`theme_ms={0.0}` snaps; `reduced_motion=>{...}`",
        "  respects reduced motion).",
        "- Instance overrides use `cls={[tw::...]}` (and `*_cls` where listed): each tag's `cls[...]` / `*_cls[...]` lists",
        "  the `tw::Field`s accepted by `take_cls`; passing any other field fails `assert_craft`. Context limits:",
        "  `ContextMenuTrigger` with `as_child=true` rejects `cls` (pass `cls` to its child); inside `<InputGroup>`,",
        "  `Text`/`Password` `Input` accepts no `cls`/`hover_cls`/`focus_cls`, while `.File` accepts `cls` and ignores",
        "  `hover_cls`/`focus_cls`.",
        "- Words: `label=` on a control (also what a screen reader calls it), `text=` on content (a Badge, a Label, a",
        "  Kbd); reactive props take a value, a signal (`prop={sig}`), or a getter (`prop=>{...}`) directly under the",
        "  same prop name (for enum reactive props, a bare `.Variant`, a signal, or a `=>` getter such as",
        "  `variant=>{ if dark { .Default } else { .Outline } }` or `variant=>{ match dark { true => .Default; false =>",
        "  .Outline } }` infers the enum; a direct `if` value expression must qualify variants via the facade, e.g.",
        "  `mode={if dark { shadcn::ShadcnMode::Dark } else { shadcn::ShadcnMode::Light }}`, while a `match` should use",
        "  a `=>` getter or a typed local `let v : shadcn::ButtonVariant = match ...` passed as `variant={v}`); bare",
        "  words among a part's children are `<shadcn::Span text=\"…\" />`. Presses: `on_press=`; state the caller holds",
        "  goes in by `prop={sig}` / `prop=>{...}` and out by `on_x_change=` callbacks, as each component's doc comment",
        "  says.",
        "- Icons are Lucide's tags, children of what holds them: `import \"lucide\"`, `<lucide::ChevronDown />`; an",
        "  icon at the start or end of a part's words says so with `ref_view={shadcn::inline_start}` /",
        "  `ref_view={shadcn::inline_end}`.",
        "- The documentation site (`$PIONC run packages/shadcn_showcase_app`, or `shadcn_showcase::showcase_page` to",
        "  embed) lists every component.",
        f"  {written_words};",
        "  every other entry has a page saying whether it is built, linking to its reference.",
        f"- Each component's reference is {DEFAULT_REF_PREFIX}<slug> (slug shown beside its package).",
        "",
        "## Enums",
        "",
    ]
    for name, variants in enums.items():
        out.append(f"- `{name}`: `{' | '.join(variants)}`")
    comp_parts, claimed = resolve_component_parts(done, tags, tag_pkg, tag_origins)
    core_pkgs = ("shadcn_tokens", "shadcn_parts")
    core_tags = [t for t in tags if t not in claimed and tag_pkg.get(t) in core_pkgs]
    other_tags = sorted(t for t in tags if t not in claimed and tag_pkg.get(t) not in core_pkgs)
    out += ["", "## Provider & Core Tags", ""]
    for t in core_tags + other_tags:
        sig = format_tag_sig(t, tags, cls_by_tag)
        out.append(f"- `<{t}>` ({tag_pkg[t]}): {sig}" if sig else f"- `<{t}>` ({tag_pkg[t]})")
    out += ["", "## Implemented", ""]
    for e in done:
        default_ref = DEFAULT_REF_PREFIX + e["slug"]
        ref_suffix = f" | Reference: {e['reference']}" if e["reference"] != default_ref else ""
        if e.get("deprecated"):
            out.append(f"- {e['name']} (`{e['slug']}`): Deprecated; use `<Toaster>` (`sonner`) instead.{ref_suffix}")
        elif e.get("tag"):
            t = e["tag"]
            sig = format_tag_sig(t, tags, cls_by_tag)
            head = f"- `<{t}>` ({e['package']}, {e['slug']}): {sig}" if sig else f"- `<{t}>` ({e['package']}, {e['slug']})"
            out.append(f"{head}{ref_suffix}")
            for p in comp_parts.get(e["slug"], ())[1:]:
                psig = format_tag_sig(p, tags, cls_by_tag)
                out.append(f"  - `<{p}>`: {psig}" if psig else f"  - `<{p}>`")
        else:
            out.append(f"- {e['name']} (`{e['slug']}`): {e['description']}{ref_suffix}")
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


def check_llms_parser(items):
    """Self-check `llms.txt` generation: 100% facade tag coverage, enums, `cls` fields, grouping, size and determinism."""
    facade_text = open(FACADE_SRC, encoding="utf-8").read()
    enums = parse_facade_enums(facade_text)
    tags, tag_pkg = parse_facade_tags(facade_text, set(enums.keys()))
    cls_by_tag, cls_conflicts = parse_take_cls_fields(tags, tag_pkg)
    faults = []

    raw_facade_tags = re.findall(r"^pub fn ([A-Z]\w*)", facade_text, re.M)
    if len(tags) != len(raw_facade_tags) or set(tags.keys()) != set(raw_facade_tags):
        faults.append(f"llms parser: parsed {len(tags)} facade tags != raw {len(raw_facade_tags)} pub fn [A-Z] declarations")
    for c in cls_conflicts:
        faults.append(f"llms parser: {c}")

    for req_enum in ("ShadcnStyle", "ShadcnMode", "ShadcnBaseColor", "Direction", "ButtonVariant", "BadgeVariant"):
        if req_enum not in enums or not enums[req_enum]:
            faults.append(f"llms parser: missing enum {req_enum}")
    if ".Desktop" not in enums.get("ShadcnStyle", []):
        faults.append("llms parser: ShadcnStyle missing .Desktop")

    for p in ("style?:ShadcnStyle", "mode?:ShadcnMode", "ground~", "fill~", "theme_ms?"):
        if p not in tags.get("ShadcnProvider", []):
            faults.append(f"llms parser: ShadcnProvider missing prop {p}")
    for p in ("label~", "variant~:ButtonVariant", "size~:ButtonSize", "cls?"):
        if p not in tags.get("Button", []):
            faults.append(f"llms parser: Button missing prop {p}")
    for tag_name, req_prop in (
        ("AccordionItem", "value!"),
        ("DataTable", "columns!"),
        ("DataTable", "row_id!"),
        ("TabsTrigger", "value!"),
        ("Bar", "data_key!"),
        ("Bar", "fill?:ChartColor"),
        ("Bar", "colors~:[ChartColor]"),
    ):
        if req_prop not in tags.get(tag_name, []):
            faults.append(f"llms parser: {tag_name} missing prop {req_prop} (got {tags.get(tag_name)})")
    want_btn_cls = ["Width", "Height", "MaxWidth", "Grow", "Shrink", "Padding", "Radius", "Ground", "Edge", "Ink", "Opacity", "Translate"]
    if cls_by_tag.get(("Button", "cls")) != want_btn_cls:
        faults.append(f"llms parser: Button cls fields {cls_by_tag.get(('Button', 'cls'))} != {want_btn_cls}")
    if cls_by_tag.get(("Button", "pressed_cls")) != ["Ground", "Edge", "Ink"]:
        faults.append(f"llms parser: Button pressed_cls fields {cls_by_tag.get(('Button', 'pressed_cls'))} != ['Ground', 'Edge', 'Ink']")
    if cls_by_tag.get(("InputGroupButton", "pressed_cls")) != ["Ground", "Edge", "Ink"]:
        faults.append(f"llms parser: InputGroupButton pressed_cls fields {cls_by_tag.get(('InputGroupButton', 'pressed_cls'))} != ['Ground', 'Edge', 'Ink']")
    if cls_by_tag.get(("Input", "hover_cls")) != ["Ground"] or cls_by_tag.get(("Input", "focus_cls")) != ["Ground", "Edge"]:
        faults.append(f"llms parser: Input hover_cls/focus_cls mismatch: {cls_by_tag.get(('Input', 'hover_cls'))}, {cls_by_tag.get(('Input', 'focus_cls'))}")
    if cls_by_tag.get(("Calendar", "day_button_cls")) != ["EdgeWidth", "Radius"]:
        faults.append(f"llms parser: Calendar day_button_cls fields {cls_by_tag.get(('Calendar', 'day_button_cls'))} != ['EdgeWidth', 'Radius']")
    if "variant~:BadgeVariant" not in tags.get("Badge", []) or "cls?" not in tags.get("Badge", []):
        faults.append("llms parser: Badge missing expected props")
    if "open?" not in tags.get("Dialog", []) or cls_by_tag.get(("DialogContent", "cls")) != ["MaxWidth"]:
        faults.append("llms parser: Dialog/DialogContent missing expected props or cls")
    if "cls?" not in tags.get("Progress", []):
        faults.append("llms parser: Progress missing cls?")
    want_prog_cls = ["Height", "Radius", "Ground", "Ink", "Width"]
    if cls_by_tag.get(("Progress", "cls")) != want_prog_cls:
        faults.append(f"llms parser: Progress cls fields {cls_by_tag.get(('Progress', 'cls'))} != {want_prog_cls}")
    for tag, props in tags.items():
        for prop in props:
            pname = prop.split(":", 1)[0].rstrip("?~!")
            if (pname == "cls" or pname.endswith("_cls")) and (tag, pname) not in cls_by_tag:
                faults.append(f"llms parser: tag {tag} takes {prop} but no take_cls fields were resolved")

    first = render_llms(items)
    second = render_llms(items)
    if first != second:
        faults.append("llms parser: render_llms is not deterministic")
    emitted = re.findall(r"^(?:  )?- `<([A-Z][A-Za-z0-9]*)>`", first, re.M)
    dups = sorted(t for t, c in Counter(emitted).items() if c > 1)
    if dups:
        faults.append(f"llms parser: duplicate tag entries in llms.txt: {', '.join(dups)}")
    missing = sorted(set(tags.keys()) - set(emitted))
    extra = sorted(set(emitted) - set(tags.keys()))
    if missing:
        faults.append(f"llms parser: llms.txt missing {len(missing)} facade tags: {', '.join(missing[:10])}")
    if extra:
        faults.append(f"llms parser: llms.txt has {len(extra)} unknown tags: {', '.join(extra[:10])}")
    msg_block = re.search(r"^- `<Message>`[^\n]*(?:\n  - [^\n]*)*", first, re.M)
    scroller_block = re.search(r"^- `<MessageScroller>`[^\n]*(?:\n  - [^\n]*)*", first, re.M)
    if not msg_block or not scroller_block:
        faults.append("llms parser: missing <Message> or <MessageScroller> block in llms.txt")
    else:
        for child in ("<MessageScrollerProvider>", "<MessageScrollerButton>"):
            if child not in scroller_block.group(0):
                faults.append(f"llms parser: {child} not grouped under <MessageScroller>")
            if child in msg_block.group(0):
                faults.append(f"llms parser: {child} mis-grouped under <Message>")
    size = len(first.encode("utf-8"))
    if size >= 45000:
        faults.append(f"llms parser: llms.txt is {size} bytes (must be < 45000)")
    return faults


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
    expect("inline if language() in JSX is refused", example_problems("bad-if", [lang] + good[1:3] + ['    <shadcn::Button label=>{ if language() == "en" { "A" } else { "B" } } />'] + good[4:]))
    expect("inline match language() in JSX is refused", example_problems("bad-match", [lang] + good[1:3] + ['    <shadcn::Button label=>{ match language() { "en" => "A", _ => "B" } } />'] + good[4:]))
    expect("inline if language.get() in JSX is refused", example_problems("bad-sig-if", [good[0], '  let language = signals::signal("ar")'] + good[2:3] + ['    <shadcn::Button label=>{ if language.get() == "en" { "A" } else { "B" } } />'] + good[4:]))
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
    if balanced_call_args('("a)b", \'"\', "x\\"y)", // )\n cls)', 1) != '"a)b", \'"\', "x\\"y)", // )\n cls':
        failed.append("balanced_call_args: failed to ignore parens in strings, char literals, or comments")
    if split_params('a~ : String = "(,)", b~ : Int = 1') != ['a~ : String = "(,)"', "b~ : Int = 1"]:
        failed.append("split_params: broke on default string containing parens or comma")
    synth_facade = (
        "/// Reworded doc comment without See line.\n"
        "pub fn SynthTag(\n"
        "  parent : view::View,\n"
        "  req~ : String,\n"
        '  opt~ : String = "(",\n'
        "  colors~ : Array[shadcn_data::ChartColor] = [],\n"
        "  loc~ : String = \"\",\n"
        ") -> view::View {\n"
        "  shadcn_data::SynthTag(parent, req=req, opt=opt, colors=colors, loc=loc)\n"
        "}\n"
    )
    stags, spkg = parse_facade_tags(synth_facade, {"ChartColor"})
    if stags.get("SynthTag") != ["req!", "opt~", "colors~:[ChartColor]"] or spkg.get("SynthTag") != "shadcn_data":
        failed.append(f"parse_facade_tags: failed without See doc comment or with default '(': {stags}, {spkg}")
    commented_cls, commented_conflicts = parse_take_cls_fields(
        {"SynthTag": ["cls?"]},
        {"SynthTag": "shadcn_data"},
        pkg_files={"shadcn_data": {"synth.pion": 'pub fn synth() -> Unit {\n  // shadcn_parts::take_cls(v, "SynthTag", cls, [tw::Field::Width])\n}\n'}},
    )
    if commented_cls or commented_conflicts:
        failed.append(f"parse_take_cls_fields: picked up commented take_cls: {commented_cls}, {commented_conflicts}")
    _conflict_cls, conflicts = parse_take_cls_fields(
        {"SynthTag": ["cls?"]},
        {"SynthTag": "shadcn_data"},
        pkg_files={"shadcn_data": {"synth.pion": 'pub fn a() -> Unit {\n  shadcn_parts::take_cls(v, "SynthTag", cls, [tw::Field::Width])\n}\npub fn b() -> Unit {\n  shadcn_parts::take_cls(v, "SynthTag", cls, [tw::Field::Height])\n}\n'}},
    )
    if not conflicts:
        failed.append("parse_take_cls_fields: failed to report conflicting take_cls fields for the same tag")
    scoped_cls, scoped_conflicts = parse_take_cls_fields(
        {"TagA": ["cls?"], "TagB": ["cls?"]},
        {"TagA": "shadcn_data", "TagB": "shadcn_data"},
        pkg_files={
            "shadcn_data": {
                "scoped.pion": (
                    'pub fn a() -> Unit {\n  let takes = [tw::Field::Width]\n  shadcn_parts::take_cls(v, "TagA", cls, takes)\n}\n'
                    'pub fn b() -> Unit {\n  let takes = [tw::Field::Height]\n  shadcn_parts::take_cls(v, "TagB", cls, takes)\n}\n'
                )
            }
        },
    )
    if scoped_conflicts or scoped_cls.get(("TagA", "cls")) != ["Width"] or scoped_cls.get(("TagB", "cls")) != ["Height"]:
        failed.append(f"parse_take_cls_fields: function-local let takes leaked across functions: {scoped_cls}, {scoped_conflicts}")
    with open(SOURCE, encoding="utf-8") as f:
        live_items = json.load(f)["components"]
    for fault in check_llms_parser(live_items):
        failed.append(fault)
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
    native = re.search(r"^\[native\]\n(?:(?!\[).*\n?)*", ws_toml, re.M)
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
            # only the root's [native] counts: the snippets' own root allows what this workspace's allows
            native.group(0) if native else "",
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
    errors += check_llms_parser(items)
    llms_text = render_llms(items)
    errors += stale_names("llms.txt", llms_text, names)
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
    outputs = {CATALOG: render_catalog(items), LLMS: llms_text, SHOWCASE: render_showcase(items), EXAMPLES_GEN: render_examples(),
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
