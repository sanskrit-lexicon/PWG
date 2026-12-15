#!/usr/bin/env python3
# coding=utf-8
"""Matcher-correctness gold-seed sampler (acl-uplift shape 3 support).

Protocol ruled interactively by MG 15-12-2026 (Uprava GTD ZKQ):
600 forms stratified by match tier from the FROZEN corpus
(abbrvoutput/sortedcrefs.txt x pwgbib14_roman.txt, default no-authority
abbrv4 run) - weak 200, normalized 100, exact control 100, miss 200
(recall side). Shadow-disagreement forms (longest-prefix candidate !=
assigned code; measured 40 on the frozen corpus: 23 weak-assigned, 17
normalized-assigned, 0 exact) are certainty-included FIRST within their
assigned tier's seats and scored as a census subgroup, never folded
silently into the RNG tier estimates. The adjudication sheet is BLIND
to tier/match-type within matched strata (miss rows are inherently
recognisable: their task differs). Deterministic RNG seed 20261215;
sampling order weak, normalized, exact, miss (shadow-first inside each
matched tier, then RNG fill), then a master shuffle before IDs.

Usage::

    python3 abbrv10_seed_sampler.py            # (re)build sheet.tsv + key.tsv
    python3 abbrv10_seed_sampler.py --score matcher_seed_2026/adjudicated.tsv

``sheet.tsv`` is the blind adjudication instrument (verdict column:
correct | wrong | no_correct_code | unsure for matched forms;
recoverable | irreducible | unsure for misses; correct_code_if_known
free text). ``key.tsv`` is the scoring key (tier, match type, shadow
candidate, stratum population totals) - do not open it while adjudicating
beyond confirming you should not.

Estimators (--score): per-tier precision = correct / judged over the
RNG-sampled rows of the tier (correct+wrong+no_correct_code; unsure
excluded but counted and reported); shadow-census rows reported
separately and folded into overall TP by exact instance/form accounting
(tier RNG precision applied to the non-shadow population, plus the
census's own correct mass). Miss recoverable share likewise. Overall
precision/recall/F0.5 are stratum-weighted by the FROZEN population
totals (forms and instances reported separately, denominators always
stated); Wilson 95% intervals per stratum proportion. Agreement
channels are human-adjudicated only - never relabelled human x human.
"""
import argparse
import csv
import json
import math
import os
import random
import sys
from collections import Counter

import abbrv4
import abbrv9_fresh_run as a9

HERE = os.path.dirname(os.path.abspath(__file__))
OUTPUT = os.path.join(HERE, "abbrvoutput", "sortedcrefs.txt")
BIB = os.path.join(HERE, "../../pwgbib/digitization/pwgbib14_roman.txt")
OUTDIR = os.path.join(HERE, "matcher_seed_2026")
SEED = 20261215
SIZES = {"weak": 200, "normalized": 100, "exact": 100, "miss": 200}
# Sampling order is part of reproducibility: weak, normalized, exact, miss
# (shadow-first inside each matched tier, then RNG fill; miss is RNG-only).
STRATUM_ORDER = ("weak", "normalized", "exact", "miss")

KEY_FIELDS = ["sample_id", "form", "tier", "match_type", "assigned_code",
              "assigned_expansion", "shadow_code", "instances",
              "stratum_forms_total", "stratum_instances_total"]
SHEET_FIELDS = ["sample_id", "form", "instances", "assigned_code",
                "assigned_expansion", "verdict", "correct_code_if_known"]


def _cell(value):
    return str(value).replace("\t", " ").replace("\r", " ").replace("\n", " ")


def load_frozen_recs():
    """abbrv4.match over the committed sortedcrefs (default no-authority)."""
    abbrv4.Bibrec.d.clear()
    abbrv4.AUTH_INDEX.clear()
    with open(OUTPUT, encoding="utf-8") as f:
        crefs = [line.rstrip("\n").split("@") for line in f if line.strip()]
    bibrecs = abbrv4.init_bibrecs(BIB)
    return abbrv4.match(crefs, bibrecs)


def tier_of(rec):
    return a9.TIER_OF.get(rec.type, "miss" if rec.type is None else "other")


