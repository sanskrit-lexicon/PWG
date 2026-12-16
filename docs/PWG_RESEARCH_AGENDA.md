# PWG research agenda — DH design memo

_Created: 12-12-2026 · Last updated: 16-12-2026_

**v2 (16-12-2026):** execution verdicts (H1/H2/H6 TRUE with measured numbers), four new hypotheses (PWG-H10–H13), viz deltas V7–V9, and the refreshed backlog live in [docs/PWG_RESEARCH_AGENDA_V2_16-12-2026.md](https://github.com/sanskrit-lexicon/PWG/blob/main/docs/PWG_RESEARCH_AGENDA_V2_16-12-2026.md). The text below is preserved verbatim from the 12-12-2026 version.

**Provenance:** authored by GLM 5.3 Flash (`zai-coding-plan/glm-5.3-flash`), 12-12-2026, per the /dh-memo spec (H265 fleet descendant). Memo-only: no pipeline was run and no `data/` layer was mutated; every number below is quoted from committed artifacts verified in the tree on 12-12-2026. Programme context: [docs/ROADMAP_abbreviations_2026-12-09.md](https://github.com/sanskrit-lexicon/PWG/blob/main/docs/ROADMAP_abbreviations_2026-12-09.md) (W1–W7, live) and [docs/PIPELINE_MANUAL.md](https://github.com/sanskrit-lexicon/PWG/blob/main/docs/PIPELINE_MANUAL.md) (operator truth) are the two antecedent docs; this memo adds the **hypothesis + visualisation + method layer** they do not carry. It does not duplicate either. Venue strategy (WSC-CSDH / ISCLS / LaTeCH-CLfL liveness, verified 07-07-2026) is reused from [H265](https://github.com/gasyoun/Uprava/blob/main/handoffs/archive/H265-Fable_SanskritLexicography_acl-anthology-dh-standards-reverse-dict_07.07.26.md) rather than re-fetched.

_Dr. Mārcis Gasūns_

## 1. Executive summary

Five highest-leverage moves, priority-tagged:

- **P0 (measured apparatus):** Convert the abbreviation-matching W3 triage into falsifiable targets — the triage table already decision-marks ~16,300 unmatched instances ([PWG-H1](#2-new-testable-hypotheses)); a frozen-fixture CI gate makes every future matcher change a number, not archaeology.
- **P0 (orphan layer):** Surface the `RussianWords/` Slavic-cognate evidence dump — 52 PNG authorities + a garbled Cyrillic txt, committed since 2016, surfaced nowhere, and invisible in the digitization ([§5.1](#5-new-sections-mining-committed-but-unsurfaced-layers), PWG-H5). Highest research novelty per unit effort: mixed-script post-OCR on a 19th-c. dictionary has a direct ACL method line.
- **P1 (prioritisation math):** Prove the uncovered-citation concentration law (PWG-H2) and let it drive the sanskrit-lexicon-scans build order, instead of ad-hoc source picks.
- **P1 (consume canonical):** Join kosha's PW→PWG cut grid (H4805) to the DCS corpus-attestation feed and measure how much abridgment cut out of the living lexicon (PWG-H3) — the pwg_ru translation pipeline gets a measured backlog for free.
- **P2 (surface committed layers):** `pagecolumn/` (123,366 located entries, no consumer page), `verbs01a/` (PWG–MW verb correlation, never hypothesised), and the 113-folder `pwgissues/` correction history are three committed datasets this memo turns into sections, charts, and hypotheses (PWG-H4, PWG-H7; §5).

## 2. New testable hypotheses

All nine are new for this repo; the nearest existing hypothesis/row plus the delta is cited per entry. Statistics convention follows the org metric convention (proportions with Wilson 95% CI; human-labeled samples frozen gold + Cohen's κ + P/R/F1). Work-family vs cleaned-string `<ls>` count discipline per H2874 is respected throughout (fold by abbreviation before summing; never mix the two families).

**PWG-H1 — The W3 decisioned tail converts ≥15,000 instances.**
- *Claim:* Adding the ~15 bibliography works that [abbrv_triage_2026-12-09.md](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwg_dhaval/abbrvwork/abbrv_triage_2026-12-09.md) marks "W3" (Verz. d. Oxf. H. 7,923; SARVADARŚANAS. 1,446; KĀM. NĪTIS. 1,097; PAÑCAR. 1,093; UṆĀDIS. 944; …) converts ≥15,000 of the 31,547 default-run unmatched instances with zero regressions.
- *Data:* frozen `abbrvoutput/` outputs ([abbrvlist.txt](https://github.com/sanskrit-lexicon/PWG/tree/main/pwg_ls/pwg_dhaval/abbrvwork/abbrvoutput), `matchcrefs.txt`, `sortedcrefs.txt`) + [abbrvaliases.tsv](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwg_dhaval/abbrvwork/abbrvaliases.tsv); bibliography via the cp1252 originals + `concat_roman.py` (never hand-edited).
- *Method:* matcher re-run on frozen inputs; per-mapping review file; fixture test asserting the before/after split (W1 pattern, already in `tests/`).
- *Output:* measured delta table + a CI-asserted fixture count.
- *Research read:* reproducible reference-resolution reporting for a resource paper (LaTeCH-CLfL resource framing).
- *Learner read:* every converted instance is a tooltip that resolves while reading a PWG entry.
- *Nearest ID:* ROADMAP W2/W3 status rows — delta: the roadmap states direction; this fixes a numeric floor on the decisioned rows.
- *Readiness:* high — inputs frozen, triage committed.

**PWG-H2 — Uncovered citations are concentrated, not diffuse.**
- *Claim:* The top decile of the 463 truly-uncovered works covers ≥40% of the 5,297 uncovered occurrence mass (the visible top-20 already sum to 2,324 = 43.9% of the table's stated total), and the concentration replicates on the full-dictionary `<ls>` mass (799,500 work-family current, [csl-observatory ls_counts](https://github.com/sanskrit-lexicon/csl-observatory/tree/main/data/pwg_scan_index_tracker/ls_counts)).
- *Data:* [uncovered_sources.json](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwg_ru_coverage/uncovered_sources.json) (article subset; join key = abbreviation string, work-family fold) × csl-observatory ls_counts (same key).
- *Method:* rank-frequency curve + Gini/top-decile share; subset→full-dictionary projection test.
- *Output:* log-log concentration figure; verdict on whether article-subset priorities generalise.
- *Research read:* prioritisation methodology for digitisation campaigns — standard linking/resource-coverage analysis, publishable.
- *Learner read:* a ranked "which texts would unlock the most citations" answer for the scan programme.
- *Nearest ID:* csl-guides GH-4 (95.3% legend exposure, corpus-wide) — delta: GH-4 measures legend documentation, this measures link-target coverage + concentration; both over the same `<ls>` universe.
- *Readiness:* high — both datasets committed.

**PWG-H3 — Kurzfassung cuts removed living words.**
- *Claim:* Of the 45,382 headwords present only in PW (not PWG) per kosha's H4805 cut grid, ≥20% carry DCS corpus attestation ≥5 tokens — i.e., the abridgment cut content that the corpus still uses.
- *Data:* kosha [`pw_pwg_headword_grid.tsv`](https://github.com/gasyoun/kosha) (canonical; join key SLP1 headword) × csl-guides corpus-attestation feed (83,277 DCS lemmas; join key SLP1 lemma). Consume both, never re-derive.
- *Method:* join + attested-share with Wilson CI; cut-first ranking preserved.
- *Output:* attested-cut-share figure + a restoration-candidate TSV ranked by attestation.
- *Research read:* quantified abridgment loss for a major 19th-c. dictionary — novel in Sanskrit lexicography, fits the historical-lexicography venues.
- *Learner read:* the pwg_ru translation pipeline gets a measured, corpus-ranked backlog of "words PWG doesn't have".
- *Nearest ID:* H4805 (kosha PR #597) — delta: H4805 measured *that* PW cut; this tests whether the cut mass is corpus-live.
- *Readiness:* high — both sides committed and registered.

**PWG-H4 — PWG and MW verb classifications disagree systematically per prefix.**
- *Claim:* Over shared k1 keys, PWG–MW verb-category agreement (genuine root / derived / preverb / gati / nominal) is measurable with κ < 1 and the disagreement concentrates in specific upasargas (a per-prefix confusion matrix, not noise).
- *Data:* [verbs01a/](https://github.com/sanskrit-lexicon/PWG/tree/main/verbs01a) 5-field records (k1, L, category, cps, parse) + MW verb records from its frozen `mwverbs.txt` fixture (needs a frozen fixture first — redo.sh is currently broken per the [bughunt F3](https://github.com/sanskrit-lexicon/PWG/blob/main/BUGHUNT-FINDINGS-PWG-05.11.2026.md) dead source-path finding).
- *Method:* paired categorical agreement — Cohen's κ over the shared-key sample + per-prefix confusion table; ≥100-token frozen gold re-check for the parse field (κ + P/R/F1).
- *Output:* κ + prefix-skew table + heatmap-ready TSV.
- *Research read:* cross-lexicon morphological-classification comparison; the first evaluation of this layer anywhere in the estate.
- *Learner read:* learners see where PWG and MW genuinely classify a verb differently, instead of silently trusting one.
- *Nearest ID:* none (verbs01a carries a readme, not a hypothesis) — delta: first hypothesis over the verb layer.
- *Readiness:* medium — fixture-freeze of MW side required first.

**PWG-H5 — The garbled Cyrillic layer is mechanically restorable.**
- *Claim:* The Cyrillic in [RussianWords/52-Russian-etym-in-PWG.txt](https://github.com/sanskrit-lexicon/PWG/blob/main/RussianWords/52-Russian-etym-in-PWG.txt) is damaged by a small systematic substitution set (visible: `жз-ъкъ`, `къ`, `льгъкъ`, `сладъкъ`, `овъ` where Old-Russian cognate forms should be), so ≥80% of damaged tokens restore mechanically against the 52 PNG authorities + pre-reform orthography patterns.
- *Data:* [RussianWords/](https://github.com/sanskrit-lexicon/PWG/tree/main/RussianWords) — PNGs are the authority (PIPELINE_MANUAL verdict); the txt is the damaged evidence.
- *Method:* post-OCR correction as translation (ACL precedent, [§4](#4-acl-anthology-method-crosswalk)): derive the substitution map, restore, score CER before/after on a frozen N≥100-token gold transcribed from PNGs (gold pass human-gated if the PNG lane stalls; κ + P/R/F1 reported).
- *Output:* substitution map + corrected TSV + CER table.
- *Research read:* mixed-script post-OCR inside dictionary etymologies — the layer is unique to PWG in the org; publishable standalone.
- *Learner read:* PWG's Slavic-cognate evidence (dropped from the digitization entirely) becomes readable and searchable for Russian-speaking learners.
- *Nearest ID:* PIPELINE_MANUAL's "frozen 2016 evidence dump" row — delta: first falsifiable restoration + surfacing proposal.
- *Readiness:* medium — needs the PNG→gold transcription lane decision first (§7).

**PWG-H6 — Legend line-drift is deterministic and re-anchorable.**
- *Claim:* The 374/395 line-drifted `pwg_legend.json` anchors (09-12 census: 0 at recorded line, 374 drifted +2/+4 per file, 20 variant-resolved, 1 unresolvable) re-derive deterministically from the committed preface pages, restoring ≥95% of keys without manual re-emission.
- *Data:* [prefaces/](https://github.com/sanskrit-lexicon/PWG/tree/main/prefaces) (source of truth, per the P0 plan) × csl-guides `pwg_legend.json` (395 rows).
- *Method:* anchor re-derivation vs recorded line; success rate with Wilson CI; the census script [prefaces/spot_check_legend.py](https://github.com/sanskrit-lexicon/PWG/blob/main/prefaces/spot_check_legend.py) becomes the gate.
- *Output:* re-anchored emit + a parity test so drift can never again be silent.
- *Research read:* stable-anchor design for citable digital editions.
- *Learner read:* reading-pack tooltips stop pointing at wrong lines.
- *Nearest ID:* GTD row ZAD (csl-guides re-emit @DO) — delta: proposes the repair mechanism and a permanent gate, not a one-off manual re-emit.
- *Readiness:* high.

**PWG-H7 — Entry density carries the dictionary's production history.**
- *Claim:* Inter-volume entry density in [pagecolumn/pwg_entry_locations.tsv](https://github.com/sanskrit-lexicon/PWG/blob/main/pagecolumn/pwg_entry_locations.tsv) (123,366 entries × volume × page × column, 1855–1875 serialization) differs ≥15% between the early and late volumes, with a change-point consistent with the fascicle production history.
- *Data:* pagecolumn TSVs (committed 2026, re-runnable; 4,329 pages, 8,171 columns).
- *Method:* descriptive time-series + change-point on the per-volume entries-per-column series; homonym column as a sanity covariate.
- *Output:* density timeline figure + a one-page quantified production history.
- *Research read:* history-of-lexicography by numbers — no comparable quantitative account exists for PWG.
- *Learner read:* a "how the Petersburg dictionary was made" timeline page.
- *Nearest ID:* none (pagecolumn has no hypothesis, no consumer page) — delta: first use of the layer beyond its build verification.
- *Readiness:* high.

**PWG-H8 — Composite `<ls>` tags are the dominant residual error class.**
- *Claim:* Among unmatched references, composite tags (multiple sources in one tag, e.g. `AV. 1, 2, 3. HARIV. 12345.`) constitute the largest share of the non-W3 residue, and W4-style splitting converts ≥5,000 unmatched instances to matched with 0 regressions; the numeric-only residue (32,089) and unknowns (2,085) are reported as named irreducibles.
- *Data:* `improperrefs.txt` + `sortedcrefs.txt` ([abbrvoutput/](https://github.com/sanskrit-lexicon/PWG/tree/main/pwg_ls/pwg_dhaval/abbrvwork/abbrvoutput)) + the pwg_ls2 edition-split precedent (Ramayana: `R.` = Schlegel 1–2, Gorresio 3–7).
- *Method:* pattern census over the residue → targeted splitter on v1e text via `pwgissues/` + `lsfix2.py` → frozen-fixture delta.
- *Output:* error-class hierarchy table + measured conversion count.
- *Research read:* an error taxonomy for historical citation markup — reusable by every Cologne dictionary.
- *Learner read:* fewer dangling or wrong-source citations in reading views.
- *Nearest ID:* ROADMAP W4 — delta: fixes a falsifiable share + conversion target on a *named* error class.
- *Readiness:* medium-high — W4 lane already open.

**PWG-H9 — The authority registry closes the tail, not the head.**
- *Claim:* The csl-pywork authority (3,053 codes vs 422 print; 8,755 verified-mode instances) matches predominantly long-tail journal/catalogue citations — its rank-share curve is flatter than the bibliography's (whose top-20 unmatched alone are 55.6% of unmatched mass), i.e. the two sources are complements, not competitors.
- *Data:* [matchcrefs_authority_verified.txt](https://github.com/sanskrit-lexicon/PWG/tree/main/pwg_ls/pwg_dhaval/abbrvwork/abbrvoutput) + `sortedcrefs.txt` + the [authority crosswalk](https://github.com/sanskrit-lexicon/PWG/tree/main/pwg_ls/pwg_dhaval/abbrvwork/abbrvoutput).
- *Method:* rank-share comparison of matched instances by source rank, per-family discipline (H2874).
- *Output:* two-slope rank curve + a complementarity verdict guiding W3 vs authority-mode policy.
- *Research read:* ensemble reference-resolution across heterogeneous registries.
- *Learner read:* tail citations get tooltips too — readers see which authority resolved what.
- *Nearest ID:* W3 verified-mode status (11-12-2026) — delta: characterises *where* authority helps, informing whether verified mode becomes default.
- *Readiness:* high.

## 3. Visualisation proposals

Repo stack: static GitHub Pages landing ([index.html](https://github.com/sanskrit-lexicon/PWG/blob/main/index.html)) + committed Python builders; proposals are committed-script → static SVG/HTML, data-table fallback per house viz convention. No new JS framework.

**V1 — Citation-resolution waterfall** (upgrade of [COVERAGE_COMPARISON.md](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwg_ru_coverage/COVERAGE_COMPARISON.md)).
- *Loader:* `citation_sources.json` + `uncovered_sources.json` (auto-generated layer; regenerate via the documented SanskritLexicography builder, never edit).
- *Chart:* horizontal waterfall, 41,380 occurrences → 34,551 linked (28,595 scan + 5,956 HTML) → 6,829 unlinked (5,297 uncovered works + 33 edge misses + 1,499 non-coordinate labels).
- *Mockup:*
  ```
  41,380 ██████████████████████████████████ total <ls> on DE surface
  −28,595 ███████████████████████ scan links
  − 5,956 █████ HTML links
  = 6,829 ████ unlinked → 5,297 truly-uncovered (463 works) / 1,532 structural
  ```
- *Research read:* the resource paper's headline coverage figure, one glance. *Learner read:* "how much of PWG cites what you can actually open."
- *Effort:* S.

**V2 — Uncovered-works rank-frequency curve** (new path `docs/viz/uncovered_rank.html` or an upgrade of [UNCOVERED_SOURCES.md](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwg_ru_coverage/UNCOVERED_SOURCES.md)).
- *Loader:* `uncovered_sources.json`; builder script under `scripts/`.
- *Chart:* log-log rank-frequency scatter with the top-25 labelled (SUŚR. 286 … ĀPAST. 56) + fitted concentration share.
- *Mockup:*
  ```
  citations (log)   • SUŚR. 286
                 •  • CHĀND. UP. 191
               • • •
             • • • •   … long tail (463 works)
             +-- top-decile share = 43.9%? --+
  ```
- *Research read:* PWG-H2's figure. *Learner read:* the scan-programme wishlist, ranked.
- *Effort:* M.

**V3 — Abbreviation-resolution rank curve (two-slope)** — new `docs/viz/matching_rank.html`.
- *Loader:* `sortedcrefs.txt` + `matchcrefs_authority_verified.txt` (frozen outputs).
- *Chart:* two overlaid rank curves (bibliography-matched vs authority-matched instances by abbreviation rank) — PWG-H9's figure.
- *Mockup:* see H9; two slopes, legend colours print vs `=A` verified.
- *Research read:* ensemble-resolution evidence. *Learner read:* which citation tiers resolve through which registry.
- *Effort:* M.

**V4 — Production-density timeline (diachronic view)** — upgrade of the [landing page](https://sanskrit-lexicon.github.io/PWG/) or new `docs/viz/density_timeline.html`.
- *Loader:* `pagecolumn/pwg_entry_locations.tsv` (123,366 rows) + `pwg_pages.tsv`.
- *Chart:* per-volume entries-per-column line, 1855→1875 x-axis, change-point marked — PWG-H7's figure.
- *Mockup:*
  ```
  entries/column
   6.5 |        ●──●
   6.0 |  ●──●       ↘ change-point vol 5?
   5.5 |●               ●──●──●
       +--1855---1860---1865---1870--1875→
  ```
- *Research read:* quantified production history. *Learner read:* the dictionary's biography in one picture.
- *Effort:* M.

**V5 — Verb-category confusion heatmap** — new `docs/viz/verb_confusion.html`.
- *Loader:* verbs01a frozen records (after the H4 fixture freeze) joined per prefix.
- *Chart:* PWG×MW category heatmap, faceted by upasarga.
- *Mockup:*
  ```
            MW: root  pre  gati  nom
  PWG root  | 812 |  14 |  3 |  2 |
  PWG pre   |  61 | 405 | 22 |  1 |   ← per-prefix facets
  ```
- *Research read:* PWG-H4's figure. *Learner read:* "PWG and MW disagree exactly here" made visible.
- *Effort:* M.

**V6 — Slavic-cognate evidence gallery (orphaned-dataset view)** — new `docs/viz/russian_words.html`.
- *Loader:* `RussianWords/` PNGs + the (post-H5) corrected TSV.
- *Chart:* evidence cards — PNG scan crop + garbled token + restored form + PWG headword, grid layout; before/after toggle once H5 lands.
- *Mockup:*
  ```
  ┌────────────┬──────────────┬─────────┐
  │ aMhati[49] │ <img PNG>    │ жз-ъкъ? │
  │            │ garbled: жз-ъкъ → restored: …  │
  └────────────┴──────────────┴─────────┘
  ```
- *Research read:* makes a frozen 2016 evidence layer auditable. *Learner read:* the Slavic cognate evidence PWG carries and the digitization dropped — visible for the first time.
- *Effort:* S–M.

## 4. ACL-Anthology method crosswalk

Live research: three citations fetched fresh this session (marked *fetched 12-12-2026*); four reused from H265's liveness-verified survey (marked *H265*). All links clickable.

| Method | ACL paper(s) | Committed dataset it applies to | Enables | Nearest existing practice (gap delta) |
|---|---|---|---|---|
| Post-OCR correction as seq2seq/BART | [Soper et al., W-NUT 2021](https://aclanthology.org/2021.wnut-1.31/) *fetched 12-12-2026* | `RussianWords/` damaged Cyrillic txt vs PNG authorities | PWG-H5, V6 | Manual PNG-vs-txt eyeballing only; no restoration attempt since 2016 |
| LLM-prompt post-OCR of historical text | [Thomas et al., LT4HALA 2024](https://aclanthology.org/2024.lt4hala-1.14/) (54.5% CER reduction, low-resource regime) *fetched 12-12-2026* | same, plus preface OCR QA | PWG-H5/H6 method upgrade path | spot_check census detects drift but never restores text |
| Scan-alignment deduplication / error detection by aligning scans of the same work | [Kim et al., Findings EMNLP 2021](https://aclanthology.org/2021.findings-emnlp.356/) *fetched 12-12-2026* | `pagecolumn/pwg_page_verification.tsv` (70 rows), preface page mirrors | H6 anchor repair; future page-level verification scale-up | verification is a 70-row manual table |
| Data statements / datasheets for resource reporting | [Bender & Friedman, TACL 2018](https://aclanthology.org/Q18-1041/) (H265) | every dataset above; PWG already ships [CITATION.cff](https://github.com/sanskrit-lexicon/PWG/blob/main/CITATION.cff) | resource-paper skeleton for H1/H2/H3 | data-cards convention adopted org-side in csl-guides (H281); PWG has none of its own |
| Sanskrit-specific resource venue (proceedings as method exemplars) | [WSC-CSDH 2025](https://aclanthology.org/2025.wsc-csdh.0/), [ISCLS 2026](https://aclanthology.org/2026.iscls-1.0/), [LaTeCH-CLfL](https://aclanthology.org/venues/latechclfl/) (H265 liveness-checked) | the memo's measured layers as paper material | publication route (nearest deadline: LaTeCH-CLfL 2027 CFP ~Nov–Dec 2026) | venue strategy exists (H265) but no PWG-specific material package |

**Applies to committed data now:** rows 1–3 against `RussianWords/` + `pagecolumn/` (both committed); row 4 trivially. **Needs net-new derivation first:** CER scoring needs the PNG→gold transcription lane (PWG-H5 readiness note); the venue package needs at least H1+H2 measured. **What to adopt first and why:** the data-statement convention (row 4) — it costs a day, immediately upgrades any future resource paper, and forces every other proposal here to declare its provenance honestly; the post-OCR line (rows 1–3) is the highest-novelty publication bet but is gated on the gold-sample decision, which is the one human gate this memo routes to [§7](#7-deferred--out-of-scope-appendix).

## 5. New sections mining committed-but-unsurfaced layers

**5.1 Slavic cognate evidence (`RussianWords/`).**
- *Surfaces:* PWG's etymological notes cite Old-Russian/Old-Slavic cognate forms (`Vgl. жз-ъкъ`, `Verstärkung къ`, `сладъкъ`) that the digitization dropped as empty `<lang n="Russian">` tags.
- *Reuse + join key:* 52 PNGs (authority) + [52-Russian-etym-in-PWG.txt](https://github.com/sanskrit-lexicon/PWG/blob/main/RussianWords/52-Russian-etym-in-PWG.txt) (damaged evidence); join key = PWG `<L>` id / headword as in the txt headers (`aMhati [49]`).
- *Chain:* Claim "PWG carries Slavic cognate evidence invisible in the digital text" → Evidence: 53 committed files, garbled Cyrillic vs PNG scans → Source: [RussianWords/](https://github.com/sanskrit-lexicon/PWG/tree/main/RussianWords) (frozen 2016 evidence dump per PIPELINE_MANUAL).
- *ETL + owner:* PNG→token gold + substitution restore — owned **here** (evidence lives here); the RU-facing glossary surface, if any, routes to SanskritLexicography (boundary: that repo owns RU learner surfaces).
- *Research read:* unique mixed-script lexicographic evidence layer. *Learner read:* Russian-speaking learners finally see the Slavic comparative material their dictionary always had.

**5.2 Page/column co-location index (`pagecolumn/`).**
- *Surfaces:* every PWG entry's print location — 123,366 entries, 4,329 pages, 8,171 columns — with a 70-row page-verification table.
- *Reuse + join key:* `L_id` ↔ headword ↔ volume/page/column; joins to everything by `L_id` (SLP1-neutral), secondarily by headword.
- *Chain:* Claim "PWG's digital entries are traceable to print pages" → Evidence: committed TSVs, byte-identical regeneration verified in CI-adjacent checks (1.0.3 bughunt) → Source: [pagecolumn/](https://github.com/sanskrit-lexicon/PWG/tree/main/pagecolumn).
- *ETL + owner:* per-volume aggregates are trivial in-repo (PWG-H7, V4); scan-page image joins route to the per-source sanskrit-lexicon-scans repos (boundary: scans org owns page images).
- *Research read:* print↔digital grounding, the base of any citability claim. *Learner read:* "show me the printed page this entry came from."

**5.3 PWG–MW verb correlation (`verbs01a/`).**
- *Surfaces:* verb/upasarga classification for PWG entries correlated with MW records (5 fields incl. parse `x+y+z`).
- *Reuse + join key:* `k1` (+ `L`) across PWG/MW records; `pw_mw_map_edit.txt` is the existing hand-curation layer.
- *Chain:* Claim "the verb layer encodes comparable classifications" → Evidence: committed records + `redo.sh` (currently broken, bughunt F3) → Source: [verbs01a/](https://github.com/sanskrit-lexicon/PWG/tree/main/verbs01a).
- *ETL + owner:* fixture-freeze + re-run is **here** (dead source-path wiring is this repo's defect); MW-side canonical verb data remains in the MW lane of csl-orig — consume, don't re-derive (boundary).
- *Research read:* first-ever evaluation of the layer (PWG-H4). *Learner read:* verb entries gain a visible cross-dictionary classification note.

**5.4 Correction-history corpus (`pwgissues/`, 113 folders).**
- *Surfaces:* a decade of correction archaeology — issue → source(s) touched → change counts (the issue190 funnel 8501→4856→1081→386→100→80→13→13 is the documented exemplar) — currently readable only by reading 113 readme files.
- *Reuse + join key:* [pwgissues/readme.txt](https://github.com/sanskrit-lexicon/PWG/blob/main/pwgissues/readme.txt) index; per-folder change logs; join key = issue number ↔ source abbreviation.
- *Chain:* Claim "correction effort concentrates in a few literary sources" → Evidence: folder index + recorded change counts → Source: [pwgissues/](https://github.com/sanskrit-lexicon/PWG/tree/main/pwgissues) (331 MB, the repo's largest layer).
- *ETL + owner:* a census parser is **here**; any cross-dictionary generalisation routes to csl-observatory (boundary: observatory owns cross-dict trackers).
- *Research read:* where editorial effort actually goes in dictionary maintenance — feeds the prioritisation story of H2. *Learner read:* "the messy parts of PWG, explained" — a transparency page.

## 6. Prioritised build backlog

Starter lines use this repo's own handoffs convention ([handoffs/](https://github.com/sanskrit-lexicon/PWG/tree/main/handoffs) — PWG handoffs live here since #239). Build handoffs are NOT minted this session; `H###` is a placeholder.

| Rank | Item | Leverage | Effort | Dependencies | Owning repo | Tier | Starter line |
|---|---|---|---|---|---|---|---|
| 1 | W3 bibliography additions + H1 measured target | converts ~16k tooltips; unblocks W5/W6 | M | ROADMAP W3 lane open; cp1252 originals | PWG | Sonnet 5 (`claude-sonnet-5`) mechanical build | `Read ~/Documents/GitHub/PWG/handoffs/H###-Sonnet_PWG_w3-bibliography-h1_12.12.26.md and execute it.` |
| 2 | H2 concentration analysis + V2 | drives scan-programme ordering with one figure | S | datasets committed | PWG | GLM 5.3 Flash (`zai-coding-plan/glm-5.3-flash`) mechanical | `Read ~/Documents/GitHub/PWG/handoffs/H###-GLM_PWG_h2-concentration-v2_12.12.26.md and execute it.` |
| 3 | H6 legend re-anchor + parity gate | closes GTD ZAD permanently | S | spot_check census committed | PWG | Sonnet 5 (`claude-sonnet-5`) mechanical | `Read ~/Documents/GitHub/PWG/handoffs/H###-Sonnet_PWG_h6-legend-reanchor_12.12.26.md and execute it.` |
| 4 | H3 cut-grid × attestation join | measured restoration backlog for pwg_ru | S | kosha grid + csl-guides feed (canonical) | PWG (analysis lands here) | GLM 5.3 Flash (`zai-coding-plan/glm-5.3-flash`) mechanical | `Read ~/Documents/GitHub/PWG/handoffs/H###-GLM_PWG_h3-cut-attestation_12.12.26.md and execute it.` |
| 5 | V1 waterfall + V6 gallery skeleton | surfaces two orphan layers on the landing | S | V6 gallery text pending H5 gold lane | PWG | GLM 5.3 Flash (`zai-coding-plan/glm-5.3-flash`) mechanical | `Read ~/Documents/GitHub/PWG/handoffs/H###-GLM_PWG_v1-v6-viz_12.12.26.md and execute it.` |
| 6 | H5 substitution map + gold lane | highest research novelty (post-OCR publication bet) | M | **gold-transcription decision (human, §7)** | PWG | Fable 5 (`claude-fable-5`) analysis-heavy | `Read ~/Documents/GitHub/PWG/handoffs/H###-Fable_PWG_h5-cyrillic-restore_12.12.26.md and execute it.` |
| 7 | verbs01a fixture freeze + redo.sh repair (bughunt F3) | unlocks H4/V5; closes a bughunt MEDIUM | S | none | PWG | Sonnet 5 (`claude-sonnet-5`) mechanical | `Read ~/Documents/GitHub/PWG/handoffs/H###-Sonnet_PWG_verbs-fixture-freeze_12.12.26.md and execute it.` |
| 8 | H4 κ + prefix confusion | first verb-layer evaluation | M | rank-7 fixture freeze | PWG | Fable 5 (`claude-fable-5`) analysis-heavy | `Read ~/Documents/GitHub/PWG/handoffs/H###-Fable_PWG_h4-verb-kappa_12.12.26.md and execute it.` |
| 9 | H7 + V4 density timeline | diachronic production view; P2 | S | none | PWG | GLM 5.3 Flash (`zai-coding-plan/glm-5.3-flash`) mechanical | `Read ~/Documents/GitHub/PWG/handoffs/H###-GLM_PWG_h7-density-timeline_12.12.26.md and execute it.` |
| 10 | H8 composite-tag splitter | W4 acceleration, error taxonomy | M | W4 lane + v1e text | PWG | Sonnet 5 (`claude-sonnet-5`) mechanical build | `Read ~/Documents/GitHub/PWG/handoffs/H###-Sonnet_PWG_h8-composite-split_12.12.26.md and execute it.` |
| 11 | H9 rank-share verdict | policy input for verified-mode default | S | outputs committed | PWG | GLM 5.3 Flash (`zai-coding-plan/glm-5.3-flash`) mechanical | `Read ~/Documents/GitHub/PWG/handoffs/H###-GLM_PWG_h9-rank-share_12.12.26.md and execute it.` |
| 12 | pwgissues census parser (§5.4) | prioritisation evidence; transparency page | M | folder index stable | PWG | Sonnet 5 (`claude-sonnet-5`) mechanical | `Read ~/Documents/GitHub/PWG/handoffs/H###-Sonnet_PWG_issues-census_12.12.26.md and execute it.` |

## 7. Deferred / out-of-scope appendix

**Boundary-routed (mapping contracts, not in-repo builds):**
- TEI/OntoLex export of PWG citations/xref — lives under the registered export-modelling boundary (PWG→RU LOD graph; pwg_ru → MDF/LIFT; PWG xref/citation → OntoLex, per [Uprava/PROJECT_INTERLINKS.md](https://github.com/gasyoun/Uprava/blob/main/PROJECT_INTERLINKS.md)); owner per that contract, not here.
- DCS corpus joins beyond the H3 attestation consume — VisualDCS owns corpus derivation; PWG consumes kosha/csl-guides feeds only (canonical-consumption rule).
- RU learner surfaces for restored Slavic cognates (§5.1) and any pwg_ru backlog from H3 — SanskritLexicography / pwg-ru-data own the RU-facing products.
- Bibliography display text and the authority registry's own rows — csl-pywork (`pwgauth/pwgbib_input.txt`); PWG matches against it, never edits it (W5 boundary).
- New sanskrit-lexicon-scans repos for uncovered works — scans org; PWG supplies the ranked wishlist (H2/V2).

**Human gates this memo surfaces:**
- `@DECIDE` — pick the first uncovered literary source for a scans-repo build. Facts: top article-subset candidates SUŚR. (286), CHĀND. UP. (191), PRAB. (170) per [UNCOVERED_SOURCES.md](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwg_ru_coverage/UNCOVERED_SOURCES.md); full-dictionary projection pending H2. Cost: a per-source scan repo (pattern: sanskrit-lexicon-scans org) + DTB index. Mirrored to [Uprava GTD](https://github.com/gasyoun/Uprava/blob/main/GTD_NEXT_ACTIONS.md) this pass.
- H5 gold lane: whether the N≥100-token PNG gold transcription is agent-OCR'd-then-human-checked or human-transcribed — `@DECIDE` folded into the rank-6 dependency above (cost estimate differs ~10×; the rest of H5 is agent-doable either way).

**Unverified reuse assets (asserted nowhere until confirmed):**
- `deepseek_pilot/` branch-only LLM pilot (not on main) — any reuse requires a branch census first; excluded from every hypothesis above.
- `misc/convertwork/` 2014 HK→SLP1 pass and `pwgheader/` scripts — Python-2.6/foreign-server landmines per the [pipeline manual](https://github.com/sanskrit-lexicon/PWG/blob/main/docs/PIPELINE_MANUAL.md); treated as historical record only.

_Dr. Mārcis Gasūns_
