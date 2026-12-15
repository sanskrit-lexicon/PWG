# Abbreviation matcher — detection metrics (acl-uplift shape 2)

_Created: 15-12-2026 · Last updated: 15-12-2026_

Executed by Muse Ember 1.1 Free (`opencode/muse-ember-1.1-free`) under
`/acl-uplift codebase` (PWG repo; no Veche paper row is owned by this repo —
A69 was uplifted shape-4 in csl-observatory 05-10-2026, A33/A56 live in
SanskritLexicography/kosha). This note is the results doc for the
field-standard-metrics extension of the committed eval script
[`abbrv9_fresh_run.py`](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwg_dhaval/abbrvwork/abbrv9_fresh_run.py);
every number below is recomputable from that script (frozen surface) or from
a fresh run over csl-orig `pwg.txt` (live surface). Denominators are stated
per surface and the two surfaces are **never pooled** (H800
denominator-artifact lesson): the frozen corpus is the 2016-17 AS-script
scrape (9,321 unique cleaned forms / 344,229 proper instances), the fresh
surface is the current roman `pwg.txt` scrape (4,350 forms / 567,462 proper
instances, `n=` split attribute dropped as in abbrv0).

## Fences quoted (Phase 0)

- Roadmap W2: “Use `levenshtein.py` only to propose candidates into a review
  file, never to auto-accept: **a wrong source match is worse than no
  match**” — hence precision-weighted reporting (the F0.5 shape), never a
  recall-chasing headline.
