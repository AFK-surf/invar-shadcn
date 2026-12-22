#!/usr/bin/env python3
"""Public-repository hygiene gate: no machine-local paths, personal addresses or secrets in tracked files, and in Pion
sources none of what the repository's rules forbid that a line shows (`|> ignore`: AGENTS.md section 3); on a pull
request, none in its commits either, each by a person; and no row said twice in docs/invar-gaps.md.

Sample data may use the reserved example domains (RFC 2606: example.com, example.org, example.net).

  python3 scripts/check_hygiene.py                        # the tracked files, the gaps' rows
  python3 scripts/check_hygiene.py --commits origin/main  # and every commit after it (not merges): what CI runs on a PR
  python3 scripts/check_hygiene.py --self-test            # the commit rules on cases that must pass and must fail
"""
import re
import shlex
import subprocess
import sys
from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:  # Python before 3.11
    try:
        import tomli as tomllib
    except ModuleNotFoundError:
        tomllib = None

PATTERNS = [
    (re.compile(r"/Users/[A-Za-z0-9_.-]+/"), "a macOS home path"),
    (re.compile(r"/home/[A-Za-z0-9_.-]+/"), "a Linux home path"),
    (re.compile(r"[A-Za-z0-9._%+-]+@(?!users\.noreply\.github\.com)(?!(?:[A-Za-z0-9-]+\.)*example\.(?:com|org|net)(?:$|[^A-Za-z0-9.-]|\.(?![A-Za-z0-9])))[A-Za-z0-9.-]+\.[A-Za-z]{2,}"), "an email address"),
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), "a private key"),
    (re.compile(r"\b(?:ghp|gho|ghs|github_pat)_[A-Za-z0-9_]{20,}"), "a GitHub token"),
    (re.compile(r"\b(?:sk|rk)_live_[A-Za-z0-9]{16,}"), "a live API key"),
    (re.compile(r"\b(?:10\.\d{1,3}|192\.168|172\.(?:1[6-9]|2\d|3[01]))\.\d{1,3}\.\d{1,3}\b"), "a private IP"),
    # Names of the machines, tools and models a change was made with have no place in a public repository.
    (re.compile(r"(?i)\b(?:still\.fail|stillfail|monoid|pvg-office|tokyo-mac|office-host|tha-\d|afk-ap-pool|claude|anthropic|opus|sonnet|gpt-\d|gemini|codex)\b"), "an internal or tool name"),
]

# What the repository's rules forbid in Pion sources, as a line shows it.
PION_PATTERNS = [
    (re.compile(r"\|>\s*ignore\b"), "`|> ignore` (write the call as a plain statement: AGENTS.md section 3)"),
]

# View methods that can call Tree::measured_now synchronously.
SYNC_METHODS = ("laid_size", "laid_window_now", "laid_place_now", "moved_end", "comes_end",
                "grows_now", "rest_height_now", "words_cut_now", "shows_words_now")
SYNC_LAYOUT = re.compile(r"\.\s*(" + "|".join(SYNC_METHODS) + r")\s*\(")


def pion_code(text):
    """Strip comments and literal text, keeping code in interpolations and the original line numbers."""
    code = []
    quote = None
    depths = []  # One brace depth per open string interpolation.
    i = 0
    while i < len(text):
        ch = text[i]
        if quote:
            if ch == "\\" and i + 1 < len(text) and text[i + 1] != "\n":
                i += 1
                if quote == '"' and text[i] == "{":
                    depths.append(1)
                    quote = None
            elif ch == quote:
                quote = None
            elif ch == "\n":
                code.append(ch)
        elif text.startswith("//", i):
            i = text.find("\n", i)
            if i < 0:
                break
            continue
        elif ch in ('"', "'"):
            quote = ch
            code.append(" ")
        else:
            if depths and ch == "{":
                depths[-1] += 1
            elif depths and ch == "}":
                depths[-1] -= 1
                if not depths[-1]:
                    depths.pop()
                    quote = '"'
            code.append(ch)
        i += 1
    return "".join(code)


def layout_faults(path, text):
    if not re.fullmatch(r"packages/[^/]+/src/.+\.pion", path) or path.endswith("_test.pion"):
        return []
    if not any(method in text for method in SYNC_METHODS):
        return []
    code = pion_code(text)
    bad = []
    for call in SYNC_LAYOUT.finditer(code):
        line = code.count("\n", 0, call.start()) + 1
        bad.append(f"{path}:{line}: .{call[1]}() can re-enter Tree::measured_now() "
                   "while draining bindings_due. Use laid_size_told() instead.")
    return bad


