"""Abbreviation chain acceptance tests (W1 of docs/ROADMAP_abbreviations_2026-12-09.md).

The committed ``abbrvoutput/`` files are the frozen record of the 2016-17
pipeline. Any change to the matching logic must reproduce them exactly or
move the recorded split visibly.
"""
from conftest import REPO, load_module, run_py

ABBRVWORK = REPO / "pwg_ls" / "pwg_dhaval" / "abbrvwork"
OUTPUT = ABBRVWORK / "abbrvoutput"
BIB = REPO / "pwg_ls" / "pwgbib" / "digitization" / "pwgbib14_roman.txt"


def load(name):
    return load_module(name, f"pwg_ls/pwg_dhaval/abbrvwork/{name}.py")


def test_clean_properref_strips_numbers_and_parentheses():
    cp = load("clean_proper")
    assert cp.clean_one_properref("RV. 1, 2, 3", "k", "1") == "RV."
    assert cp.clean_one_properref("P. 1,2", "k", "1") == "P."
    assert cp.clean_one_properref("WILSON (ed. Calc.)", "k", "1") == "WILSON"


def test_abbrv1_segregation():
    a1 = load("abbrv1")
    improper, proper = a1.segregatepurenumbers([
        ("RV.", "k", "1"), ("an. x", "k", "2"), ("abc", "k", "3"),
        ("II. x", "k", "4"), ("X y", "k", "5"),
    ])
    assert [x[0] for x in proper] == ["RV.", "an. x"]
    assert [x[0] for x in improper] == ["abc", "II. x", "X y"]


def test_abbrv2_dedupes_by_clean_form():
    a2 = load("abbrv2")
    recs = a2.removenumbers([("RV. 1", "a", "1"), ("RV. 2", "b", "2")])
    assert len(recs) == 1
    assert recs[0][0] == "RV."


def test_abbrv3_counts_occurrences(tmp_path):
    src = tmp_path / "properrefs.txt"
    src.write_text("RV. 1@A10C2V@1\nRV. 2@A10C2V@2\nMBH.@M B@3\n", encoding="utf-8")
    dst = tmp_path / "sortedcrefs.txt"
    # 14-12-2026 drain (bughunt O6): abbrv3 resolves its transcoder + xml
    # from its own script dir, so any CWD works — pinned from REPO root.
    r = run_py(ABBRVWORK / "abbrv3.py", [src, dst], cwd=REPO)
    assert r.returncode == 0, r.stderr
    rows = [line.split("@") for line in dst.read_text(encoding="utf-8").splitlines()]
    counts = {row[1]: row[2] for row in rows}
    assert counts["RV."] == "2"
    assert counts["MBH"] == "1"


def test_abbrv3_c2_mapping_is_the_intentional_as_roman1_divergence(tmp_path):
    """Bughunt 14-12 O6 reconsidered: as_roman1.xml (abbrv3) vs as_roman.xml
    (digitization) diverge INTENTIONALLY — C2 -> Ś here, ç -> ś there.
    Single-sourcing the maps would silently change one chain's output."""
    src = tmp_path / "properrefs.txt"
    src.write_text("C2.@k@1\n", encoding="utf-8")
    dst = tmp_path / "sortedcrefs.txt"
    r = run_py(ABBRVWORK / "abbrv3.py", [src, dst], cwd=REPO)
    assert r.returncode == 0, r.stderr
    row = dst.read_text(encoding="utf-8").splitlines()[0].split("@")
    assert row[0] == "Ś"  # transcoded form; row[1] is the untouched C2


def test_abbrv0_scrapes_ls():
    import pytest

    pytest.importorskip("lxml")
    a0 = load("abbrv0")
    from lxml import etree

    # Mirrors the xpath abbrv0 assumes: /pwg/H1/body/ls, with h/ and tail/
    # hanging off H1 (the grandparent of <ls>).
    root = etree.fromstring(
        '<pwg><H1><h><key1>k1</key1><key2>k2</key2></h>'
        '<body><ls>RV. 1</ls><ls><is n="Vārttika">Vārtt.</is> 10</ls></body>'
        '<tail><L>123</L></tail></H1></pwg>'
    )
    entries = etree.ElementTree(root)
    # nested <is> text must survive: abbrv0 reads itertext(), not elt.text
    assert a0.scrapeabbrv("ls", entries, "pwg") == [
        ("RV. 1", "k1", "123"), ("Vārtt. 10", "k1", "123")]


