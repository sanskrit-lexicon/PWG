# PWG research agenda v2 — post-execution delta memo

_Created: 16-12-2026 · Last updated: 16-12-2026_

**Provenance:** authored by GLM 5.3 Flash (`zai-coding-plan/glm-5.3-flash`), 16-12-2026, per the /dh-memo spec (H265 fleet descendant), v2-refresh scope ruled interactively by MG 16-12-2026: **a delta memo, not a rewrite** — v1 ([docs/PWG_RESEARCH_AGENDA.md](https://github.com/sanskrit-lexicon/PWG/blob/main/docs/PWG_RESEARCH_AGENDA.md)) is preserved verbatim and nothing in it is edited except a v2 pointer. This memo anchors the execution verdicts that landed 12–16-12-2026, adds four genuinely-new post-execution hypotheses (**PWG-H10…H13** — none a reword; nearest-ID-plus-delta cited per entry), three viz deltas, and the refreshed backlog. Ground truth = `origin/main` @ `9cefec7` (#331, 16-12-2026) — read from a fresh fetch, not the stale local tree; every number below is quoted from committed artifacts verified in the tree today. Memo-only: no pipeline was run and no `data/` layer was mutated. ACL citations: live-fetched this session (marked *fetched 16-12*); everything else reused from v1/H265 or from in-repo records that already live-verified their citation (marked).

_Dr. Mārcis Gasūns_

## 1. Executive summary (delta)

Five highest-leverage moves since v1, priority-tagged:

- **P0 (verdicts):** Three of nine v1 hypotheses executed TRUE in four days — H1 (15,301 conversions ≥ the pre-registered 15,000 floor, 0 regressions), H2 (top-decile 63.5%, Gini 0.746, projection ρ = −0.6555), H6 (395/395 anchors + a proven both-ways drift gate). The agenda format works; the backlog below re-ranks what is left ([§2](#2-verdict-table--what-drained-since-12-12)).
- **P0 (measurement):** The matcher now has a **frozen 600-form human-adjudicated gold seed** (MG, 15–16-12): instance F0.5 **0.9805**, form F0.5 **0.8474**, weak-tier P **0.791**, miss recoverable **1/199** — under the BEA-2019 F0.5 detection protocol. Every future matcher change is now a number ([§5](#5-acl-crosswalk-delta), PWG-H11).
- **P1 (last clean miss class):** The ZN5 census (#331) measured *why* the misses miss: the `prose_work` class (works cited without a siglum) is ~524 forms (Wilson 361–747) with a draft conversion list pending MG's ruling — PWG-H11 converts it at measured precision.
- **P1 (reproducibility):** abbrv9's fresh-run drift machinery (snapshots + RED/YELLOW/GREEN verdicts) is landed but ledger-less — PWG-H10 turns it into the resource paper's reproducibility section.
- **P2 (second concentration law):** PWG-H12 generalises H2's concentration result from citation mass to editorial effort over the 113-folder `pwgissues/` correction history.

## 2. Verdict table — what drained since 12-12

| v1 item | v1 claim (abridged) | Status | Evidence (all committed) |
|---|---|---|---|
| **PWG-H1** | W3 decisioned tail converts ≥15,000 instances | **✅ TRUE** (13-12, [H8894](https://github.com/gasyoun/Uprava/blob/main/handoffs/archive/H8894-GLM_PWG_w3-bibliography-h1_13.12.26.md)) | 13 triage-decisioned works added through the concat sources: unmatched 30,821 → **15,520** (**15,301** converted ≥ the 15,000 floor), 0 regressions; records 422 → 435 (411 used). Report: [abbrv_w3_additions_H8894_2026-12-13.md](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwg_dhaval/abbrvwork/abbrv_w3_additions_H8894_2026-12-13.md) |
| **PWG-H2** | Uncovered citations concentrated; replicate full-dictionary | **✅ TRUE** (both legs; 13-12, [H8898](https://github.com/gasyoun/Uprava/blob/main/handoffs/archive/H8898-GLM_PWG_h2-concentration-v2_13.12.26.md)) | Top decile (n=46) carries **63.5%** of the 5,297 uncovered mass (Wilson [62.2–64.8]% vs the ≥40% bar); Gini **0.746**; Spearman ρ **−0.6555** over the 257/463 joined works (rank-1 = most-uncovered ⇒ highest full-dict counts). Record: [docs/H2_CONCENTRATION_13-12-2026.md](https://github.com/sanskrit-lexicon/PWG/blob/main/docs/H2_CONCENTRATION_13-12-2026.md); figure: [docs/viz/uncovered_rank.svg](https://github.com/sanskrit-lexicon/PWG/blob/main/docs/viz/uncovered_rank.svg) |
| **PWG-H6** | Legend line-drift deterministic, re-anchorable ≥95% | **✅ TRUE** (13-12, [H8899](https://github.com/gasyoun/Uprava/blob/main/handoffs/archive/H8899-GLM_PWG_h6-legend-reanchor_13.12.26.md)) | 394/395 re-derived deterministically, then **395/395** after `Yaj. V.` resolved as a transliteration variant (`Jaǵ. V.`, `pwgpref09.md:15`); content-parity gate proven positive AND by negative control; headword-locus uplift 14-12 (#305). Records: [docs/H6_REANCHOR_13-12-2026.md](https://github.com/sanskrit-lexicon/PWG/blob/main/docs/H6_REANCHOR_13-12-2026.md), [prefaces/legend_anchors.json](https://github.com/sanskrit-lexicon/PWG/blob/main/prefaces/legend_anchors.json) |
| **PWG-H3** | Cut mass is corpus-live | OPEN, unblocked | kosha grid + csl-guides feed both committed and registered; the join itself (rank 2 below) has not run |
| **PWG-H4** | Verb classifications disagree per prefix | OPEN, fixture gate | `verbs01a` fixture freeze still owed (bughunt F3) |
| **PWG-H5** | Cyrillic mechanically restorable ≥80% | OPEN, human gate | PNG→gold transcription lane `@DECIDE` still pending (§8) |
| **PWG-H7** | Entry density carries production history | OPEN | pagecolumn layer committed; no analysis run |
| **PWG-H8** | Composite tags dominant residual class | **PARTIALLY SUPPORTED** (sample-level) | ZN5 (#331) measured the judged-miss sample: composite = largest shape class, **92/198 forms (46.5%)**, pop. est. ~1,930 forms [1,646–2,219] / ~4,884 instances — supports the dominance claim; the ≥5,000-conversion target stays open |
| **PWG-H9** | Authority closes the tail, not the head | PARTIALLY INFORMED | #323 measured authority-reattribution harm **0/530,206** instances; the rank-share curve verdict is still open |

**Drained beyond the memo** (ground truth v1 could not have cited): the frozen gold seed + adjudication ([matcher_seed_2026/RESULTS.md](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwg_dhaval/abbrvwork/matcher_seed_2026/RESULTS.md)); the ZN5 miss census ([abbrv_zn5_ncc_census_2026-12-16.md](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwg_dhaval/abbrvwork/abbrv_zn5_ncc_census_2026-12-16.md)); the pwgbib overlay collapse 251 → 216 → **43 rows** (bughunt S1/O1/O1b, gate now wired into [tests/test_pwgbib_chain_gate.py](https://github.com/sanskrit-lexicon/PWG/blob/main/tests/test_pwgbib_chain_gate.py)); fresh-run drift machinery (#322/#323); detection metrics with stated denominators (frozen corpus: 55.22% of forms / 95.53% of instances covered; weak tier = 11.56% of matched instances).

*Notation warning:* the 14-12 bughunt minted its own validator numbering **V1–V8** (changelog validator = bughunt-V1, matcher-drift gate = bughunt-V2, …), colliding with the memo's viz numbering. In this memo series "V# without prefix" always means the **viz** series (V1–V6 in v1, V7–V9 here); bughunt items are cited as "bughunt-V#".

## 3. New testable hypotheses

Statistics convention per v1 (Wilson 95% CI; human-labeled samples frozen gold + κ + P/R/F1; work-family vs cleaned-string `<ls>` discipline per H2874).

**PWG-H10 — Fresh-run drift is bounded and attributable.**
- *Claim:* ≥4 consecutive fresh runs of [abbrv9_fresh_run.py](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwg_dhaval/abbrvwork/abbrv9_fresh_run.py) over the same `pwg.txt` produce byte-identical snapshots (GREEN verdicts), and every non-GREEN verdict is attributable to a declared input change (text fingerprint, bibliography rows, alias table) — unattributable output drift never occurs.
- *Data:* the snapshot/verdict machinery landed in #322/#323 (`--json-out` snapshot: pwg.txt fingerprint + stage counts + sorted unknown-code sets; `--compare PREV` verdicts). Seeded 15-12: GREEN re-compare over csl-orig `pwg.txt` (54,603,996 bytes, sha256 `39ba1f78493f`; 804,017 `<ls>`, 4,350 unique forms, authority residual 2,562 unknown codes / 18,102 instances). The weekly lane install is GTD `ZK9` (unblocked: #322 merged).
- *Method:* snapshot-history ledger; run-pair diff; on YELLOW/RED, diff the declared inputs and assert the attribution (fingerprint change ⇒ text moved). A RED on new unknown codes stays human-review-gated by the existing bughunt-V2 identity pin ([tests/test_matcher_drift_gate.py](https://github.com/sanskrit-lexicon/PWG/blob/main/tests/test_matcher_drift_gate.py)).
- *Output:* a dated drift ledger (one row per weekly run) + measured GREEN rate.
- *Research read:* reproducibility/reporting rigor per Dodge et al. [D19-1224](https://aclanthology.org/D19-1224/) (*fetched 16-12*): the checklist asks for exactly this — stated denominators, stability across runs, attributable deltas. The resource paper's reproducibility section writes itself from the ledger.
- *Learner read:* a visible data-freshness/stability stamp behind every citation tooltip — "this resolution is from corpus state X, verified stable".
- *Nearest ID:* none in v1 — delta: v1's hypotheses measured the matcher **statically**; H10 measures its **temporal determinism** (bughunt-V2 pins commit-level identity; H10 pins run-level).
- *Readiness:* high — tooling landed; only the ZK9 lane install + ledger discipline remain.

**PWG-H11 — ZN5 prose-work additions convert the last clean miss class at measured precision.**
- *Claim:* After MG rules triage list A (~12–25 `prose_work` rows, H8894 pattern), ≥300 of the ~524 prose_work-class miss forms (Wilson pop. 361–747) convert with 0 regressions on the frozen split, instance F0.5 holds ≥0.97, weak-tier precision is non-inferior to the measured 0.791 (Wilson-margin test), and re-running the ZN5 census shrinks the class's population estimate from ~524 to ≤200.
- *Data:* [zn5_ncc_census.tsv](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwg_dhaval/abbrvwork/matcher_seed_2026/zn5_ncc_census.tsv) (198 irreducible miss forms / 531 instances, shape-labelled, NCC-tiered against the 152,526-record works catalogue) + [adjudicated.tsv](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwg_dhaval/abbrvwork/matcher_seed_2026/adjudicated.tsv) (frozen gold) + the concat_roman.py bibliography sources (never hand-edited).
- *Method:* bibliography addition via the H8894 pattern → matcher re-run → frozen-split delta table (W1 pattern); re-run [abbrv11_zn5_ncc_census.py](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwg_dhaval/abbrvwork/abbrv11_zn5_ncc_census.py) for the class-shrink measurement; MG re-sits only on seed rows whose assignment changed (ZL8 pattern, 600-form precedent).
- *Output:* conversion table + re-scored per-tier precision + shrunk census estimate.
- *Research read:* a measured quality uplift of reference resolution on a frozen human gold under the BEA-2019 F0.5 protocol (Bryant et al., [W19-4406](https://aclanthology.org/W19-4406/), live-verified in-repo 15-12 in [RESULTS.md](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwg_dhaval/abbrvwork/matcher_seed_2026/RESULTS.md)) — the evaluation section of the resource paper.
- *Learner read:* prose-cited works start resolving — `GOLĀDHY.` alone carries 62 instances at seed row S592.
- *Nearest ID:* PWG-H1 ✅ — delta: H1 measured conversion **count** from siglum-bearing works; H11 targets the class **without** sigla (prose-cited), is pre-registered on a committed population estimate, and pre-commits non-inferiority instead of only counting.
- *Readiness:* medium-high — gated on the MG list-A ruling (@DO in the ZN5 flow); the build itself is mechanical.

**PWG-H12 — Correction effort is concentrated like citations.**
- *Claim:* Recorded change mass across the 113 `pwgissues/` folders is heavy-tailed: the top decile of folders carries ≥50% of change mass and Gini ≥0.6 — H2's concentration law replicating in the editorial dimension.
- *Data:* [pwgissues/](https://github.com/sanskrit-lexicon/PWG/tree/main/pwgissues) (113 folders; the repo's largest layer) + the readme issue index + the retro SOURCE pointers landed 14-12 (#300–#303); join key = issue number ↔ source abbreviation.
- *Method:* census parser (the v1 §5.4/rank-12 item) → per-folder change mass → rank-frequency curve + Gini, reusing the committed [build_uncovered_rank.py](https://github.com/sanskrit-lexicon/PWG/blob/main/scripts/build_uncovered_rank.py) pattern and its test-fixture discipline.
- *Output:* effort rank curve (V9 below) + a concentration verdict + the transparency page data.
- *Research read:* measured maintenance-effort allocation for a historical dictionary — paired with H2 it yields a "two concentration laws" analysis (where citations point vs where editors bled) that no comparable PWG account has.
- *Learner read:* the "messy parts of PWG, explained" transparency page, now quantified.
- *Nearest ID:* PWG-H2 ✅ — delta: H2 measured citation-target concentration; H12 measures editorial-effort concentration over a disjoint layer with the same builder pattern and the same pre-registration discipline.
- *Readiness:* high — layer committed, pointers landed; the parser is S–M effort.

**PWG-H13 — The honest overlay stays honest.**
- *Claim:* Every future bibliography insertion (H8894 pattern) grows the pwgbib curation overlay by **exactly its inserted rows** (zero renumber rows): overlay count = 43 + Σ(inserted), chain gate diff 0 — the bughunt O1b collapse (251 → 216 → 43 rows) is permanent because engine-side renumbering absorbed the noise class, not because the data stopped changing.
- *Data:* the pwgbib chain ([apply_curation.py](https://github.com/sanskrit-lexicon/PWG/tree/main/pwg_ls/pwgbib) + `verify_chain.py`, gated by [tests/test_pwgbib_chain_gate.py](https://github.com/sanskrit-lexicon/PWG/blob/main/tests/test_pwgbib_chain_gate.py)); the live probe is H11's own insertion.
- *Method:* pre/post-insertion `--derive`; assert `Δoverlay == inserted rows`; gate exit 0; pin the invariant as a test.
- *Output:* an invariant assertion in `tests/` + the measured post-H11 overlay delta.
- *Research read:* per-correction provenance verifiability — dataset-maintenance reporting hygiene in the D19-1224 sense; generalises the H6 lesson (silent drift made impossible) from legend anchors to the bibliography layer.
- *Learner read:* a stable bibliography is what keeps legend/tooltip sources stable for readers.
- *Nearest ID:* none in v1; bughunt O1b measured the collapse — delta: O1b landed a **one-time** collapse; H13 pre-registers the **invariant** and tests it at the next insertion.
- *Readiness:* high — the trigger (H11) is already backlog rank 1.

## 4. Visualisation deltas (V7–V9)

Stack per v1: committed Python builder → static SVG/HTML, table fallback, no JS framework.

**V7 — Matcher-quality panel** (upgrade: [matcher_seed_2026/RESULTS.md](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwg_dhaval/abbrvwork/matcher_seed_2026/RESULTS.md) content → new `docs/viz/matcher_quality.html`).
- *Loader:* a small emitter in [abbrv10_seed_sampler.py](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwg_dhaval/abbrvwork/abbrv10_seed_sampler.py) (`--score` already computes everything; emit JSON, SVG follows).
- *Chart:* the honest headline pair as paired bars (instance F0.5 0.9805 vs form F0.5 0.8474) + per-tier precision bars with Wilson whiskers (exact 1.000, normalized 1.000, weak 0.791, miss-recoverable 0.005).
- *Mockup:*
  ```
  F0.5  instance ████████████████████ 0.9805   (pop 328,833)
        form     █████████████████▌   0.8474   (pop 5,147)
  P     exact    ████████████████████ 1.000
        weak     ████████████████     0.791 ±.06
  ```
- *Research read:* the eval table of the resource paper, one glance, with denominators stated. *Learner read:* "how much to trust a citation tooltip" — honest, including the weak tail. *Effort:* S.

**V8 — Miss-shape taxonomy** (new `docs/viz/miss_shapes.html`).
- *Loader:* aggregate of [zn5_ncc_census.tsv](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwg_dhaval/abbrvwork/matcher_seed_2026/zn5_ncc_census.tsv) (5 shapes × forms/instances/pop. intervals).
- *Chart:* horizontal bars per shape class, sample share + population-estimate whiskers.
- *Mockup:*
  ```
  composite    ███████████ 92/198  → pop ~1,930 [1,646–2,219]
  fragment     █████       41/198  → pop ~860  [650–1,117]
  author_only  ███▌        29/198  → pop ~608  [432–841]
  prose_work   ██▌         25/198  → pop ~524  [361–747]
  coded_variant █           11/198  → pop ~231  [130–402]
  ```
- *Research read:* H8's claim, upgraded from hypothesis to measured taxonomy. *Learner read:* "why some citations can't resolve" — five named reasons instead of a black box. *Effort:* S.

**V9 — Editorial-effort rank curve** (new `docs/viz/issue_effort.html`; PWG-H12's figure).
- *Loader:* the H12 census parser output (per-folder change mass).
- *Chart:* log-log rank-frequency curve with top-decile boundary + Gini annotation — visually rhyming with the executed [V2 uncovered-rank chart](https://github.com/sanskrit-lexicon/PWG/blob/main/docs/viz/uncovered_rank.svg) so the "two concentration laws" read side by side.
- *Mockup:*
  ```
  change mass (log)  • issue190
                  •  •
               • • •      +-- top-decile ≥50%? --+
             • • • • … 113 folders
  ```
- *Research read:* the second concentration law. *Learner read:* the transparency page's figure. *Effort:* M.

*XS upgrade note:* annotate the executed V2 chart with the projection result (ρ = −0.6555, join 257/463) — a one-line builder edit, parity-gated by the existing H2 tests.

## 5. ACL crosswalk delta

v1's crosswalk rows stand unchanged (reused, not re-fetched: post-OCR rows for the RussianWords lane, datasheets [Q18-1041](https://aclanthology.org/Q18-1041/), venue liveness per [H265](https://github.com/gasyoun/Uprava/blob/main/handoffs/archive/H265-Fable_SanskritLexicography_acl-anthology-dh-standards-reverse-dict_07.07.26.md)). Two movements since:

| Method | ACL paper(s) | Committed dataset it applies to | Enables | Nearest existing practice (gap delta) |
|---|---|---|---|---|
| Detection F0.5 eval (BEA-2019 shared-task shape) | Bryant, Felice, Andersen & Briscoe, [W19-4406](https://aclanthology.org/W19-4406/) (live-verified in-repo 15-12, [RESULTS.md](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwg_dhaval/abbrvwork/matcher_seed_2026/RESULTS.md)) | frozen 600-form gold seed + scorer | **adopted 15-12** (#323/#330): per-tier precision, Wilson CIs, instance/form weighting, stated denominators — PWG-H11's protocol | v1 had no detection-metric framing at all — the largest single crosswalk movement since v1 |
| Reporting checklist / expected-validation framing | Dodge et al., [D19-1224](https://aclanthology.org/D19-1224/) (*fetched live 16-12*) | every PWG eval claim (seed metrics, H10 ledger, H13 invariant) | the resource paper's reporting/reproducibility section; the drift ledger as a reporting artifact | the CHANGELOG-ledger culture is close; no checklist-framed reporting doc exists |

**Applies to committed data now:** both rows. **What to adopt first and why:** formalize the reporting pair — [matcher_seed_2026/PROTOCOL.md](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwg_dhaval/abbrvwork/matcher_seed_2026/PROTOCOL.md) is already ~80% of a data statement, so promoting it to the v1 D19-1224 + Q18-1041 datasheet shape is an XS edit that closes v1's "PWG has no datasheet of its own" gap and gives the resource paper both citations in one artifact.

## 6. New sections delta

- **§5.5 (new) — The frozen gold seed as a transparency artifact.** *Surfaces:* how the matcher's published quality numbers were produced — 600 stratified forms (weak 200 / normalized 100 / exact 100 / miss 200), blind sheet + key + MG's 600/600 adjudication, scorer and sensitivity bounds. *Chain:* Claim "instance F0.5 = 0.9805" → Evidence: [sheet.tsv](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwg_dhaval/abbrvwork/matcher_seed_2026/sheet.tsv) / key.tsv / adjudicated.tsv + pinned test ([tests/test_matcher_gold_seed.py](https://github.com/sanskrit-lexicon/PWG/blob/main/tests/test_matcher_gold_seed.py)) → Source: [RESULTS.md](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwg_dhaval/abbrvwork/matcher_seed_2026/RESULTS.md). *Join key:* seed id (`S0xx`). *Research read:* the audit trail behind every published number. *Learner read:* the V7 panel makes the same numbers public.
- **§5.4 progress:** the pwgissues census lane advanced — retro SOURCE pointers landed 14-12 (#300–#303) and the snapshot policy was ruled (#295: pointers only, no full-text copies); the census parser (H12) remains the entry item.

## 7. Prioritised build backlog v2

Executed v1 ranks struck through; starter lines use [handoffs/](https://github.com/sanskrit-lexicon/PWG/tree/main/handoffs) (H### placeholder; not minted this session). Bughunt validators V1–V8 executed 14-15-12 were not backlog items — they are cited only as infrastructure.

| Rank | Item | Leverage | Effort | Dependencies | Owning repo | Tier | Starter line |
|---|---|---|---|---|---|---|---|
| ~~1~~ | ~~W3 bibliography additions + H1~~ | ✅ **executed TRUE 13-12** ([H8894](https://github.com/gasyoun/Uprava/blob/main/handoffs/archive/H8894-GLM_PWG_w3-bibliography-h1_13.12.26.md)) | — | — | PWG | — | — |
| ~~2~~ | ~~H2 concentration + V2~~ | ✅ executed TRUE 13-12 ([H8898](https://github.com/gasyoun/Uprava/blob/main/handoffs/archive/H8898-GLM_PWG_h2-concentration-v2_13.12.26.md)) | — | — | PWG | — | — |
| ~~3~~ | ~~H6 re-anchor + gate~~ | ✅ executed TRUE 13-12 ([H8899](https://github.com/gasyoun/Uprava/blob/main/handoffs/archive/H8899-GLM_PWG_h6-legend-reanchor_13.12.26.md)) | — | — | PWG | — | — |
| 1 | MG rules ZN5 list-A rows → PWG-H11 build + re-score | converts the last clean miss class at measured precision; closes the @DO already in the ZN5 flow | S | MG ruling; concat sources | PWG | Sonnet 5 (`claude-sonnet-5`) mechanical + MG re-sitting | `Read ~/Documents/GitHub/PWG/handoffs/H###-Sonnet_PWG_h11-zn5-convert_16.12.26.md and execute it.` |
| 2 | PWG-H3 cut-grid × attestation join | measured restoration backlog for pwg_ru | S | kosha grid + csl-guides feed (canonical, committed) | PWG | GLM 5.3 Flash (`zai-coding-plan/glm-5.3-flash`) mechanical | `Read ~/Documents/GitHub/PWG/handoffs/H###-GLM_PWG_h3-cut-attestation_16.12.26.md and execute it.` |
| 3 | pwgissues census parser + PWG-H12 + V9 | the second concentration law; transparency page | M | pointers landed (#300–#303) | PWG | Sonnet 5 (`claude-sonnet-5`) mechanical | `Read ~/Documents/GitHub/PWG/handoffs/H###-Sonnet_PWG_h12-issues-census_16.12.26.md and execute it.` |
| 4 | ZK9 lane install + PWG-H10 drift ledger | reproducibility section, written by the machine | S | #322 merged (done) | PWG + Uprava (lane) | Sonnet 5 (`claude-sonnet-5`) mechanical | `Read ~/Documents/GitHub/PWG/handoffs/H###-Sonnet_PWG_h10-drift-ledger_16.12.26.md and execute it.` |
| 5 | V7 matcher-quality panel + V8 miss-shapes | honest eval surfaces on the landing | S | scores committed | PWG | GLM 5.3 Flash (`zai-coding-plan/glm-5.3-flash`) mechanical | `Read ~/Documents/GitHub/PWG/handoffs/H###-GLM_PWG_v7-v8-viz_16.12.26.md and execute it.` |
| 6 | V1 waterfall + V6 gallery skeleton (v1 rank 5, unchanged) | surfaces two orphan layers | S | V6 text pending H5 gold lane | PWG | GLM 5.3 Flash (`zai-coding-plan/glm-5.3-flash`) mechanical | `Read ~/Documents/GitHub/PWG/handoffs/H###-GLM_PWG_v1-v6-viz_16.12.26.md and execute it.` |
| 7 | verbs01a fixture freeze (F3) → PWG-H4 κ + V5 heatmap (v1 ranks 7–8, unchanged) | first verb-layer evaluation; closes a bughunt MEDIUM | S→M | none | PWG | Sonnet 5 (`claude-sonnet-5`) → Fable 5 (`claude-fable-5`) analysis | `Read ~/Documents/GitHub/PWG/handoffs/H###-Sonnet_PWG_verbs-fixture-freeze_16.12.26.md and execute it.` |
| 8 | PWG-H7 + V4 density timeline (v1 rank 9, unchanged) | diachronic production view | S | none | PWG | GLM 5.3 Flash (`zai-coding-plan/glm-5.3-flash`) mechanical | `Read ~/Documents/GitHub/PWG/handoffs/H###-GLM_PWG_h7-density-timeline_16.12.26.md and execute it.` |
| 9 | PWG-H8 W4 composite splitter (now ZN5-informed: composite pop ~1,930 forms [1,646–2,219]) | W4 acceleration on a named class | M | ZN5 composite census + v1e text | PWG | Sonnet 5 (`claude-sonnet-5`) mechanical | `Read ~/Documents/GitHub/PWG/handoffs/H###-Sonnet_PWG_h8-composite-split_16.12.26.md and execute it.` |
| 10 | PWG-H9 rank-share verdict | verified-mode policy input | S | #323 metrics + frozen outputs | PWG | GLM 5.3 Flash (`zai-coding-plan/glm-5.3-flash`) mechanical | `Read ~/Documents/GitHub/PWG/handoffs/H###-GLM_PWG_h9-rank-share_16.12.26.md and execute it.` |
| 11 | PWG-H5 gold lane (@DECIDE) → restore | highest-novelty publication bet | M | **human gate (§8)** | PWG | Fable 5 (`claude-fable-5`) analysis-heavy | `Read ~/Documents/GitHub/PWG/handoffs/H###-Fable_PWG_h5-cyrillic-restore_16.12.26.md and execute it.` |
| 12 | Datasheet formalization (PROTOCOL.md → D19-1224/Q18-1041 shape) | closes the v1 datasheet gap, XS | XS | none | PWG | GLM 5.3 Flash (`zai-coding-plan/glm-5.3-flash`) mechanical | `Read ~/Documents/GitHub/PWG/handoffs/H###-GLM_PWG_seed-datasheet_16.12.26.md and execute it.` |

## 8. Deferred / out-of-scope appendix (delta)

**Boundary-routed (unchanged from v1, plus):**
- ZN5 parked classes — composite (92 forms, W4 split lane), fragment (41, markup lane), author_only (29, no work row; the VYĀḌI pattern) — no codes drafted; disposition per the [census doc](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwg_dhaval/abbrvwork/abbrv_zn5_ncc_census_2026-12-16.md), MG rules each addition.
- The full-set `<ls>` taxonomy classifier (GTD H5466) — builds in csl-observatory; PWG consumes.
- beaverbeard disposition (#328/#329) — third-party account matter, not a PWG data layer; excluded.

**Human gates this memo surfaces:**
- `@DECIDE` ZE0 (MG, open since 12-12) — pick the first uncovered literary source for a scans-repo build. **Evidence refresh:** the pending clause is satisfied — H2 executed 13-12 with the projection leg TRUE (ρ = −0.6555; article-subset priorities generalise dictionary-wide), so SUŚR. (286), CHĀND. UP. (191), PRAB. (170) can be ranked with the measured concentration numbers in hand. Not re-decided here; the row stays MG's.
- H5 gold-lane `@DECIDE` (carried unchanged from v1 §7) — still the one human gate on the publication bet.

**Still unverified reuse assets (unchanged):** `deepseek_pilot/` branch-only pilot; `misc/convertwork/` + `pwgheader/` Python-2 landmines — historical record only.

_Dr. Mārcis Gasūns_
