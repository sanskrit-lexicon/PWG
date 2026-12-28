# tests/ — PWG smoke suite (H5799)

_Run: `python3 -m pytest tests/ -v` (CI: `.github/workflows/ci.yml` →
**Smoke tests (parse + export critical path)** job). Scope: the active
pipeline (`pwg_ls2/`, `pagecolumn/`, `prefaces/`) plus the ported
`pwg_ls/pwg_dhaval/abbrvwork/` abbreviation chain; the remaining legacy dirs
(`misc/`, `pwg_ls1/`, `pwgissues/`, `verbs01*`) stay excluded per `ruff.toml`
(the lint exclusion is unchanged). Fixtures use real entry data (provenance in
`conftest.py`): metalines from `pwg_ls2/mbh/change_01.txt`, the
csl-orig header form from `pagecolumn/pwg_page_index.py`, correction
lines from `pwg_ls2/p/change_01.txt`, and the frozen `abbrvoutput/` files
for the abbreviation chain. One exception to the `misc/` exclusion:
`misc/accentdisplay/` — `example2.py` and `make_deva3.py` are generated-and-checked
machinery (a bounded transducer over measured corpus classes), not a one-off, and
a silent regression there would mis-encode Vedic accents; the lint exclusion is
unchanged, only the test scope grows._

## Entry points exercised (159 tests)