SKIP_SUFFIXES = (".png", ".jpg", ".gif", ".lock")

# The files the repository's root holds; anything else there (a work note, a ledger, a bundle, a log) is a change's own
# scratch, never the repository's. Directories are free.
ROOT_FILES = {".gitignore", "AGENTS.md", "LICENSE", "README.md", "THIRD_PARTY_NOTICES.md", "catalog.json", "llms.txt", "pion.lock", "pion.toml"}
# Icon path data (numbers that read as an address, `10.702.5`): looked over for all but that.
PATH_DATA = ("packages/lucide/upstream/icons.json", "packages/lucide/src/icons_gen.pion")


# The people who author this repository's commits, by their GitHub noreply address (`<id>+<login>@users.noreply.github
# .com`, the id from `gh api users/<login>`). A commit's author, and anyone a `Co-authored-by` trailer names, is one of
# them: never guessed from a name (a bot can be called anything). A merge by rebase keeps them (AGENTS.md section 3).
# A new person is added here, in the pull request of their first commit.
PEOPLE = {
    "6104981+losfair@users.noreply.github.com",
    "17165520+zzj3720@users.noreply.github.com",
    "26162189+zuozijian@users.noreply.github.com",
    "584378+pengx17@users.noreply.github.com",
}
CO_AUTHOR = re.compile(r"^co-authored-by:\s*(.*?)\s*<([^>]*)>\s*$", re.I | re.M)


def person_fault(name, email, what):
    """What is wrong with `name <email>` as a commit's person, or None."""
    if email.strip().lower() not in PEOPLE:
        return f"{what} {name} <{email}> is none of the repository's people (PEOPLE in scripts/check_hygiene.py)"
    for rx, kind in PATTERNS:
        if rx.search(name):
            return f"{what} {name} <{email}>: the name is {kind}"
    return None


def commit_faults(name, email, message):
    """What is wrong with one commit: its author, its message (title, body, trailers) against the same words as the
    files, and every `Co-authored-by`."""
    bad = []
    f = person_fault(name, email, "author")
    if f:
        bad.append(f)
    for n, line in enumerate(message.splitlines(), 1):
        co = CO_AUTHOR.match(line)
        if co:
            f = person_fault(co.group(1), co.group(2), "Co-authored-by")
            if f:
                bad.append(f"message line {n}: {f}")
        for rx, what in PATTERNS:
            if rx.search(line):
                bad.append(f"message line {n}: {what}")
    return bad


def commits_since(base):
    """[(sha, author name, author email, message)] of the commits after `base`, merges left out (a pull request's
    test merge is GitHub's)."""
    out = subprocess.run(["git", "log", "--no-merges", "-z", "--format=%H%x1f%an%x1f%ae%x1f%B", f"{base}..HEAD"],
                         capture_output=True, text=True, check=True).stdout
    rows = []
    for rec in out.split("\0"):
        if rec.strip():
            sha, name, email, msg = rec.lstrip("\n").split("\x1f", 3)
            rows.append((sha, name, email, msg))
    return rows


SELF_CASES = [
    # (name, email, message, faults expected)
    ("zuozijian", "26162189+zuozijian@users.noreply.github.com", "pnpm 10.18.0", 0),
    ("zuozijian", "26162189+zuozijian@users.noreply.github.com", "10.18.0.1", 1),
    ("zuozijian", "26162189+zuozijian@users.noreply.github.com", "172.16.0.2", 1),
    ("zuozijian", "26162189+zuozijian@users.noreply.github.com", "192.168.1.3", 1),
    ("zuozijian", "26162189+zuozijian@users.noreply.github.com", "sample-Sonnet-v1", 1),
    ("zuozijian", "26162189+zuozijian@users.noreply.github.com", "Badge said as_child keeps its rest look\n\nWhy.", 0),
    ("zuozijian", "26162189+zuozijian@users.noreply.github.com",
     "A title\n\nCo-authored-by: zuozijian <26162189+zuozijian@users.noreply.github.com>", 0),
    ("CommaBot", "github-bot@example.com", "A title", 1),
    ("dependabot[bot]", "49699333+dependabot[bot]@users.noreply.github.com", "A title", 1),
    # (a name is no evidence either way: a noreply address that is no listed person fails, whatever it is called)
    ("Talbot", "123+talbot@users.noreply.github.com", "A title", 1),
    ("Helper", "123+helper@users.noreply.github.com", "A title", 1),
    ("Opus", "26162189+zuozijian@users.noreply.github.com", "A title", 1),
    ("zuozijian", "26162189+zuozijian@users.noreply.github.com",
     "A title\n\nCo-authored-by: Helper <123+helper@users.noreply.github.com>", 1),
    ("zuozijian", "26162189+zuozijian@users.noreply.github.com",
     "A title\n\nCo-Authored-By: Some Model <noreply@example.com>", 1),
    ("zuozijian", "26162189+zuozijian@users.noreply.github.com",
     "A title\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>", 3),
    ("zuozijian", "26162189+zuozijian@users.noreply.github.com", "Measured on pvg-office-1", 1),
]


