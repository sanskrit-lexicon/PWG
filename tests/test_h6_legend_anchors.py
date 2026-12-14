"""H6 legend re-anchor gate (H8899).

The committed prefaces/legend_anchors.json must stay byte-current with the
committed prefaces — any preface edit that moves a matched line trips the
gate until re-anchoring. Also pins the resolution semantics (headword
locus over substring mention, variant order, `mention` fallback) on
tiny fixtures.
"""
import importlib.util
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
TOOL = REPO / "prefaces" / "reanchor_legend.py"

spec = importlib.util.spec_from_file_location("reanchor_legend", TOOL)
rl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rl)


def test_locate_first_match_and_variants():
    lines = ["intro", "GAṆ. = GAṆAPATI.", "tail"]
    assert rl.locate(lines, "GAṆ.") == (2, "exact")
    # documented variant (' oder ' split) still resolves as variant
    lines2 = ["x", "PRABODH. = PRABODHACANDRODAYA."]
    assert rl.locate(lines2, "PRAB. oder PRABODH.") == (2, "variant")
    # documented transliteration variant: Yaj. V. -> printed Jaǵ. V.
    lines3 = ["x", "**Jaǵ. V.** = Jaǵurveda."]
    assert rl.locate(lines3, "Yaj. V.") == (2, "variant")
    assert rl.locate(lines2, "NOSUCHKEY") == (None, None)


def test_locate_prefers_headword_over_earlier_mention():
    """Substring mentions inside other entries are not the entry locus.

    Regression (14-12-2026): first-substring-hit anchored 7 keys at
    cross-reference lines (e.g. `Gild. Bibl.` at the Çâk. entry that
    merely cites it). The headword line must win wherever it occurs.
    """
    lines = [
        "**Çâk.** = Çikuntala, in der Ausgabe von Böhtlingk (Gild. Bibl. 191).",
        "intro",
        "**Gild. Bibl.** = Bibliothecae sanskritae.",
    ]
    assert rl.locate(lines, "Gild. Bibl.") == (3, "exact")
    # plain (pwgpref19-style) headword at line start
    lines2 = ["see DAŚABH. 12 in text", "DAŚABH. = daśabhūmi."]
    assert rl.locate(lines2, "DAŚABH.") == (2, "exact")


def test_locate_starred_headword_and_mention_fallback():
    # starred entries print `**\*KEY** =`; the legend key is `\KEY`
    lines = ["x", "**\\*Mit.** = Mitâksharâ."]
    assert rl.locate(lines, "\\Mit.") == (2, "exact")
    # no headword anywhere: substring hit is labelled `mention`, not a locus
    lines2 = ["a passing mention of GAṆ. here"]
    assert rl.locate(lines2, "GAṆ.") == (1, "mention")
    assert rl.locate(lines2, "NOSUCHKEY") == (None, None)


def test_spot_check_locate_sync_and_recorded_line():
    """spot_check_legend shares the headword semantics (keep-in-sync lock)."""
    scl_spec = importlib.util.spec_from_file_location(
        "spot_check_legend", REPO / "prefaces" / "spot_check_legend.py")
    scl = importlib.util.module_from_spec(scl_spec)
    scl_spec.loader.exec_module(scl)
    lines = ["mention of Gild. Bibl. 191", "**Gild. Bibl.** = Bibliothecae."]
    assert scl.locate(lines, "Gild. Bibl.") == rl.locate(lines, "Gild. Bibl.")[0]
    assert scl.locate_substring(lines, "Gild. Bibl.") == 1
    # multi-source rows (`;`-joined) record the anchor of the first file
    assert scl.recorded_line("pwgpref10.md:47;pwgpref16.md:53") == 47
    assert scl.recorded_line("pwgpref09.md:11") == 11
    assert scl.recorded_line("pwgpref09.md:") is None


def test_derive_counts_on_tiny_legend(tmp_path):
    (tmp_path / "pwgpref00.md").write_text(
        "a\nĀŚV. ŚR. = test entry.\nc\n", encoding="utf-8")
    legend = {"rows": [
        {"key": "ĀŚV. ŚR.", "sources": "pwgpref00.md:2"},
        {"key": "NOSUCH", "sources": "pwgpref00.md:1"},
    ]}
    lp = tmp_path / "legend.json"
    lp.write_text(__import__("json").dumps(legend), encoding="utf-8")
    out = rl.derive(str(lp), prefdir=str(tmp_path))
    assert out["anchored"] == 1 and out["keys_total"] == 2
    assert out["anchors"]["ĀŚV. ŚR."] == {"file": "pwgpref00.md", "line": 2, "match": "exact"}
    assert out["unresolvable"][0]["key"] == "NOSUCH"
    assert out["unresolvable"][0]["reason"] == "missing_key"


def test_gate_check_passes_on_committed_state():
    """--check must pass on the committed legend_anchors.json + prefaces."""
    r = subprocess.run([sys.executable, str(TOOL), "--check"],
                       capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stdout + r.stderr
    # full enforcement where the legend lives; SKIP where it does not (CI)
    assert ("GATE OK" in r.stdout) or ("GATE SKIP" in r.stdout)
