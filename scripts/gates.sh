#!/usr/bin/env bash
# Every gate CI runs, in one place: CI's jobs call this, and so does anyone before pushing (AGENTS.md section 2).
#
#   PIONC=... PION_QBE=... PION_RT_LIB=... scripts/gates.sh [--commits <base>]
#
# The generators' checks; the hygiene gate over the files and the commits after <base> (default origin/main where it
# is known: a branch's commits are looked over before they are pushed, as CI looks them over on its pull request); the
# org's CI policy linter over .github/workflows (the pion revision ci.yml pins it at; PION_CI_POLICY=<script> to use a
# copy at hand); the parity report's and the hygiene gate's self-tests; then side by side: format and check of the
# workspace, its tests, and the check and format of every package outside it (any pion.toml under packages/ or apps/
# the workspace does not list, at any depth: packages/shadcn_shots, the showcase apps, which link the native host, so
# `pionc check` / `test` on the workspace never sees them), whose tests run where the host links (macOS).
#
# Everything runs at once, in an order that does no work twice: the workspace's tests (the longest) and its format
# start first, beside the generators, hygiene and policy checks; the workspace's check runs beside them, and only once
# it has filled the cache do the packages outside it and the isolated snippets (which check the same packages again)
# go, reading what it left there instead of working it out a second time in parallel.
set -euo pipefail
cd "$(dirname "$0")/.."
: "${PIONC:?set PIONC to the Pion compiler (and PION_QBE, PION_RT_LIB)}"
COMMITS=""
if [ "${1:-}" = "--commits" ]; then
  COMMITS="${2:?--commits takes a base}"
elif git rev-parse -q --verify origin/main >/dev/null; then
  COMMITS=origin/main
else
  echo "no origin/main here: the commits are not looked over (CI's pull request job does)"
fi

# The packages outside the workspace: every directory with a pion.toml the workspace does not list.
OUTSIDE="$(python3 - <<'PY'
import os, re
root = open("pion.toml", encoding="utf-8").read()
members = set(re.findall(r'"([^"]+)"', root.split("members", 1)[1].split("]", 1)[0]))
out = []
for top in ("packages", "apps"):
    for d, dirs, files in sorted(os.walk(top)):
        dirs[:] = sorted(x for x in dirs if x not in ("node_modules", ".git", "src", "upstream"))
        if "pion.toml" in files and d not in members:
            out.append(d)
print(" ".join(out))
PY
)"
echo "outside the workspace: ${OUTSIDE:-none}"

