#!/usr/bin/env python3
"""Propagate/check the copy-distributed script groups locked by tests.

Reads the manifest in ``tests/fixtures/copy_parity_baseline.json`` (the
same baseline ``tests/test_copy_parity.py`` enforces):

- ``--check`` (default): report any group whose copies are not all
  byte-identical; exit 1 if any drifted.
- ``--sync <basename>``: copy the first listed path's bytes over every
  other listed path in that group (the canonical-copy workflow for an
  intentional edit), then report.

Group *composition* changes (a copy added or retired) belong in the
baseline: regenerate with ``python3 tests/test_copy_parity.py --update``.
Stdlib only; run from anywhere.
"""
import hashlib
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
BASELINE = REPO / "tests" / "fixtures" / "copy_parity_baseline.json"


def _md5(path):
    return hashlib.md5(path.read_bytes()).hexdigest()


def _drifted(groups):
    bad = []
    for name, paths in sorted(groups.items()):
        if len({_md5(REPO / p) for p in paths}) != 1:
            bad.append(name)
    return bad


def main(argv):
    if not BASELINE.exists():
        print(f"missing {BASELINE}; generate with "
              "`python3 tests/test_copy_parity.py --update`", file=sys.stderr)
        return 2
    groups = json.loads(BASELINE.read_text(encoding="utf-8"))
    if argv[:1] == ["--sync"]:
        if len(argv) != 2 or argv[1] not in groups:
            print(f"usage: sync_identical_copies.py --sync <basename>\n"
                  f"locked groups: {', '.join(sorted(groups))}",
                  file=sys.stderr)
            return 2
        name = argv[1]
        paths = groups[name]
        src = REPO / paths[0]
        data = src.read_bytes()
        for rel in paths[1:]:
            (REPO / rel).write_bytes(data)
            print(f"synced {rel} <- {paths[0]}")
        print(f"{name}: {len(paths)} copies now identical")
        return 0
    if argv and argv != ["--check"]:
        print("usage: sync_identical_copies.py [--check | --sync <basename>]",
              file=sys.stderr)
        return 2
    bad = _drifted(groups)
    total = sum(len(v) for v in groups.values())
    if bad:
        print(f"DRIFT in {len(bad)} group(s): {', '.join(bad)}")
        print("propagate with --sync <basename> or regenerate the baseline "
              "via tests/test_copy_parity.py --update")
        return 1
    print(f"ok: {len(groups)} groups, {total} copies byte-identical")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