def invar_pins(value, path):
    """Walk both manifest dependency tables and the lock's array of packages."""
    if isinstance(value, list):
        for n, entry in enumerate(value):
            yield from invar_pins(entry, f"{path}[{n}]")
    elif isinstance(value, dict):
        if value.get("git") == "https://github.com/AFK-surf/invar.git":
            yield path, value
        for key, entry in value.items():
            yield from invar_pins(entry, f"{path}.{key}")


def pin_tables(text):
    """Read just Pion's single-line dependency tables and lock package fields on older Python."""
    tables = {}
    block = {}
    for n, line in enumerate(text.splitlines(), 1):
        # Keep quoted values together, including any embedded commas or comment marks.
        lexer = shlex.shlex(line, posix=True)
        lexer.wordchars += "-."
        words = list(lexer)
        if not words:
            continue
        if words[0] == "[":
            block = tables[n] = {}
        elif words[1:3] == ["=", "{"]:
            if words[-1] != "}":
                raise ValueError(f"line {n}: unfinished inline dependency")
            fields = tables[n] = {}
            for i in range(3, len(words) - 1, 4):
                if words[i + 1:i + 2] != ["="] or words[i + 3:i + 4] not in ([","], ["}"]):
                    raise ValueError(f"line {n}: expected a dependency field")
                if words[i] in fields:
                    raise ValueError(f"line {n}: duplicate {words[i]}")
                fields[words[i]] = words[i + 2]
        elif words[0] in ("git", "ref", "rev"):
            if len(words) != 3 or words[1] != "=" or words[0] in block:
                raise ValueError(f"line {n}: invalid or duplicate {words[0]}")
            block[words[0]] = words[2]
    return tables


def pin_faults(sources, parse=tomllib.loads if tomllib else pin_tables):
    bad = []
    expected = None
    for path, text in sources:
        try:
            data = parse(text)
        except ValueError as e:
            bad.append(f"{path}: {e}")
            continue
        for location, pin in invar_pins(data, path):
            rev = pin.get("rev")
            if not isinstance(rev, str) or not re.fullmatch("[a-f0-9]{40}", rev):
                bad.append(f"{location}: Invar needs a full revision")
                continue
            if expected is None:
                expected = rev
            if rev != expected:
                bad.append(f"{location}: Invar rev {rev} differs from {expected}")
            if path.endswith(".lock") and pin.get("ref") != "rev:" + rev:
                bad.append(f"{location}: Invar lock ref disagrees with rev {rev}")
    if expected is None:
        bad.append("No Invar revision found")
    return bad


