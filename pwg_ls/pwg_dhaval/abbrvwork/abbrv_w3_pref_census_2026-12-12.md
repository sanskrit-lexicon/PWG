# W3 print-bibliography census (prefaces OCR vs pwgbib14)

_Created: 12-12-2026 · Last updated: 12-12-2026_

Census for W3 of
[docs/ROADMAP_abbreviations_2026-12-09.md](https://github.com/sanskrit-lexicon/PWG/blob/main/docs/ROADMAP_abbreviations_2026-12-09.md):
which abbreviation entries do the printed volumes list, and are they in the
bibliography transcription?

Reproduce with
[`abbrv9_pref_census.py`](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwg_dhaval/abbrvwork/abbrv9_pref_census.py):

```
python3 pwg_ls/pwg_dhaval/abbrvwork/abbrv9_pref_census.py \
    --tsv pwg_ls/pwg_dhaval/abbrvwork/abbrvoutput/pref_bib_census.tsv
```

## Inputs

| Side | File | Entries |
|---|---|---|
| Printed lists (OCR of the scans) | `prefaces/pwgpref07..19.md` | 392 keys |
| Bibliography transcription | [`pwgbib14_roman.txt`](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwgbib/digitization/pwgbib14_roman.txt) | 426 codes |

The two sides use different orthographies: the print OCR keeps the 19th
century German transliteration (`â`, `ç`, `ǵ`, `ń`, `j` for y), the
bibliography is AS-derived standard romanization. Matching compares a
diacritic-free skeleton, with the old German letters mapped on the print side
and `j`→`y` tried both ways (old `j` is ambiguous: *Journal* vs *Yajurveda*).
Bibliography entries written `X. oder Y.` serve both keys.

## Result

| Tier | Meaning | Keys |
|---|---|---|
| A | exact skeleton of the code, line head or an `oder` alternative | 360 |
| B | exact after dropping parenthetical qualifiers | 0 |
| C | unique prefix match | 0 |
| D | fuzzy proposal only (ratio ≥ 0.85) — never applied | 20 |
| — | no candidate | 12 |

So 360/392 printed keys match a bibliography entry exactly after skeleton
normalization, and the 20 fuzzy rows are alias-shaped (`Kaush. Br.` vs
`KAUṢ. BR.`, `Khandom.` vs `CHANDOM.`, `Koshṭhîpr.` vs `KOṢṬHĪPR.`,
`Durgârkât.` vs `DURGĀRCĀT.`, …): the same work
under a different transliteration, not a missing entry.

## Triage of the 12 no-candidate rows

Read against the bibliography expansions:

| Print key | Pref | Bibliography counterpart | Verdict |
|---|---|---|---|
| `Çvut.` | 08:35 | `ŚRUT.` = Śrutabodha | alias (OCR/transliteration) |
| `Kân.` | 09:26 | `CĀṆ.` = Cāṇakya in Haeb. Chrest. | alias (K/C) |
| `Kâturbhú.` | 09:35 | `CATURBH.` = Caturbhuja | alias (K/C) |
| `Kâurap.` | 09:37 | `CAURAP.` = Caurapañcāśikā | alias (K/C) |
| `Kâvjâk.` | 09:41 | `KĀVYAC.` = Kāvyacandrikā | alias (key truncated differently) |
| `Mṛkkh.` | 09:90 | `MṚCCH.` = Mṛcchakaṭikā | alias (OCR/transliteration) |
| `Paṅkat.` | 10:22 | `PAÑCAT.` = Pañcatantra | alias (OCR/transliteration) |
| `ʼRâga-Tar.` | 10:39 | `*RĀJA-TAR.` = Rājataraṃgiṇī, ed. Troyer | alias (OCR `Râga` for `Râja`) |
| `Vâḱasp.` | 10:96 | `VĀCASP.` = Vācaspati | alias (ḱ = c) |
| `Gaṭâdh.` | 08:54 | none | missing candidate |
| `Râgan.` | 10:38 | `RĀJAN.` = Rājanirghaṇṭa | alias (Rāga/Rāja) |
| `Râgav.` | 10:40 | none | missing candidate |

Ten of twelve are the same work under a different spelling; two
(`Gaṭâdh.` = Gāṭādhara, `Râgav.` = Rāgavallabha) have no counterpart and would
need the scan as evidence before any bibliography row is added.

## Conclusion for the head works

`Verz. d. Oxf. H.`, `SARVADARŚANAS.`, `KĀM. NĪTIS.`, `PAÑCAR.`, `UJJVAL.`,
`WILSON Sel. Works`, `WEBER RĀMAT. UP.` and `CARAKA` appear in **none** of the
printed abbreviation pages (`grep` over `prefaces/pwgpref07..19.md`). They
cannot be added through the cp1252 originals without inventing print rows;
they stay on the authority path (`abbrv4.py --authority`, `=A`).

The practical residue was therefore alias rows (a matcher change, W2 style)
and two scan-verification candidates, not bibliography additions; the aliases
are drained in the follow-up below.

## Alias follow-up (ZDL, 12-12-2026)

The ten alias-shaped pairs were checked against the 413,925 `<ls>` references
in `abbrvlist.txt`. Eight variant spellings (`Kân.`, `Kâturbhú.`, `Kâurap.`,
`Kâvjâk.`, `Mṛkkh.`, `Çvut.`, `ʼRâga-Tar.`, `Vâḱasp.`) occur **zero** times in
the corpus, so an alias would never fire; `Râgan.` is already served by the
bibliography entry `RĀJAN.`.

Of the 20 fuzzy rows, only three forms occur among unmatched references, and
all three have print evidence:

| Ref form | Alias target | Print evidence |
|---|---|---|
| `PANKAT.` | `PAÑCAT.` (Pañcatantra) | pref 10:22 `Paṅkat.` |
| `GANARATNAM` | `GAṆAR.` (Gaṇaratnamahodadhi) | pref 08:51 `gaṇa.` |
| `CHAND. UP.` | `CHĀND. UP.` (Chāndogyopaniṣad) | pref 09:45 `Chând. Up.` |

Measured on the frozen input: matched records 5,076 → **5,079**, matched
instances 313,405 → **313,408**; misses 4,245 → 4,242 / 30,824 → 30,821; zero
regressions. The frozen-split test was updated with the same numbers.

`Gaṭâdh.` and `Râgav.` have no bibliography entry and no references, so no
action is possible until a scan or a corpus hit appears.
