# ZCU leg 2 — scan-backed print rows for TARKAS. and SAṂKṢIPTAS.

_Created: 13-12-2026 · Last updated: 13-12-2026_

Execution record for the one open leg of GTD row `ZCU`
([abbrv_source_ids_2026-12-12.md](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwg_dhaval/abbrvwork/abbrv_source_ids_2026-12-12.md),
step 3: "Print rows for `TARKAS.` and `SAṂKṢIPTAS.` through the cp1252
originals and `concat_roman.py`, with a scan as evidence for the edition").
Legs 1 (MUIR aliases, PWG #275) and 3 (csl-pywork authority fills c.048/c.199/c.227,
[sanskrit-lexicon/csl-pywork#118](https://github.com/sanskrit-lexicon/csl-pywork/pull/118))
are already shipped; the row was narrowed accordingly on 13-12-2026 (Uprava PR #9261).
Same house way as [abbrv_w3_additions_H8894_2026-12-13.md](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwg_dhaval/abbrvwork/abbrv_w3_additions_H8894_2026-12-13.md):
rows go into the concat SOURCE `pwgbib1_roman.txt`, never hand-editing the
committed `pwgbib14_roman.txt`.

## What landed

| Change | Where | Effect |
|---|---|---|
| `TARKAS. = TARKASAṂGRAHA des ANNAM̃BHAṬṬA.` | `pwgbib1_roman.txt` (after TANTRAS., before TEJOV. UP.) | new legend row |
| `SAṂKṢIPTAS. = SAṂKṢIPTASĀRA, Grammatik des KRAMADĪŚVARA.` | `pwgbib1_roman.txt` (after SIDDH. K., before SARVADARŚANAS.) | new legend row |
| 3 `prefix` aliases to `TARKAS.` (`TARKASAM̃GR.`, `TARKASAṂGR.`, `TARKASAM̃GRAHA`) | `abbrvaliases.tsv` | fuller spellings of the same work |

The expansion texts are verbatim the csl-pywork authority fills (#118), so the
print legend and the authority registry now agree word for word.

## Scan-backed verification

**TARKAS. = Tarkasaṃgraha of Annambhaṭṭa — certain.** PWG's own headword
entry `tarkasaṃgraha` names the work and author in full and cites `TARKAS. 1
... 59` (csl-orig `v02/pwg/pwg.txt`), i.e. the abbreviation is the dictionary's
own name for this exact work; NCC cross-check (70 commentary-tradition entries
s.v. Annambhaṭṭa) in the source doc concurs.

**The cited section numbers track a fixed 59-part division of the text.** All
244 TARKAS./TARKASAM̃GR. citations in `pwg.txt` were extracted with their
headwords: 50 distinct sections, maximum 59, dense coverage 37-58 (the
inference/fallacies block). Eight content anchors all sit where a continuous
numbering of the root text puts them:

| PWG § | PWG headwords citing it | Root-text content at that position |
|---|---|---|
| 1 | tarkasaṃgraha | maṅgala/naming verse ("kriyate tarkasaṃgrahaḥ") |
| 26 | ciṭṭa, nirvikalpaka … | savikalpaka example ("yathā ciṭṭo 'yaṃ brāhmaṇo 'yaṃ") |
| 39 | sādhavat | pakṣa ("saṃdigdhasādhavān pakṣaḥ") |
| 44 | cākṣuṣatva, śrāvaṇatva | svarūpāsiddha example ("śabdo guṇaś cākṣuṣatvāt") |
| 45-46 | sopādika, vyāpaka | upādhi block |
| 53 | pratikūla | duḥkha ("pratikūlatayā vedanīyaṃ duḥkham") |
| 57 | traikālika, prāgabhāva, pradhvaṃsa | abhāva caturvidha |
| 59 | tarkasaṃgraha, yathāyatham | final verse ("…saptaiva padārthā iti siddham") |

**The exact print behind PWG's 59-part division is NOT located — three
candidate schemes checked and ruled out against scans:**

- Jīvānanda Vidyāsāgara, Calcutta 1872 (PWG-era; read page-by-page from the
  scan [tarkasangrahaed00bhagoog](https://archive.org/details/tarkasangrahaed00bhagoog)):
  the Devanāgarī mulamatra is numbered **1-82** (the English translation
  likewise 1-82; pakṣa = 44, bādhita = 55, śabda = 57). Not PWG's scheme.
- The 1876 English translation
  ([tarkasangrahaofa00annaiala](https://archive.org/details/tarkasangrahaofa00annaiala)):
  "the figures refer to the sections of the text" — numbered **1-70**
  (pakṣa = 45, śabda = 48). Not PWG's scheme.
- The modern public root text (nithinpalal/GRETIL-derived): **81 sections with
  the maṅgala verse as 1** (pakṣa = 49, śabda = 59). Not PWG's scheme.

PWG's division splits the long compound kārikās differently (e.g. the pramā
definition block alone spans PWG §19-24) and ends at 59, so it belongs to some
other 19th-century print not in the PWG abbreviation list. **Consequence:** the
legend row carries title + author only (like the authority row), no edition
claim; section-precise deep links for TARKAS. stay blocked on locating that
print.

**SAṂKṢIPTAS. = Saṃkṣiptasāra of Kramadīśvara — title-level, as scoped.** The
source doc's witness chain stands: NCC XXXVII p. 93b (main entry, "gr. by
Kramadīśvara, son of Cakrapāṇi …"), manuscript witness EAP781/1/1-174, and
PWG's own usage (the Uṇādi-vṛtti container: `UṆĀDIVṚ. im SAṂKṢIPTAS.`,
`SAṂKṢIPTAS. ŚKDR.`). In the frozen census the family is spelled
`SAM̃KṢIPTAS.` and already matches through the committed nasal fold
(`normalize_abbrv` folds m̃ → ṃ), so no alias row was needed — the two
drafted alias candidates measured as no-ops and were dropped before landing.

## Measured result (frozen `abbrvlist.txt` census, default run)

| | Before | After | Δ |
|---|---:|---:|---:|
| Matched records | 5,144 | 5,147 | +3 |
| Matched instances | 328,709 | 328,833 | +124 |
| Missed records | 4,177 | 4,174 | −3 |
| Missed instances | 15,520 | 15,396 | −124 |
| Bibliography records | 435 | 437 | +2 |
| Records used | 411 | 413 | +2 |

The +124 census instances: `TARKAS.` 114 (direct) + `TARKASAM̃GR.` 9 + 
`TARKASAM̃GRAHA` 1 (aliases). **0 regressions** — set comparison of the
committed `matchcrefs.txt` vs the regenerated one: every previously matched
census row persists with its verdict (matched→matched only).

Control proof repeated: unmodified HEAD sources → `concat_roman.py` →
`pwgbib14_apply_fixups.py` is byte-identical to the committed
`pwgbib14_roman.txt` before the additions (verified 13-12-2026); the
post-addition regen differs from the committed file ONLY in the two new rows
plus pure lineid renumbering (verified by lineid-stripped diff).

## Fixtures updated

- frozen-match split in `tests/test_abbrv_pipeline.py`: (5144, 328709) /
  (4177, 15520) → (5147, 328833) / (4174, 15396)
- Vārtt. lineid renumber pin: 1.319 → 1.321 (SAṂKṢIPTAS. + TARKAS. both sort
  above it in vol 1)
- legend-parity baseline: +2 bib codes (`SAṂKṢIPTAS.`, `TARKAS.`), 398 pref
  keys unchanged
- full suite green: 77 passed

## Residue

- Exact PWG-era print with the 59-part division: unlocated (three schemes
  ruled out; next probe would be the 1887/1888 scans and Bombay/Madras prints).
  GTD row `ZCU` remains open on this half only if anyone wants section-precise
  TARKAS. deep links; the matcher needs no more from it.
- Compound citations that open with another code stay in the W2 compound lane
  (`TATTVAS. st. TARKASAM̃GR` 1, `GOYĪCANDRA im SAM̃KṢIPTAS. ŚKDR` 1, …) —
  unchanged by design.

_Dr. Mārcis Gasūns_