def test_abbrv4_frozen_match_split():
    a4 = load("abbrv4")
    a4.Bibrec.d.clear()
    a4.AUTH_INDEX.clear()
    crefs = [
        line.split("@")
        for line in (OUTPUT / "sortedcrefs.txt").read_text(encoding="utf-8").splitlines()
    ]
    bibrecs = a4.init_bibrecs(str(BIB))
    recs = a4.match(crefs, bibrecs)
    matched = [r for r in recs if r.bibrec is not None]
    missed = [r for r in recs if r.bibrec is None]
    # 12-12-2026: three print-evidenced aliases (PANKAT->PAÑCAT.,
    # GANARATNAM->GAṆAR., CHAND. UP->CHĀND. UP.) moved 3 records / 3 instances
    # from missed to matched: (5076,313405)/(4245,30824) -> below.
    # 13-12-2026 (H8894): W3 bibliography additions — 13 works (Verz. d. Oxf.
    # H., SARVADARŚANAS., KĀM. NĪTIS., PAÑCAR., UṆĀDIS., UJJVAL + combined-form
    # alias, WASSILYEW, WEBER RĀMAT. UP., WILSON Sel. Works, CARAKA, HEM.
    # YOGAŚ., TAITT. UP., KĀVYĀD.) through the concat sources + concat_roman.py:
    # (5079,313408)/(4242,30821) -> below; 15,301 unmatched instances converted,
    # 0 regressions.
    # 13-12-2026 (ZCU leg 2): TARKAS. + SAṂKṢIPTAS. print rows (concat source)
    # + three TARKAS. fuller-spelling aliases: +3 records / +124 census
    # instances matched (114 TARKAS. + 9 TARKASAM̃GR. + 1 TARKASAM̃GRAHA),
    # 0 regressions.
    assert (len(matched), sum(int(r.c) for r in matched)) == (5147, 328833)
    assert (len(missed), sum(int(r.c) for r in missed)) == (4174, 15396)



def test_abbrv4_longest_prefix_fallback():
    """A ref that opens with a full bib code matches that code, longest first."""
    a4 = load("abbrv4")
    a4.Bibrec.d.clear()
    bibrecs = a4.init_bibrecs(str(BIB))
    m = a4.Match(("AIT. BR. a. a. O.", "AIT. BR. a. a. O.", "1"))
    m.match_one(bibrecs)
    assert m.type == "~P"
    assert m.bibrec.code == "AIT. BR."
    # longest prefix wins over a shorter code that is also a prefix
    m = a4.Match(("AV. PARIŚ. in Ind. St.", "AV. PARIC2. in Ind. St.", "1"))
    m.match_one(bibrecs)
    assert m.bibrec.code == "AV. PARIŚ."


def test_abbrv4_aliases_and_normalization():
    a4 = load("abbrv4")
    exact, prefix = a4.aliases()
    assert exact["Z."] == "Z. d. d. m. G."
    assert exact["WILSON"] == "WILS."
    assert ("HIOUEN", "HIOUEN-THSANG") in prefix
    assert ("MUIR, ST", "MUIR, Sanskr. Texts") in prefix
    assert a4.normalize_abbrv("ĀŚV.  ŚR") == "āśv.śr"


def test_abbrv4_authority_fallback(tmp_path):
    a4 = load("abbrv4")
    a4.Bibrec.d.clear()
    bib = tmp_path / "bib.txt"
    bib.write_text('1.000 [Volume 1]\n1.001 <HI code="RV.">RV. = RGVEDA.\n', encoding="utf-8")
    bibrecs = a4.init_bibrecs(str(bib))
    auth = tmp_path / "auth.txt"
    auth.write_text('c.001\tFOO.\tFoo.\tFOO. = Foo work.\n', encoding="utf-8")
    a4.load_authority(str(auth))
    try:
        m = a4.Match(("FOO.", "x", "2"))
        m.match_one(bibrecs)
        assert m.type == "=A"
        assert m.authrec.code == "FOO."
        # a print-bibliography match always wins over the authority
        m2 = a4.Match(("RV.", "x", "1"))
        m2.match_one(bibrecs)
        assert m2.type == "="
        assert m2.authrec is None
    finally:
        a4.AUTH_INDEX.clear()


