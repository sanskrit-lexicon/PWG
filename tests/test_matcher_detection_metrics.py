"""Matcher detection metrics (acl-uplift shape 2, 15-12-2026).

``abbrv9_fresh_run.detection_metrics`` reports the matcher as a detector:
per-stage/per-tier records+instances with stated denominators (unique
cleaned forms, proper instances), type/instance coverage, weak-tier
harm-risk mass, and longest-prefix shadow disagreement. Reporting only —
the frozen split (test_abbrv_pipeline) and the V2 unknown-identity gate
(test_matcher_drift_gate) remain the hard shipping gates; no matcher
logic changes here, and coverage is never labelled recall (no adjudicated
gold seed exists yet, so precision/recall/F0.5 are not computed).

Frozen-corpus numbers below were measured 15-12-2026 over the committed
``abbrvoutput/sortedcrefs.txt`` + ``pwgbib14_roman.txt`` (denominators
9,321 forms / 344,229 instances) and are recomputable by this test.
"""
from types import SimpleNamespace

from conftest import REPO, load_module

ABBRVWORK = REPO / "pwg_ls" / "pwg_dhaval" / "abbrvwork"
OUTPUT = ABBRVWORK / "abbrvoutput"
BIB = REPO / "pwg_ls" / "pwgbib" / "digitization" / "pwgbib14_roman.txt"


def load(name):
    return load_module(name, f"pwg_ls/pwg_dhaval/abbrvwork/{name}.py")


def fake_rec(a, type_, n, code=None, auth_code=None):
    return SimpleNamespace(
        a=a, type=type_, c=str(n),
        bibrec=SimpleNamespace(code=code) if code else None,
        authrec=SimpleNamespace(code=auth_code) if auth_code else None,
    )


def test_detection_metrics_denominators_coverage_and_tiers():
    a9 = load("abbrv9_fresh_run")
    recs = [
        fake_rec("RV.", "=", 100, code="RV."),          # exact
        fake_rec("RV", "~", 10, code="RV."),             # normalized
        fake_rec("AV. 1, 2", "~P", 5, code="AV."),       # weak (prefix)
        fake_rec("X.", None, 3),                         # miss
        fake_rec("Y.", "=A", 2, auth_code="Y."),         # authority
    ]
    m = a9.detection_metrics(recs)
    assert (m["total_records"], m["total_instances"]) == (5, 120)
    assert (m["matched_records"], m["matched_instances"]) == (4, 117)
    assert (m["missed_records"], m["missed_instances"]) == (1, 3)
    assert m["coverage_records"] == 4 / 5
    assert m["coverage_instances"] == 117 / 120
    assert m["by_tier"]["exact"] == {"records": 1, "instances": 100}
    assert m["by_tier"]["weak"] == {"records": 1, "instances": 5}
    assert m["by_tier"]["authority"] == {"records": 1, "instances": 2}
    assert m["by_tier"]["miss"] == {"records": 1, "instances": 3}
    assert m["weak_share_of_matched_instances"] == 5 / 117
    assert "shadow_disagreement" not in m  # no bib code set supplied


def test_shadow_prefix_disagreement_counts_precedence_ambiguity():
    a9 = load("abbrv9_fresh_run")
    bib_codes = {"AV.", "AV. PARIŚ."}
    recs = [
        # assigned the short code, shadow longest-prefix is the long one
        fake_rec("AV. PARIŚ. 3", "=", 7, code="AV."),
        # assigned == shadow: no disagreement
        fake_rec("AV. PARIŚ. 4", "~P", 3, code="AV. PARIŚ."),
        # no shadow candidate at all: not counted
        fake_rec("ZZZ. 1", "~2", 2, code="BENF. Chr."),
        # authority-matched: shadow only scores print-matched recs
        fake_rec("Q.", "=A", 4, auth_code="Q."),
    ]
    m = a9.detection_metrics(recs, bib_codes)
    assert m["shadow_disagreement"] == {
        "records": 1, "instances": 7,
        "of_print_matched_records": 3, "of_print_matched_instances": 12,
    }


def test_reattribution_harm_measures_code_changes():
    a9 = load("abbrv9_fresh_run")
    print_recs = [
        fake_rec("A.", "=", 10, code="A."),
        fake_rec("B.", "=", 5, code="B."),
        fake_rec("C.", None, 2),
    ]
    auth_recs = [
        fake_rec("A.", "=", 10, code="A."),        # unchanged
        fake_rec("B.", "=A", 5, auth_code="B2."),  # changed assignment
        fake_rec("C.", "=A", 2, auth_code="C."),   # gained (not harm)
    ]
    harm = a9.reattribution_harm(print_recs, auth_recs)
    assert harm == {
        "changed_records": 1, "changed_instances": 5,
        "of_matched_in_both_records": 2, "of_matched_in_both_instances": 15,
    }


def test_frozen_corpus_detection_metrics_measured_15_12_2026():
    a4 = load("abbrv4")
    a9 = load("abbrv9_fresh_run")
    a4.Bibrec.d.clear()
    a4.AUTH_INDEX.clear()
    crefs = [
        line.split("@")
        for line in (OUTPUT / "sortedcrefs.txt").read_text(
            encoding="utf-8").splitlines()
    ]
    bibrecs = a4.init_bibrecs(str(BIB))
    recs = a4.match(crefs, bibrecs)
    m = a9.detection_metrics(recs, set(a4.Bibrec.d))
    # Denominators + frozen split (same numbers test_abbrv_pipeline pins).
    assert (m["total_records"], m["total_instances"]) == (9321, 344229)
    assert (m["matched_records"], m["matched_instances"]) == (5147, 328833)
    assert (m["missed_records"], m["missed_instances"]) == (4174, 15396)
    assert m["coverage_records"] == 5147 / 9321
    assert m["coverage_instances"] == 328833 / 344229
    # Tier mass: exact identity dominates instances, weak stages carry
    # 37,998 instances (11.56% of matched) — the harm-risk mass.
    assert m["by_tier"]["exact"] == {"records": 279, "instances": 275394}
    assert m["by_tier"]["normalized"] == {"records": 369, "instances": 15441}
    assert m["by_tier"]["weak"] == {"records": 4499, "instances": 37998}
    assert m["by_tier"]["miss"] == {"records": 4174, "instances": 15396}
    assert m["weak_share_of_matched_instances"] == 37998 / 328833
    assert m["by_type"]["="] == {"records": 270, "instances": 271906}
    assert m["by_type"]["~P"] == {"records": 3100, "instances": 28625}
    assert m["shadow_disagreement"] == {
        "records": 40, "instances": 2209,
        "of_print_matched_records": 5147, "of_print_matched_instances": 328833,
    }
    # Reconciliation: tiers partition both denominators exactly.
    assert sum(c["records"] for c in m["by_tier"].values()) == 9321
    assert sum(c["instances"] for c in m["by_tier"].values()) == 344229


def test_compare_snapshots_tolerates_pre_metrics_snapshots():
    """V5 weekly lane: old snapshots without detection keys still compare."""
    a9 = load("abbrv9_fresh_run")
    old = {
        "pwg_text_sha256_12": "abc123",
        "counts": {"ls_extracted": 1, "proper": 1, "improper": 0,
                   "unique": 1, "matched_records": 1, "matched_instances": 1,
                   "missed_records": 0, "missed_instances": 0,
                   "used_codes": 1},
        "unknown_codes": [],
        "unknown_codes_authority": None,
    }
    verdict = a9.compare_snapshots(old, dict(old))
    assert verdict["verdict"] == "GREEN"
