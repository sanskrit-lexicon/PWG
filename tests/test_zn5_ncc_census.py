"""ZN5 census: gold-seed irreducible misses vs NCC (GTD ZN5, 16-12-2026).

The census (`abbrv11_zn5_ncc_census.py`) matches the seed's 198
irreducible miss forms against the SanskritLexicography works_catalogue
`ncc.jsonl` (crosswalk keying: IAST -> SLP1 -> slp1_simplify) and drafts
the new-code + alias triage for MG ruling. These tests pin the
committed TSV against the adjudicated seed (counts, instance total,
shape census, seed-example row S593), unit-test the mechanical tier
matcher on a synthetic NCC fixture, and — where the local NCC clone is
present — prove byte-identical regeneration. No bibliography rows or
aliases are applied by the census; MG rules additions.
"""
import csv
import json
from collections import Counter

from conftest import REPO, load_module

SEED_DIR = REPO / "pwg_ls" / "pwg_dhaval" / "abbrvwork" / "matcher_seed_2026"
WORK = REPO / "pwg_ls" / "pwg_dhaval" / "abbrvwork"

SHAPE_COUNTS = {"prose_work": 25, "coded_variant": 11, "composite": 92,
                "author_only": 29, "fragment": 41}


def load(name="abbrv11_zn5_ncc_census"):
    return load_module(name, f"pwg_ls/pwg_dhaval/abbrvwork/{name}.py")


def read_tsv(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def test_committed_census_matches_adjudicated_irreducibles():
    census = read_tsv(SEED_DIR / "zn5_ncc_census.tsv")
    adjudicated = read_tsv(SEED_DIR / "adjudicated.tsv")
    irred = {r["sample_id"]: r for r in adjudicated
             if r["verdict"] == "irreducible"}
    assert len(census) == 198 == len(irred)
    assert {c["sample_id"] for c in census} == set(irred)
    for c in census:
        src = irred[c["sample_id"]]
        assert c["form"] == src["form"]
        assert int(c["instances"]) == int(src["instances"])
    assert sum(int(c["instances"]) for c in census) == 531


def test_shape_census_and_seed_rows_pinned():
    census = read_tsv(SEED_DIR / "zn5_ncc_census.tsv")
    assert dict(Counter(c["shape"] for c in census)) == SHAPE_COUNTS
    by_id = {c["sample_id"]: c for c in census}
    # seed example from GTD ZN5: prose-cited work lacking siglum
    assert by_id["S593"]["form"] == "VIṢNU'S DHARMAŚ"
    assert by_id["S593"]["shape"] == "prose_work"
    assert by_id["S593"]["bucket"] == "new_code_candidate"
    # largest prose_work mass: Golādhyāya chapter siglum
    assert by_id["S592"]["shape"] == "prose_work"
    assert int(by_id["S592"]["instances"]) == 62
    pw_instances = sum(int(c["instances"]) for c in census
                       if c["shape"] == "prose_work")
    assert pw_instances == 107
    # bucket mapping is 1:1 with shape
    mod = load()
    for c in census:
        code = [k for k, v in mod.SHAPE_NAMES.items()
                if v == c["shape"]][0]
        assert c["bucket"] == mod.BUCKET_OF[code]
        assert c["ncc_tier"] in {"exact", "prefix_unique", "prefix_ambig",
                                 "revprefix", "none"}


def test_coded_variant_notes_name_real_bib_codes():
    census = read_tsv(SEED_DIR / "zn5_ncc_census.tsv")
    mod = load()
    codes = mod.bib_codes(mod.BIB_DEFAULT)
    targets = {"S112": "*BHĀṢĀP.", "S206": "GṚHYASAM̃GR.",
               "S231": "CHĀND. UP.", "S306": "*DAŚAK.", "S352": "*NYĀYA-S.",
               "S403": "PAÑCAR.", "S405": "VAJRĀSANASĀDHANAM.",
               "S410": "KĀṬH.", "S488": "ANEKĀRTHADHV.", "S587": "*HARIV.",
               "S595": "SARVADARŚANAS."}
    cv_ids = {c["sample_id"] for c in census if c["shape"] == "coded_variant"}
    assert cv_ids == set(targets)
    for code in targets.values():
        assert code in codes, code


def fake_ncc(tmp_path):
    recs = [
        {"ncc_id": "1_1_a_1", "iast": "Golādhyāya",
         "match_key": "goladhyaya"},
        {"ncc_id": "1_1_a_2", "iast": "Golādhyāyagatabhaṅgi",
         "match_key": "goladhyayagatabhangi"},
        {"ncc_id": "1_1_a_3", "iast": "Prāyaścittenduśekhara",
         "match_key": "prayascittendusekhara"},
        {"ncc_id": "1_1_a_4", "iast": "Anekārthadhvanimañjarī",
         "match_key": "anekarthadhvanimanjari"},
        {"ncc_id": "1_1_a_5", "iast": "Dhāraṇī",
         "match_key": "dharani"},
    ]
    p = tmp_path / "ncc.jsonl"
    p.write_text("".join(json.dumps(r) + "\n" for r in recs),
                 encoding="utf-8")
    return str(p)


def test_matcher_tiers_on_synthetic_ncc(tmp_path):
    mod = load()
    idx = mod.NccIndex(fake_ncc(tmp_path))
    assert idx.match_form("Golādhyāya")[0] == "exact"
    tier, key, n, _ = idx.match_form("GOLĀDHY.")
    assert tier == "prefix_ambig" and n == 2
    tier, key, n, hits = idx.match_form("PRĀYAŚCITTEND")
    assert tier == "prefix_unique" and key == "prayascittendusekhara"
    assert hits[0][1] == "Prāyaścittenduśekhara"
    assert idx.match_form("ANEKĀRTHADHVANIM")[0] == "prefix_unique"
    assert idx.match_form("DHĀRAṆĪSAM̃GRAHA")[0] == "revprefix"
    assert idx.match_form("JUMARAVYĀKARAṆA")[0] == "none"
    assert mod.match_key("JUMARAVYĀKARAṆA") == "jumaravyakarana"


def test_regeneration_byte_identical_when_ncc_present(tmp_path):
    import os
    import pytest
    mod = load()
    ncc_path = mod.default_ncc_path()
    if not os.path.exists(ncc_path):
        pytest.skip("local NCC clone not present on this box")
    out_tsv = str(tmp_path / "zn5.tsv")
    out_md = str(tmp_path / "zn5.md")
    mod.run(str(SEED_DIR / "adjudicated.tsv"), mod.BIB_DEFAULT,
            ncc_path, out_tsv, out_md)
    assert open(out_tsv, encoding="utf-8").read() == \
        open(SEED_DIR / "zn5_ncc_census.tsv", encoding="utf-8").read()