def build_sample(recs, bib_codes, sizes=SIZES, seed=SEED):
    """Deterministic stratified sample; returns (rows, population).

    rows carry sample_id (assigned after the master shuffle), form,
    tier, match_type, assigned/shadow codes, expansion, instances.
    population maps tier -> (forms_total, instances_total) over ALL recs.
    """
    rng = random.Random(seed)
    population = {}
    pools = {}
    for r in recs:
        tier = tier_of(r)
        forms, inst = population.get(tier, (0, 0))
        population[tier] = (forms + 1, inst + int(r.c))
        pools.setdefault(tier, []).append(r)

    def shadow_of(r):
        if r.bibrec is None:
            return None
        cand = a9.shadow_prefix_code(r.a, bib_codes)
        return cand if cand != r.bibrec.code else None

    selected = {}  # tier -> [rec]
    for tier in STRATUM_ORDER:
        pool = pools.get(tier, [])
        want = sizes[tier]
        by_form = {r.a: r for r in pool}
        if tier == "miss":
            chosen = rng.sample(sorted(by_form), min(want, len(pool)))
            selected[tier] = [by_form[f] for f in chosen]
            continue
        # Shadow-disagreement forms are certainty-included FIRST within
        # their assigned tier (measured frozen: weak 23, normalized 17,
        # exact 0); the scorer reports them as a census subgroup.
        shadow_forms = sorted(r.a for r in pool if shadow_of(r) is not None)
        head = [by_form[f] for f in shadow_forms[:want]]
        rest = sorted(f for f in by_form if shadow_of(by_form[f]) is None)
        fill = rng.sample(rest, max(0, want - len(head))) if rest else []
        selected[tier] = head + [by_form[f] for f in fill]

    master = []
    for tier in STRATUM_ORDER:
        for r in selected[tier]:
            master.append({
                "form": r.a,
                "tier": tier,
                "match_type": r.type or "",
                "assigned_code": a9.assigned_code(r) or "",
                "assigned_expansion": (r.bibrec.text if r.bibrec else ""),
                "shadow_code": shadow_of(r) or "",
                "instances": int(r.c),
            })
    rng.shuffle(master)
    for i, row in enumerate(master, 1):
        row["sample_id"] = f"S{i:03d}"
        row["stratum_forms_total"], row["stratum_instances_total"] = \
            population[row["tier"]]
    return master, population


def write_tsv(path, fieldnames, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, delimiter="\t",
                                lineterminator="\n", extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: _cell(row.get(k, "")) for k in fieldnames})


