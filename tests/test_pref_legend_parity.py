"""Invariant locks for the abbreviation inventories (W7 of the abbreviation roadmap).

The abbreviation apparatus exists in three independent transcriptions:

- ``prefaces/pwgpref*.md`` - front-matter OCR/transcription (the source),
- ``pwg_legend.json`` - the csl-guides legend store emitted from those pages,
- ``pwg_ls/pwgbib/digitization/pwgbib14_roman.txt`` - the matching bibliography.

They use different orthographies (old PWG transliteration vs IAST), so this
module does NOT assert semantic equality - the csl-guides crosscheck owns the
normalization. What it locks is that no inventory can change silently:

- the pref keys and the bibliography codes are compared against
  ``tests/fixtures/pref_abbr_parity_baseline.json``; any addition or removal
  fails until the baseline is reviewed and regenerated with
  ``python3 tests/test_pref_legend_parity.py --update``;
- when the legend store is discoverable locally (``PWG_LEGEND`` env var, or a
  sibling csl-guides clone), every legend row must still point at a pref file
  that exists. Key resolution is deliberately not asserted: Uprava GTD row
  ``ZAD`` tracks re-emitting ``pwg_legend.json`` (its key ``Yaj. V.`` has no
  pref line today), and that bookkeeping lives in csl-guides.

The legend is deliberately not part of the committed baseline: it lives in
another repository, and changes there must not turn PWG's CI red.
"""
import json
import re
import sys
from pathlib import Path

import pytest

from conftest import REPO, load_module

PREFACES = REPO / "prefaces"
BIB = REPO / "pwg_ls" / "pwgbib" / "digitization" / "pwgbib14_roman.txt"
BASELINE = REPO / "tests" / "fixtures" / "pref_abbr_parity_baseline.json"

# Bolded inventory rows: ``**KEY** = expansion.`` (pwgpref07-11,16)
BOLD_RE = re.compile(r"^\*\*(?P<key>.+?)\*\*\s*=\s")
# Plain inventory rows: ``KEY. = expansion.`` (pwgpref19). Requiring the key to
# end with a period keeps correction prose (``« 397, Art. **x** lies: = ...``)
# out of the inventory.
PLAIN_RE = re.compile(r"^(?P<key>[^#*_\s].{1,80}?\.)\s=\s")
BIB_RE = re.compile(r'<HI code="(?P<code>[^"]+)"')


def pref_abbr_keys():
    """Every abbreviation key transcribed in the front-matter pages."""
    keys = set()
    for page in sorted(PREFACES.glob("pwgpref??.md")):
        for line in page.read_text(encoding="utf-8").splitlines():
            m = BOLD_RE.match(line) or PLAIN_RE.match(line)
            if m:
                keys.add(m.group("key").strip())
    return sorted(keys)


def bib_codes():
    """Every code in the matching bibliography (Malten's romanized list)."""
    return sorted({m.group("code") for m in BIB_RE.finditer(BIB.read_text(encoding="utf-8"))})


def _baseline():
    return json.loads(BASELINE.read_text(encoding="utf-8"))


def _drift_message(name, recorded, current):
    added = sorted(set(current) - set(recorded))
    removed = sorted(set(recorded) - set(current))
    lines = [f"{name} drifted from the committed baseline:"]
    if added:
        lines.append(f"  added ({len(added)}): {added[:20]}")
    if removed:
        lines.append(f"  removed ({len(removed)}): {removed[:20]}")
    lines.append(
        "Review the inventory change, then regenerate with "
        "`python3 tests/test_pref_legend_parity.py --update`."
    )
    return "\n".join(lines)


def test_pref_abbr_inventory_unchanged():
    recorded = _baseline()["pref_keys"]
    assert pref_abbr_keys() == recorded, _drift_message("pref_keys", recorded, pref_abbr_keys())


def test_bibliography_codes_unchanged():
    recorded = _baseline()["bib_codes"]
    assert bib_codes() == recorded, _drift_message("bib_codes", recorded, bib_codes())


def test_legend_rows_point_at_existing_prefaces():
    """Every legend row's recorded source file still exists in prefaces/."""
    scl = load_module("spot_check_legend", "prefaces/spot_check_legend.py")
    legend = Path(scl.DEFAULT_LEGEND)
    if not legend.exists():
        pytest.skip("pwg_legend.json not discoverable (set PWG_LEGEND or clone csl-guides)")
    rows = json.loads(legend.read_text(encoding="utf-8"))["rows"]
    referenced = {scl.first_source(row).partition(":")[0] for row in rows}
    missing = sorted(name for name in referenced if not (PREFACES / name).exists())
    assert not missing, f"legend rows point at missing pref files: {missing}"


if __name__ == "__main__":
    if "--update" not in sys.argv:
        raise SystemExit("usage: python3 tests/test_pref_legend_parity.py --update")
    payload = {
        "_note": (
            "Drift lock for W7 (docs/ROADMAP_abbreviations_2026-12-09.md): pref "
            "abbreviation keys from prefaces/pwgpref*.md and codes from "
            "pwgbib14_roman.txt. Regenerate only after reviewing the change: "
            "python3 tests/test_pref_legend_parity.py --update"
        ),
        "pref_keys": pref_abbr_keys(),
        "bib_codes": bib_codes(),
    }
    BASELINE.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {BASELINE} ({len(payload['pref_keys'])} pref keys, "
          f"{len(payload['bib_codes'])} bib codes)")
