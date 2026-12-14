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
    gen = _write(tmp_path, "gen.txt", ["1.001 alpha", "1.002 beta", "1.003 gamma"])
    com = _write(tmp_path, "com.txt", ["1.001 alpha!", "1.002 beta", "1.002+ NEW ROW", "1.003 gamma"])
    cur = str(tmp_path / "curation.tsv")
    _run(["--derive", gen, com, cur])
    out = str(tmp_path / "out.txt")
    _run([gen, cur, out])
    expected = Path(com).read_text(encoding="utf-8").splitlines()
    assert Path(out).read_text(encoding="utf-8").splitlines() == expected


def test_apply_two_insertions_same_anchor_keep_order(tmp_path):
    gen = _write(tmp_path, "gen.txt", ["a", "b"])
    com = _write(tmp_path, "com.txt", ["a", "first", "second", "b"])
    cur = str(tmp_path / "curation.tsv")
    _run(["--derive", gen, com, cur])
    out = str(tmp_path / "out.txt")
    _run([gen, cur, out])
    assert Path(out).read_text(encoding="utf-8").splitlines() == ["a", "first", "second", "b"]


def test_apply_fails_on_anchor_that_stopped_matching(tmp_path):
    gen = _write(tmp_path, "gen.txt", ["something else", "also changed"])
    cur = _write(tmp_path, "curation.tsv", ["a\t+inserted"])
    proc = _run([gen, cur, str(tmp_path / "out.txt")], expect_ok=False)
    assert "insertion anchors no longer match" in proc.stderr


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
