"""Unit pins for the curation overlay's add-row semantics.

Bughunt 14-12-2026 S1 (MG ruled the add-row shape in chat): the overlay used
to be strictly 1:1 text-keyed, so it could not express the row insertions the
W3 commits made to the curated volume files — the chain gate went red on main
(bug 14-12 S1). The overlay now also carries `anchor<TAB>+inserted line` rows
and --derive aligns committed-vs-generated with difflib.
"""
import subprocess
import sys
from pathlib import Path

APPLY = Path(__file__).resolve().parents[1] / "pwg_ls" / "pwgbib" / "digitization" / "apply_curation.py"


def _run(args, expect_ok=True):
    proc = subprocess.run([sys.executable, str(APPLY)] + args,
                          capture_output=True, text=True)
    if expect_ok:
        assert proc.returncode == 0, proc.stderr + proc.stdout
    return proc


def _write(tmp_path, name, lines):
    p = tmp_path / name
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return str(p)


def test_apply_insertion_and_replacement_round_trip(tmp_path):
    # O1 model: the inserted entry carries the anchor's committed seq + 1 and
    # every later passthrough of that volume is renumbered by the engine.
    gen = _write(tmp_path, "gen.txt", ["1.001 alpha", "1.002 beta", "1.003 gamma"])
    com = _write(tmp_path, "com.txt", ["1.001 alpha!", "1.002 beta", "1.003 NEW ROW", "1.004 gamma"])
    cur = str(tmp_path / "curation.tsv")
    _run(["--derive", gen, com, cur])
    rows = [l for l in Path(cur).read_text(encoding="utf-8").splitlines() if l and not l.startswith("#")]
    # difflib may align the tiny fixture either of two valid ways; both must
    # carry at least one '+' insertion row and round-trip byte-exactly.
    assert any(r.split("\t")[1].startswith("+") for r in rows), rows
    out = str(tmp_path / "out.txt")
    _run([gen, cur, out])
    expected = Path(com).read_text(encoding="utf-8").splitlines()
    assert Path(out).read_text(encoding="utf-8").splitlines() == expected


def test_apply_two_insertions_same_anchor_keep_order_and_renumber(tmp_path):
    gen = _write(tmp_path, "gen.txt", ["1.001 a", "1.002 b"])
    com = _write(tmp_path, "com.txt", ["1.001 a", "1.002 first", "1.003 second", "1.004 b"])
    cur = str(tmp_path / "curation.tsv")
    _run(["--derive", gen, com, cur])
    out = str(tmp_path / "out.txt")
    _run([gen, cur, out])
    assert Path(out).read_text(encoding="utf-8").splitlines() == [
        "1.001 a", "1.002 first", "1.003 second", "1.004 b"]


def test_apply_fails_on_anchor_that_stopped_matching(tmp_path):
    gen = _write(tmp_path, "gen.txt", ["1.009 something else", "1.010 also changed"])
    cur = _write(tmp_path, "curation.tsv", ["1.008 old anchor\t+1.009 inserted"])
    proc = _run([gen, cur, str(tmp_path / "out.txt")], expect_ok=False)
    assert "insertion anchors no longer match" in proc.stderr


def test_apply_insertion_id_out_of_step_fails_loudly(tmp_path):
    # O1 drift guard: an insertion payload whose committed id does not equal
    # anchor seq + shift + 1 means the committed numbering broke the model.
    gen = _write(tmp_path, "gen.txt", ["1.001 a", "1.002 b"])
    cur = _write(tmp_path, "curation.tsv", ["1.001 a\t+1.005 bogus numbering"])
    proc = _run([gen, cur, str(tmp_path / "out.txt")], expect_ok=False)
    assert "shift" in proc.stderr and "re-derive" in proc.stderr


def test_apply_renumbers_passthrough_after_insertion(tmp_path):
    gen = _write(tmp_path, "gen.txt", ["1.001 a", "1.002 b"])
    cur = _write(tmp_path, "curation.tsv", ["1.001 a\t+1.002 inserted"])
    out = str(tmp_path / "out.txt")
    _run([gen, cur, out])
    # 'b' is a passthrough: engine shifts its id 1.002 -> 1.003.
    assert Path(out).read_text(encoding="utf-8").splitlines() == ["1.001 a", "1.002 inserted", "1.003 b"]


def test_apply_fails_on_unused_replacement_row(tmp_path):
    gen = _write(tmp_path, "gen.txt", ["a"])
    cur = _write(tmp_path, "curation.tsv", ["gone\trewritten"])
    proc = _run([gen, cur, str(tmp_path / "out.txt")], expect_ok=False)
    assert "overlay rows no longer match" in proc.stderr


def test_derive_refuses_when_committed_loses_generated_lines(tmp_path):
    gen = _write(tmp_path, "gen.txt", ["a", "b", "c"])
    com = _write(tmp_path, "com.txt", ["a", "c"])
    proc = _run(["--derive", gen, com, str(tmp_path / "curation.tsv")], expect_ok=False)
    assert "LOSES" in proc.stderr


def test_derive_refuses_leading_insertion(tmp_path):
    gen = _write(tmp_path, "gen.txt", ["a", "b"])
    com = _write(tmp_path, "com.txt", ["lead", "a", "b"])
    proc = _run(["--derive", gen, com, str(tmp_path / "curation.tsv")], expect_ok=False)
    assert "leading insertion" in proc.stderr


def test_reader_still_rejects_duplicate_1to1_keys(tmp_path):
    cur = _write(tmp_path, "curation.tsv", ["a\tone", "a\ttwo"])
    gen = _write(tmp_path, "gen.txt", ["a"])
    proc = _run([gen, cur, str(tmp_path / "out.txt")], expect_ok=False)
    assert "duplicate source line" in proc.stderr