| Entry point (script) | Tests | What is exercised |
| --- | --- | --- |
| `pwg_ls/pwg_dhaval/abbrvwork/abbrv0–4.py`, `abbrv7_unused_triage.py`, `abbrv8_v1e_census.py`, `abbrv9_fresh_run.py`, `clean_proper.py` | 30 | `<ls>` scrape shape, proper/improper segregation, cleaning (numbers, parentheses), per-source counting with real AS→Roman transcoding (any CWD; the `C2`→`Ś` `as_roman1.xml` divergence from the digitization chain is intentional and pinned), alias-table loading + normalization, authority-fallback precedence, authority expansion classification + verified-mode filtering, the frozen matcher split (5,147 matched / 328,833 instances vs 4,174 misses / 15,396 instances), the W3 unused-row evidence classes, alias targets existing in the bibliography, the longest-prefix fallback, nested `<is>` text in the `<ls>` extractor, the W4 v1e site scan, the fresh v1e-run replay (extraction, unicode-capital segregation, match), the V5 drift snapshot/compare verdicts + CLI json-out/compare contract (RED on new unknown codes), old-PWG m̃/ṃ folding, dropped-period and volume-qualified authority fallbacks, embedded-form degradation on subset bibliographies (N1), CLI usage errors (N2), acl-uplift detection metrics (`test_matcher_detection_metrics.py`: per-tier denominators/coverage/weak-share/shadow disagreement pinned on the frozen corpus, synthetic harm units, pre-metrics snapshot backward-compat), matcher gold-seed sampler/scorer (`test_matcher_gold_seed.py`: deterministic 600-strata build, shadow-census inclusion, hand-computed P/R/F0.5 accounting, committed sheet/key shape + blinding, ZL8 scored headline numbers pinned) |
| repo gates: `test_repo_py_compile.py`, `test_ruff_legacy_baseline.py` (V3), `test_shellcheck_maintained.py` (V4), `test_copy_parity.py`, `test_repo_utf8_no_bom.py` (V6), `test_validate_changefile.py` (V1), `test_matcher_drift_gate.py` (V2), `test_page_markers.py` (V8), `test_digitization_py3_parse.py`, `test_pwgbib_chain_gate.py`, `test_curation_overlay.py`, `test_transcoder_involution.py` (V7) | — | maintained-surface parse/F821/shellcheck/copy-parity/BOM/changefile/chain gates walk git-tracked files only (`conftest.tracked_files`, 14-12-2026 drain — untracked trees never enter a gate); the parse gate also fails on any invalid-escape-sequence warning (W605, 28-12-2026 sweep — 207 sites across 15 `pwg_ls2/` files fixed AST-identically, `ruff.toml` selects W605 too); V7 pins the roman→as→roman non-fixed set (5 titles, all `sh`→`ṣ`; all 438 codes fixed) against `tests/fixtures/transcoder_noninvolution_baseline.json`; V2 pins the identity of the 4,174-code unknown set (clean refs `abbrv4` cannot match) against `tests/fixtures/matcher_drift_baseline.json` — the frozen split's counts cannot see a substitution that preserves both totals; regenerate after review with `python3 tests/test_matcher_drift_gate.py --update`; V8 pins the page/column-marker structure of the csl-orig corpus (one known gap, boundary markers, rev-anchor histograms) in `tests/fixtures/page_marker_baseline.json`, regenerate with `python3 scripts/validate_page_markers.py --update-baseline` |
| `scripts/validate_page_markers.py` (V8) | 16 | page/column-marker continuity of a pwg.txt-shaped ingest: normal (integer-L) stream monotonic per volume — drops, known/unknown forward gaps vs `tests/fixtures/page_marker_baseline.json` (the ONE measured gap: vol 5, cols 938–940), volume starts/order/regressions, cross-volume `[PageV+1-0001]` boundary-marker shape+counts, rev-section (float-L) count/anchor-histogram pins, unparseable-header + orphan-marker parse refusals, `--update-baseline` round-trip (refuses parse problems), live sibling gate (skipped without a local csl-orig `pwg.txt`, so CI-safe) |
| `pwg_ls2/*/parseheadline.py` | 5 | real metalines (`<L>16850<pc>292-3…`, `<L>8<pc>1-0004…`), empty-value keys, 8-copy byte-identity drift lock |
| `pwg_ls2/p/diff_to_changes.py` | 3 | change-pair generation, **round-trip contract** `updateByLine(old, diff(old,new)) == new`, zero-change case |
| `pwg_ls2/p/make_change3_ls.py` | 8 | `init_entries` metaline→`<LEND>` parsing + line bounds, duplicate-L refusal, single-shot `Entry.Ldict` behavior, `make_number_change` forms 1/2/3/3a on real `<ls>` citation shapes |
| `pagecolumn/pwg_page_index.py` | 5 | `page_of` 2-columns/page, `parse_source` headers+`[PageV-CCCC]` spans, optional `<h>`, float-L Nachtrag form, CLI writes 3 TSV views |
| `prefaces/build_combined.py` | 3 | PAGES table vs 27×3 per-page files, combined `pwgpref_all.{de,en,ru}.md` carry all 27 sections + TOC + scan-source notes (read-only) |
| `misc/accentdisplay/example2.py`, `make_deva3.py` | 11 | deva3 reorders all 11 measured accent/mark classes (`^H` -> `0903 0951`, `^\H` -> `0903 0951 0952`, ...); deva2 control still emits the accent first; deva3 is a pure permutation of deva2 (no code point lost); control rows (`da\rta`, `rAma`, unaccented prose) stay byte-identical; committed `example2.html` and `slp1_deva3.xml` are byte-identical to regeneration; deva3 keeps every deva2 entry and adds exactly 11 edges; the generator guard rejects an unmeasured class (`x^^^H`) |
| `tests/test_varttika_split.py` | 7 | Vārttika composite split (issue160 W4): the splitter rewrites a tag only when the Vārttika ref is the single `<is>` and the tail is a bare number sequence; ambiguous shapes stay untouched and are reported |
| `tests/test_pref_legend_parity.py` | 3 | pref abbreviation-key and `pwgbib14_roman.txt` code inventories locked against `tests/fixtures/pref_abbr_parity_baseline.json` (regenerate after review with `--update`), legend rows point at existing pref files (skipped without a local `pwg_legend.json`) |
| `pwg_ls/pwg_dhaval/abbrvwork/abbrv11_zn5_ncc_census.py` | 5 | ZN5 census gates: committed `zn5_ncc_census.tsv` pinned against the adjudicated irreducibles (198 forms / 531 instances, shape census PW 25 · CV 11 · CO 92 · AU 29 · FR 41, seed row S593), coded-variant targets verified against pwgbib14 codes, mechanical NCC tier matcher (exact/prefix_unique/prefix_ambig/revprefix/none) on a synthetic fixture, byte-identical regeneration where the SanskritLexicography NCC clone is present (skipped otherwise) |

## Known behaviors locked on purpose

- `Entry.Ldict` is class-level state; change builders are single-shot CLIs
  (second `init_entries` in one process exits 1).
- `updateByLine.py` refuses changes whose old-text mismatches the input
  (exit 1) — correction batches must never partially apply silently.
- `parseheadline.py` / `updateByLine.py` exist as per-workdir copies; the
  active-copy groups are byte-identity locked.

_2026-10-11 · H5799 · OxAlpha; 09-12-2026 · abbreviation chain ported to Python 3 (W1, docs/ROADMAP_abbreviations_2026-12-09.md); 11-12-2026 · W7 front-matter parity locks; 12-12-2026 · accentdisplay example2; 15-12-2026 · V2 matcher-drift gate / slp1_deva3; 23-12-2026 · V8 page-marker continuity gate (H9331); 28-12-2026 · W605 invalid-escape sweep + compile gate_
