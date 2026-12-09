# W2 abbreviation-matching triage

_Created: 09-12-2026 · Last updated: 09-12-2026_

Review record for the W2 run of
[docs/ROADMAP_abbreviations_2026-12-09.md](https://github.com/sanskrit-lexicon/PWG/blob/main/docs/ROADMAP_abbreviations_2026-12-09.md).
All work is in
[`pwg_ls/pwg_dhaval/abbrvwork/`](https://github.com/sanskrit-lexicon/PWG/tree/main/pwg_ls/pwg_dhaval/abbrvwork).

## What changed

- The ad-hoc `match_special_exact` / `match_special_startswith` tables moved from
  [`abbrv4.py`](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwg_dhaval/abbrvwork/abbrv4.py)
  into [`abbrvaliases.tsv`](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwg_dhaval/abbrvwork/abbrvaliases.tsv)
  (77 migrated rows + 6 curated), loaded at run time. `kind` is `exact` or
  `prefix`; prefix rows are tried in file order.
- A case- and spacing-insensitive fallback (`=N`) indexes bibliography codes by
  `normalize_abbrv`; ambiguous normalized keys are dropped, never guessed.
- [`abbrv5_candidates.py`](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwg_dhaval/abbrvwork/abbrv5_candidates.py)
  writes `abbrvoutput/candidates.tsv`: for every unmatched abbreviation, the
  normalized-exact / unique-prefix / unique-contained / Levenshtein ≤ 2
  proposals. Proposals are review input only; nothing is applied automatically.

## Measured result (same frozen `abbrvlist.txt` input)

| | Before | After |
|---|---|---|
| Matched records | 4,735 | 4,786 |
| Matched instances | 309,796 | 312,682 |
| Unmatched records | 4,586 | 4,535 |
| Unmatched instances | 34,433 | 31,547 |
| Bibliography records used | 398 / 422 | 399 / 422 |

No previously matched reference became unmatched (0 regressions). Of the 2,886
recovered instances: 2,759 via curated exact aliases, 127 via normalization;
a further 990 instances moved from the first-word fallback (`=1`) to a more
specific normalized match (`=N`) without changing the matched total.

## Curated mappings (6)

| Abbreviation | Target | Why |
|---|---|---|
| `Z.` | `Z. d. d. m. G.` | Zeitschrift der Deutschen Morgenländischen Gesellschaft |
| `WILSON` | `WILS.` | bibliography: WILS. = WILSON'S Wörterbuch |
| `Lot. de la b. l.` | `BURN. Lot. de la b. l.` | Burnouf, Le Lotus de la bonne loi |
| `Inschr. in Journ. of the Am. Or. S.` | `Journ. of the Am. Or. S.` | inscription cited within the journal |
| `Schol. zu KĀTY. ŚR.` | `KĀTY. ŚR.` | commentary folds to base text (house `Sch.` convention, cf. `P.,Sch` → `P`) |
| `Schol. zu P.` | `P.` | same convention |

## Top unmatched after the run

Counts are instances; the decision column is the triage.

| Count | Abbreviation | Decision |
|---|---|---|
| 7,923 | Verz. d. Oxf. H. | W3: no bibliography entry (Oxford manuscript catalogue; B. H./Pet. H. are different catalogues) |
| 1,446 | SARVADARŚANAS. | W3: Sarvadarśanasaṃgraha absent |
| 1,097 | KĀM. NĪTIS. | W3: Kāmandakīya Nītisāra absent |
| 1,093 | PAÑCAR. | W3: Pañcarātra absent (`PAÑCAT.` is the Pañcatantra, a different work) |
| 944 | UṆĀDIS. | W3: bibliography has `UṆĀDIK.` = UṆĀDIKOṢA, not the Uṇādisūtra; conflation unverified |
| 628 | UJJVAL. zu UṆĀDIS. | W3: `UJJVAL.` itself absent |
| 556 | WILSON, Sel. Works | W3: Wilson's Selected Works absent (`Hindu Th. (WILSON)` is another book) |
| 444 | WEBER, RĀMAT. UP. | W3 |
| 429 | CARAKA | W3: Carakasaṃhitā absent |
| 416 | ŚABDĀRTHAK. bei WILSON | W3 |
| 370 | No. | Markup defect: bare fragment, not a source |
| 332 | WASSILYEW | W3 |
| 328 | UJJVAL | W3 |
| 303 | HEM. YOGAŚ. | W3: no `HEM.` code in the bibliography |
| 275 | Schol | Markup defect: bare fragment |
| 203 | TAITT. UP. | W3: only `TAITT. ĀR./BR./PRĀT.` exist |
| 190 | KĀVYĀD. | W3 |
| 185 | Sp. | Markup defect: ambiguous single token |
| 171 | S. | Markup defect: ambiguous single token |

## Next

- W3: add the missing works above to the bibliography through its cp1252
  originals + `concat_roman.py` (never hand-edit `pwgbib14_roman.txt`).
- W4: the bare-fragment rows (`No.`, `Schol`, `Sp.`, `S.`) belong to `<ls>`
  markup cleanup, not matching.
- Re-run `abbrv.sh` after each batch and compare against the table above.

_Dr. Mārcis Gasūns_
