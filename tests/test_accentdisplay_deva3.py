"""Smoke tests — misc/accentdisplay example2 (accent-order test-bench).

Covers the claim the test-bench exists to demonstrate: `slp1_deva3.xml` is
`slp1_deva2.xml` plus one behaviour — when accent(s) precede anusvara, visarga
or candrabindu, the mark code points come first and the tone marks after.

Every assertion has a control: the "deva3 reorders" tests fail if deva2 and
deva3 ever become the same transcoding, and the control-row tests fail if
deva3 starts touching rows it has no business touching.
"""
import unicodedata

from conftest import REPO, load_module, run_py

ACC_DIR = REPO / "misc" / "accentdisplay"
ex2 = load_module("example2", "misc/accentdisplay/example2.py")

ACCENT = {0x0951, 0x0952, 0x1CE0, 0xA8EB}
MARK = {0x0900, 0x0901, 0x0902, 0x0903}


def cps(s):
    return [ord(c) for c in s]


def test_deva3_reorders_every_measured_class():
    """One representative per measured (accent run, mark run) class."""
    expected = {
        # accent run + trailing mark -> mark code points first
        "^H": [0x0903, 0x0951],
        "\\H": [0x0903, 0x0952],
        "/H": [0x0903, 0xA8EB],
        "^M": [0x0902, 0x0951],
        "\\M": [0x0902, 0x0952],
        "/M": [0x0902, 0xA8EB],
        "^~": [0x0901, 0x0951],
        "\\~": [0x0901, 0x0952],
        "^\\H": [0x0903, 0x0951, 0x0952],
        "^\\M": [0x0902, 0x0951, 0x0952],
        "/~H": [0x0901, 0x0903, 0xA8EB],
    }
    for slp1, want in expected.items():
        d3 = ex2.transcode(slp1)[1]
        assert cps(d3) == want, "%r -> %s, want %s" % (slp1, cps(d3), want)


def test_deva2_is_order_preserving_control():
    """Negative control: deva2 must emit the accent FIRST, or the pair is moot."""
    for slp1, accent, mark in (("^H", 0x0951, 0x0903),
                               ("\\M", 0x0952, 0x0902),
                               ("/M", 0xA8EB, 0x0902)):
        d2 = ex2.transcode(slp1)[0]
        assert cps(d2) == [accent, mark], slp1
        assert ex2.order_violations(d2), "deva2 should violate the order rule"


def test_marks_move_but_nothing_is_lost():
    """deva3 is a pure permutation of deva2 — same code points, new order."""
    for slp1 in ex2.read_rows(str(ACC_DIR / "example2.txt")):
        d2, d3 = ex2.transcode(slp1)
        assert sorted(d2) == sorted(d3), slp1
        assert not ex2.order_violations(d3), slp1


def test_accent_pairs_keep_their_slp1_order():
    """Documented, not "fixed": svarita (ccc 230) precedes anudatta (ccc 220).

    SLP1 order is kept inside a run, exactly as slp1_deva1.xml's `^\\H` entry
    did, so NFC would reorder these two marks. The readme's rule covers the
    post-vocalic marks only; canonical ordering of accent pairs is an open
    question recorded in cases_issue5.md, not a silent change here.
    """
    d3 = ex2.transcode("sva1^\\H")[1]
    assert cps(d3)[-3:] == [0x0903, 0x0951, 0x0952]
    assert unicodedata.normalize("NFC", d3) != d3


def test_control_rows_are_untouched():
    """Rows with no accent-before-mark must render identically in both."""
    controls = ["da\\rta", "saMskftam", "rAma",
                "agnimIle purohitaM yajYasya devamftvijam"]
    for slp1 in controls:
        d2, d3 = ex2.transcode(slp1)
        assert d2 == d3, slp1


def test_self_check_is_green_on_committed_rows():
    rows = ex2.read_rows(str(ACC_DIR / "example2.txt"))
    failures, stats = ex2.self_check(rows)
    assert failures == []
    assert stats["rows"] == len(rows) >= 25
    assert stats["reordered"] >= 21
    # the exhibit is not vacuous: deva2 really does misorder rows
    assert stats["deva2_violating"] >= 21


def test_self_check_catches_a_bad_transcoding(monkeypatch):
    """The checker is not a rubber stamp: break deva3 and it must fail."""
    real_transcode = ex2.transcode

    def broken(slp1):
        d2, _ = real_transcode(slp1)
        return d2, d2  # deva3 == deva2: no reordering at all
    monkeypatch.setattr(ex2, "transcode", broken)
    failures, _ = ex2.self_check(["sva1^\\H"])
    assert failures and "deva3 still has accent before mark" in failures[0]


def test_committed_html_is_byte_identical_to_regeneration(tmp_path):
    out = tmp_path / "example2.html"
    r = run_py(ACC_DIR / "example2.py", [ACC_DIR / "example2.txt", out])
    assert r.returncode == 0, r.stdout + r.stderr
    assert out.read_bytes() == (ACC_DIR / "example2.html").read_bytes()


def test_committed_deva3_xml_is_byte_identical_to_generation(tmp_path):
    out = tmp_path / "slp1_deva3.xml"
    r = run_py(ACC_DIR / "make_deva3.py", ["--out", out])
    assert r.returncode == 0, r.stdout + r.stderr
    assert out.read_bytes() == (ACC_DIR / "slp1_deva3.xml").read_bytes()


def test_deva3_is_deva2_plus_generated_edges():
    """No silent divergence: deva3 keeps every deva2 entry and adds 11 edges."""
    import xml.etree.ElementTree as ET

    def entries(name):
        root = ET.parse(ACC_DIR / name).getroot()
        return ["%s|%s|%s" % (e.findtext("in"), e.findtext("out"), e.findtext("next"))
                for e in root if e.tag == "e"]

    d2 = entries("slp1_deva2.xml")
    d3 = entries("slp1_deva3.xml")
    assert d3[:len(d2)] == d2
    assert len(d3) - len(d2) == 11


def test_generator_guard_rejects_an_unmeasured_class(tmp_path):
    """A corpus combination outside the generated set must turn --check red."""
    corpus = tmp_path / "pwg.txt"
    corpus.write_text("<h>1</h> {#x^^^H#}\n", encoding="utf-8")
    r = run_py(ACC_DIR / "make_deva3.py", ["--check", corpus])
    assert r.returncode == 1
    assert "not encoded in slp1_deva3.xml" in r.stdout
