#!/usr/bin/env python3
"""Run one probe on two commits and set what it says side by side: the evidence that a change is no worse than its base.

  python3 scripts/probe_compare.py --base origin/main --head HEAD --probe probe_test.pion --package shadcn_parts \\
      [--filter <test name part>] [--out table.md]

The probe is a test file (`test "..." { ... }`) that prints a line per measure, `PROBE <name>: <value>`
(`halt::println("PROBE build ms: \\{ms}")`; the package needs `halt` among its dev-dependencies). For each commit it is
copied into the package's `src/` of a detached worktree of that commit (made in a scratch directory, removed after)
and run with `$PIONC test --package <package>`; the table has a row a name, in the order the head said them: the base's
value, the head's, and whether they differ (`same`, `differs`, or `only base` / `only head`). Both runs' tests must pass:
a failing probe is no evidence (exit 1). Standard library only; `PIONC` (and `PION_QBE`, `PION_RT_LIB`) as for any test.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LINE = re.compile(r"^PROBE ([^:]+):\s*(.*)$")


def run_at(commit, probe, package, filt, scratch):
    """(lines {name: value} in order, passed, the run's output) of the probe on `commit`."""
    wt = os.path.join(scratch, re.sub(r"[^A-Za-z0-9_.-]", "_", commit))
    subprocess.run(["git", "-C", ROOT, "worktree", "add", "--detach", "--quiet", wt, commit], check=True)
    try:
        dest = os.path.join(wt, "packages", package, "src", "zz_probe_compare_test.pion")
        if not os.path.isdir(os.path.dirname(dest)):
            raise SystemExit(f"{commit}: no package {package}")
        shutil.copyfile(probe, dest)
        cmd = [os.environ.get("PIONC", "pionc"), "test", "--package", package, "."]
        if filt:
            cmd += ["--filter", filt]
        out = subprocess.run(cmd, cwd=wt, capture_output=True, text=True)
        text = out.stdout + out.stderr
        lines = {}
        for line in text.splitlines():
            m = LINE.match(line.strip())
            if m:
                lines[m.group(1).strip()] = m.group(2).strip()
        passed = out.returncode == 0 and "FAILED" not in text
        return lines, passed, text
    finally:
        subprocess.run(["git", "-C", ROOT, "worktree", "remove", "--force", wt], check=False)


def table(base, head, a, b):
    rows = [f"| Probe | `{base}` | `{head}` | |", "| --- | --- | --- | --- |"]
    names = list(b) + [n for n in a if n not in b]
    for n in names:
        va, vb = a.get(n), b.get(n)
        what = "only head" if va is None else "only base" if vb is None else "same" if va == vb else "differs"
        rows.append(f"| {n} | {va if va is not None else ''} | {vb if vb is not None else ''} | {what} |")
    return "\n".join(rows)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--base", required=True)
    ap.add_argument("--head", required=True)
    ap.add_argument("--probe", required=True, help="a test file printing `PROBE <name>: <value>` lines")
    ap.add_argument("--package", required=True)
    ap.add_argument("--filter")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    shas = []
    for c in (a.base, a.head):
        shas.append(subprocess.run(["git", "-C", ROOT, "rev-parse", "--short=9", c], capture_output=True, text=True, check=True).stdout.strip())
    scratch = tempfile.mkdtemp(prefix="probe-compare-")
    try:
        la, pa, ta = run_at(shas[0], os.path.abspath(a.probe), a.package, a.filter, scratch)
        lb, pb, tb = run_at(shas[1], os.path.abspath(a.probe), a.package, a.filter, scratch)
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    md = table(shas[0], shas[1], la, lb)
    print(md)
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(md + "\n")
    bad = False
    for sha, ok, text, lines in ((shas[0], pa, ta, la), (shas[1], pb, tb, lb)):
        if not ok:
            print(f"\nthe probe failed on {sha}:\n{text[-2000:]}", file=sys.stderr)
            bad = True
        elif not lines:
            print(f"\nthe probe said nothing on {sha} (no `PROBE <name>: <value>` line)", file=sys.stderr)
            bad = True
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
