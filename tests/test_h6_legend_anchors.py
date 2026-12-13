"""H6 legend re-anchor gate (H8899).

The committed prefaces/legend_anchors.json must stay byte-current with the
committed prefaces — any preface edit that moves a matched line trips the
gate until re-anchoring. Also pins the resolution semantics (first-match,
variant order) on a tiny fixture.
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