def read_tsv(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def wilson(k, n, z=1.959964):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


def _f05(p, r):
    if p <= 0 or r <= 0:
        return 0.0
    return 1.25 * p * r / (0.25 * p + r)


def score_adjudication(key_rows, filled_rows):
    """Per-tier precision, miss recoverable share, weighted P/R/F0.5.

    filled_rows must carry sample_id + verdict (the adjudicated sheet).
    Rows whose key shadow_code is non-empty are certainty-included
    shadow-disagreement forms: excluded from the RNG tier estimates and
    reported as a census subgroup; overall TP folds their exact correct
    mass back in (tier RNG precision applied to the non-shadow
    population only). Instance- and form-weighted estimates use the
    stratum population totals stored in the key; denominators stated.
    """
    verdicts = {row["sample_id"]: (row.get("verdict") or "").strip()
                for row in filled_rows}
    strata = {}
    shadow = {"sampled_forms": 0, "sampled_instances": 0, "unsure": 0,
              "correct_forms": 0, "correct_instances": 0,
              "judged_forms": 0}
    shadow_pop = {}  # tier -> [forms, instances] certainty-included mass
    for row in key_rows:
        tier = row["tier"]
        cell = strata.setdefault(tier, {
            "forms_total": int(row["stratum_forms_total"]),
            "instances_total": int(row["stratum_instances_total"]),
            "sampled": 0, "unsure": 0, "counts": Counter(),
        })
        cell["sampled"] += 1
        verdict = verdicts.get(row["sample_id"], "")
        if (row.get("shadow_code") or "") and tier != "miss":
            pop = shadow_pop.setdefault(tier, [0, 0])
            pop[0] += 1
            pop[1] += int(row.get("instances") or 0)
            shadow["sampled_forms"] += 1
            shadow["sampled_instances"] += int(row.get("instances") or 0)
            if verdict == "unsure":
                shadow["unsure"] += 1
            elif verdict:
                shadow["judged_forms"] += 1
                if verdict == "correct":
                    shadow["correct_forms"] += 1
                    shadow["correct_instances"] += int(row.get("instances") or 0)
            continue
        if verdict == "unsure":
            cell["unsure"] += 1
        elif verdict:
            cell["counts"][verdict] += 1

    per_tier = {}
    for tier, cell in strata.items():
        counts = cell["counts"]
        if tier == "miss":
            good = counts.get("recoverable", 0)
            judged = good + counts.get("irreducible", 0)
            label = "recoverable_share"
        else:
            good = counts.get("correct", 0)
            judged = good + counts.get("wrong", 0) \
                + counts.get("no_correct_code", 0)
            label = "precision"
        point = good / judged if judged else 0.0
        per_tier[tier] = {
            "forms_total": cell["forms_total"],
            "instances_total": cell["instances_total"],
            "sampled": cell["sampled"],
            "unsure": cell["unsure"],
            "judged": judged,
            label: point,
            label + "_wilson95": list(wilson(good, judged)),
        }

    def weighted(weight_key, est_key, census_correct, census_pop_idx):
        matched_population = 0
        tp = float(census_correct)
        for tier in ("exact", "normalized", "weak"):
            cell = per_tier[tier]
            matched_population += cell[weight_key]
            shadow_population = shadow_pop.get(tier, [0, 0])[census_pop_idx]
            tp += cell[est_key] * (cell[weight_key] - shadow_population)
        precision = tp / matched_population if matched_population else 0.0
        miss = per_tier["miss"]
        fn = miss["recoverable_share"] * miss[weight_key]
        recall = tp / (tp + fn) if (tp + fn) else 0.0
        return {
            "population_matched": matched_population,
            "population_miss": miss[weight_key],
            "precision": precision,
            "recall": recall,
            "f05": _f05(precision, recall),
        }

    return {
        "per_tier": per_tier,
        "shadow_census": shadow,
        "instance_weighted": weighted(
            "instances_total", "precision",
            shadow["correct_instances"], 1),
        "form_weighted": weighted(
            "forms_total", "precision",
            shadow["correct_forms"], 0),
        "notes": (
            "unsure excluded from judged denominators but counted; "
            "tier precision estimated from RNG rows only, shadow-census "
            "rows folded in by exact correct mass; matched positives are "
            "correct assignments, miss positives are recoverable misses "
            "(a correct code exists); F0.5 is the BEA-2019 "
            "precision-weighted shape (beta=0.5)."),
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--score", default=None, metavar="FILLED_SHEET",
                    help="adjudicated sheet.tsv to score against key.tsv")
    ap.add_argument("--key", default=os.path.join(OUTDIR, "key.tsv"))
    args = ap.parse_args()
    if args.score:
        result = score_adjudication(read_tsv(args.key), read_tsv(args.score))
        print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
        return 0
    recs = load_frozen_recs()
    rows, population = build_sample(recs, set(abbrv4.Bibrec.d))
    os.makedirs(OUTDIR, exist_ok=True)
    write_tsv(os.path.join(OUTDIR, "key.tsv"), KEY_FIELDS, rows)
    sheet = [{k: row.get(k, "") for k in SHEET_FIELDS} for row in rows]
    for row in sheet:
        row["verdict"] = ""
        row["correct_code_if_known"] = ""
    write_tsv(os.path.join(OUTDIR, "sheet.tsv"), SHEET_FIELDS, sheet)
    counts = Counter(r["tier"] for r in rows)
    print(f"wrote {OUTDIR}: {len(rows)} sampled "
          + ", ".join(f"{t}={counts[t]}" for t in STRATUM_ORDER)
          + f" (seed {SEED}; population " 
          + ", ".join(f"{t}={population[t][0]}f/{population[t][1]}i"
                      for t in sorted(population)) + ")")
    return 0


if __name__ == "__main__":
    sys.exit(main())
