"""Matcher gold-seed sampler/scorer (protocol ruled by MG 15-12-2026, ZKQ).

Sampler: 600 forms stratified by tier from the frozen corpus - weak 200,
normalized 100, exact control 100, miss 200 - deterministic seed
20261215, sheet blind to tier/match-type within matched strata;
shadow-disagreement forms certainty-included first within their assigned
tier (frozen census: 40 forms). Scorer: per-tier precision over RNG rows
(Wilson 95%), shadow census reported separately and folded into overall
TP by exact accounting, miss recoverable share, stratum-weighted
P/R/F0.5 with denominators. These tests pin determinism, strata,
blinding (sheet has no tier column), shadow-first inclusion, and
hand-computed scorer numbers on a synthetic fill; the committed
artifacts are shape-checked.
"""
from collections import Counter
from types import SimpleNamespace

from conftest import REPO, load_module

SEED_DIR = REPO / "pwg_ls" / "pwg_dhaval" / "abbrvwork" / "matcher_seed_2026"


def load(name):
    return load_module(name, f"pwg_ls/pwg_dhaval/abbrvwork/{name}.py")


def fake_rec(a, type_, n, code=None, text=""):
    return SimpleNamespace(
        a=a, type=type_, c=str(n),
        bibrec=SimpleNamespace(code=code, text=text) if code else None,
        authrec=None,
    )


def synthetic_recs():
    recs = []
    # weak-assigned shadow form: assigned AV. (~!), shadow AV. PARIŚ. wins
    # the longest-prefix probe -> disagreement, certainty-included first.
    recs.append(fake_rec("AV. PARIŚ. 3", "~!", 7, code="AV."))
    # normalized-assigned shadow form: assigned ŚĀK. CH. (~), shadow ŚĀK.
    recs.append(fake_rec("ŚĀK. CH", "~", 5, code="ŚĀK. CH."))
    for i in range(9):
        recs.append(fake_rec(f"W{i}. x", "~P", 1, code="AV."))
    for i in range(5):
        recs.append(fake_rec(f"N{i}", "~", 2, code="AV."))
    for i in range(5):
        recs.append(fake_rec(f"E{i}.", "=", 3, code="AV."))
    for i in range(6):
        recs.append(fake_rec(f"M{i}.", None, 4))
    return recs


def test_build_sample_strata_shadow_first_and_deterministic():
    sampler = load("abbrv10_seed_sampler")
    sizes = {"weak": 4, "normalized": 2, "exact": 2, "miss": 3}
    bib_codes = {"AV.", "AV. PARIŚ.", "ŚĀK.", "ŚĀK. CH."}
    rows1, pop = sampler.build_sample(synthetic_recs(), bib_codes,
                                      sizes=sizes, seed=7)
    rows2, _ = sampler.build_sample(synthetic_recs(), bib_codes,
                                    sizes=sizes, seed=7)
    assert rows1 == rows2  # deterministic under the ruled seed discipline
    assert Counter(r["tier"] for r in rows1) == sizes
    # Shadow-disagreement forms are certainty-included first in THEIR tier
    # (measured frozen: weak 23, normalized 17, exact 0).
    weak_forms = {r["form"] for r in rows1 if r["tier"] == "weak"}
    norm_forms = {r["form"] for r in rows1 if r["tier"] == "normalized"}
    assert "AV. PARIŚ. 3" in weak_forms
    assert "ŚĀK. CH" in norm_forms
    assert [r["sample_id"] for r in rows1] == \
        [f"S{i:03d}" for i in range(1, len(rows1) + 1)]
    assert pop["weak"] == (10, 16)
    assert pop["normalized"] == (6, 15)
    assert pop["miss"] == (6, 24)
    for r in rows1:
        assert r["stratum_forms_total"] > 0
        assert r["stratum_instances_total"] > 0


