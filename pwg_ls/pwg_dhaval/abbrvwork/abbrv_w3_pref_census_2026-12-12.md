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
| `Râgan.` | 10:38 | none | missing candidate |
| `Râgav.` | 10:40 | none | missing candidate |

Nine of twelve are the same work under a different spelling; three
(`Gaṭâdh.` = Gāṭādhara, `Râgan.` = Rāganirghaṇṭa, `Râgav.` = Rāgavallabha) have
no counterpart and would need the scan as evidence before any bibliography
row is added.

## Conclusion for the head works

`Verz. d. Oxf. H.`, `SARVADARŚANAS.`, `KĀM. NĪTIS.`, `PAÑCAR.`, `UJJVAL.`,
`WILSON Sel. Works`, `WEBER RĀMAT. UP.` and `CARAKA` appear in **none** of the
printed abbreviation pages (`grep` over `prefaces/pwgpref07..19.md`). They
cannot be added through the cp1252 originals without inventing print rows;
they stay on the authority path (`abbrv4.py --authority`, `=A`).

The practical residue is therefore the 9+ alias rows (a matcher change, W2
style) and 3 scan-verification candidates, not bibliography additions.
