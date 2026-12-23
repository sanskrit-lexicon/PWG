#!/usr/bin/env python3
"""validate_page_markers.py — page/column-marker continuity validator (V8).

The csl-orig corpus (v02/pwg/pwg.txt) encodes print layout twice:

  * entry headers carry the column an entry STARTS in:
        <L>8<pc>1-0004<k1>aMSa<k2>aMSa<h>1
  * long entries embed column-break markers:
        [Page1-0002]

A scan-drop or a mangled ingest breaks the marker stream. This validator
walks the file in encounter order and checks the stream's continuity, with
the corpus's real structure measured and pinned (bughunt 14-12-2026, V8;
census over csl-orig pwg.txt @ sha256:39ba1f78493f2e3b, 54,603,996 bytes):

  * REV SECTIONS (Nachtrag/revision entries) carry a FLOAT L id
    ("14148.004" — see pagecolumn/pwg_page_index.py) and are anchored at the
    body-end column; their bodies cite pages BACKWARD ([<ab>vgl.</ab>
    [Page1-0010]]). All 473 non-monotonic transitions in the live corpus
    live inside rev entries — they are back-references, not breaks. Rev
    entries are EXCLUDED from the continuity stream; their per-volume
    counts and anchor-column histograms are pinned in the baseline instead.
  * The NORMAL (integer-L) stream is per volume perfectly monotonic with
    exactly ONE known gap (vol 5: columns 938-940 skipped — homonym-3 "a"
    block starts at col 0941 after col 0937). Any other gap, any drop, any
    volume regression is a scan-drop error and fails the gate.
  * CROSS-VOLUME markers sit on the last normal entry of a volume and point
    at the NEXT volume's first column: [Page2-0001]. Shape and counts are
    pinned (one per volume transition, (v+1, col 1)).

Checks (report-all-errors, exit 0 clean / 1 with any error):
  UNPARSEABLE_HEADER   a "<L>" line not matching the header grammar
  MARKER_OUTSIDE_ENTRY a [Page…] marker before the first entry
  BAD_VOLUME_START     a volume's first marker column != 1
  NORMAL_DROP          the normal stream goes BACKWARD within a volume
  UNKNOWN_GAP          a forward gap absent from the frozen known set
  MISSING_KNOWN_GAP    a frozen known gap disappeared (retire it after review)
  FIRST_COLUMN_DRIFT   a volume's first column moved vs the baseline
  LAST_COLUMN_DRIFT    a volume's last column moved vs the baseline
  VOLUME_REGRESSION    a volume's normal entries reappear after a later
                       volume started
  VOLUME_MISSING /     the volume inventory changed vs the baseline
  VOLUME_EXTRA
  BAD_BOUNDARY_MARKER  a cross-volume marker not pointing at (v+1, col 1)
  BOUNDARY_COUNT_DRIFT per-transition boundary-marker count vs the baseline
  REV_COUNT_DRIFT      rev entries per volume vs the baseline
  REV_ANCHOR_DRIFT     rev anchor-column histogram vs the baseline

Baseline: tests/fixtures/page_marker_baseline.json (frozen corpus structure).
Deviations fail the gate UNTIL REVIEWED, then regenerate:

    python3 scripts/validate_page_markers.py --update-baseline

Usage:
    python3 scripts/validate_page_markers.py [--src FILE] [--baseline FILE]
                                             [--update-baseline]

`--src` defaults to the csl-orig sibling of this checkout (or the canonical
~/Documents/GitHub location on this box). Without a local corpus the gate is
CI-safe: the pytest lane skips, the unit pins carry the contract.

Bughunt 14-12-2026 V8 (ledger item) — landed 23-12-2026, MG: go.
"""
import argparse
import collections
import hashlib
import io
import json
import os
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")

HERE = Path(__file__).resolve().parent
REPO = HERE.parent

# Same grammar as pagecolumn/pwg_page_index.py (header + break markers);
# L-id may be a float (rev/Nachtrag records), <h> homonym marker optional.
HEADER_RE = re.compile(r"^<L>([\d.]+)<pc>(\d+)-(\d+)<k1>")
PAGEBREAK_RE = re.compile(r"\[Page(\d+)-(\d+)\]")

