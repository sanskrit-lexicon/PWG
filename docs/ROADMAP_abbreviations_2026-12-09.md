# Abbreviations roadmap

_Created: 09-12-2026 · Last updated: 16-12-2026_

Program for PWG's literary-source abbreviation apparatus: extraction, markup,
matching, bibliography, display and link targets. Grounded in the committed
pipeline outputs measured 09-12-2026.

## Goal

One measured, tested, continuously improving chain from `<ls>` in `pwg.xml` to
a clickable, human-readable source reference, with every layer's state
recoverable from a number in CI rather than from archaeology.

## Baseline (measured 09-12-2026)

From `pwg_ls/pwg_dhaval/abbrvwork/abbrvoutput/`:

| Metric | Value |
|---|---|
| `<ls>` references extracted | 413,925 |
| "Proper" references (start with a capital) | 344,229 |
| "Improper" references | 69,696 |
| Unique cleaned abbreviations | 9,321 |
| Matched to bibliography | 4,735 records / 309,796 instances |
| Unmatched | 4,586 records / 34,433 instances |
| Top-20 unmatched share | 19,158 instances (55.6%) |
| Bibliography entries (`pwgbib14_roman.txt`) | 422 (398 used, 24 unused) |

The chain is Python 2, `makeabbrv.sh` is broken, and `tests/` deliberately
excludes `pwg_ls/` as legacy. Every number above is therefore a static
snapshot with no regression guard.

## Layer map

| Layer | Surface | Where the fix belongs |
|---|---|---|
| Pipeline code | `abbrv0`–`abbrv4`, `clean_proper`, `levenshtein`, `pwgls` | This repo (`pwg_ls/pwg_dhaval/abbrvwork/`) |
| Markup | `<ls>` tag standardization, hidden/composite refs | `pwgissues/` + `lsfix2.py` against v1e text in csl-orig |
| Matching | alias table, normalization, fuzzy proposals | This repo (`abbrv4.py`) |
| Bibliography | codes, display text, missing works | `pwgbib/digitization/` (matching) and csl-pywork `pwgauth/pwgbib_input.txt` (display) |
| Display | `pwgls.txt` lookup database, tooltips | `pwgls.py` here; tooltip text in csl-pywork |
| Link targets | `<ls>` → scanned PDF page (DTB) | Per-source indexes + `make_js_index.py` / `lsfix2.py` |
| Front matter | abbreviation pages, legend store | `prefaces/` → csl-guides `pwg_legend.json` |

## Work packages

### W1 — Foundation: port and test the abbreviation chain

- Port `abbrv0`–`abbrv4`, `clean_proper.py`, `levenshtein.py` (and `pwgls.py`
  when touched) to Python 3, preserving byte-identical outputs on the frozen
  inputs.
- Add pytest coverage under `tests/` with frozen fixtures from
  `abbrvoutput/` (`abbrvlist.txt`, `sortedcrefs.txt`, `pwgbib14_roman.txt`)
  asserting the matched/unmatched split, so every matcher change shows a
  measured delta.
