"""Byte-parity lock for copy-distributed scripts (the census umbrella).

PWG scripts are copy-distributed: the per-workdir run model (cd into the
workdir, run ``python updateByLine.py ...``) means dozens of identical
copies of the same tool live in different folders. Until now only two
groups were locked against silent drift — ``parseheadline.py`` (8 copies,
``test_parseheadline.py``) and ``updateByLine.py`` (6 copies,
``test_updatebyline.py``). This test extends the lock, from a live census
(14-12-2026, 870 tracked ``.py``), to every basename whose largest
byte-identical subset has >= 3 copies of >= 100 bytes each — e.g.
``digentry.py`` (98 copies), ``diff_to_changes_dict.py`` (63),
``dict_replace2.py`` (22), ``lsfix2.py`` (21), ``transcoder.py`` (4).

The locked path lists live in
``tests/fixtures/copy_parity_baseline.json``; any drift fails CI until it
is reviewed. Intentional synced edits propagate with
``python3 scripts/sync_identical_copies.py --sync <basename>`` (copies the
first listed path over the rest); a group composition change (new copy
added, copy retired) regenerates the baseline with
``python3 tests/test_copy_parity.py --update``.

Excluded basenames (already locked by dedicated tests with deliberately
scoped subsets): ``parseheadline.py`` and ``updateByLine.py``.
"""
import hashlib
import json
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from conftest import REPO

BASELINE = REPO / "tests" / "fixtures" / "copy_parity_baseline.json"
EXCLUDED = {"parseheadline.py", "updateByLine.py"}
MIN_GROUP = 3
MIN_SIZE = 100  # bytes; keeps trivial placeholders out of the lock


def _tracked_py():
    try:
        out = subprocess.run(
            ["git", "ls-files"], cwd=REPO, capture_output=True, text=True,
            check=True).stdout
        return [f for f in out.splitlines() if f.endswith(".py")]
    except Exception:
        return [str(p.relative_to(REPO)) for p in REPO.rglob("*.py")
                if ".git" not in p.parts]


def _md5(relpath):
    return hashlib.md5((REPO / relpath).read_bytes()).hexdigest()


def census_groups():
    """basename -> sorted paths of its largest byte-identical subset."""
    by_name = defaultdict(list)
    for rel in _tracked_py():
        by_name[Path(rel).name].append(rel)
    groups = {}
    for name, paths in by_name.items():
        if name in EXCLUDED or len(paths) < MIN_GROUP:
            continue
        digests = Counter(_md5(p) for p in paths)
        top_digest, top_n = digests.most_common(1)[0]
        if top_n < MIN_GROUP:
            continue
        members = sorted(p for p in paths if _md5(p) == top_digest)
        if (REPO / members[0]).stat().st_size < MIN_SIZE:
            continue
        groups[name] = members
    return groups


def test_copy_groups_byte_identical():
    assert BASELINE.exists(), (
        f"missing {BASELINE.name}; generate with "
        "`python3 tests/test_copy_parity.py --update`")
    baseline = json.loads(BASELINE.read_text(encoding="utf-8"))
    assert baseline, "copy-parity baseline is empty"
    drifted = []
    for name, paths in sorted(baseline.items()):
        missing = [p for p in paths if not (REPO / p).exists()]
        assert not missing, f"{name}: baseline paths missing: {missing}"
        digests = {_md5(p) for p in paths}
        if len(digests) != 1:
            drifted.append(name)
    assert not drifted, (
        f"copy groups drifted: {drifted}. Propagate an intentional edit "
        "with `python3 scripts/sync_identical_copies.py --sync <name>`, "
        "or review and regenerate with "
        "`python3 tests/test_copy_parity.py --update`.")


if __name__ == "__main__":
    if "--update" not in sys.argv:
        raise SystemExit("usage: python3 tests/test_copy_parity.py --update")
    groups = census_groups()
    payload = {name: groups[name] for name in sorted(groups)}
    BASELINE.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8")
    total = sum(len(v) for v in payload.values())
    print(f"wrote {BASELINE} ({len(payload)} groups, {total} locked copies)")
    for name, paths in payload.items():
        print(f"  {name}: {len(paths)} copies")
