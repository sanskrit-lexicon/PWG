"""Smoke tests — validate_changefile.py (correction-batch pre-flight, V1).

Bughunt 14-12-2026 V1: correction batches had no input gate — wrong line
numbers or mangled pairs surfaced mid-apply inside a correction workdir. The
validator mirrors the updateByLine engine's grammar exactly; these pins hold
it to that contract (report-all-errors, exit 0/1, BOM refusal, target pass).
"""
import pytest
from conftest import FIXTURES, REPO, run_py

VALIDATOR = REPO / "scripts" / "validate_changefile.py"
ENTRIES = FIXTURES / "pwg_entries_fixture.txt"

OLD2 = '<ls>P. 1, 1, 14,</ls> gaṇa {#aTarvaveda#} {%ohne Grund%}'
NEW2 = '<ls>P. 1, 1, 14</ls>, <ls>Sch.</ls>; gaṇa {#aTarvaveda#} {%ohne Grund%}'


def _write(tmp_path, name, body, bom=False):
    p = tmp_path / name
    data = body.encode("utf-8")
    if bom:
        data = b"\xef\xbb\xbf" + data
    p.write_bytes(data)
    return str(p)


def _run(tmp_path, chg_body, target=ENTRIES, bom=False):
    chg = _write(tmp_path, "changes.txt", chg_body, bom=bom)
    args = [chg] + ([str(target)] if target else [])
    return run_py(VALIDATOR, args)


def test_valid_new_pair_against_fixture(tmp_path):
    r = _run(tmp_path, f"2 old {OLD2}\n2 new {NEW2}\n")
    assert r.returncode == 0, r.stdout + r.stderr
    assert "pairs: 1 (new 1, ins 0, del 0)" in r.stdout
    assert "VALID" in r.stdout


def test_ins_and_del_shapes_pass(tmp_path):
    # Engine grammar: every pair OPENS with 'NNNN old <existing text>';
    # ins/del are the SECOND row's code. del's payload text is ignored.
    r = _run(tmp_path, f"2 old {OLD2}\n2 ins appended after line 2\n3 old whatever line three\n3 del \n")
    assert r.returncode == 0, r.stdout + r.stderr
    assert "pairs: 2 (new 0, ins 1, del 1)" in r.stdout


def test_old_text_mismatch_fails(tmp_path):
    r = _run(tmp_path, f"2 old totally different text\n2 new whatever\n")
    assert r.returncode == 1
    assert "does not match the target" in r.stdout


def test_out_of_range_line_fails(tmp_path):
    r = _run(tmp_path, "99999 old something\n99999 new something else\n")
    assert r.returncode == 1
    assert "out of range" in r.stdout


def test_number_mismatch_fails(tmp_path):
    r = _run(tmp_path, f"2 old {OLD2}\n3 new {NEW2}\n")
    assert r.returncode == 1
    assert "does not match its pair opener" in r.stdout


def test_dangling_opener_fails(tmp_path):
    r = _run(tmp_path, f"2 old {OLD2}\n")
    assert r.returncode == 1
    assert "dangling pair opener" in r.stdout


def test_del_without_trailing_space_is_grammar_error(tmp_path):
    # The engine's regex requires the space: '1234 del ' — mirror it.
    r = _run(tmp_path, "2 old x\n2 del\n")
    assert r.returncode == 1
    assert "expected 'NNNN (new|ins|del)" in r.stdout


def test_bom_changefile_fails(tmp_path):
    r = _run(tmp_path, f"2 old {OLD2}\n2 new {NEW2}\n", bom=True)
    assert r.returncode == 1
    assert "BOM" in r.stdout


def test_grammar_only_mode(tmp_path):
    # No target: grammar checks run, target pass skipped.
    r = _run(tmp_path, "7 old anything at all\n7 new replacement\n", target=None)
    assert r.returncode == 0, r.stdout + r.stderr


def test_comments_and_blanks_skipped(tmp_path):
    r = _run(tmp_path, f"; a comment\n\n2 old {OLD2}\n2 new {NEW2}\n; tail comment\n")
    assert r.returncode == 0, r.stdout + r.stderr