def test_abbrv4_authority_verified_mode(tmp_path):
    a4 = load("abbrv4")
    a4.Bibrec.d.clear()
    bib = tmp_path / "bib.txt"
    bib.write_text('1.000 [Volume 1]\n1.001 <HI code="RV.">RV. = RGVEDA.\n', encoding="utf-8")
    bibrecs = a4.init_bibrecs(str(bib))
    auth = tmp_path / "auth.txt"
    auth.write_text(
        'c.001\tREAL.\tReal.\tREAL. = A real work.\n'
        'c.002\tNONE.\tNone.\tNONE. = ? [Cologne Addition]\n'
        'c.003\tNOTE.\tNote.\tNOTE. = (A different Number of previous reference) ? [Cologne Addition]\n'
        'c.004\tTENT.\tTent.\tTENT. = Maybe this work ? [Cologne Addition]\n',
        encoding="utf-8")
    assert a4.authority_class('X = ?') == "none"
    assert a4.authority_class('X = (a note) ?') == "none"
    assert a4.authority_class('X = Maybe ?') == "tentative"
    assert a4.authority_class('X = A work.') == "real"
    a4.load_authority(str(auth), verified_only=True)
    try:
        assert sorted(r.code for r in a4.AUTH_INDEX.values()) == ["REAL."]
        m = a4.Match(("NONE.", "x", "1"))
        m.match_one(bibrecs)
        assert m.authrec is None
    finally:
        a4.AUTH_INDEX.clear()


def test_abbrv7_unused_classification():
    """W3 triage classes: evidence measure only, no fuzzy acceptance."""
    a7 = load("abbrv7_unused_triage")
    refs = ["v. l.", "v. l., schol.", "x schol. y", "other"]
    # lowercase codes can never pass abbrv1's capital-letter rule
    assert a7.classify("v. l.", refs)[0] == "meta-lowercase"
    # ... except the hardcoded 'an.' exception
    assert a7.classify("an.", ["an. x"])[0] == "eligible-unmatched"
    assert a7.classify("Schol.", refs)[0] == "embedded"
    assert a7.classify("VOP.", refs)[0] == "no-evidence"
    # exact and prefix counts are reported, not just the class
    cls, exact, prefix, contained = a7.classify("v. l.", refs)
    assert (exact, prefix, contained) == (1, 2, 2)


def test_abbrv_alias_targets_exist_in_bibliography():
    """Every alias target must be a real bib code (prefix targets sys.exit otherwise)."""
    a4 = load("abbrv4")
    assert a4.init_bibrecs(str(BIB))
    exact, prefix = a4.aliases()
    targets = list(exact.values()) + [target for _, target in prefix]
    missing = sorted({t for t in targets if t not in a4.Bibrec.d})
    assert not missing, f"alias targets missing from pwgbib14_roman.txt: {missing}"


def test_abbrv8_census_scans_ls_sites(tmp_path):
    """The W4 census finds only <ls> bodies naming a campaign source."""
    a8 = load("abbrv8_v1e_census")
    text = tmp_path / "pwg.txt"
    text.write_text(
        "x <ls>SAUN.</ls> y <ls>P. 1, 1</ls> z <ls>Journ. as. IV</ls>\n",
        encoding="utf-8")
    sites = a8.scan_sites(text, ["SAUN.", "Journ. as."])
    assert [(lineno, body) for lineno, body, _ in sites] == [
        (1, "SAUN."), (1, "Journ. as. IV")]


FRESH_FIXTURE = (
    "<L>1<pc>1-0001<k1>aMSa<k2>aMSa<h>1\n"
    "<hom>1.</hom> x <ls>P. 7,4,60, <is n=\"Vārttika\">Vārtt.</is> 1</ls>. "
    "y <ls n=\"MBH.\">4,39</ls> z <ls><is n=\"Vārttika\">Vārtt.</is> 10</ls>.\n"
    "<LEND>\n"
    "<L>2<pc>1-0001<k1>artha<k2>artha\n"
    "<hom>2.</hom> z <ls>ṚV. 1,1</ls>.\n"
    "<LEND>\n"
)


