"""Transcoder non-involution baseline (bughunt 14-12-2026 V7).

roman -> as -> roman is not involutive in general: the ``sh`` digraph of
Latin words (``English``) round-trips to ``ṣ``. Measured 14-12-2026 on the
committed bibliography: all 438 ``pwgbib14`` codes are fixed points; 5 of
879 titles across pwgbib{14,1,23,4} are not — one class, all ``sh`` ->
``ṣ`` artifacts. This gate freezes that non-fixed set: a map edit that
changes the asymmetry in either direction (new non-fixed strings, or a
baseline string becoming fixed) fails CI until reviewed, instead of
surfacing as silent output drift in the digitization chain.

Regenerate after review with:
``python3 tests/test_transcoder_involution.py --update``
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from conftest import REPO, load_module

DIG = REPO / "pwg_ls" / "pwgbib" / "digitization"
BASELINE = REPO / "tests" / "fixtures" / "transcoder_noninvolution_baseline.json"
ROMAN_FILES = ("pwgbib14_roman.txt", "pwgbib1_roman.txt",
               "pwgbib23_roman.txt", "pwgbib4_roman.txt")


def _transcoder():
    tr = load_module("transcoder", "pwg_ls/pwgbib/digitization/transcoder.py")
    tr.transcoder_set_dir(str(DIG))
    return tr


def _roundtrip(tr, text):
    as_form = tr.transcoder_processString(text, "roman", "as")
    return tr.transcoder_processString(as_form, "as", "roman")


def nonfixed_set():
    """file|kind|text for every committed string that is not a fixed point
    of roman -> as -> roman: pwgbib14 codes + titles of all roman volumes."""
    tr = _transcoder()
    rows = []
    for fname in ROMAN_FILES:
        text = (DIG / fname).read_text(encoding="utf-8")
        samples = [("title", line.split(" = ", 1)[1])
                   for line in text.splitlines() if " = " in line]
        if fname == "pwgbib14_roman.txt":
            samples += [("code", c) for c in
                        sorted(set(re.findall(r'<HI code="([^"]+)"', text)))]
        for kind, sample in samples:
            if _roundtrip(tr, sample) != sample:
                rows.append({"file": fname, "kind": kind, "text": sample})
    return sorted(rows, key=lambda r: (r["file"], r["kind"], r["text"]))


def test_transcoder_noninvolution_baseline_frozen():
    assert BASELINE.exists(), (
        f"missing {BASELINE.name}; generate with "
        "`python3 tests/test_transcoder_involution.py --update`")
    baseline = json.loads(BASELINE.read_text(encoding="utf-8"))
    current = nonfixed_set()
    assert current == baseline, (
        "transcoder asymmetry drifted.\n"
        f"new non-fixed: {[r for r in current if r not in baseline][:5]}\n"
        f"now fixed (retire rows): {[r for r in baseline if r not in current][:5]}\n"
        "Regenerate after review with "
        "`python3 tests/test_transcoder_involution.py --update`.")


if __name__ == "__main__":
    if "--update" not in sys.argv:
        raise SystemExit(
            "usage: python3 tests/test_transcoder_involution.py --update")
    BASELINE.write_text(
        json.dumps(nonfixed_set(), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8")
    rows = json.loads(BASELINE.read_text(encoding="utf-8"))
    print(f"wrote {BASELINE} ({len(rows)} non-fixed strings)")
