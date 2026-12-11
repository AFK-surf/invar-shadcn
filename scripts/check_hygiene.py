#!/usr/bin/env python3
"""Public-repository hygiene gate: no machine-local paths, personal addresses or secrets in tracked files; and in Pion
sources none of what the repository's rules forbid that a line shows (`|> ignore`: AGENTS.md section 3).

Sample data may use the reserved example domains (RFC 2606: example.com, example.org, example.net).

  python3 scripts/check_hygiene.py
"""
import re
import subprocess
import sys

PATTERNS = [
    (re.compile(r"/Users/[A-Za-z0-9_.-]+/"), "a macOS home path"),
    (re.compile(r"/home/[A-Za-z0-9_.-]+/"), "a Linux home path"),
    (re.compile(r"[A-Za-z0-9._%+-]+@(?!users\.noreply\.github\.com)(?!(?:[A-Za-z0-9-]+\.)*example\.(?:com|org|net)(?:$|[^A-Za-z0-9.-]|\.(?![A-Za-z0-9])))[A-Za-z0-9.-]+\.[A-Za-z]{2,}"), "an email address"),
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), "a private key"),
    (re.compile(r"\b(?:ghp|gho|ghs|github_pat)_[A-Za-z0-9_]{20,}"), "a GitHub token"),
    (re.compile(r"\b(?:sk|rk)_live_[A-Za-z0-9]{16,}"), "a live API key"),
    (re.compile(r"\b(?:10|192\.168|172\.(?:1[6-9]|2\d|3[01]))\.\d{1,3}\.\d{1,3}(?:\.\d{1,3})?\b"), "a private IP"),
    # Names of the machines, tools and models a change was made with have no place in a public repository.
    (re.compile(r"(?i)\b(?:still\.fail|stillfail|monoid|pvg-office|tokyo-mac|office-host|tha-\d|afk-ap-pool|claude|anthropic|opus|gpt-\d|gemini|codex)\b"), "an internal or tool name"),
]

# What the repository's rules forbid in Pion sources, as a line shows it.
PION_PATTERNS = [
    (re.compile(r"\|>\s*ignore\b"), "`|> ignore` (write the call as a plain statement: AGENTS.md section 3)"),
]

SKIP_SUFFIXES = (".png", ".jpg", ".gif", ".lock")
# Icon path data (numbers that read as an address, `10.702.5`): looked over for all but that.
PATH_DATA = ("packages/lucide/upstream/icons.json", "packages/lucide/src/icons_gen.pion")


def main():
    files = subprocess.run(["git", "ls-files"], capture_output=True, text=True, check=True).stdout.split()
    bad = []
    for path in files:
        if path.endswith(SKIP_SUFFIXES) or path == "scripts/check_hygiene.py":
            continue
        try:
            text = open(path, encoding="utf-8").read()
        except (UnicodeDecodeError, FileNotFoundError):
            continue
        for n, line in enumerate(text.splitlines(), 1):
            for rx, what in PATTERNS:
                if what == "a private IP" and path in PATH_DATA:
                    continue
                if rx.search(line):
                    bad.append(f"{path}:{n}: {what}")
            if path.endswith(".pion"):
                for rx, what in PION_PATTERNS:
                    if rx.search(line):
                        bad.append(f"{path}:{n}: {what}")
    if bad:
        print("\n".join(bad), file=sys.stderr)
        return 1
    print(f"hygiene ok: {len(files)} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
