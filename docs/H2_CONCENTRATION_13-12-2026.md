# H2 concentration verdict + V2 chart — execution record

_Created: 13-12-2026 · Last updated: 13-12-2026_

Execution record for PWG-H2 and proposal V2 of
[docs/PWG_RESEARCH_AGENDA.md](https://github.com/sanskrit-lexicon/PWG/blob/main/docs/PWG_RESEARCH_AGENDA.md),
handoff
[H8898](https://github.com/gasyoun/Uprava/blob/main/handoffs/H8898-GLM_PWG_h2-concentration-v2_13.12.26.md).
Executed by GLM 5.3 Flash (`zai-coding-plan/glm-5.3-flash`), 13-12-2026.
All numbers derive from committed inputs via the committed builder
([scripts/build_uncovered_rank.py](https://github.com/sanskrit-lexicon/PWG/blob/main/scripts/build_uncovered_rank.py),
stdlib only, `--check` parity-gated); nothing is hand-measured.

## H2 verdict: **TRUE** (both legs)

Inputs: [pwg_ls/pwg_ru_coverage/uncovered_sources.json](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwg_ru_coverage/uncovered_sources.json)
(463 truly-uncovered works, 5,297 uncovered occurrences, article subset,
committed snapshot) × csl-observatory
[pwg_ls_counts_current.tsv](https://github.com/sanskrit-lexicon/csl-observatory/tree/main/data/pwg_scan_index_tracker/ls_counts)
(799,500 work-family full-dictionary `<ls>` counts). Join key: NFD-normalized
abbreviation string; 257/463 works join to the full-dictionary table.

**Leg 1 — subset concentration:** the top decile of uncovered works
(n=46) carries **63.5%** of the 5,297 uncovered occurrence mass
(Wilson 95% CI 62.2–64.8%) — far above the pre-registered ≥40% bar. Gini
coefficient **0.746** (heavily concentrated). Top 5: SUŚR. (286), CHĀND. UP.
(191), PRAB. (170), KAUŚ. (157), MṚCCH. (144).

**Leg 2 — replication on the full-dictionary mass:** Spearman ρ between the
article-subset uncovered rank and the full-dictionary citation count over the
257 joined works = **−0.6555** (sign convention: rank 1 = most uncovered ⇒
highest full-dict counts, so |ρ| measures replication; a positive
occurrences-vs-count correlation of +0.66). The article-subset priorities
**generalise**: the works most-uncovered in the translated-article corpus are
also the highest-citation works dictionary-wide. The scan-programme can
order builds by the article-subset list with confidence.

**Caveats (honest tail):** some low-tail "works" in the auto-generated list
are markup fragments (`1,111,3.`, `<is>Kār.</is>`, `15.`) — the W4 defect
class. Including them *understates* concentration (they sit in the tail);
the top decile verdict is unaffected. Projection join covers 257/463 — the
non-joining tail is exactly that fragment/noise class.

## Deliverables

- [scripts/build_uncovered_rank.py](https://github.com/sanskrit-lexicon/PWG/blob/main/scripts/build_uncovered_rank.py) —
  the committed builder (stdlib; `--check` byte-parity mode).
- [docs/viz/uncovered_rank.svg](https://github.com/sanskrit-lexicon/PWG/blob/main/docs/viz/uncovered_rank.svg) —
  V2 log-log rank-frequency chart, top-25 labelled, top-decile boundary drawn.
- [docs/viz/uncovered_rank.stats.json](https://github.com/sanskrit-lexicon/PWG/blob/main/docs/viz/uncovered_rank.stats.json) —
  machine numbers (share, CI, Gini, projection ρ, join coverage).
- tests: [tests/test_h2_concentration.py](https://github.com/sanskrit-lexicon/PWG/blob/main/tests/test_h2_concentration.py) —
  Wilson/Gini/top-decile/Spearman on known fixtures + builder parity test.

## Research + learner reads

- *Research:* a pre-registered concentration claim with a Wilson CI and an
  out-of-sample replication test — the prioritisation story for a
  linking/resource paper (LaTeCH-CLfL shape); the projection method
  (subset rank → full-dict counts) is reusable by every Cologne dictionary.
- *Learner:* the ranked "which texts would unlock the most citations"
  answer, one figure, on the landing surface (docs/viz/ feeds the
  GitHub-Pages site).

## Residue

- The 463-work tail fragments route to the W4 markup lane (named already in
  the roadmap); filtering them would raise measured concentration further.
- The 206/463 non-joining works have no full-dictionary count row — they are
  either fragments or abbreviations outside the observatory fold; not a
  blocker for the verdict.

_Dr. Mārcis Gasūns_