def test_abbrv9_extracts_ls_with_nested_tags(tmp_path):
    """Fresh-run scrape: itertext semantics, <ls n=> attr dropped (abbrv0 parity)."""
    a9 = load("abbrv9_fresh_run")
    text = tmp_path / "pwg.txt"
    text.write_text(FRESH_FIXTURE, encoding="utf-8")
    refs, stats = a9.extract_refs(text)
    assert refs == [
        ("P. 7,4,60, Vārtt. 1", "aMSa", "1"),
        ("4,39", "aMSa", "1"),
        ("Vārtt. 10", "aMSa", "1"),
        ("ṚV. 1,1", "artha", "2"),
    ]
    assert stats["entries"] == 2
    assert stats["ls_with_n_attr"] == 1
    assert stats["ls_with_nested_tag"] == 2
    assert stats["ls_outside_entries"] == 0


def test_abbrv9_fresh_run_matches_fixture(tmp_path):
    """End-to-end on the fixture: nested-<is> Vārtt. and ṚV. match; '4,39' is improper."""
    a9 = load("abbrv9_fresh_run")
    text = tmp_path / "pwg.txt"
    text.write_text(FRESH_FIXTURE, encoding="utf-8")
    result = a9.run_fresh(text)
    assert result["proper"] == 3
    assert result["improper"] == 1
    by_clean = {r.a: r for r in result["recs"]}
    assert by_clean["Vārtt."].bibrec is not None
    # 13-12-2026 (H8894): Vārtt. lineid shifted 1.309 -> 1.319 — the 10 vol-1
    # legend entries inserted above it (CARAKA, HEM. YOGAŚ., KĀM. NĪTIS.,
    # KĀVYĀD., PAÑCAR., SARVADARŚANAS., TAITT. UP., UJJVAL, UṆĀDIS., Verz. d.
    # Oxf. H.) renumbered the concat output; renumbering itself is the
    # determinism this pin guards.
    # 13-12-2026 (ZCU leg 2): SAṂKṢIPTAS. + TARKAS. (both above Vārtt.) shift
    # the pin two more: 1.319 -> 1.321.
    assert by_clean["Vārtt."].bibrec.lineid == "1.321"
    assert by_clean["ṚV."].bibrec is not None


def _fresh_fixture_with_unknown(tmp_path):
    """FRESH_FIXTURE plus one proper ref no bibliography code can match."""
    text = tmp_path / "pwg_unknown.txt"
    text.write_text(
        FRESH_FIXTURE.replace("<ls>ṚV. 1,1</ls>",
                              "<ls>ṚV. 1,1</ls> <ls>ZZZUNKNOWN. 1</ls>"),
        encoding="utf-8")
    return text


def test_abbrv9_snapshot_and_compare_verdicts(tmp_path):
    """V5 weekly-eval core: snapshot shape + RED/YELLOW/GREEN verdicts."""
    import copy
    import json

    a9 = load("abbrv9_fresh_run")
    base_text = tmp_path / "pwg.txt"
    base_text.write_text(FRESH_FIXTURE, encoding="utf-8")
    snap = a9.snapshot(a9.run_fresh(base_text), str(base_text))
    json.dumps(snap)  # snapshot must be JSON-serializable as-is
    assert snap["unknown_codes"] == []
    assert snap["unknown_codes_authority"] is None

    same = a9.compare_snapshots(snap, copy.deepcopy(snap))
    assert same["verdict"] == "GREEN" and same["added_codes"] == []

    moved = copy.deepcopy(snap)
    moved["pwg_text_sha256_12"] = "000000000000"
    moved["counts"]["unique"] = snap["counts"]["unique"] + 5
    v = a9.compare_snapshots(snap, moved)
    assert v["verdict"] == "YELLOW" and v["text_moved"] is True
    assert v["count_deltas"] == {"unique": 5}

    regressed = copy.deepcopy(snap)
    regressed["unknown_codes"] = ["ZZZUNKNOWN."]
    v = a9.compare_snapshots(snap, regressed)
    assert v["verdict"] == "RED" and v["added_codes"] == ["ZZZUNKNOWN."]

    retired = a9.compare_snapshots(regressed, snap)
    assert retired["verdict"] == "YELLOW"
    assert retired["retired_codes"] == ["ZZZUNKNOWN."]

    # both snapshots carry an authority residual -> it becomes primary
    prev_a = copy.deepcopy(snap)
    prev_a["unknown_codes_authority"] = []
    cur_a = copy.deepcopy(snap)
    cur_a["unknown_codes"] = ["PRINTONLY."]
    cur_a["unknown_codes_authority"] = ["AUTHONLY."]
    v = a9.compare_snapshots(prev_a, cur_a)
    assert v["primary_set"] == "unknown_codes_authority"
    assert v["added_codes"] == ["AUTHONLY."] and v["verdict"] == "RED"

    # the unknown fixture really lands in the snapshot's unknown set
    unk_text = _fresh_fixture_with_unknown(tmp_path)
    unk_snap = a9.snapshot(a9.run_fresh(unk_text), str(unk_text))
    assert unk_snap["unknown_codes"] == ["ZZZUNKNOWN."]