_SIBLING = HERE.parent.parent / "csl-orig" / "v02" / "pwg" / "pwg.txt"
_BOX = Path.home() / "Documents" / "GitHub" / "csl-orig" / "v02" / "pwg" / "pwg.txt"
DEFAULT_BASELINE = REPO / "tests" / "fixtures" / "page_marker_baseline.json"


def default_src():
    """First existing csl-orig candidate; the sibling path is the fallback."""
    for cand in (_SIBLING, _BOX):
        if cand.exists():
            return cand
    return _SIBLING


def parse_entries(path):
    """Walk the file in encounter order.

    Returns (entries, problems) where entries is a list of dicts:
      {line, L, vol, col, float, markers: [(vol, col, line), ...]}
    and problems is a list of (slug, line, message) found while parsing
    (unparseable headers, markers outside any entry).
    """
    entries = []
    problems = []
    cur = None
    with io.open(path, encoding="utf-8") as f:
        for lineno, line in enumerate(f, 1):
            if line.startswith("<L>"):
                m = HEADER_RE.match(line)
                if not m:
                    problems.append((
                        "UNPARSEABLE_HEADER", lineno,
                        "<L> line does not match the header grammar: %r"
                        % line[:80]))
                    cur = None
                    continue
                lid, vol, col = m.group(1), int(m.group(2)), int(m.group(3))
                cur = {
                    "line": lineno, "L": lid, "vol": vol, "col": col,
                    "float": "." in lid, "markers": [],
                }
                entries.append(cur)
                # Header-line inline markers are ignored, matching
                # pwg_page_index.parse_source (none exist in the live corpus).
                continue
            if cur is not None and "[Page" in line:
                for pv, pc in PAGEBREAK_RE.findall(line):
                    cur["markers"].append((int(pv), int(pc), lineno))
            elif cur is None and "[Page" in line:
                problems.append((
                    "MARKER_OUTSIDE_ENTRY", lineno,
                    "[Page…] marker before the first entry: %r" % line[:80]))
    return entries, problems


def check(entries):
    """Continuity checks that need NO baseline. Returns (events, state).

    events: (slug, line|None, message) error list.
    state:  measured aggregates for the baseline (or the baseline compare).
    """
    events = []
    rows_all = []   # global normal stream (line, vol, col) in encounter order
    boundary = collections.Counter()         # (vol, next_vol) -> count
    rev_total = collections.Counter()        # vol -> count
    rev_anchor = collections.defaultdict(collections.Counter)  # vol -> {col: n}
    for e in entries:
        if e["float"]:
            rev_total[e["vol"]] += 1
            rev_anchor[e["vol"]][e["col"]] += 1
            # Rev bodies cite pages backward; every marker inside a rev
            # entry is a back-reference, none enter the continuity stream.
            continue
        for pv, pc, lineno in e["markers"]:
            if pv != e["vol"]:
                boundary[(e["vol"], pv)] += 1
                if pc != 1 or pv != e["vol"] + 1:
                    events.append((
                        "BAD_BOUNDARY_MARKER", lineno,
                        "cross-volume marker [Page%d-%04d] on a vol-%d entry "
                        "(line %d) — expected the next volume's first column "
                        "[Page%d-0001]" % (pv, pc, e["vol"], lineno,
                                           e["vol"] + 1)))
                continue
            rows_all.append((lineno, e["vol"], pc))
        rows_all.append((e["line"], e["vol"], e["col"]))
    # line order (stable: same-line markers keep encounter order)
    rows_all.sort(key=lambda r: r[0])
    stream = collections.defaultdict(list)   # vol -> [(line, col)] line order
    drops = []
    gaps = collections.defaultdict(collections.Counter)  # vol -> {size: n}
    first_col = {}
    last_col = {}
    regression = []
    last_vol = None
    for lineno, vol, col in rows_all:
        if last_vol is not None and vol < last_vol:
            regression.append((lineno, vol, last_vol))
        last_vol = vol
        rows = stream[vol]
        if not rows:
            first_col[vol] = col
        prev = rows[-1][1] if rows else None
        if prev is not None:
            if col < prev:
                drops.append((vol, prev, col, lineno))
            elif col > prev + 1:
                gaps[vol][col - prev - 1] += 1
        rows.append((lineno, col))
        last_col[vol] = col
    for vol, prev, col, lineno in drops:
        events.append((
            "NORMAL_DROP", lineno,
            "vol %d normal stream goes backward: column %d -> %d "
            "(scan drop or mislabeled ingest)" % (vol, prev, col)))
    for lineno, vol, last in regression:
        events.append((
            "VOLUME_REGRESSION", lineno,
            "volume %d normal entries appear after volume %d started"
            % (vol, last)))
    for vol in sorted(stream):
        if first_col[vol] != 1:
            events.append((
                "BAD_VOLUME_START", stream[vol][0][0],
                "volume %d starts at column %d, expected 1"
                % (vol, first_col[vol])))
    state = {
        "volumes": sorted(stream),
        "first_col": first_col,
        "last_col": last_col,
        "gaps": {str(v): dict(c) for v, c in sorted(gaps.items())},
        "boundary": {"%d>%d" % k: v for k, v in sorted(boundary.items())},
        "rev_total": {str(v): n for v, n in sorted(rev_total.items())},
        "rev_anchor": {str(v): dict(c) for v, c in sorted(rev_anchor.items())},
    }
    return events, state


