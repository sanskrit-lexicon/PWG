# PLAN — PWG thin support for preface enrichment P0

_Created: 24-07-2026 · Last updated: 09-12-2026_

**Parent:** [csl-guides PLAN P0](https://github.com/sanskrit-lexicon/csl-guides/blob/main/docs/plans/PLAN_csl-guides_preface_enrichment_P0_2026-07.md)  
**Ruling R11:** thin support only — METHODS note + sample spot-check.

## Goal

Confirm PWG pref pages remain the source of truth for expansions used by the csl-guides legend emit; document the join; spot-check a small sample of legend keys against `prefaces/`.

## Wave-1 work

1. METHODS.md: paragraph linking csl-guides legend store + naming authority.
2. Spot-check ≥10 keys from `pwg_legend.json` (once emitted) against `pwgpref*.md`.
3. No bulk key rewrites unless a named handoff says so.

## Non-goals

FAIR Zenodo cut; residual align wave; EN/RU expansion rewrites.

## Status (09-12-2026)

1. ✅ done 05-09-2026 — METHODS.md § [Legend store join](https://github.com/sanskrit-lexicon/PWG/blob/main/prefaces/METHODS.md).
2. ✅ done — 12-row sample 24-07/28-07-2026; full-population census 09-12-2026 via
   [prefaces/spot_check_legend.py](https://github.com/sanskrit-lexicon/PWG/blob/main/prefaces/spot_check_legend.py)
   (395 rows: 0 at the recorded line, 374 line-drifted, 20 variant-resolved, 1 unresolvable key).
3. n/a — no bulk key rewrites performed.

---

_Dr. Mārcis Gasūns_
