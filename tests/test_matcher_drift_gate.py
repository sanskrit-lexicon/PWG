"""Matcher-code drift gate (bughunt 14-12-2026 V2).

test_abbrv_pipeline pins the frozen matcher split as counts (5,147 matched /
328,833 instances vs 4,174 missed records / 15,396 instances), but counts
cannot see a substitution: one NEW unknown <ls> code entering the missed
set while a known one leaves keeps both totals green. This gate freezes
the IDENTITY of the unknown set — the clean refs from the committed
``sortedcrefs.txt`` that abbrv4.match() cannot place in pwgbib14_roman.txt
with no authority loaded — against
``tests/fixtures/matcher_drift_baseline.json`` (generated 15-12-2026:
4,174 unknown codes, the same records the frozen split counts).

A code NOT in the baseline -> CI red (new unknown code: match it via the
bibliography or an alias, or accept it into the baseline after review).
A baseline code that disappears -> CI red (it now matches, or left the
crefs: retire its row). Regenerate after review with:

    python3 tests/test_matcher_drift_gate.py --update
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from conftest import REPO, load_module

ABBRVWORK = REPO / "pwg_ls" / "pwg_dhaval" / "abbrvwork"
OUTPUT = ABBRVWORK / "abbrvoutput"
BIB = REPO / "pwg_ls" / "pwgbib" / "digitization" / "pwgbib14_roman.txt"
BASELINE = REPO / "tests" / "fixtures" / "matcher_drift_baseline.json"


def unknown_code_set():
    """Sorted clean refs the default (no-authority) abbrv4 run cannot match."""
    a4 = load_module("abbrv4", "pwg_ls/pwg_dhaval/abbrvwork/abbrv4.py")
    a4.Bibrec.d.clear()
    a4.AUTH_INDEX.clear()
    crefs = [
        line.split("@")
        for line in (OUTPUT / "sortedcrefs.txt").read_text(encoding="utf-8").splitlines()
    ]
    bibrecs = a4.init_bibrecs(str(BIB))
    recs = a4.match(crefs, bibrecs)
    return sorted({r.a for r in recs if r.bibrec is None})


def drift(recorded, current):
    """(added, removed): codes in current-but-not-recorded and the reverse."""
    recorded_set, current_set = set(recorded), set(current)
    return sorted(current_set - recorded_set), sorted(recorded_set - current_set)


def test_unknown_codes_unchanged():
    assert BASELINE.exists(), (
        f"missing {BASELINE.name}; generate with "
        "`python3 tests/test_matcher_drift_gate.py --update`")
    recorded = json.loads(BASELINE.read_text(encoding="utf-8"))["unknown_codes"]
    current = unknown_code_set()
    added, removed = drift(recorded, current)
    assert not added and not removed, (
        "unknown-code set drifted from the committed baseline.\n"
        f"new unknown codes ({len(added)}): {added[:20]}\n"
        f"no longer unknown ({len(removed)}): {removed[:20]}\n"
        "Review the change (match the code via bibliography/alias, or "
        "retire/accept rows), then regenerate with "
        "`python3 tests/test_matcher_drift_gate.py --update`.")


def test_drift_helper_flags_added_and_removed():
    added, removed = drift(["A.", "B.", "C."], ["B.", "C.", "D."])
    assert added == ["D."]
    assert removed == ["A."]
    assert drift(["A."], ["A."]) == ([], [])


if __name__ == "__main__":
    if "--update" not in sys.argv:
        raise SystemExit(
            "usage: python3 tests/test_matcher_drift_gate.py --update")
    codes = unknown_code_set()
    payload = {
        "_note": (
            "Drift lock for V2 (BUGHUNT-FINDINGS-PWG-14.12.2026.md): the "
            "clean refs in abbrvoutput/sortedcrefs.txt that abbrv4.match() "
            "cannot place in pwgbib14_roman.txt (no authority loaded). "
            "Regenerate only after reviewing the change: "
            "python3 tests/test_matcher_drift_gate.py --update"
        ),
        "unknown_codes": codes,
    }
    BASELINE.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8")
    print(f"wrote {BASELINE} ({len(codes)} unknown codes)")