- Roadmap non-goals: “No silent fuzzy matching.”
- Two-gates principle (H825 pattern): the frozen-split counts
  ([`tests/test_abbrv_pipeline.py`](https://github.com/sanskrit-lexicon/PWG/blob/main/tests/test_abbrv_pipeline.py)),
  the V2 unknown-identity gate
  ([`tests/test_matcher_drift_gate.py`](https://github.com/sanskrit-lexicon/PWG/blob/main/tests/test_matcher_drift_gate.py))
  and the V5 drift verdicts are **hard shipping gates and are unchanged**;
  detection metrics are research reporting layered beside them. Matcher
  logic (`abbrv4.py`) is untouched — this is a reporting transform, so no
  gate moves.

## Why F0.5 is named but not computed (honest caveat)

Field-standard detection reporting (BEA-2019: systems “evaluated in terms of
ERRANT F0.5” — [Bryant, Felice, Andersen & Briscoe 2019, ACL Anthology
W19-4406](https://aclanthology.org/W19-4406/), live-verified 15-12-2026)
needs an adjudicated gold seed of correct/incorrect
assignments. This repo has none for matcher correctness: reviewed rows exist
only inside prose status notes (e.g. “seven reviewed rows, all correct”,
W2 11-12-2026). Fabricating precision/recall against the matcher's own
output would be circular, so this pass reports **coverage**
(matched share — explicitly *not* recall), per-tier mass, and gold-free harm
metrics, and specifies the seed as the follow-up (Uprava GTD row, human
adjudication — `@DECIDE`-class judgement stays human). Exact-tier (`=`, `=!`)
rows are identity matches against the bibliography code list; every weaker
tier is unvalidated until that seed exists.

## Frozen corpus (CI-pinned surface)

`sortedcrefs.txt` × `pwgbib14_roman.txt`, default no-authority `abbrv4` run.
Pinned by
[`tests/test_matcher_detection_metrics.py`](https://github.com/sanskrit-lexicon/PWG/blob/main/tests/test_matcher_detection_metrics.py).

| tier | records (forms) | instances | share of 344,229 proper instances |
|---|---|---|---|
| exact (`=`, `=!`) | 279 | 275,394 | 80.01 % |
| normalized (`=N`, `~`, `~N`, `=RN`) | 369 | 15,441 | 4.49 % |
| weak (`~P`, `~!`, `~2`; `=1` = 0 forms here) | 4,499 | 37,998 | 11.04 % |
| miss | 4,174 | 15,396 | 4.47 % |

- Coverage: **55.22 % of forms** (5,147/9,321) but **95.53 % of instances**
  (328,833/344,229) — the head is exact-matched; the long tail of rare forms
  is where misses live. Reporting either number alone would mislead.
- Harm-risk mass: weak-tier assignments carry **37,998 instances = 11.56 %
  of matched instances** (4,499/5,147 forms). By type: `~P` longest-prefix
  3,100 forms / 28,625 instances; `~!` alias-prefix 727 / 7,654; `~2`
  embedded-form 672 / 1,719. Under the W2 fence these are the rows a
  precision audit reads first.
- Shadow disagreement (gold-free ambiguity metric): on **40/5,147
  print-matched forms (2,209/328,833 instances, 0.67 %)** the independent
  longest-token-prefix candidate differs from the code `abbrv4` precedence
  assigned — attribution there is decided by stage order, correctness
  unvalidated either way.

## Fresh run (live surface, 15-12-2026)

`abbrv9_fresh_run.py` over csl-orig `v02/pwg/pwg.txt` (54,603,996 bytes,
sha256 `39ba1f78493f…` — the same fingerprint the V5 weekly snapshot seeded
15-12-2026), ± verified authority (`pwgbib_input.txt`, verified mode).
Denominators: 4,350 unique cleaned forms / 567,462 proper instances.

| tier | records | instances (print-only) | instances (+verified authority) |
|---|---|---|---|
| exact | 274 | 430,036 (75.78 %) | 430,036 |
| normalized | 493 | 76,554 (13.49 %) | 76,554 |
| weak | 780 | 23,616 (4.16 %) | 23,616 |
| authority (`=A`, `~A`, `~AP`) | — / 241 | — | 19,154 (3.38 %) |
| miss | 2,803 / 2,562 | 37,256 (6.57 %) | 18,102 (3.19 %) |

- Coverage print-only: 35.56 % of forms (1,547/4,350), 93.43 % of instances
  (530,206/567,462). With verified authority: 41.10 % of forms
  (1,788/4,350), 96.81 % of instances (549,360/567,462).
- Weak-tier harm-risk mass: 23,616 instances = **4.45 % of matched**
  print-only instances (4.30 % with authority) — much smaller than the
  frozen corpus's 11.56 %, because the live scrape's head forms dominate.
  Surfaces differ; do not trend them naively.
- Shadow disagreement (fresh): **18/1,547 forms, 8,327/530,206 instances
  (1.57 % of matched instances)**.
- Authority reattribution harm (measured, not assumed): **0/1,547 forms,
  0/530,206 instances** changed assigned code between the print-only and
  verified-authority runs — the “print matches always win” precedence claim
  verified on this surface. The check now runs in every fresh run
  (`reattribution_harm`), so a future precedence regression turns this
  number before it turns a link target.

## What ships

- `abbrv9_fresh_run.py`: `TIER_OF`, `detection_metrics()`,
  `shadow_prefix_code()`, `reattribution_harm()`, rendered
  “Detection metrics” sections, and `detection` /
  `detection_authority` blocks in the V5 snapshot JSON (backward compatible:
  pre-metrics snapshots still compare — pinned by test).
- `tests/test_matcher_detection_metrics.py`: 5 tests (synthetic unit pins
  for denominators/tiers/shadow/harm, frozen-corpus measured numbers,
  snapshot backward-compat).
- Unchanged on purpose: `abbrv4.py` matching logic, frozen split counts,
  V2 baseline, V5 verdicts, all other gates.

## Follow-up (residual)

An adjudicated matcher-correctness seed (human-labelled sample stratified
by tier, oversampling weak-tier forms) would unlock true detection
precision/recall/F0.5 in the BEA-2019 shape. Filed as a dated GTD row in
Uprava in the same pass; adjudication is a human step, seed *construction
machinery* (tier-stratified sampler in `abbrv9`) can be agent-built once
the labelling protocol is ruled.

_Dr. Mārcis Gasūns_
