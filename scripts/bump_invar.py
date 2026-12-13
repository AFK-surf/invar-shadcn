#!/usr/bin/env python3
"""Bump the pinned AFK-surf/invar revision across all manifests and lockfiles.

Updates all five manifests that pin `AFK-surf/invar.git` (root, `shadcn_parts`, `shadcn_shots`,
`shadcn_showcase_app`, `shadcn_showcase_web`), regenerates all four `pion.lock` files with
`$PIONC fetch`, verifies `.github/workflows/ci.yml`'s `PION_SHA`, and prints the rows of
`docs/invar-gaps.md` to review against the new Invar revision.

  PIONC=... python3 scripts/bump_invar.py <40-char-invar-sha> [--dry-run] [--no-lock] [--pion-sha <sha>]
  python3 scripts/bump_invar.py --self-test
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INVAR_GIT_URL = "https://github.com/AFK-surf/invar.git"

MANIFESTS = (
    "pion.toml",
    "packages/shadcn_parts/pion.toml",
    "packages/shadcn_shots/pion.toml",
    "packages/shadcn_showcase_app/pion.toml",
    "packages/shadcn_showcase_web/pion.toml",
)

LOCK_DIRS = (
    ".",
    "packages/shadcn_shots",
    "packages/shadcn_showcase_app",
    "packages/shadcn_showcase_web",
)

CI_YML = ".github/workflows/ci.yml"
GAPS_DOC = "docs/invar-gaps.md"

SHA40_RE = re.compile(r"^[0-9a-f]{40}$")
REV_RE = re.compile(r'(\brev\s*=\s*)(["\'])([0-9a-f]{40})\2')
PION_SHA_RE = re.compile(r"^\s*PION_SHA:\s*([0-9a-f]{40})\s*$", re.M)


def validate_sha(sha: str, label: str = "invar SHA") -> str:
    s = sha.strip().lower()
    if not SHA40_RE.fullmatch(s):
        raise ValueError(f"{label} must be a 40-character lowercase hex SHA, got {sha!r}")
    return s


def rewrite_manifest(text: str, new_rev: str) -> tuple[str, int]:
    """Replace `rev = "..."` on every line referencing AFK-surf/invar.git."""
    new_rev = validate_sha(new_rev)
    out = []
    count = 0
    for line in text.splitlines(keepends=True):
        if INVAR_GIT_URL in line:
            replaced, n = REV_RE.subn(rf'\g<1>\g<2>{new_rev}\g<2>', line, count=1)
            if n == 0:
                raise ValueError(f"invar dependency line lacks a 40-hex rev: {line.strip()!r}")
            out.append(replaced)
            count += 1
        else:
            out.append(line)
    return "".join(out), count


def read_ci_pion_sha(text: str) -> str | None:
    m = PION_SHA_RE.search(text)
    return m.group(1) if m else None


def parse_invar_gaps(text: str) -> list[tuple[int, str, str]]:
    """Return [(line_no, missing_col, where_col)] for every data row in docs/invar-gaps.md."""
    rows = []
    in_table = False
    for n, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) < 2:
            continue
        if all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
            in_table = True
            continue
        if in_table:
            rows.append((n, cells[0], cells[1]))
    return rows


def discover_invar_manifests(repo_root: Path) -> list[str]:
    found = []
    for p in sorted(repo_root.rglob("pion.toml")):
        rel = p.relative_to(repo_root).as_posix()
        if any(part in (".git", ".pion", "target", "node_modules") for part in p.parts):
            continue
        if INVAR_GIT_URL in p.read_text(encoding="utf-8"):
            found.append(rel)
    return found


def regen_lock(repo_root: Path, rel_dir: str, pionc: str) -> None:
    target_dir = repo_root if rel_dir == "." else repo_root / rel_dir
    cmd = [pionc, "fetch", "--json"]
    if rel_dir != ".":
        cmd.append(str(target_dir))
    res = subprocess.run(cmd, cwd=str(repo_root), capture_output=True, text=True)
    if res.returncode != 0 or '"ok":true' not in res.stdout:
        msg = (res.stdout + "\n" + res.stderr).strip()
        raise RuntimeError(f"pionc fetch failed for {rel_dir}: {msg}")


def self_test() -> int:
    errors = []

    # 1. validate_sha
    good_a = "a" * 40
    good_b = "b" * 40
    try:
        if validate_sha(good_a) != good_a:
            errors.append("validate_sha altered valid sha")
    except ValueError as e:
        errors.append(f"validate_sha rejected valid sha: {e}")
    for bad in ("", "abcd1234", "g" * 40, "a" * 41):
        try:
            validate_sha(bad)
            errors.append(f"validate_sha accepted invalid sha {bad!r}")
        except ValueError:
            pass

    # 2. rewrite_manifest preserves non-invar deps and updates all invar lines
    sample = (
        '[workspace.dependencies]\n'
        f'view = {{ git = "{INVAR_GIT_URL}", rev = "{good_a}", subdir = "packages/view" }}\n'
        f"ui = {{ git = '{INVAR_GIT_URL}', rev = '{good_a}', subdir = 'packages/ui' }}\n"
        f'markdown = {{ git = "https://github.com/AFK-surf/pion-packages.git", rev = "{good_a}", subdir = "packages/markdown" }}\n'
    )
    rewritten, count = rewrite_manifest(sample, good_b)
    if count != 2:
        errors.append(f"rewrite_manifest expected count=2, got {count}")
    if f'view = {{ git = "{INVAR_GIT_URL}", rev = "{good_b}"' not in rewritten:
        errors.append("rewrite_manifest failed on double-quoted invar line")
    if f"ui = {{ git = '{INVAR_GIT_URL}', rev = '{good_b}'" not in rewritten:
        errors.append("rewrite_manifest failed on single-quoted invar line")
    if f'pion-packages.git", rev = "{good_a}"' not in rewritten:
        errors.append("rewrite_manifest mutated non-invar dependency")

    # 3. rewrite_manifest rejects invar line without 40-hex rev
    try:
        rewrite_manifest(f'ui = {{ git = "{INVAR_GIT_URL}", tag = "v1" }}\n', good_b)
        errors.append("rewrite_manifest accepted invar line without 40-hex rev")
    except ValueError:
        pass

    # 4. read_ci_pion_sha
    ci_sample = f"env:\n  PION_SHA: {good_a}\n"
    if read_ci_pion_sha(ci_sample) != good_a:
        errors.append("read_ci_pion_sha failed to parse PION_SHA")
    if read_ci_pion_sha("env:\n  OTHER: 1\n") is not None:
        errors.append("read_ci_pion_sha returned non-None when absent")

    # 5. parse_invar_gaps
    gaps_sample = (
        "# Gaps\n\n"
        "| Missing in `invar` | Where it shows here | Meanwhile |\n"
        "| --- | --- | --- |\n"
        "| Foo primitive | Bar component | Workaround |\n"
        "| Baz bug | Qux test | Pinned |\n"
    )
    parsed = parse_invar_gaps(gaps_sample)
    if len(parsed) != 2 or parsed[0] != (5, "Foo primitive", "Bar component") or parsed[1][0] != 6:
        errors.append(f"parse_invar_gaps unexpected result: {parsed!r}")

    # 6. Repository consistency check: MANIFESTS matches actual manifests referencing invar.git
    actual = discover_invar_manifests(ROOT)
    if sorted(MANIFESTS) != actual:
        errors.append(f"MANIFESTS {sorted(MANIFESTS)} != discovered {actual}")

    if errors:
        for e in errors:
            print(f"FAIL: {e}", file=sys.stderr)
        return 1
    print(f"bump_invar.py self-test ok ({len(MANIFESTS)} manifests, {len(LOCK_DIRS)} lock dirs)")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Bump pinned AFK-surf/invar revision across manifests and lockfiles.")
    ap.add_argument("rev", nargs="?", help="40-character lowercase hex commit SHA of AFK-surf/invar")
    ap.add_argument("--dry-run", action="store_true", help="Show planned changes without writing files or running pionc")
    ap.add_argument("--no-lock", action="store_true", help="Update pion.toml manifests only; skip regenerating pion.lock")
    ap.add_argument("--pion-sha", help="Expected PION_SHA in .github/workflows/ci.yml (40-char hex)")
    ap.add_argument("--self-test", action="store_true", help="Run built-in unit tests")
    args = ap.parse_args()

    if args.self_test:
        return self_test()
    if not args.rev:
        ap.error("rev is required unless --self-test is given")

    new_rev = validate_sha(args.rev, "invar rev")
    expected_pion_sha = validate_sha(args.pion_sha, "--pion-sha") if args.pion_sha else None

    discovered = discover_invar_manifests(ROOT)
    if sorted(MANIFESTS) != discovered:
        print(f"ERROR: expected manifests {sorted(MANIFESTS)}, found {discovered}", file=sys.stderr)
        return 1

    total_lines = 0
    for rel in MANIFESTS:
        p = ROOT / rel
        old_text = p.read_text(encoding="utf-8")
        new_text, count = rewrite_manifest(old_text, new_rev)
        total_lines += count
        changed = "updated" if new_text != old_text else "unchanged"
        if not args.dry_run and new_text != old_text:
            p.write_text(new_text, encoding="utf-8")
        print(f"[manifest] {rel}: {count} invar deps -> {new_rev[:12]} ({changed})")

    if not args.dry_run and not args.no_lock:
        pionc = os.environ.get("PIONC", "")
        if not pionc:
            print("ERROR: set PIONC to regenerate pion.lock (or pass --no-lock)", file=sys.stderr)
            return 1
        for rel_dir in LOCK_DIRS:
            print(f"[lock] regenerating {rel_dir}/pion.lock ...")
            regen_lock(ROOT, rel_dir, pionc)
            print(f"[lock] {rel_dir}/pion.lock ok")

    ci_path = ROOT / CI_YML
    ci_pion_sha = read_ci_pion_sha(ci_path.read_text(encoding="utf-8"))
    if ci_pion_sha is None:
        print(f"ERROR: PION_SHA not found in {CI_YML}", file=sys.stderr)
        return 1
    if expected_pion_sha and ci_pion_sha != expected_pion_sha:
        print(
            f"WARNING: {CI_YML} PION_SHA={ci_pion_sha} differs from expected {expected_pion_sha}",
            file=sys.stderr,
        )
        return 1
    print(f"[ci] {CI_YML} PION_SHA = {ci_pion_sha} (ok)")

    gaps_path = ROOT / GAPS_DOC
    if gaps_path.exists():
        rows = parse_invar_gaps(gaps_path.read_text(encoding="utf-8"))
        print(f"[gaps] {GAPS_DOC}: {len(rows)} row(s) to review against invar@{new_rev[:12]}:")
        for line_no, missing, where in rows:
            summary = missing if len(missing) <= 96 else missing[:93] + "..."
            print(f"  L{line_no}: {summary}")

    print(f"bump_invar.py done ({len(MANIFESTS)} manifests, {total_lines} invar entries -> {new_rev})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