def test_abbrv9_cli_json_out_and_compare(tmp_path):
    """V5 CLI contract the weekly lane drives: files written, RED exits 1."""
    import json

    base_text = tmp_path / "pwg.txt"
    base_text.write_text(FRESH_FIXTURE, encoding="utf-8")
    snap1, cmp1 = tmp_path / "snap1.json", tmp_path / "cmp1.json"
    r = run_py(ABBRVWORK / "abbrv9_fresh_run.py",
               ["--pwg-text", base_text, "--out", tmp_path / "r1.md",
                "--json-out", snap1],
               cwd=ABBRVWORK)
    assert r.returncode == 0, r.stdout + r.stderr
    # seed written; the same text again must compare GREEN against it
    r = run_py(ABBRVWORK / "abbrv9_fresh_run.py",
               ["--pwg-text", base_text, "--out", tmp_path / "r1b.md",
                "--compare", snap1, "--compare-out", cmp1],
               cwd=ABBRVWORK)
    assert r.returncode == 0, r.stdout + r.stderr
    assert json.loads(cmp1.read_text(encoding="utf-8"))["verdict"] == "GREEN"

    unk_text = _fresh_fixture_with_unknown(tmp_path)
    snap2, cmp2 = tmp_path / "snap2.json", tmp_path / "cmp2.json"
    r = run_py(ABBRVWORK / "abbrv9_fresh_run.py",
               ["--pwg-text", unk_text, "--out", tmp_path / "r2.md",
                "--json-out", snap2, "--compare", snap1,
                "--compare-out", cmp2],
               cwd=ABBRVWORK)
    assert r.returncode == 1, r.stdout + r.stderr
    verdict = json.loads(cmp2.read_text(encoding="utf-8"))
    assert verdict["verdict"] == "RED"
    assert verdict["added_codes"] == ["ZZZUNKNOWN."]
    assert json.loads(snap2.read_text(encoding="utf-8"))["unknown_codes"] == [
        "ZZZUNKNOWN."]


def test_abbrv1_unicode_capitals_are_proper():
    """Regression: /^[A-Z]/ sent 76,764 diacritic-capital refs to improper."""
    a1 = load("abbrv1")
    numrefs, properrefs = a1.segregatepurenumbers([
        ("ṚV.", "a", "1"), ("ŚKDR.", "a", "2"), ("ĀŚV. ŚR. 2,1", "a", "3"),
        ("ṢAḌV. BR.", "a", "4"), ("ĪŚOP. 17", "a", "5"),
        ("ebend. 72", "a", "6"), ("padap.", "a", "7"),
        ("21", "a", "8"), ("II. x", "a", "9"),
    ])
    assert properrefs == [
        ("ṚV.", "a", "1"), ("ŚKDR.", "a", "2"), ("ĀŚV. ŚR. 2,1", "a", "3"),
        ("ṢAḌV. BR.", "a", "4"), ("ĪŚOP. 17", "a", "5")]
    assert numrefs == [
        ("ebend. 72", "a", "6"), ("padap.", "a", "7"),
        ("21", "a", "8"), ("II. x", "a", "9")]