def baseline_compare(state, baseline):
    """Baseline-pinned checks. Returns (slug, line, message) error list."""
    events = []
    inv = baseline.get("volume_inventory", [])
    have = state["volumes"]
    for v in inv:
        if v not in have:
            events.append((
                "VOLUME_MISSING", None,
                "volume %s is in the baseline but has no normal stream" % v))
    for v in have:
        if inv and v not in inv:
            events.append((
                "VOLUME_EXTRA", None,
                "volume %d has a normal stream but is not in the baseline "
                "inventory" % v))
    first_b = baseline.get("first_column_per_volume", {})
    last_b = baseline.get("last_column_per_volume", {})
    for v in have:
        key = str(v)
        if key in first_b and first_b[key] != state["first_col"][v]:
            events.append((
                "FIRST_COLUMN_DRIFT", None,
                "volume %d first column %d, baseline %s"
                % (v, state["first_col"][v], first_b[key])))
        if key in last_b and last_b[key] != state["last_col"][v]:
            events.append((
                "LAST_COLUMN_DRIFT", None,
                "volume %d last column %d, baseline %s"
                % (v, state["last_col"][v], last_b[key])))
    gaps_b = baseline.get("normal_gaps", {})
    measured = state["gaps"]
    for v in set(gaps_b) | set(measured):
        # JSON round-trips dict keys to strings; normalize both sides.
        known = {str(k): int(x) for k, x in gaps_b.get(v, {}).items()}
        seen = {str(k): int(x) for k, x in measured.get(v, {}).items()}
        for size in set(known) | set(seen):
            k, s = known.get(size, 0), seen.get(size, 0)
            if s > k:
                events.append((
                    "UNKNOWN_GAP", None,
                    "vol %s has %d gap(s) of size %s, baseline allows %d — "
                    "review, then regenerate the baseline" % (v, s, size, k)))
            elif s < k:
                events.append((
                    "MISSING_KNOWN_GAP", None,
                    "vol %s known gap(s) of size %s count %d -> %d — retire "
                    "the row after review" % (v, size, k, s)))
    bound_b = baseline.get("boundary_markers", {})
    bound_m = state["boundary"]
    for t in set(bound_b) | set(bound_m):
        k, m = int(bound_b.get(t, 0)), int(bound_m.get(t, 0))
        if m != k:
            events.append((
                "BOUNDARY_COUNT_DRIFT", None,
                "boundary marker %s count %d, baseline %d"
                % (t, m, k)))
    rev_b = baseline.get("rev_entries_per_volume", {})
    rev_m = state["rev_total"]
    for v in set(rev_b) | set(rev_m):
        k, m = int(rev_b.get(v, 0)), int(rev_m.get(v, 0))
        if m != k:
            events.append((
                "REV_COUNT_DRIFT", None,
                "vol %s rev entries %d, baseline %d" % (v, m, k)))
    anch_b = baseline.get("rev_anchor_columns", {})
    anch_m = state["rev_anchor"]
    for v in set(anch_b) | set(anch_m):
        kb = {str(k): int(x) for k, x in anch_b.get(v, {}).items()}
        km = {str(k): int(x) for k, x in anch_m.get(v, {}).items()}
        for col in set(kb) | set(km):
            k, m = kb.get(col, 0), km.get(col, 0)
            if m != k:
                events.append((
                    "REV_ANCHOR_DRIFT", None,
                    "vol %s rev anchor column %s count %d, baseline %d"
                    % (v, col, m, k)))
    return events


