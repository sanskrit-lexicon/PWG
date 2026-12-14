#!/usr/bin/env python3
"""validate_changefile.py — validate an updateByLine changefile WITHOUT applying it.

Correction batches ride on the updateByLine engine (no repo-root copy; each
workdir carries one — see CLAUDE.md). The engine refuses mismatched old-text
and bad grammar at APPLY time; nothing validated the batch BEFORE it reached a
workdir, so a wrong line number or mangled pair surfaced mid-correction.
This validator mirrors the engine's grammar exactly (pwg_ls2/ak/updateByLine.py)
and checks everything that can be checked without an apply:

Grammar pass (always):
  * UTF-8 decode, no BOM (the changefile contract is UTF-8, no BOM);
  * `;` comment lines and blank lines are skipped;
  * pairs: `NNNN old <oldtext>` then `NNNN (new|ins|del) <text>` with equal
    line numbers — `del` keeps the engine's trailing-space requirement
    (`1234 del `, text ignored); a dangling final line is an error.

Target pass (when a target file is given):
  * every pair's line number must exist in the target (1-based, the engine's
    numbering);
  * `old`'s text must match the target line EXACTLY (the engine's refusal
    condition);
  * `ins` anchors AFTER an existing line; `del` deletes an existing line
    (its text field is ignored by the engine too).

Report-all-errors, never first-only. Exits 0 clean, 1 with a per-error report.

Usage:
    python3 validate_changefile.py <changefile> [targetfile]

Bughunt 14-12-2026 V1 (+V6 changefile half) — MG: go.
"""
import sys
from pathlib import Path

PAIR_OLD_RE = None  # compiled lazily; kept import-time cheap
import re

OLD_RE = re.compile(r"^(\d+) old (.*)$")
NEW_RE = re.compile(r"^(\d+) (new|ins|del) (.*)$")
BOM = b"\xef\xbb\xbf"


def read_text(path):
    """Read utf-8 strictly; refuse BOM. Returns (lines, errors)."""
    errors = []
    raw = Path(path).read_bytes()
    if raw.startswith(BOM):
        errors.append("%s: starts with a UTF-8 BOM — the changefile contract is UTF-8, no BOM" % path)
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        errors.append("%s: not valid UTF-8: %s" % (path, exc))
        return None, errors
    return text.split("\n"), errors


def grammar_pass(lines):
    """Parse pairs; returns (pairs, errors). Each pair: dict(cf_lineno, n, code, old, new)."""
    errors = []
    pairs = []
    pending = None  # (cf_lineno, n, oldtext) awaiting its second row
    for idx, line in enumerate(lines, 1):
        stripped = line.rstrip("\r")
        if not stripped.strip() or stripped.startswith(";"):
            continue
        if pending is None:
            m = OLD_RE.match(stripped)
            if not m:
                errors.append("changefile line %d: expected 'NNNN old <text>' (pair opener), got: %r"
                              % (idx, stripped[:120]))
                continue
            pending = (idx, int(m.group(1)), m.group(2))
        else:
            m = NEW_RE.match(stripped)
            if not m:
                errors.append("changefile line %d: expected 'NNNN (new|ins|del) <text>' to pair "
                              "with line %d, got: %r" % (idx, pending[0], stripped[:120]))
                pending = None
                continue
            n_new, code, newtext = int(m.group(1)), m.group(2), m.group(3)
            if n_new != pending[1]:
                errors.append("changefile line %d: line number %d does not match its pair opener's %d"
                              % (idx, n_new, pending[1]))
            pairs.append({"cf_lineno": pending[0], "n": pending[1], "code": code,
                          "old": pending[2], "new": newtext})
            pending = None
    if pending is not None:
        errors.append("changefile line %d: dangling pair opener 'old' with no second row" % pending[0])
    return pairs, errors


def target_pass(pairs, target_lines, errors):
    """Existence + exact old-text checks against the 1-based target."""
    for p in pairs:
        n = p["n"]
        if not (1 <= n <= len(target_lines)):
            errors.append("changefile line %d: line %d is out of range (target has %d lines)"
                          % (p["cf_lineno"], n, len(target_lines)))
            continue
        if p["code"] == "del":
            continue  # the engine ignores del's text field
        want = target_lines[n - 1].rstrip("\r")
        if p["old"] != want:
            errors.append("changefile line %d: old-text for line %d does not match the target\n"
                          "  changefile: %r\n  target:     %r"
                          % (p["cf_lineno"], n, p["old"][:110], want[:110]))


def main(argv):
    if len(argv) not in (1, 2):
        print(__doc__)
        return 2
    changefile, errors = read_text(argv[0])
    if changefile is None:
        for e in errors:
            print("ERROR:", e)
        return 1
    pairs, gerrors = grammar_pass(changefile)
    errors.extend(gerrors)
    if len(argv) == 2:
        target_lines, terrs = read_text(argv[1])
        if target_lines is None:
            errors.extend(terrs)
        else:
            target_pass(pairs, target_lines, errors)
    counts = {"new": 0, "ins": 0, "del": 0}
    for p in pairs:
        counts[p["code"]] += 1
    print("pairs: %d (new %d, ins %d, del %d)" % (len(pairs), counts["new"], counts["ins"], counts["del"]))
    if errors:
        for e in errors:
            print("ERROR:", e)
        print("NOT VALID: %d error(s)" % len(errors))
        return 1
    print("VALID")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
