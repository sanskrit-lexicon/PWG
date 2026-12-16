# PWG matcher gold seed — labelling protocol (ruled 15-12-2026)

_Created: 15-12-2026 · Last updated: 15-12-2026_

Ruling: MG, interactive session 15-12-2026 (“rule the matcher gold-seed
labelling protocol … interactive”), closing the protocol leg of Uprava GTD
`ZKQ`. Sampler built same pass by Muse Ember 1.1 Free
(`opencode/muse-ember-1.1-free`):
[`abbrv10_seed_sampler.py`](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwg_dhaval/abbrvwork/abbrv10_seed_sampler.py).
Parent measurement note:
[`abbrv_detection_metrics_2026-12-15.md`](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwg_dhaval/abbrvwork/abbrv_detection_metrics_2026-12-15.md)
(PR [#323](https://github.com/sanskrit-lexicon/PWG/pull/323)).

## Ruled protocol (4 forks, all recommended options chosen)

| fork | ruling | consequence accepted |
|---|---|---|
| Seed size | **600 stratified** | weak 200 + normalized 100 + exact control 100 + miss 200; tier precision ±7–10pp (95% CI); ~40–60 min adjudication sitting |
| Blinding | **Blind to tier** | sheet hides tier/match-type/shadow candidate within matched strata; misses are inherently recognisable (different task) — stated, not hidden |
| Miss stratum | **Included (recall side)** | miss verdicts recoverable/irreducible make recall and F0.5 estimable |
| Corpus surface | **Frozen corpus** | committed `sortedcrefs.txt` × `pwgbib14_roman.txt` (9,321 forms / 344,229 instances), byte-stable and CI-recomputable; authority tier deferred to a fresh-surface reseed under this identical protocol (authority = 3.38% of fresh instances, measured 15-12-2026) |

Sampling discipline: deterministic `random.Random(20261215)`; strata
sampled in order weak → normalized → exact → miss; master shuffle, then
IDs `S001…S600`. **Refinement recorded at build (measurement-driven):**
the ruling foresaw shadow-disagreement forms leading the weak stratum;
measured on the frozen corpus they span assigned tiers (40 forms /
2,209 instances = **23 weak-assigned + 17 normalized-assigned**, 0 exact —
the two `H.` forms alone carry 1,946 instances). They are therefore
certainty-included **first within their assigned tier's seats** (weak
200 = 23 shadow + 177 RNG; normalized 100 = 17 shadow + 83 RNG), so the
sample contains the full 40-form shadow census. The scorer keeps them
out of the RNG tier estimates and folds their exact correct mass into
overall TP — certainty inclusion never silently biases a tier rate.

## Instruments

- [`sheet.tsv`](sheet.tsv) — blind adjudication sheet. Columns:
  `sample_id, form, instances, assigned_code, assigned_expansion,
  verdict, correct_code_if_known`. Verdict vocabulary: matched forms —
  `correct | wrong | no_correct_code | unsure`; miss forms —
  `recoverable | irreducible | unsure` (recoverable = a correct
  bibliography code exists for this form). Copy to `adjudicated.tsv`,
  fill `verdict` (+ `correct_code_if_known` when wrong/recoverable),
  never edit other columns.
- [`key.tsv`](key.tsv) — scoring key: tier, match type, shadow candidate,
  and stratum population totals (denominators). **Do not open while
  adjudicating.**

## Estimators (scorer: `abbrv10_seed_sampler.py --score adjudicated.tsv`)

- Per-tier precision = correct / judged over the tier's **RNG-sampled**
  rows (correct+wrong+no_correct_code; `unsure` excluded from the
  denominator, counted and reported). The 40 shadow-census forms are
  reported as their own subgroup (forms + instances) and folded into
  overall TP by exact accounting: tier RNG precision × non-shadow
  population + census correct mass.
- Miss recoverable share = recoverable / judged misses.
- Overall precision/recall/F0.5: stratum-weighted by frozen population
  totals, reported **instance-weighted and form-weighted separately**,
  denominators stated (matched population 5,147 forms / 328,833
  instances; miss population 4,174 / 15,396). F0.5 = BEA-2019
  precision-weighted shape (β=0.5):
  [Bryant, Felice, Andersen & Briscoe 2019, W19-4406](https://aclanthology.org/W19-4406/)
  (live-verified 15-12-2026). Wilson 95% intervals per stratum proportion.
- Channels: single human adjudicator (MG) — reports are human-only
  labels; no model×human agreement figure is produced by this seed.

## Status

Sampler + scorer built and test-pinned 15-12-2026 (PR
[#324](https://github.com/sanskrit-lexicon/PWG/pull/324)). Adjudication
sitting executed 15–16-12-2026 under GTD `ZL8` (600/600 verdicts in
`adjudicated.tsv`): exact/normalized precision 1.000 in-sample, weak
0.791, miss recoverable share 1/199; instance-weighted F0.5 0.9805,
form-weighted 0.8474 — full numbers, denominators, and the `?`-flag
sensitivity bound in [`RESULTS.md`](RESULTS.md).

_Dr. Mārcis Gasūns_
