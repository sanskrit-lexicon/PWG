_Created: 13-06-2026 · Last updated: 11-12-2026_

# Changelog

All notable changes to PWG are documented here.

This repository does not currently publish versioned release notes. Entries use
dated maintenance snapshots; keep upcoming work under [Unreleased] until it is
ready for a dated entry.

## [Unreleased]
<!-- entries land in changelog_queue/ -- appended via tools/changelog_queue_consume.py, consumed by cut_release.py at release-cut (H3355); direct bullets here are hook-blocked -->

- **Abbreviation chain ported to Python 3** (W1 of [docs/ROADMAP_abbreviations_2026-12-09.md](https://github.com/sanskrit-lexicon/PWG/blob/main/docs/ROADMAP_abbreviations_2026-12-09.md)) — `abbrv0`–`abbrv4`, `clean_proper.py` and the shared `transcoder.py` now run on Python 3 with byte-identical outputs on the frozen 2016-17 inputs (4,735 matched / 309,796 instances; 4,586 misses / 34,433 instances), guarded by 6 new pytest cases; the roadmap documents the full multi-layer abbreviation program.
- **Abbreviation matcher W2** — the ad-hoc alias tables moved from `abbrv4.py` into a reviewable `abbrvaliases.tsv` (77 migrated + 6 curated rows), a case/spacing-insensitive fallback was added, and `abbrv5_candidates.py` emits proposal TSVs; unmatched instances drop 34,433 → 31,547 (4,786 matched records / 312,682 instances, 0 regressions), with the top-20 triage in `abbrv_triage_2026-12-09.md`.
- **Abbreviation W3 authority census** — `abbrv6_authority_crosswalk.py` reconciles the 422-code print bibliography with the 3,053-code csl-pywork authority: 356 join, 2,698 are authority-only, and the authority covers 19,082 of the 31,547 remaining unmatched instances (9,641 with a real expansion). Provenance kept separate (no registry rows copied into the print files); recommendation recorded in `abbrv_w3_authority_2026-12-09.md`.
- **Abbreviation W3 authority flag (MG ruled option a)** — `abbrv4.py --authority <pwgbib_input.txt>` consumes the registry as a labelled secondary source (`=A`; print matches always win): unmatched instances 31,547 → 12,429 (19,118 via the authority, 752 records), committed as `abbrvoutput/matchcrefs_authority.txt`; the default run stays byte-identical.
- **Abbreviation W3 placeholder review + verified mode** — the `=A` expansions split real 8,740 / tentative 504 / placeholder 9,874 instances, so `--authority-mode verified` keeps only real titles: 8,755 authority instances, unmatched 22,792, committed as `abbrvoutput/matchcrefs_authority_verified.txt`; default and `all` outputs unchanged.
- **Front-matter parity locks (W7)** — `tests/test_pref_legend_parity.py` pins the 398 abbreviation keys transcribed in `prefaces/pwgpref*.md` and the 423 codes of `pwgbib14_roman.txt` against a committed baseline (`tests/fixtures/pref_abbr_parity_baseline.json`), so any inventory change fails CI until it is reviewed and regenerated with `python3 tests/test_pref_legend_parity.py --update`; when a local `pwg_legend.json` is present, its rows are also checked to point at existing pref files (the full legend re-emit stays tracked as Uprava GTD `ZAD`). 3 new tests (42 total).
- **Abbreviation W3 unused-row triage** — `abbrv7_unused_triage.py` classifies every UNUSED row of `pwgbib14_usage.txt` by evidence in `abbrvlist.txt` and writes `abbrv_w3_unused_2026-12-11.md`: 3 meta-lowercase (`v. l.` 427 exact refs, `ved.` 1 exact / 6 prefix, `avy.` 0 - `abbrv1` admits only capital-initial refs, `an.` excepted, so matching them is a policy call), 6 embedded in composite `<ls>` refs (W4), 14 no-evidence. No alias added (no unambiguous row; fuzzy proposals stay review-only). 1 new test (43 total).
- **W4 v1e campaign census** — `abbrv8_v1e_census.py` measures every UNUSED code against the current v1e text in csl-orig and writes `abbrv_w4_v1e_2026-12-11.md`: 2,673 `<ls>` sites, **0 composite tags** (the W3 "embedded" rows are ordinary single-source citations, so no split is owed), 34 matcher misses (Vārtt. 26, Berichte d. k. s. Ges. d. Ww. 4, Journ. as. 3, Hort. beng. 1), everything else matches today's matcher. Also repairs a latent alias crash the census exposed: the `DURGĀRCĀT` prefix alias pointed at a bib code that does not exist. 2 new tests (45 total).
- **Abbreviation matcher: old-PWG nasal fold + authority variants (W2/W3)** — `normalize_abbrv` now folds `m̃`/`ṁ` onto `ṃ` (the print bibliography writes `ŚAM̃K.`, the live text `ŚAṂK.`), and `abbrv4.py` gained three fallbacks: a normalized dropped-period match (`~N`: `ŚAṂK` -> print `ŚAM̃K.`), an authority dropped-period match (`~A`) and an authority longest-token-prefix match (`~AP`: `PAÑCAT. I,` -> `PAÑCAT.`; `Med` -> `MED.`), always after print matches and only inside the opt-in authority registry. Measured: frozen split 5,058/313,337 -> 5,064/313,347 (misses 4,257/30,882, 0 lost, 7 reviewed re-attributions); live v1e print matches 1,480 records / 501,798 instances (393 codes used), verified authority 1,731 / 535,568 (misses 2,619 / 29,687). The residual top-20 now has a concrete home: every row has an authority entry, 18 are `?` placeholders and 2 tentative (`TAITT. UP.` c.375, `HEM` c.376), no print candidates - authority curation in csl-pywork, not more matcher aliases. `abbrv9_fresh_run.py` also now uses the authority-aware recs for its residual top-20. 2 new tests (51 total).
- **Fresh abbreviation-chain run on current v1e (W2/W4)** — new `abbrv9_fresh_run.py` replays abbrv0→abbrv1→abbrv3→abbrv4 over the canonical `csl-orig/v02/pwg/pwg.txt` (read-only, `abbrvoutput/` untouched) and writes `abbrv_w5_fresh_2026-12-11.md`: 801,788 `<ls>` occurrences in 123,366 entries (233,058 with the `n=` split attribute dropped as before, 2,288 with nested tag text now preserved), 4,350 unique cleaned forms, 1,462 matched records / 499,590 instances (misses 2,888 / 65,665), 386 of 422 print codes used; `--authority` verified: 1,557 records / 531,180 instances (31,590 `=A`). All 34 W4 census misses are recovered (`Vārtt.` 26/26, `Berichte…` 4/4, `Journ. as.` 5/5, `Hort. beng.` 3); 8 of the 23 UNUSED codes have no evidence in the live text. The run also caught that abbrv1's ASCII-only `^[A-Z]` capital test sent 76,764 diacritic-capital refs (`ṚV.`, `ŚKDR.`, `ĀŚV.`, ...) to the improper pile — the rule is now a Unicode `isupper()` test (`abbrv1.py`). 3 new tests (49 total).
- **Abbreviation matcher: longest-prefix fallback (W2/W4)** — `abbrv4.py` now matches a ref that opens with a complete bibliography code, longest code first (e.g. `AIT. BR. a. a. O.` → `AIT. BR.`, `AV. PARIŚ. in Ind. St.` → `AV. PARIŚ.`). Measured on the frozen snapshot: matched 4,786 → 5,058 records / 312,682 → 313,337 instances, misses 4,535 → 4,263 / 31,547 → 30,892, 0 lost, 48 re-attributions all to the more specific code, 2,747 rows re-labelled `=1` → `~P` with the same code; `matchcrefs.txt` regenerated. `abbrv0.py` now reads `itertext()` so text nested in `<is>` tags is no longer dropped (the W4 census's 26 Vārtt. misses) - effective on the next fresh pwg.xml run. 2 new tests (46 total).

## [1.0.3] - 2026-11-30

### Changed

- **Nightly bug hunt 05-11-2026 (OxAlpha lane, GLM 5.3 Flash `opencode/z-ai/glm-5.3-flash`)** — code hunt over maintained surface + active pwg_ls2 pipeline: [BUGHUNT-FINDINGS-PWG-05.11.2026.md](BUGHUNT-FINDINGS-PWG-05.11.2026.md). Verdict: no HIGH findings — 3 MEDIUM (two-arg `fdbg.write()` TypeError crash on error path ×3 copies in mbh/hariv make_change_ls; `pwg_page_verify.py --per 1` ZeroDivisionError; dead source-path wiring in verbs01/verbs01a redo.sh) + 1 LOW (unbound `mwpreverb` NameError path in preverb1.py). 30/30 tests green, ruff clean, all 123,366 entry headers parse, committed pagecolumn TSVs byte-identical to regeneration, no committed secrets. MEDIUM/LOW report-only per the auto-fix fence; 0 of 3 fix attempts spent.
- **CLAUDE.md truth refresh (H4578, OxAlpha `opencode/z-ai/glm-5.3-flash`, 13-09-2026)** — dropped two dead pointers (both 404, verified 13-09-2026): the `sanskrit-lexicon/pwgxml` GitHub repo link (repo gone) and the Cologne 2013 `pwgxml.zip` curl recipe; "obtain pwg.xml" now points at regeneration from [csl-orig `v02/pwg/`](https://github.com/sanskrit-lexicon/csl-orig/tree/main/v02/pwg) via [`make_xml.py`](https://github.com/sanskrit-lexicon/csl-pywork/blob/main/v02/makotemplates/pywork/make_xml.py) per the correction workflow. All 15 referenced repo paths and remaining external links re-verified live; dated header bumped.

## [1.0.2] - 2026-10-12
- Added a root `AGENTS.md` agent-entrypoint stub (H4634): names itself the agent entrypoint, links [CLAUDE.md](CLAUDE.md), points at the [Uprava org standard](https://github.com/gasyoun/Uprava/blob/main/AGENTS.md).
## [1.0.1] - 2026-08-30
### Changed

- **README: Wilson print base is 1819, not CDSL 1832** (Grok 4.5 `grok-4.5`, 02-08-2026) — standing edition-basis fact + pointer to [WIL edition lineage](https://github.com/sanskrit-lexicon/WIL/blob/main/docs/WIL_EDITION_LINEAGE_1819_1832.md) (PWG ← WIL 1819; MW/MW72 ← WIL 1832; 1819 full body OCR out of scope, preface is the bounded next unit).

### Added
- [`docs/PIPELINE_MANUAL.md`](https://github.com/sanskrit-lexicon/PWG/blob/main/docs/PIPELINE_MANUAL.md) + [`docs/PIPELINE_MANUAL.meta.md`](https://github.com/sanskrit-lexicon/PWG/blob/main/docs/PIPELINE_MANUAL.meta.md) — operator manual for the whole pipeline family (universal correction loop, link-target/splitting, AB v1e stream, `pwg_ls*` archaeology, prefaces, pagecolumn), modelled on PWK's H530 manual; commands quoted verbatim from in-repo readme logs, lifecycle + landmine tables included (H1785).
- [`prefaces/METHODS.md`](https://github.com/sanskrit-lexicon/PWG/blob/main/prefaces/METHODS.md) § Legend store join (csl-guides UC-3): documents `prefaces/` as source-of-truth for the csl-guides machine legend store (`pwg_legend.json`) and the naming-authority join to body `csl-orig/v02/pwg/pwg.txt`; records a 12-key deterministic spot-check (12/12 content matches; flags a 2-line `sources` locus drift in 3 rows caused by the H1721 page-boundary OCR fix landing after the legend's 24-07-2026 generation date) (H1596).
- `pagecolumn/` — page/column co-location index. `pwg_page_index.py` derives, from the entry-start column (`<pc>`) in `csl-orig/v02/pwg/pwg.txt`, three views: column → entries that start in it (8,171 columns), physical page (2 columns merged) → entries (4,329 pages), and entry → its column(s)/page(s) (123,366 entries). `pwg_page_verify.py` emits a 70-row scan-verification anchor sheet so the derived `page = (column+1)//2` mapping can be checked against a scan (per-volume front-matter offset, column pairing). Derived `.tsv` views are git-ignored/regenerable; tools + the verification sheet are tracked.
- Front-matter OCR methods note and cite path: [`prefaces/METHODS.md`](https://github.com/sanskrit-lexicon/PWG/blob/main/prefaces/METHODS.md) (scan source, engines A/B, translation policy, BibTeX); root [`CITATION.cff`](https://github.com/sanskrit-lexicon/PWG/blob/main/CITATION.cff) expanded with OCR identifiers and dual-cite message (H1558).

### Fixed
- Merged the two duplicate `[Unreleased]` sections (an append had landed above the older one) into a single section (H1785).

## [1.0.0] - 2026-06-13

### Added
- Added this changelog so repository-level changes have a stable home.
- Recorded the current repository purpose: Scripts and data for correcting and enriching the PWG (Petersburger Wörterbuch, Sanskrit-Wörterbuch, Böhtlingk & Roth, 1855–1875) as part of the Sanskrit Lexicon project.

### Recent Git History
- 2026-05-29 ai-wip: add .pre-commit-config.yaml (yaml-only)
- 2026-05-29 ai-wip: add .github/dependabot.yml for GitHub Actions auto-updates
- 2026-05-29 fix(ci): backport improved validator from batch deploy
- 2026-05-29 fix(ci): exclude pwgissues/ and legacy dirs; skip non-change stats files
- 2026-05-29 fix(ci): add ruff.toml to configure lint exclusions persistently

_Dr. Mārcis Gasūns_
