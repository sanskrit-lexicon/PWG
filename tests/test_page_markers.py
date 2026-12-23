"""Smoke tests — validate_page_markers.py (page-marker continuity gate, V8).

Bughunt 14-12-2026 ledger item V8: a scan-drop or mangled csl-orig ingest
breaks the [PageV-CCCC] / <pc>V-CCCC marker stream. The validator walks the
corpus in encounter order, keeps the NORMAL (integer-L) stream per volume
monotonic, and pins the measured corpus structure (exactly ONE known gap —
vol 5, columns 938-940 — plus rev-section anchor histograms and one
cross-volume boundary marker per transition) in
tests/fixtures/page_marker_baseline.json. These pins hold the CLI contract
(report-all-errors, exit 0/1, baseline round-trip) on synthetic corpora;
the live sibling gate runs whenever a local csl-orig pwg.txt exists
(CI-safe: skipped, the committed baseline + unit pins carry the contract).
"""
import json
from pathlib import Path

import pytest

from conftest import REPO, run_py

VALIDATOR = REPO / "scripts" / "validate_page_markers.py"
BASELINE = REPO / "tests" / "fixtures" / "page_marker_baseline.json"

_SIBLING_A = REPO.parent.parent / "csl-orig" / "v02" / "pwg" / "pwg.txt"
_SIBLING_B = Path.home() / "Documents" / "GitHub" / "csl-orig" / "v02" / "pwg" / "pwg.txt"
SIBLING = next((p for p in (_SIBLING_A, _SIBLING_B) if p.exists()), None)


def _hdr(lid, vol, col, k1="a"):
    return "<L>%s<pc>%d-%04d<k1>%s<k2>%s" % (lid, vol, col, k1, k1)


def _entry(lid, vol, col, body="", k1="a", lend="<LEND>"):
    lines = [_hdr(lid, vol, col, k1)]
    if body:
        lines.append(body)
    lines.append(lend)
    return "\n".join(lines) + "\n"


def _write(tmp_path, body, name="corpus.txt"):
    p = tmp_path / name
    p.write_text(body, encoding="utf-8")
    return str(p)


def _run(src, *extra):
    return run_py(VALIDATOR, ["--src", src, *extra])


def _freeze(tmp_path, body):
    """Build a corpus and freeze its baseline; returns (corpus, baseline)."""
    src = _write(tmp_path, body)
    baseline = str(tmp_path / "baseline.json")
    r = _run(src, "--baseline", baseline, "--update-baseline")
    assert r.returncode == 0, r.stdout + r.stderr
    return src, baseline


def test_valid_corpus_passes(tmp_path):
    body = "".join([
        _entry("1", 1, 1),
        _entry("2", 1, 2, body="text [Page1-0003] more"),
        _entry("3", 1, 4),
        _entry("4", 2, 1, body="x [Page2-0001]"),
        _entry("5", 2, 2),
    ])
    src, baseline = _freeze(tmp_path, body)
    r = _run(src, "--baseline", baseline)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "VALID" in r.stdout
    assert "FAIL" not in r.stdout


def test_normal_drop_trips_gate(tmp_path):
    body = _entry("1", 1, 1) + _entry("2", 1, 2) + _entry("3", 1, 1)
    src = _write(tmp_path, body)
    r = _run(src, "--baseline", str(tmp_path / "none.json"))
    assert r.returncode == 1
    assert "NORMAL_DROP" in r.stdout


def test_unknown_gap_trips_gate(tmp_path):
    clean = _entry("1", 1, 1) + _entry("2", 1, 2) + _entry("3", 1, 3)
    src, baseline = _freeze(tmp_path, clean)
    mutated = (_entry("1", 1, 1) + _entry("2", 1, 2) + _entry("3", 1, 5))
    bad = _write(tmp_path, mutated, name="mutated.txt")
    r = _run(bad, "--baseline", baseline)
    assert r.returncode == 1
    assert "UNKNOWN_GAP" in r.stdout
    # the clean corpus stays green against the same baseline
    assert _run(src, "--baseline", baseline).returncode == 0


def test_missing_known_gap_trips_gate(tmp_path):
    gapped = _entry("1", 1, 1) + _entry("2", 1, 4)  # one gap of size 2
    src, baseline = _freeze(tmp_path, gapped)
    healed = _write(tmp_path, _entry("1", 1, 1) + _entry("2", 1, 2) +
                    _entry("3", 1, 3) + _entry("4", 1, 4),
                    name="healed.txt")
    r = _run(healed, "--baseline", baseline)
    assert r.returncode == 1
    assert "MISSING_KNOWN_GAP" in r.stdout


def test_bad_volume_start(tmp_path):
    body = _entry("1", 1, 1) + _entry("2", 2, 3)
    src = _write(tmp_path, body)
    r = _run(src, "--baseline", str(tmp_path / "none.json"))
    assert r.returncode == 1
    assert "BAD_VOLUME_START" in r.stdout


def test_volume_regression(tmp_path):
    body = (_entry("1", 1, 1) + _entry("2", 1, 2) +
            _entry("3", 2, 1) + _entry("4", 2, 2) +
            _entry("5", 1, 3))
    src = _write(tmp_path, body)
    r = _run(src, "--baseline", str(tmp_path / "none.json"))
    assert r.returncode == 1
    assert "VOLUME_REGRESSION" in r.stdout


