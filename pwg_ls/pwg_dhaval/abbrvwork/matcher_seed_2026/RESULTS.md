# PWG matcher gold seed — adjudication results

_Created: 16-12-2026 · Last updated: 16-12-2026_

Adjudication sitting executed interactively 15-12-2026 (batches 1–6) and
16-12-2026 (batches 7–12) under GTD `ZL8` / protocol
[`PROTOCOL.md`](PROTOCOL.md): 600 forms, blind to tier within matched
strata, frozen corpus. **Labels are MG's (single human adjudicator);
the agent only transcribed, persisted, and scored** — channels are
human-only, never human×human. Sampler/scorer:
[`abbrv10_seed_sampler.py`](../abbrv10_seed_sampler.py) (PR
[#324](https://github.com/sanskrit-lexicon/PWG/pull/324)); parent
metrics: [`abbrv_detection_metrics_2026-12-15.md`](../abbrv_detection_metrics_2026-12-15.md)
(PR [#323](https://github.com/sanskrit-lexicon/PWG/pull/323)).
Detection reporting shape: BEA-2019 F0.5 —
[Bryant, Felice, Andersen & Briscoe 2019, W19-4406](https://aclanthology.org/W19-4406/)
(live-verified 15-12-2026). Recompute anytime:
`python3 abbrv10_seed_sampler.py --score matcher_seed_2026/adjudicated.tsv`.

## Headline (frozen corpus; denominators stated)

| weighting | precision | recall | F0.5 | matched pop. | miss pop. |
|---|---|---|---|---|---|
| instance-weighted | 0.9759 | 0.9998 | **0.9805** | 328,833 instances | 15,396 |
| form-weighted | 0.8170 | 0.9950 | **0.8474** | 5,147 forms | 4,174 |

The instance headline is dominated by the exact-matched head; the form
headline exposes the weak-tier long tail. Both are the honest pair —
neither alone.

## Per-tier precision (RNG rows; shadow census separate)

| tier | judged | correct | precision | Wilson 95% |
|---|---|---|---|---|
| exact (control) | 99 (+1 unsure) | 99 | 1.000 | [0.963, 1.000] |
| normalized | 83 | 83 | 1.000 | [0.956, 1.000] |
| weak | 177 | 140 | **0.791** | [0.725, 0.844] |
| miss → recoverable share | 199 (+1 unsure) | 1 | 0.005 | [0.001, 0.028] |

- Exact/normalized stages produced **zero** wrong assignments in-sample.
- All 43 wrong assignments are weak-tier: by match type `~2`
  embedded-form 25, `~P` longest-prefix 11, `~!` alias-prefix 7. By
  assigned code: `ŚKDR.` 28 of 43 — the “X im ŚKDR” composite forms the
  embedded-form heuristic (`~2`) assigns straight to ŚKDR. are the
  single largest error class, exactly the audit-first mass §“harm-risk”
  in the metrics note predicted (weak tier = 4,499 forms / 37,998
  instances frozen).
- Misses are almost all **irreducible** (198/199 judged): only **1**
  recoverable miss in-sample (S014, `WILSON'S SĀṂKHYAKĀRASĀRA`). The
  matcher abstains overwhelmingly where no correct bibliography code
  exists — the W2 fence (“a wrong source match is worse than no
  match”) is what the system already does; recall ≈ 1 is structural,
  not a coverage boast.
- Shadow census (40 forms / 2,209 instances, certainty-included):
  34/40 forms and 2,187/2,209 instances (99.0%) correct; the 6 wrong
  shadow forms are 1-instance `~!` rows. Longest-prefix shadow
  disagreement is ambiguity mass, mostly resolved correctly by
  precedence.

## Sensitivity to `?`-flagged verdicts (stated, not smoothed)

MG marked ~61 miss verdicts “irreducible?” (doubt, but verdict as
stated stands) plus ~15 corrects with “?”. Worst-case bound if **every**
`?`-irreducible flipped to recoverable (62/199): form-weighted recall
→ ≈0.764, F0.5 → ≈0.81; instance-weighted F0.5 → ≈0.978 (miss-instance
mass is tiny). The instance headline is robust to the flags; the form
headline's honest range is **0.81–0.85**. Amendments by sample ID are
accepted until this results PR merges; scores re-run in one command.

## Caveats

- Single adjudicator (MG), no second annotator: no agreement figure is
  computable; instrument = the ruled protocol itself.
- Two `unsure` rows excluded from judged denominators (S041 miss,
  S055 exact), counted above.
- Frozen-corpus seed: authority-tier precision remains unmeasured until
  a fresh-surface reseed under the identical protocol (ruled deferral).
- `correct_code_if_known` was recorded only where MG named a code
  (S002 `N. pr. R.`, S006 `SUŚR.`, S014, S074 `MBH.`); “wrong X” rows
  naming the assigned code carry empty `correct_code`.

_Dr. Mārcis Gasūns_