def test_abbrv4_nasal_fold_and_period_variants():
    """Old-PWG m̃ folds onto ṃ; a dropped final period still matches a code."""
    a4 = load("abbrv4")
    assert a4.normalize_abbrv('ŚAM̃K.') == a4.normalize_abbrv('ŚAṂK.')
    a4.Bibrec.d.clear(); a4.AUTH_INDEX.clear()
    bibrecs = a4.init_bibrecs(str(BIB))
    a4.build_norm_index()
    m = a4.Match(("ŚAṂK", "ŚAṂK", "1")); m.match_one(bibrecs)
    assert m.type == "~N"
    assert m.bibrec.lineid == "1.065"


def test_abbrv4_authority_period_and_prefix(tmp_path):
    """Verified authority: dropped-period and volume-qualified refs match."""
    a4 = load("abbrv4")
    a4.Bibrec.d.clear(); a4.AUTH_INDEX.clear()
    a4.init_bibrecs(str(BIB))
    a4.build_norm_index()
    auth = tmp_path / "auth.txt"
    auth.write_text(
        'c.001\tZZZ.\tZzz.\tZZZ. = A real work.\n', encoding="utf-8")
    a4.load_authority(str(auth), verified_only=True)
    try:
        m = a4.Match(("ZZZ", "ZZZ", "1")); m.match_one([])
        assert m.type == "~A" and m.authrec.lineid == "c.001"
        m = a4.Match(("ZZZ. V,", "ZZZ. V,", "1")); m.match_one([])
        assert m.type == "~AP" and m.authrec.lineid == "c.001"
    finally:
        a4.AUTH_INDEX.clear()


def test_abbrv4_embedded_forms_match_real_bibliography():
    """Bughunt 14-12-2026 N1 positive pin: both 2017-era embedded forms match."""
    a4 = load("abbrv4")
    a4.Bibrec.d.clear(); a4.AUTH_INDEX.clear()
    bibrecs = a4.init_bibrecs(str(BIB))
    m = a4.Match(("QQQ im ŚKDR", "QQQ im ŚKDR", "1")); m.match_one(bibrecs)
    assert m.type == "~2" and m.bibrec.code == "ŚKDR."
    m = a4.Match(("BENFEY story", "BENFEY story", "1")); m.match_one(bibrecs)
    assert m.type == "~2" and m.bibrec.code == "BENF. Chr."


def test_abbrv4_embedded_forms_degrade_to_miss_on_subset_bibliography(tmp_path):
    """Bughunt 14-12-2026 N1: a bib without ŚKDR./BENF. Chr. must not KeyError.

    The embedded-form heuristics depend on the *input bibliography*; a subset
    run lacking the target code must fall through to a normal miss, the way
    every other unmatched heuristic path does.
    """
    a4 = load("abbrv4")
    a4.Bibrec.d.clear(); a4.AUTH_INDEX.clear()
    bib = tmp_path / "bib.txt"
    bib.write_text('1.000 [Volume 1]\n1.001 <HI code="RV.">RV. = RGVEDA.\n', encoding="utf-8")
    bibrecs = a4.init_bibrecs(str(bib))
    m = a4.Match(("QQQ im ŚKDR", "QQQ im ŚKDR", "1")); m.match_one(bibrecs)
    assert m.bibrec is None and m.authrec is None
    m = a4.Match(("BENFEY story", "BENFEY story", "1")); m.match_one(bibrecs)
    assert m.bibrec is None and m.authrec is None


def test_abbrv4_cli_flag_without_value_is_usage_error():
    """Bughunt 14-12-2026 N2: a flag without its value exits 2, no IndexError."""
    for flag in ("--authority", "--authority-mode"):
        r = run_py(ABBRVWORK / "abbrv4.py", [flag], cwd=ABBRVWORK)
        assert r.returncode == 2, (flag, r.stdout, r.stderr)
        assert "requires a value" in r.stdout
        assert "Traceback" not in r.stderr