# Each check's output kept and printed when it fails (a failing compiler's exit does not end the step before its output
# is shown), so a failure is never silent; every one runs to the end and the step fails if any did.
ok() { printf '%s' "$1" | grep -q '"ok":true'; }
(
  OUT="$("$PIONC" test --json || true)"
  printf '%s' "$OUT" | grep -o '"ok":[a-z]*,"total":[0-9]*,"passed":[0-9]*,"failed":[0-9]*' || printf '%s\n' "$OUT" | tail -c 2000
  ok "$OUT" && printf '%s' "$OUT" | grep -q '"failed":0'
) &
P_TEST=$!
(
  OUT="$("$PIONC" fmt --check --json || true)"; ok "$OUT" || { printf 'fmt: %s\n' "$OUT"; exit 1; }
) &
P_FMT=$!
(
  RC=0
  OUT="$("$PIONC" check --json || true)"; ok "$OUT" || { printf 'check: %s\n' "$OUT"; RC=1; }
  (
    for P in $OUTSIDE; do
      # (a package of the browser's host is checked for wasm32 alone, and tested nowhere: it runs in a page)
      if grep -q '^host_web *=' "$P/pion.toml"; then
        OUT="$("$PIONC" check --target wasm32 --json "$P" || true)"; ok "$OUT" || { printf 'check %s: %s\n' "$P" "$OUT"; exit 1; }
        OUT="$("$PIONC" fmt --check --json "$P" || true)"; ok "$OUT" || { printf 'fmt %s: %s\n' "$P" "$OUT"; exit 1; }
        continue
      fi
      OUT="$("$PIONC" check --json "$P" || true)"; ok "$OUT" || { printf 'check %s: %s\n' "$P" "$OUT"; exit 1; }
      OUT="$("$PIONC" fmt --check --json "$P" || true)"; ok "$OUT" || { printf 'fmt %s: %s\n' "$P" "$OUT"; exit 1; }
      if [ "$(uname)" = Darwin ] && ls "$P"/src/*_test.pion >/dev/null 2>&1; then
        OUT="$("$PIONC" test --json "$P" || true)"
        { ok "$OUT" && printf '%s' "$OUT" | grep -q '"failed":0'; } || { printf 'test %s: %s\n' "$P" "$OUT" | tail -c 2000; exit 1; }
      fi
    done
  ) &
  P_OUT=$!
  python3 scripts/gen_catalog.py --check-snippets || RC=1
  wait "$P_OUT" || RC=1
  exit "$RC"
) &
P_CHK=$!
# The generators' checks, the hygiene gate and the org's CI policy, beside the compiler's work (set -e holds in here).
(
  set -e
python3 scripts/gen_tokens.py --check
python3 packages/lucide/scripts/gen_lucide.py --check
for g in packages/*/scripts/gen_theme.py; do
  [ -e "$g" ] && python3 "$g" --check
done
python3 scripts/gen_facade.py --check
python3 scripts/gen_catalog.py --check
python3 scripts/gen_catalog.py --self-test
python3 scripts/bump_invar.py --self-test
python3 scripts/audit_previews.py --self-test
python3 scripts/check_hygiene.py --self-test
python3 scripts/parity_report.py --self-test
if [ -n "$COMMITS" ]; then
  python3 scripts/check_hygiene.py --commits "$COMMITS"
else
  python3 scripts/check_hygiene.py
fi

# The org's CI policy, as the ci-policy job runs it: its linter from the pion revision ci.yml pins, with the inputs
# ci.yml gives it (read from there, never written twice), turned into the linter's flags as the reusable workflow does.
POLICY_ARGS="$(python3 - <<'PY'
import re
text = open(".github/workflows/ci.yml", encoding="utf-8").read()
job = text[text.index("reusable-ci-policy.yml"):]
block = re.search(r"\n\s+with:\n((?:\s{6,}[a-z-]+:.*\n?)+)", job)
inputs = dict(re.findall(r"^\s+([a-z-]+):\s*(.*?)\s*$", block.group(1), re.M)) if block else {}
args = ["--default-branch", inputs.get("default-branch", "main"), "--max-timeout", inputs.get("max-timeout", "3")]
if inputs.get("require-timing", "true").lower() == "false":
    args.append("--no-require-timing")
if inputs.get("forbid-pr-cache-save", "false").lower() == "true":
    args.append("--forbid-pr-cache-save")
for spec in re.split(r"[\s,]+", inputs.get("allow-legacy-shards", "").strip("'\"")):
    if spec:
        args += ["--allow-legacy-shard", spec]
for spec in re.split(r"[\s,]+", inputs.get("allow-notarize-timeouts", "").strip("'\"")):
    if spec:
        args += ["--allow-notarize-timeout", spec]
print(inputs["policy-ref"], " ".join(args))
PY
)"
REF="${POLICY_ARGS%% *}"
POLICY="${PION_CI_POLICY:-}"
if [ -z "$POLICY" ]; then
  POLICY="$(mktemp)"
  curl -fsSL --retry 2 -o "$POLICY" "https://raw.githubusercontent.com/AFK-surf/pion/$REF/scripts/check-ci-policy.sh" \
    || { echo "cannot fetch the CI policy linter at $REF: set PION_CI_POLICY to a copy"; exit 1; }
fi
echo "+ check-ci-policy.sh ${POLICY_ARGS#* } ."
# (the arguments, one word each, as the workflow passes them)
# shellcheck disable=SC2086
sh "$POLICY" ${POLICY_ARGS#* } .
) &
P_PY=$!
RC=0
wait "$P_PY" || RC=1
wait "$P_FMT" || RC=1
wait "$P_CHK" || RC=1
wait "$P_TEST" || RC=1
[ "$RC" -eq 0 ] && echo "gates ok"
exit "$RC"