def test_bad_boundary_marker_shape(tmp_path):
    body = _entry("1", 1, 1) + _entry("2", 2, 1, body="x [Page3-0007] y")
    src = _write(tmp_path, body)
    r = _run(src, "--baseline", str(tmp_path / "none.json"))
    assert r.returncode == 1
    assert "BAD_BOUNDARY_MARKER" in r.stdout
    assert "[Page3-0001]" in r.stdout  # the expected shape is named


def test_boundary_count_drift(tmp_path):
    clean = _entry("1", 1, 1) + _entry("2", 2, 1, body="x [Page2-0001] y")
    src, baseline = _freeze(tmp_path, clean)
    doubled = _write(tmp_path, clean + _entry("9", 2, 2, body="y [Page3-0001] z"),
                     name="doubled.txt")
    r = _run(doubled, "--baseline", baseline)
    assert r.returncode == 1
    assert "BOUNDARY_COUNT_DRIFT" in r.stdout


def test_rev_backrefs_do_not_poison_stream(tmp_path):
    # float-L rev entry anchored BELOW the body end, citing pages backward:
    # the measured corpus shape (all 473 non-monotonic transitions live here).
    body = (_entry("1", 1, 1) + _entry("2", 1, 2) + _entry("3", 1, 3) +
            _entry("14148.004", 1, 2,
                   body="{#akUpAra#} [<ab>vgl.</ab> [Page1-0001]] <ab>Z.</ab>",
                   k1="akUpAra"))
    src = _write(tmp_path, body)
    r = _run(src, "--baseline", str(tmp_path / "none.json"))
    assert r.returncode == 0, r.stdout + r.stderr


def test_rev_count_and_anchor_drift(tmp_path):
    clean = (_entry("1", 1, 1) + _entry("2", 1, 2) +
             _entry("14148.004", 1, 2, body="vgl. [Page1-0001]", k1="ak"))
    src, baseline = _freeze(tmp_path, clean)
    more = _write(tmp_path, clean +
                  _entry("14148.008", 1, 3, body="vgl. [Page1-0001]", k1="akz"),
                  name="more.txt")
    r = _run(more, "--baseline", baseline)
    assert r.returncode == 1
    assert "REV_COUNT_DRIFT" in r.stdout
    assert "REV_ANCHOR_DRIFT" in r.stdout


def test_last_column_drift(tmp_path):
    clean = _entry("1", 1, 1) + _entry("2", 1, 2) + _entry("3", 1, 3)
    src, baseline = _freeze(tmp_path, clean)
    truncated = _write(tmp_path, _entry("1", 1, 1) + _entry("2", 1, 2),
                       name="truncated.txt")
    r = _run(truncated, "--baseline", baseline)
    assert r.returncode == 1
    assert "LAST_COLUMN_DRIFT" in r.stdout


def test_unparseable_header_and_orphan_marker(tmp_path):
    body = ("[Page1-0001]\n"          # marker before any entry
            "<L>9x9<pc>1-0001<k1>broken\n"  # no <k2> -> unparseable
            "<LEND>\n")
    src = _write(tmp_path, body)
    r = _run(src, "--baseline", str(tmp_path / "none.json"))
    assert r.returncode == 1
    assert "UNPARSEABLE_HEADER" in r.stdout
    assert "MARKER_OUTSIDE_ENTRY" in r.stdout


def test_update_baseline_refuses_parse_problems(tmp_path):
    body = "<L>broken<pc>1-0001<k1>no-k2\n<LEND>\n"
    src = _write(tmp_path, body)
    r = _run(src, "--baseline", str(tmp_path / "b.json"), "--update-baseline")
    assert r.returncode != 0
    assert "refusing" in (r.stdout + r.stderr)
    assert not (tmp_path / "b.json").exists()


def test_missing_baseline_note_is_advisory(tmp_path):
    src = _write(tmp_path, _entry("1", 1, 1))
    r = _run(src, "--baseline", str(tmp_path / "none.json"))
    assert r.returncode == 0
    assert "structural checks only" in r.stderr


def test_committed_baseline_shape():
    """The frozen live-corpus baseline keeps its measured shape."""
    data = json.loads(BASELINE.read_text(encoding="utf-8"))
    assert data["volume_inventory"] == [1, 2, 3, 4, 5, 6, 7]
    assert data["first_column_per_volume"] == {
        str(v): 1 for v in range(1, 8)}
    # the ONE measured known gap: vol 5 skips columns 938-940
    assert data["normal_gaps"] == {"5": {"3": 1}}
    # one cross-volume marker per transition, each pointing at (v+1, col 1)
    assert data["boundary_markers"] == {
        "%d>%d" % (v, v + 1): 1 for v in range(1, 7)}
    assert sum(data["rev_entries_per_volume"].values()) == 636
    assert data["corpus"]["bytes"] > 0
    assert len(data["corpus"]["sha256_16"]) == 16


@pytest.mark.skipif(SIBLING is None,
                    reason="no local csl-orig pwg.txt sibling (CI)")
def test_live_sibling_corpus_against_frozen_baseline():
    """The live csl-orig corpus passes the committed frozen baseline."""
    r = run_py(VALIDATOR, [])
    assert r.returncode == 0, r.stdout + r.stderr
    assert "VALID" in r.stdout
    assert "123366 entries" in r.stdout
    assert "sha256:39ba1f78493f2e3b" in r.stdout