def test_abbrv4_cli_missing_positionals_is_usage_error():
    """Bughunt 14-12-2026 N2: wrong positional arity prints usage, no IndexError."""
    r = run_py(ABBRVWORK / "abbrv4.py", ["only.txt"], cwd=ABBRVWORK)
    assert r.returncode == 2, (r.stdout, r.stderr)
    assert "usage:" in r.stdout
    assert "Traceback" not in r.stderr


def test_abbrv_shell_drivers_portable():
    """Bughunt 14-12-2026 N3: no bare `python` in the shell drivers, and the
    py2-era makeabbrv.sh steps stay commented out."""
    for name in ("abbrv.sh", "makeabbrv.sh"):
        text = (ABBRVWORK / name).read_text(encoding="utf-8")
        active = [l for l in text.splitlines()
                  if l.strip() and not l.strip().startswith("#")]
        bare = [l for l in active if l.lstrip().startswith("python ")]
        assert not bare, f"{name}: bare `python` must be `python3`: {bare}"
    make = (ABBRVWORK / "makeabbrv.sh").read_text(encoding="utf-8")
    active = [l for l in make.splitlines()
              if l.strip() and not l.strip().startswith("#")]
    dead = [l for l in active if "as_roman" in l or "displayhtml" in l]
    assert not dead, f"makeabbrv.sh: py2-era steps must stay commented (N3): {dead}"


def test_clean_proper_no_dead_tables():
    """Bughunt 14-12-2026 N4: the 2017-disabled curated tables stay deleted —
    no built-then-discarded literals behind the live assignments."""
    src = (ABBRVWORK / "clean_proper.py").read_text(encoding="utf-8")
    for var in ("starts", "startpairs"):
        # a revived literal opens with `var = [` and no closing `]` on the
        # same line; the live empty assignment `var = []` must stay alone
        bad = [l for l in src.splitlines()
               if l.lstrip().startswith(var + " = [") and "]" not in l]
        assert not bad, f"dead {var} literal is back: {bad}"
        assert src.count(var + " = []") == 1


def test_abbrv6_authority_env_override(monkeypatch):
    """Bughunt 14-12-2026 N5: PWG_AUTHORITY overrides the machine-specific
    default; unset, the documented last-resort fallback stays."""
    monkeypatch.setenv("PWG_AUTHORITY", "/some/other/clone/pwgbib_input.txt")
    a6 = load("abbrv6_authority_crosswalk")
    assert a6.DEFAULT_AUTHORITY == "/some/other/clone/pwgbib_input.txt"
    monkeypatch.delenv("PWG_AUTHORITY", raising=False)
    a6 = load("abbrv6_authority_crosswalk")
    assert "/Users/mac/" in a6.DEFAULT_AUTHORITY


def test_abbrv_chain_malformed_tsv_is_contextual_error(tmp_path):
    """Bughunt 14-12-2026 N6: a malformed @-row dies at the loading stage with
    file+line context and exit 1 — not a bare unpack ValueError downstream."""
    import pytest

    bad = tmp_path / "bad.txt"
    bad.write_text("RV.@A10C2V@1\n\nMBH.@M\n", encoding="utf-8")
    out = tmp_path / "out.txt"
    for script, args in (
        ("abbrv1.py", [bad, out, out]),
        ("abbrv3.py", [bad, out]),
        ("abbrv4.py", [bad, tmp_path / "bib.txt", out]),
    ):
        r = run_py(ABBRVWORK / script, args, cwd=ABBRVWORK)
        assert r.returncode == 1, (script, r.stdout, r.stderr)
        assert f"{bad} line 2: expected 3 @-fields, got 1" in r.stdout, script
        assert "Traceback" not in r.stderr, script


def test_abbrv6_unmatched_reader_flags_short_row(tmp_path):
    """Bughunt 14-12-2026 N6: read_unmatched flags a short @-row by line."""
    import pytest

    a6 = load("abbrv6_authority_crosswalk")
    bad = tmp_path / "matchcrefs.txt"
    bad.write_text(
        "    1@Match = RV. 1.001 RV.@RV.@x\n"
        "shortrow\n",
        encoding="utf-8")
    with pytest.raises(SystemExit) as exc:
        a6.read_unmatched(str(bad))
    assert exc.value.code == 1
