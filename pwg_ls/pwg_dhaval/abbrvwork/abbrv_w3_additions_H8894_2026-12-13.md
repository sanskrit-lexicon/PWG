# W3 bibliography additions — H8894 execution record

_Created: 13-12-2026 · Last updated: 13-12-2026_

Execution record for W3 of
[docs/ROADMAP_abbreviations_2026-12-09.md](https://github.com/sanskrit-lexicon/PWG/blob/main/docs/ROADMAP_abbreviations_2026-12-09.md)
and hypothesis PWG-H1 of
[docs/PWG_RESEARCH_AGENDA.md](https://github.com/sanskrit-lexicon/PWG/blob/main/docs/PWG_RESEARCH_AGENDA.md):
the ~15 triage-decisioned works from
[abbrv_triage_2026-12-09.md](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwg_dhaval/abbrvwork/abbrv_triage_2026-12-09.md)
added to the bibliography **through the concat sources** (`pwgbib1_roman.txt`),
never hand-editing `pwgbib14_roman.txt`. Executed by GLM 5.3 Flash
(`zai-coding-plan/glm-5.3-flash`), handoff
[H8894](https://github.com/gasyoun/Uprava/blob/main/handoffs/H8894-GLM_PWG_w3-bibliography-h1_13.12.26.md).

## Measured result (frozen `abbrvlist.txt`, default run, no authority flag)

| | Before | After | Δ |
|---|---:|---:|---:|
| Matched records | 5,079 | 5,144 | +65 |
| Matched instances | 313,408 | 328,709 | +15,301 |
| Unmatched records | 4,242 | 4,177 | −65 |
| Unmatched instances | 30,821 | 15,520 | −15,301 |
| Bibliography records | 422 | 435 | +13 |
| Records used | 399 | 411 | +12 |

**H1 target met:** 15,301 unmatched instances converted (≥15,000), **0
regressions** (all 5,079 previously matched refs persist in the matched set,
verified by set comparison of `matchcrefs_base.txt` vs `matchcrefs.txt`).
Frozen-input discipline: `abbrv1`–`abbrv3` re-run from the committed
`abbrvoutput/abbrvlist.txt`; baseline reproduced the committed fixture numbers
(5079/313408) exactly before the additions.

## The 13 works added (print-legend format, vol-1 block placement)

| Code (as cited) | Expansion (legend entry) | Provenance | Instances |
|---|---|---|---:|
| `Verz. d. Oxf. H.` | AUFRECHT, Verzeichniss der Oxforder Handschriften, 1864. | authority crosswalk c.006 (verbatim) | 7,923 |
| `SARVADARŚANAS.` | SARVADARŚANASAM̃GRAHA. | standard (Mādhava's compendium) | 1,446 |
| `KĀM. NĪTIS.` | KĀMANDAKĪYANĪTISĀRA. | standard | 1,097 |
| `PAÑCAR.` | PAÑCARĀTRA. | standard | 1,093 |
| `UṆĀDIS.` | UṆĀDISŪTRA. | standard (distinct from UṆĀDIK. = UṆĀDIKOṢA and Uṇ. = Böhtlingk's edition) | 944 |
| `UJJVAL. zu UṆĀDIS.` | → alias `exact` to `UJJVAL` in [abbrvaliases.tsv](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwg_dhaval/abbrvwork/abbrvaliases.tsv) | combined citation form | 628 |
| `WILSON, Sel. Works` | Select Works of HORACE HAYMAN WILSON, herausgegeben von F. E. HALL. | standard; dates deliberately omitted — verifier to fill | 556 |
| `WEBER, RĀMAT. UP.` | RĀMATĀPAṆĪYOPAṆIṢAD, herausgegeben von A. WEBER. | corpus co-citation (BHĀG. P. contexts) + standard; **flagged for verifier double-check** | 444 |
| `CARAKA` | CARAKASAM̃HITĀ, ein medizinisches Werk. | standard | 429 |
| `WASSILYEW` | W. WASSILJEW, Buddhismus, seine Dogmen, Geschichte und Literatur. Th. 1. St. Petersburg 1857. | authority crosswalk c.095a (Russian original, transliterated) | 332 |
| `UJJVAL` | UJJVALADATTA, Commentator des UṆĀDIS. | standard | 328 |
| `HEM. YOGAŚ.` | YOGAŚĀSTRA des HEMACANDRA. | standard | 303 |
| `TAITT. UP.` | TAITTIRĪYOPANIṢAD. | standard + authority c.375 | 203 |
| `KĀVYĀD.` | KĀVYĀDARŚA des DAṆḌIN. | standard + authority c.042 (ed. 1866) | 190 |

Sum of converted instances ≈ 15,916 (with the residual tail); the measured
default-run conversion is 15,301 (variant citation forms remain unmatched —
see irreducibles).

**Parked (named irreducibles, not added):** `ŚABDĀRTHAK. bei WILSON` (416) —
work identification unverified (Śabdārthakaustubha is a guess, not a fact;
needs a human ruling or corpus-context verification); `No.` (370), `Schol`
(275), `Sp.` (185), `S.` (171) — markup defects per the W2 triage, W4 lane.

## The regen chain, made honest

`concat_roman.py` alone does **not** reproduce the committed
`pwgbib14_roman.txt`: the committed file carries 16 hand-curated rows
(code attributes and OCR fixes — `Yourn. as.`→`Journ. as.`, `GOBU.`→`GOBH.`,
`MRCCH.`→`MṚCCH.`, trailing commas dropped from parenthesised codes, variant
codes selected: `PRAB.` out of `PRAB. oder PRABODH.`) that existed only in the
2016-17 output. The curation is now a committed, deterministic stage:

- [pwgbib14_code_fixups.json](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwgbib/digitization/pwgbib14_code_fixups.json) —
  the 16 rows, keyed by lineid-stripped line content.
- [pwgbib14_apply_fixups.py](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwgbib/digitization/pwgbib14_apply_fixups.py) —
  the applier (py3).

**Control proof:** unmodified HEAD sources → concat → apply fixups ⇒
byte-identical to the committed pre-H8894 `pwgbib14_roman.txt` (verified
13-12-2026 before applying to the post-addition regen). Future regen recipe:
`concat_roman.py pwgbib14_roman.txt && pwgbib14_apply_fixups.py
pwgbib14_roman.txt pwgbib14_code_fixups.json`.

## Residue

- Remaining unmatched: 4,177 records / 15,520 instances — next targets are the
  parked irreducibles above (W4/human) and long-tail variants (W2 alias lane;
  see GTD `ZCU` MUIR/ST. follow-up).
- Verified-mode authority run (`--authority-mode verified`) would now layer on
  top of the improved default run; re-measure in W3 follow-up.

_Dr. Mārcis Gasūns_