def test_score_adjudication_hand_computed():
    sampler = load("abbrv10_seed_sampler")

    def krow(sid, tier, forms, inst, n=1, shadow=""):
        return {"sample_id": sid, "tier": tier,
                "stratum_forms_total": str(forms),
                "stratum_instances_total": str(inst),
                "instances": str(n), "shadow_code": shadow}

    def vrow(sid, verdict):
        return {"sample_id": sid, "verdict": verdict}

    key = [
        krow("S1", "exact", 100, 900, n=50),
        krow("S2", "exact", 100, 900, n=50),
        krow("S3", "normalized", 100, 100, n=10),
        krow("S4", "weak", 100, 1000, n=10),                    # RNG weak
        krow("S5", "weak", 100, 1000, n=90, shadow="SH."),      # census
        krow("S6", "weak", 100, 1000, n=10, shadow="SH."),      # census
        krow("S7", "miss", 200, 200, n=5),
        krow("S8", "miss", 200, 200, n=5),
    ]
    filled = [
        vrow("S1", "correct"), vrow("S2", "correct"),          # exact P=1
        vrow("S3", "wrong"),                                   # norm P=0
        vrow("S4", "correct"),                                 # weak RNG P=1
        vrow("S5", "correct"), vrow("S6", "wrong"),            # census 1/2
        vrow("S7", "recoverable"), vrow("S8", "irreducible"),  # miss rec=0.5
    ]
    out = sampler.score_adjudication(key, filled)
    assert out["per_tier"]["exact"]["precision"] == 1.0
    assert out["per_tier"]["normalized"]["precision"] == 0.0
    assert out["per_tier"]["weak"]["precision"] == 1.0  # RNG rows only
    assert out["per_tier"]["weak"]["judged"] == 1
    assert out["per_tier"]["miss"]["recoverable_share"] == 0.5
    census = out["shadow_census"]
    assert census["sampled_forms"] == 2
    assert census["sampled_instances"] == 100
    assert census["correct_forms"] == 1
    assert census["correct_instances"] == 90
    # instance-weighted TP = census 90 + exact 900*1 + norm 100*0
    #   + weak RNG rate 1 * (1000 - 100 census instances) = 1890 of 2000;
    # FN = 0.5 * 200 = 100.
    iw = out["instance_weighted"]
    assert iw["population_matched"] == 2000
    assert iw["population_miss"] == 200
    p_i, r_i = 1890 / 2000, 1890 / 1990
    assert abs(iw["precision"] - p_i) < 1e-12
    assert abs(iw["recall"] - r_i) < 1e-12
    assert abs(iw["f05"] - 1.25 * p_i * r_i / (0.25 * p_i + r_i)) < 1e-12
    # form-weighted TP = census 1 + 100*1 + 100*0 + (100-2)*1 = 199 of 300.
    fw = out["form_weighted"]
    assert fw["population_matched"] == 300
    assert abs(fw["precision"] - 199 / 300) < 1e-12
    assert abs(fw["recall"] - 199 / 299) < 1e-12
    lo, hi = out["per_tier"]["exact"]["precision_wilson95"]
    assert 0.0 < lo < 1.0 and hi == 1.0


def test_committed_seed_artifacts_shape_and_blinding():
    sampler = load("abbrv10_seed_sampler")
    key = sampler.read_tsv(str(SEED_DIR / "key.tsv"))
    sheet = sampler.read_tsv(str(SEED_DIR / "sheet.tsv"))
    assert len(key) == len(sheet) == 600
    assert Counter(r["tier"] for r in key) == {
        "weak": 200, "normalized": 100, "exact": 100, "miss": 200}
    assert [r["sample_id"] for r in sheet] == \
        [f"S{i:03d}" for i in range(1, 601)]
    assert {r["sample_id"] for r in key} == {r["sample_id"] for r in sheet}
    # Blinding: the sheet carries no tier/match-type/shadow column.
    assert set(sheet[0]) == set(sampler.SHEET_FIELDS)
    assert "tier" not in sheet[0] and "match_type" not in sheet[0]
    assert all(r["verdict"] == "" for r in sheet)  # awaiting adjudication
    miss_rows = [r for r in key if r["tier"] == "miss"]
    assert all(r["assigned_code"] == "" for r in miss_rows)
    # Population totals in the key are the measured frozen denominators.
    totals = {r["tier"]: (r["stratum_forms_total"],
                           r["stratum_instances_total"]) for r in key}
    assert totals["exact"] == ("279", "275394")
    assert totals["normalized"] == ("369", "15441")
    assert totals["weak"] == ("4499", "37998")
    assert totals["miss"] == ("4174", "15396")
    # Shadow-disagreement census: all 40 measured forms (23 weak-assigned,
    # 17 normalized-assigned, 2,209 instances) are in the sample.
    shadow = [r for r in key if r["shadow_code"]]
    assert len(shadow) == 40
    assert Counter(r["tier"] for r in shadow) == {"weak": 23,
                                                   "normalized": 17}
    assert sum(int(r["instances"]) for r in shadow) == 2209


def test_committed_adjudication_scores_recompute():
    """ZL8 sitting (MG, 15–16-12-2026): pin the scored headline numbers."""
    sampler = load("abbrv10_seed_sampler")
    key = sampler.read_tsv(str(SEED_DIR / "key.tsv"))
    filled = sampler.read_tsv(str(SEED_DIR / "adjudicated.tsv"))
    assert all(r["verdict"] for r in filled)  # 600/600 adjudicated
    out = sampler.score_adjudication(key, filled)
    pt = out["per_tier"]
    assert pt["exact"]["judged"] == 99 and pt["exact"]["precision"] == 1.0
    assert pt["normalized"]["judged"] == 83
    assert pt["normalized"]["precision"] == 1.0
    assert pt["weak"]["judged"] == 177
    assert pt["weak"]["precision"] == 140 / 177
    assert pt["miss"]["judged"] == 199
    assert pt["miss"]["recoverable_share"] == 1 / 199
    shadow = out["shadow_census"]
    assert shadow["correct_forms"] == 34 and shadow["judged_forms"] == 40
    assert shadow["correct_instances"] == 2187
    iw, fw = out["instance_weighted"], out["form_weighted"]
    assert abs(iw["f05"] - 0.9805) < 5e-4
    assert abs(fw["f05"] - 0.8474) < 5e-4
    assert iw["population_matched"] == 328833
    assert fw["population_matched"] == 5147