def self_test():
    wrong = []
    component = "packages/shadcn_parts/src/words.pion"
    for method in ("laid_size", "laid_window_now", "laid_place_now", "moved_end", "comes_end",
                   "grows_now", "rest_height_now", "words_cut_now", "shows_words_now"):
        call = f"v.{method} ()"
        if len(layout_faults(component, call)) != 1 or layout_faults(component.replace(".pion", "_test.pion"), call):
            wrong.append(f"layout guard for {method}")
    for sample, count in [
        (r'foo("a \{x}", v.laid_size(), "b")', 1),
        (r'foo("a \{x}", v.laid_size()) // "comment"', 1),
        (r'foo("a \{v.laid_size()}")', 1),
        (r'foo("\{if x { "b \{v.laid_size()}" } else { "" }} .laid_size()")', 1),
        (r'foo("\{if x { "b \{x}" } else { "" }} .laid_size()")', 0),
        (r'foo("a \"v.laid_size()\" \\{v.laid_size()}")', 0),
        ('v.placed_now() + v.laid_size_told() // v.laid_size()\n".laid_size()"', 0),
    ]:
        if len(layout_faults(component, sample)) != count:
            wrong.append(f"layout guard expected {count} calls in {sample!r}")
    nested = "packages/ui/src/nested/view.pion"
    faults = layout_faults(nested, '// comment\nv\n  .laid_size(\n  )')
    if len(faults) != 1 or not faults[0].startswith(f"{nested}:3:"):
        wrong.append(f"layout guard for nested paths and wrapped calls: {faults}")
    rev = "a" * 40
    git = 'git = "https://github.com/AFK-surf/invar.git"'
    manifest = f'[workspace.dependencies]\nui = {{ {git}, rev = "{rev}" }}'
    lock = f'[[package]]\n{git}\nref = "rev:{rev}"\nrev = "{rev}"'
    root = ("pion.toml", manifest)
    for path, sample, valid in [
        ("nested/pion.toml", manifest, True),
        ("nested/pion.toml", manifest.replace('"', "'") + " # rev = 'ignored'", True),
        ("nested/pion.toml", f'ui = {{ subdir = "a,b#c", rev = "{rev}", {git} }}', True),
        ("nested/pion.lock", lock + '\n[[package]]\ngit = "other"\nrev = "other"', True),
        ("nested/pion.toml", manifest.replace(rev, "b" * 40), False),
        ("nested/pion.lock", lock + "\n" + lock.replace(rev, "b" * 40), False),
        ("nested/pion.lock", lock.replace("rev:" + rev, "rev:" + "b" * 40), False),
        ("nested/pion.toml", manifest.replace("rev =", "tag ="), False),
        ("nested/pion.lock", lock.split("ref =")[0] + f'rev = "{rev}"', False),
        ("nested/pion.toml", manifest + f'\nother = {{ {git}, rev = "short" }}', False),
        ("nested/pion.lock", lock + f'\nrev = "{rev}"', False),
    ]:
        for parse in ([tomllib.loads, pin_tables] if tomllib else [pin_tables]):
            faults = pin_faults([root, (path, sample)], parse)
            if valid == bool(faults):
                wrong.append(f"{parse.__name__} pin check {path}: valid={valid}, got {faults}")
    for name, email, msg, want in SELF_CASES:
        got = commit_faults(name, email, msg)
        if len(got) != want:
            wrong.append(f"{name} <{email}> {msg!r}: {len(got)} faults, not {want}: {got}")
    rows = gap_rows("| a | b |\n| --- | --- |\n| one | x |\n| two | y |\n| one | z |\n")
    if duplicate_rows(rows) != ["one"]:
        wrong.append(f"duplicate gap rows: {duplicate_rows(rows)}")
    if wrong:
        print("\n".join(wrong), file=sys.stderr)
        return 1
    print(f"hygiene self-test ok: {len(SELF_CASES)} commit cases, layout reads, Invar revisions and the gaps' rows")
    return 0


GAPS = "docs/invar-gaps.md"


def gap_rows(text):
    """The first cell of each row of the gaps' table (its header and rule left out)."""
    cells = []
    for line in text.splitlines():
        if line.startswith("| ") and not line.startswith("| ---"):
            cells.append(line[2:].split(" | ", 1)[0].strip())
    return cells[1:]


def duplicate_rows(rows):
    """The rows said twice: the same first cell, or the same words once code, links and punctuation are set aside."""
    seen, dup = {}, []
    for r in rows:
        key = re.sub(r"[^a-z0-9]+", " ", re.sub(r"`[^`]*`|\([^)]*\)", "", r.lower())).strip()
        if key in seen:
            dup.append(r)
        seen[key] = r
    return dup


def main():
    if "--self-test" in sys.argv:
        return self_test()
    files = subprocess.run(["git", "ls-files", "-z"], capture_output=True, text=True, check=True).stdout.split("\0")[:-1]
    bad = pin_faults((p, Path(p).read_text(encoding="utf-8")) for p in files
                     if Path(p).name in ("pion.toml", "pion.lock"))
    for path in files:
        if "/" not in path and path not in ROOT_FILES:
            bad.append(f"{path}: a file the root does not hold (a work note? keep it out of the repository, or add it to ROOT_FILES with why)")
    if "--commits" in sys.argv:
        base = sys.argv[sys.argv.index("--commits") + 1]
        rows = commits_since(base)
        for sha, name, email, msg in rows:
            for f in commit_faults(name, email, msg):
                bad.append(f"commit {sha[:9]}: {f}")
        print(f"commits after {base}: {len(rows)}")
    try:
        for r in duplicate_rows(gap_rows(open(GAPS, encoding="utf-8").read())):
            bad.append(f"{GAPS}: a row said twice: {r[:80]}")
    except FileNotFoundError:
        pass
    for path in files:
        if path.endswith(SKIP_SUFFIXES) or path == "scripts/check_hygiene.py":
            continue
        try:
            text = open(path, encoding="utf-8").read()
        except (UnicodeDecodeError, FileNotFoundError):
            continue
        bad.extend(layout_faults(path, text))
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