- Document `abbrv.sh` as the only supported driver and retire or repair
  `makeabbrv.sh` (see landmine №1 in the
  [pipeline manual](https://github.com/sanskrit-lexicon/PWG/blob/main/docs/PIPELINE_MANUAL.md)).
- Known constraint: `abbrv0.py` needs `../pwgxml/pwg.xml`, which is not part
  of this checkout; matching and the test fixtures need nothing extra.

Acceptance: `python3 -m pytest tests/ -v` green including the new abbreviation
tests; `abbrv1`→`abbrv4` on the frozen `abbrvlist.txt` reproduces the
committed outputs byte-for-byte.

### W2 — Matching: curate the ranked head

The unmatched queue is concentrated: the top 20 abbreviations are 19,158 of
34,433 unmatched instances (55.6%) — `Verz. d. Oxf. H.` (7,923),
`SARVADARŚANAS.` (1,446), `KĀM. NĪTIS.` (1,097), `PAÑCAR.` (1,093), `Z.`
(1,077), `UṆĀDIS.` (944), …

- Move the ad-hoc `match_special_*` tables out of code into a reviewable TSV
  mapping.
- Normalize both sides before matching (casefold, collapse periods/whitespace,
  strip edition qualifiers).
- Use `levenshtein.py` only to propose candidates into a review file, never to
  auto-accept: a wrong source match is worse than no match.
- Distinguish the two causes per row: missing bibliography entry vs alias
  variant of an existing one.

Acceptance: a re-run of `abbrv.sh` records a higher matched-instance count with
every new mapping listed in the review file.

**Status 09-12-2026:** matcher half landed — alias table
(`abbrvaliases.tsv`) + normalized fallback; unmatched instances 34,433 →
31,547 with 0 regressions; top-20 triage in
`pwg_ls/pwg_dhaval/abbrvwork/abbrv_triage_2026-12-09.md`. Bibliography
reconciliation remains (W3).

**Status 11-12-2026:** a longest-prefix fallback landed in `abbrv4.py`
(a ref opening with a complete bibliography code matches it, longest code
first). Measured on the frozen snapshot: matched 4,786 → 5,058 records
(312,682 → 313,337 instances), misses 4,535 → 4,263 (31,547 → 30,892), 0
lost, 48 re-attributions all to the more specific code (AV. → AV. PARIŚ.
etc.), 2,747 rows re-labelled `=1` → `~P` with the same code. `abbrv0.py`
now reads `itertext()` so nested `<is>` markup (Vārtt. 26 of the W4 census)
is no longer dropped; the committed `abbrvlist.txt` snapshot predates the
fix and changes only on the next fresh pwg.xml run.

**Status 11-12-2026 (fresh run):** the committed `abbrvoutput/` snapshot was
finally replayed end-to-end on the current canonical text by
`abbrv9_fresh_run.py` -> `abbrv_w5_fresh_2026-12-11.md` (read-only; the old
snapshot is left untouched for regression tests). It scrapes the romanized
txt surface directly (801,788 `<ls>` occurrences, 233,058 with the `n=` split
attribute dropped as the old XML scrape dropped it, 2,288 with nested tag
text preserved), so it is NOT comparable to the 2016-17 AS snapshot row for
row. Measured on 123,366 entries: 4,350 unique cleaned forms, 1,462 matched
records / 499,590 instances (misses 2,888 / 65,665), 386 of 422 print codes
used; `--authority` verified lifts it to 1,557 records / 531,180 instances
(31,590 authority `=A`; misses 2,793 / 34,075). All 34 W4 census misses are
recovered (`Vārtt.` 26/26, `Berichte…` 4/4, `Journ. as.` 5/5, `Hort. beng.`
3/2) and 8 of the 23 UNUSED codes have zero evidence in the live text. The
run also exposed a third extraction defect: abbrv1's `^[A-Z]` capital test
sent 76,764 diacritic-capital refs (`ṚV.`, `ŚKDR.`, `ĀŚV.`, ...) to the
improper pile - replaced with a Unicode `isupper()` test in the same PR.

**Status 11-12-2026 (head triage):** the fresh run's top-20 unmatched list
was then attacked mechanically. `abbrv4.py` gained the old-PWG nasal fold
(`m̃`/`ṁ` -> `ṃ`, so `SĀṂKHYAK.`, `GṚHYASAṂGR.` and `SAṂSK. K.` resolve to
their print codes), a normalized dropped-period fallback (`~N`, including
`ŚAṂK` -> `ŚAM̃K.`), and authority-side period/prefix fallbacks (`~A`,
`~AP`: `PAÑCAT. I,` -> `PAÑCAT.`, `Med` -> `MED.`). Print matches always
win; the frozen split moved 5,058/313,337 -> 5,064/313,347 with 0 lost and
seven reviewed rows, all correct. On the live text print matching is now
1,480 records / 501,798 instances (393 codes used) and verified-authority
matching 1,731 / 535,568 (misses 2,619 / 29,687). The remaining top-20 is
no longer a matcher problem: every row has an authority entry, 18 are `?` placeholders and 2 are tentative (`TAITT. UP.` c.375, `HEM` c.376), with no
print candidate - they belong to authority curation in csl-pywork, not to
another alias batch.

**Status 15-12-2026 (acl-uplift shape 2):** `abbrv9_fresh_run.py` now emits
detection metrics per match tier with stated denominators (coverage by
forms and by instances, weak-tier harm-risk mass, longest-prefix shadow
disagreement, measured authority-reattribution harm) on both the frozen
corpus (CI-pinned: 55.22% of forms / 95.53% of instances covered;
weak tier = 11.56% of matched instances) and the fresh surface (35.56% /
93.43% print-only; authority harm measured 0/530,206 instances). Reporting
only — frozen split, V2 identity gate and V5 verdicts unchanged. True
detection precision/recall/F0.5 await an adjudicated correctness seed
(Uprava GTD row). Record:
[abbrv_detection_metrics_2026-12-15.md](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwg_dhaval/abbrvwork/abbrv_detection_metrics_2026-12-15.md).

**Status 15-12-2026 (gold-seed protocol ruled + sampler built):** MG ruled
interactively (Uprava GTD `ZKQ`): 600 stratified (weak 200 / normalized 100 /
exact 100 / miss 200), blind to tier, miss stratum included, frozen corpus.
`abbrv10_seed_sampler.py` builds the blind sheet + scoring key
(`matcher_seed_2026/`, deterministic seed 20261215) and scores adjudications
to per-tier precision + weighted P/R/F0.5. Build-time refinement, stated in
the protocol: the 40 shadow-disagreement forms span assigned tiers
(23 weak + 17 normalized) and are certainty-included within their tier,
scored as a census subgroup. Adjudication sitting pending (GTD follow-up).
Protocol: [`matcher_seed_2026/PROTOCOL.md`](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwg_dhaval/abbrvwork/matcher_seed_2026/PROTOCOL.md).

**Status 16-12-2026 (gold seed adjudicated + scored):** MG executed the
600-form sitting (GTD `ZL8`, batches 15–16-12-2026); scored same pass.
Exact/normalized precision 1.000 in-sample, weak tier 0.791 (all 43 wrong
assignments weak-tier; 28× assigned `ŚKDR.` via the embedded-form
heuristic), miss recoverable share 1/199. Instance-weighted F0.5 0.9805,
form-weighted 0.8474 (worst-case `?`-flag bound ≈0.81 form / ≈0.978
instance). Record:
[`matcher_seed_2026/RESULTS.md`](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwg_dhaval/abbrvwork/matcher_seed_2026/RESULTS.md).

**Status 16-12-2026 (NCC triage, ZN5).** After the 600-form adjudication ([#330](https://github.com/sanskrit-lexicon/PWG/pull/330)), the census covered 198 irreducible forms, 531 instances ([#331](https://github.com/sanskrit-lexicon/PWG/pull/331)). It found 51 exact NCC matches, 9 unique prefixes, 46 ambiguous prefixes, 4 reverse prefixes and 88 without a hit. These are leads, not approved bibliography entries. Keep the 25 new-code and 11 alias candidates separate from the 92 composites on the W4 track.

### W3 — Bibliography reconciliation

`pwgbib14_roman.txt` is generated by `concat_roman.py` from Malten's three
cp1252 originals; fix the originals, not the output.

- Add works cited by the dictionary but absent (`UṆĀDIS.` is a verified
  example).
- Resolve the 24 unused entries (dead codes or variants).
- Cross-check against the OCR'd abbreviation pages in `prefaces/` and the live
  authority file `csl-pywork/v02/distinctfiles/pwg/pywork/pwgauth/pwgbib_input.txt`.

Acceptance: bibliography regenerated; unused count explained row by row;
`abbrv4.py` re-run with no regression.

**Status 09-12-2026:** authority census done (`abbrv6_authority_crosswalk.py`,
`abbrv_w3_authority_2026-12-09.md`): the csl-pywork authority holds 3,053 codes
vs the 422 print codes and covers 60.5% of the remaining unmatched instances.
MG ruled option (a) the same day: `abbrv4.py --authority` now consumes the
registry as a labelled secondary source (`=A`), taking unmatched instances
31,547 → 12,429 with the flag while the default run stays byte-identical. No
bibliography rows were copied (provenance). 11-12-2026: placeholder review
(half the authority mass has no expansion) → `--authority-mode verified`,
8,755 authority instances all with real titles (unmatched 22,792).
**Status 13-12-2026 (H8894):** bibliography additions landed — 13
triage-decisioned works added through the concat sources (never hand-editing
`pwgbib14_roman.txt`; historical 16-row curation captured as
`pwgbib14_code_fixups.json` + `pwgbib14_apply_fixups.py` with a byte-identity
control proof): default-run unmatched 30,821 → **15,520** (15,301 converted,
0 regressions); matched 313,408 → 328,709; records 422 → 435 (411 used).
Report: [abbrv_w3_additions_H8894_2026-12-13.md](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwg_dhaval/abbrvwork/abbrv_w3_additions_H8894_2026-12-13.md).
Parked: `ŚABDĀRTHAK. bei WILSON` (unverified identification), markup-defect
fragments (W4).
11-12-2026: the UNUSED bibliography rows are triaged by
`abbrv7_unused_triage.py` → `abbrv_w3_unused_2026-12-11.md`: of the 23
UNUSED lines in the committed usage file (the 09-12 baseline table said 24;
W2 regenerated the file), 3 are meta-lowercase (`v. l.` 427 exact refs,
`ved.` 1 exact / 6 prefix, `avy.` 0) - `abbrv1` only admits refs starting
with a capital letter (`an.` is the hardcoded exception), so matching them
is a policy change, not an alias; 6 are embedded (composite `<ls>`, W4
markup work), 14 have no evidence. No alias was added: no row has an
unambiguous mapping, and fuzzy proposals stay review-only.

### W4 — Markup campaigns on v1e

The `pwg_ls2` corpus is closed (frozen bases, gitignored temps; replay aborts
on old text). New per-source work belongs in `pwgissues/` with `lsfix2.py`
against the v1e text installed in csl-orig (tag vocabulary grew 14→32).

- Continue per-source `<ls>` standardization named in
  `pwg_ls2/readme.txt`.
- Split composite tags (`AV. 1, 2, 3. HARIV. 12345.`): one tag, one source.
- Drain numeric-only refs (initially 32,089) and unknowns (initially 2,085).
- v1e residues already forked: #186 tooltips, #188 `lang`, #193 `ls n` audit.

Acceptance: per-campaign before/after counts with named irreducibles, per the
house standard recorded in the pipeline manual.

**Status 11-12-2026:** the six "embedded" rows from the W3 triage were censused
against the current v1e text (`abbrv8_v1e_census.py` →
`abbrv_w4_v1e_2026-12-11.md`, 2,673 `<ls>` sites across all 23 UNUSED codes):
**0 composite tags** - the old snapshot's "embedded" rows are ordinary
single-source citations with volume/page text, so no "one tag, one source"
split is owed for them. 34 sites are matcher misses (Vārtt. 26, Berichte d. k.
s. Ges. d. Ww. 4, Journ. as. 3, Hort. beng. 1); everything else already matches
today's `abbrv4.py`. The census also exposed a latent alias crash, fixed here:
`prefix DURGĀRCĀT → DURGĀRCĀT` pointed at a bib code that does not exist.

### W5 — Display chain

- Fix bibliography display text in csl-pywork
  `pwgauth/pwgbib_input.txt`, not here.
- Regenerate `pwgls.txt` after the mapping improves.
- Keep the three abbreviation inventories in step: `pwgbib14_roman.txt`
  (matching), `pwg_legend.json` (csl-guides legend store, 395 rows, parity
  gate), preface OCR.

### W6 — Link targets (DTB)

- Prioritize new scan indexes by citation count from
  `pwg_ls/pwg_ru_coverage/UNCOVERED_SOURCES.md` (coverage today is measured
  only on the translated article subset).
- Per source: build the section→page TSV, validate with `make_js_index.py`,
  install links with `lsfix2.py`.
- Keep the edition split recorded in `pwg_ls2/ramayana0/`: `R.` is Schlegel
  for books 1–2 and Gorresio for books 3–7.

### W7 — Front matter parity

`prefaces/` feeds two live consumers (csl-guides legend store and reading
packs) but has no CI gate here. Add a test that checks abbreviation-key parity
across `prefaces/`, `pwg_legend.json` and `pwgbib14_roman.txt`, so the three
inventories cannot drift silently.

**Status 11-12-2026:** in-repo half landed: `tests/test_pref_legend_parity.py`
locks the 398 pref abbreviation keys and the 423 matching-bibliography codes
against a committed baseline (`tests/fixtures/pref_abbr_parity_baseline.json`),
so any transcription change fails CI until reviewed and regenerated. The
legend join is checked only when a local `pwg_legend.json` exists (skip in CI)
and currently asserts just that its rows point at existing pref files: the
full re-emit is tracked as Uprava GTD `ZAD` (395 rows: 374 line drifts, 20
normalization variants, 1 unresolved key `Yaj. V.` = `Jaǵ. V.`).

## Sequencing

1. **Sprint 1:** W1 (port + tests) and this roadmap.
2. **Sprint 2:** W2 head curation + W3 reconciliation, then re-measure.
3. **Sprint 3:** W4 campaigns feeding W6 link targets.
4. **Parallel:** W5 display fixes (csl-pywork PR) and W7 parity gate.

## Non-goals

- No direct edits of `pwgxml/pwg.xml`; corrections go through change files to
  csl-orig.
- No hand-editing of generated `abbrvoutput/` files.
- No silent fuzzy matching.
- No forking of shared guard scripts (`changelog_guard/`, `updateByLine.py`,
  `parseheadline.py` copies).

## References

- [Pipeline operator manual](https://github.com/sanskrit-lexicon/PWG/blob/main/docs/PIPELINE_MANUAL.md)
- [abbrvwork readme](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwg_dhaval/abbrvwork/readme.txt)
- [pwgbib digitization readme](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwgbib/digitization/readme.md)
- [pwg_ru_coverage readme](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwg_ru_coverage/readme.md)
- [tests README](https://github.com/sanskrit-lexicon/PWG/blob/main/tests/README.md)
- [Repository readme](https://github.com/sanskrit-lexicon/PWG/blob/main/readme.md)

_Dr. Mārcis Gasūns_