def build_baseline(src):
    """Measure the corpus into the frozen-baseline shape (dict)."""
    entries, problems = parse_entries(src)
    if problems:
        # A corpus with unparseable headers must not freeze silently.
        for slug, line, msg in problems[:10]:
            print("FAIL %s line %d: %s" % (slug, line, msg), file=sys.stderr)
        raise SystemExit(
            "refusing to --update-baseline: %d parse problem(s) — fix the "
            "corpus first" % len(problems))
    _, state = check(entries)
    raw = Path(src).read_bytes()
    return {
        "_comment": (
            "Frozen page/column-marker structure of csl-orig v02/pwg/pwg.txt "
            "(V8 gate). Deviations FAIL the gate until reviewed; regenerate "
            "with: python3 scripts/validate_page_markers.py --update-baseline. "
            "corpus fingerprint is informational (ingests move it by design). "
            "See BUGHUNT-FINDINGS-PWG-14.12.2026.md V8."),
        "corpus": {
            "bytes": len(raw),
            "sha256_16": hashlib.sha256(raw).hexdigest()[:16],
        },
        "volume_inventory": state["volumes"],
        "first_column_per_volume": {
            str(v): state["first_col"][v] for v in sorted(state["first_col"])},
        "last_column_per_volume": {
            str(v): state["last_col"][v] for v in sorted(state["last_col"])},
        "normal_gaps": state["gaps"],
        "boundary_markers": state["boundary"],
        "rev_entries_per_volume": state["rev_total"],
        "rev_anchor_columns": state["rev_anchor"],
    }


def main(argv=None):
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--src", default=None,
                    help="pwg.txt-shaped corpus (default: csl-orig sibling)")
    ap.add_argument("--baseline", default=str(DEFAULT_BASELINE),
                    help="frozen baseline JSON (default: tests/fixtures/…)")
    ap.add_argument("--update-baseline", action="store_true",
                    help="measure --src and REWRITE --baseline (after review)")
    args = ap.parse_args(argv)

    src = Path(args.src) if args.src else default_src()
    if not src.exists():
        print("no corpus found (%s)" % src, file=sys.stderr)
        return 2
    entries, problems = parse_entries(src)
    events, state = check(entries)
    events.extend(problems)

    if args.update_baseline:
        baseline = build_baseline(src)
        out = Path(args.baseline)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(baseline, indent=2, sort_keys=True,
                                  ensure_ascii=False) + "\n",
                       encoding="utf-8")
        print("baseline written: %s" % out)
        print("  volumes: %s" % baseline["volume_inventory"])
        print("  known gaps: %s" % baseline["normal_gaps"])
        print("  rev entries: %s" % baseline["rev_entries_per_volume"])
        return 0

    baseline = None
    bpath = Path(args.baseline)
    if bpath.exists():
        baseline = json.loads(bpath.read_text(encoding="utf-8"))
        events.extend(baseline_compare(state, baseline))
    else:
        print("note: baseline not found (%s) — structural checks only" % bpath,
              file=sys.stderr)

    for slug, line, msg in events:
        loc = "line %d" % line if line else "-"
        print("FAIL %s %s: %s" % (slug, loc, msg))
    if events:
        print("INVALID: %d error(s) in %s" % (len(events), src))
        return 1
    fp = ""
    if baseline and "corpus" in baseline:
        c = baseline["corpus"]
        fp = " (baseline corpus: %s bytes, sha256:%s)" % (
            c.get("bytes", "?"), c.get("sha256_16", "?"))
    print("VALID: %d entries, %d volumes, rev %s%s" % (
        len(entries), len(state["volumes"]),
        sum(state["rev_total"].values()), fp))
    return 0


if __name__ == "__main__":
    sys.exit(main())
