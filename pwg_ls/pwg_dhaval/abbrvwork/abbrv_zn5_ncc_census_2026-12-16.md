# ZN5 census — gold-seed irreducible misses vs NCC

_Created: 16-12-2026 · Last updated: 16-12-2026_

Agent-side execution of Uprava GTD `ZN5`: the matcher gold seed's 198 irreducible miss forms ([`matcher_seed_2026/RESULTS.md`](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwg_dhaval/abbrvwork/matcher_seed_2026/RESULTS.md); frozen miss population 4,174 forms / 15,396 instances) matched against the New Catalogus Catalogorum in SanskritLexicography `HeadwordLists/works_catalogue/ncc.jsonl` (152,526 records, 124,523 distinct match keys; provenance: SanskritLexicography clone @ 3e741a9b (read-only)), keyed IAST -> SLP1 -> `slp1_simplify` exactly as the ACCxNCC crosswalk keys NCC headwords. Per-form rows: [`matcher_seed_2026/zn5_ncc_census.tsv`](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwg_dhaval/abbrvwork/matcher_seed_2026/zn5_ncc_census.tsv); generator: [`abbrv11_zn5_ncc_census.py`](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwg_dhaval/abbrvwork/abbrv11_zn5_ncc_census.py). **Draft for MG ruling — no bibliography rows or aliases are added by this census.** Shape classes are agent adjudication (draft labels), unlike the seed's own MG verdicts; the NCC tier is a mechanical registration signal only (NCC headwords collide across persons and works).

## Sized classes (sample 198 judged irreducible of 199 judged misses; population extrapolation over 4,174 miss forms)

| shape | forms | share of 198 | instances | share of 531 | pop. forms est. (Wilson 95%) | pop. instances est. | triage bucket |
|---|---:|---:|---:|---:|---:|---:|---|
| prose_work | 25 | 12.6% | 107 | 20.2% | ~524 (361–747) | ~2233 | new_code_candidate |
| coded_variant | 11 | 5.6% | 12 | 2.3% | ~231 (130–402) | ~250 | alias_candidate |
| composite | 92 | 46.5% | 234 | 44.1% | ~1930 (1646–2219) | ~4884 | composite_w4 |
| author_only | 29 | 14.6% | 74 | 13.9% | ~608 (432–841) | ~1544 | author_only_no_row |
| fragment | 41 | 20.7% | 104 | 19.6% | ~860 (650–1117) | ~2170 | fragment_w4 |

**The ZN5 class** — prose-cited works lacking a siglum (`prose_work`): **25 of 198 sample forms (12.6% of judged misses; population estimate ~524 of 4,174 miss forms)** carrying 107 sample instances (population estimate ~2233 of 15,396 miss instances, dominated by S592 `GOLĀDHY.` at 62). Instance scaling uses the stratum factor 4,174/200; form-interval via Wilson on 25/199. The remaining 173 forms are not code candidates: composites bound inside another citation, bare authors, markup fragments, and fuller spellings of works that already have a code (alias lane, below).

## Draft triage list A — new-code candidates (MG rules; H8894 pattern)

Proposed print rows **only if MG rules yes**. Expansion from the NCC hit where tier is exact/prefix-unique; UNVERIFIED rows need a corpus-context or scan check first. Sorted by instances (sample mass).

| sample | form as cited | inst. | proposed expansion | NCC tier | NCC hit(s) |
|---|---|---:|---|---|---|
| S592 | `GOLĀDHY.` | 62 | GOLĀDHYĀYA (chapter 1 of the coded SIDDHĀNTAŚIROMAṆI) | prefix_ambig | 6_180_a_2881:Golādhyāya; 6_180_a_2882:Golādhyāya; 6_180_b_2883:Golādhyāya; 6_180_b_2884:Golādhyāya |
| S449 | `PRĀYAŚCITTEND` | 12 | PRĀYAŚCITTENDUŚEKHARA | prefix_unique | 13_185_a_2179:Prāyaścittenduśekhara; 13_185_a_2180:Prāyaścittenduśekhara; 13_185_b_2181:Prāyaścittenduśekhara |
| S552 | `WINDISCHMANN, Sancara` | 5 | WINDISCHMANN on ŚAṄKARA(?) — UNVERIFIED | prefix_ambig | 37_166_b_1930:Sañcārakalpa |
| S077 | `VIKRAMAC.` | 3 | VIKRAMACARITA / VIKRAMACAMPŪ — UNVERIFIED (ambiguous abbreviation) | prefix_ambig | 29_12_a_184:Vikramacampūvṛtti |
| S458 | `NĀNĀRTHARATNAM` | 3 | NĀNĀRTHARATNAMĀLĀ (or -MALIKĀ — UNVERIFIED) | prefix_ambig | 10_37_a_528:Nānārtharatnamālā; 10_37_a_529:Nānārtharatnamālā; 10_37_b_530:Nānārtharatnamālā |
| S183 | `KṚṢISAM̃GRAHA` | 2 | KṚṢISAṂGRAHA | none | — |
| S412 | `BHAVIṢYOTTARA-P` | 2 | BHAVIṢYOTTARAPURĀṆA | prefix_unique | 16_203_b_1439:Bhaviṣyottarapurāṇa |
| S054 | `JUMARAVYĀKARAṆA` | 1 | JUMARAVYĀKARAṆA (Jumara-school grammar; identity per NCC XXXVII p. 93b s.v. Saṃkṣiptasāra — UNVERIFIED as standalone work) | none | — |
| S075 | `PAÑKAT.` | 1 | PAÑCATANTRA | none | — |
| S101 | `VEDĀNTASŪTRA` | 1 | VEDĀNTASŪTRA | exact | 31_245_b_2279:Vedāntasūtra; 31_245_b_2280:Vedāntasūtra |
| S141 | `PAÑCAT.:` | 1 | PAÑCATANTRA (colon variant of S075) | prefix_ambig | 11_14_a_270:Pañcatantra; 11_14_a_271:Pañcatantra |
| S145 | `DIVYĀVADĀNA` | 1 | DIVYĀVADĀNA | exact | 9_52_b_858:Divyāvadāna |
| S185 | `VEDĀNTAPARIBHĀṢĀ` | 1 | VEDĀNTAPARIBHĀṢĀ | exact | 31_209_a_2003:Vedāntaparibhāṣā; 31_209_a_2004:Vedāntaparibhāṣā |
| S186 | `DURGOTSAVAPRAYOGA` | 1 | DURGOTSAVAPRAYOGA | exact | 9_86_b_1392:Durgotsavaprayoga |
| S217 | `MAHĀNĀT.` | 1 | MAHĀNĀṬAKA | prefix_ambig | 19_72_a_869:Mahānāṭaka; 19_75_b_870:Mahānāṭaka |
| S237 | `VĀMANA - P.` | 1 | VĀMANAPURĀṆA | exact | 28_118_b_1099:Vāmana; 28_119_a_1100:Vāmana; 28_119_a_1101:Vāmana; 28_119_a_1102:Vāmana |
| S323 | `ŚABDĀRTHAKALPATARU` | 1 | ŚABDĀRTHAKALPATARU | exact | 33_122_b_1269:Śabdārthakalpataru |
| S328 | `GOPATHA-BR.` | 1 | GOPATHA-BRĀHMAṆA | exact | 6_128_a_2062:Gopatha |
| S419 | `UTPATTITANTRA` | 1 | UTPATTITANTRA | exact | 2_315_b_5380:Utpattitantra |
| S471 | `SAMPUṬODBHAVA` | 1 | SAMPUṬODBHAVA | exact | 38_27_a_399:Sampuṭodbhava |
| S521 | `ŚĀNKH. ŚR.` | 1 | ŚĀṄKHĀYANA-ŚRAUTASŪTRA — UNVERIFIED | prefix_ambig | 33_10_b_85:Śaṅkha; 33_10_b_86:(Bhāgavata)Śaṅkha; 33_10_b_87:Śaṅkha; 33_10_b_88:Śaṅkha(muni) |
| S549 | `MULLER, SL.` | 1 | MÜLLER, SĀHITYADARPAṆA(?) — UNVERIFIED | none | — |
| S566 | `MUGDHAB` | 1 | MUGDHABODHA | prefix_ambig | 20_304_b_2818:Mugdhabālāvabodha |
| S580 | `DHĀRAṆĪSAM̃GRAHA` | 1 | DHĀRAṆĪSAṂGRAHA | revprefix | 9_297_b_4960:Dhāraṇī |
| S593 | `VIṢNU'S DHARMAŚ` | 1 | VIṢṆU'S DHARMAŚĀSTRA / DHARMASŪTRA — UNVERIFIED (seed example) | exact | 30_143_b_1455:Viṣṇu; 30_143_b_1456:Viṣṇu; 30_143_b_1457:Viṣṇu; 30_143_b_1458:Viṣṇu_(Viṣṇupūjā_?) |

Fork inside the list: S592 `GOLĀDHY.` (62 inst.) names a chapter of the already-coded SIDDHĀNTAŚIROMAṆI (`SIDDHĀNTAŚIR.` 1.282) — new code vs alias to the parent is MG's call; the census recommends the alias reading (one work, chapter cited).

## Draft triage list B — alias candidates (fuller/typo spellings of coded works)

| sample | form as cited | inst. | existing code | NCC tier |
|---|---|---:|---|---|
| S488 | `ANEKĀRTHADHVANIM` | 2 | ANEKĀRTHADHV. | prefix_unique |
| S112 | `BHĀṢĀPAR` | 1 | *BHĀṢĀP. | prefix_unique |
| S206 | `GRHYASAM̃GR.` | 1 | GṚHYASAM̃GR. | none |
| S231 | `CHĀHND. UP.` | 1 | CHĀND. UP. | none |
| S306 | `DĀŚAK.` | 1 | *DAŚAK. | prefix_ambig |
| S352 | `NYĀYASŪTRA` | 1 | *NYĀYA-S. | exact |
| S403 | `NĀRADA'S PAÑCARĀTRA,` | 1 | PAÑCAR. | exact |
| S405 | `VAJRĀSANASĀDHANAMĀLĀ` | 1 | VAJRĀSANASĀDHANAM. | revprefix |
| S410 | `KĀṬHAKA-Rec` | 1 | KĀṬH. | exact |
| S587 | `HVRIV.` | 1 | *HARIV. | none |
| S595 | `SARVADARŚARNAS.` | 1 | SARVADARŚANAS. | none |

## NCC mechanical tiers by shape (registration signal, not identification)

| shape | exact | prefix_unique | prefix_ambig | revprefix | none |
|---|---:|---:|---:|---:|---:|
| prose_work | 10 | 2 | 8 | 1 | 4 |
| coded_variant | 3 | 2 | 1 | 1 | 4 |
| composite | 29 | 4 | 23 | 2 | 34 |
| author_only | 9 | 0 | 6 | 0 | 14 |
| fragment | 0 | 1 | 8 | 0 | 32 |

Reading: `exact`/`prefix_unique` on a `prose_work` form is the strong-candidate core; the same tiers on `author_only` rows are mostly NCC person-name headwords (registration of the person, no work cited — the VYĀḌI pattern from `abbrv_source_ids_2026-12-12.md`), and on `composite` rows they attach to the embedded token, not to the form as a citable siglum.

## Parked classes (no code drafted)

- **author_only (29 forms / 74 instances)** — bare persons (European scholars and Indian authors). Draft disposition: no bibliography row (VYĀḌI pattern); three rows carry a person/work ambiguity flag for MG (S118 KARAKA, S314 NAYANĀNANDA, S391 RĀJAṆ.). Top mass: `LANGLOIS` (20), `BROCKHAUS` (11), `SCHIEFNER` (6), `YOHNS` (5), `KARAKA` (3), `POLEY` (3).
- **composite (92 forms / 234 instances)** — work or author bound inside another citation (`in/im/bei/nach/zu`, `Schol./Comm. zu`, manuscript-catalogue containers `in Verz. d. Oxf./B. H.`, enumerations). Draft disposition: W4 split/embedded-form lane, not new codes. Top mass: `Schol. zu ŚĀK.` (56), `NĀRADA in MIT.` (19), `Comm. zu TBR.` (12), `Schol. zu BHAṬṬ.` (12), `MAD. in NIGH. PR` (8), `GAṆIT. SPAṢṬĀDH.` (7).
- **fragment (41 forms / 104 instances)** — markup defects, anaphora (`dass.`, `ebend.`, `vgl.`), broken composites, unresolved abbreviations. Draft disposition: W4 markup lane; no referent recoverable from the form alone. Top mass: `Schol.).` (14), `SĀY.)` (11), `KULL.) M.` (10), `SĀY.) AIT. BR.` (9), `Schol.) HARIV.` (9), `Sch.:` (7).

## Premortem

- **Failure mode:** shape misjudgement (agent draft labels) sends a composite or author row into the new-code list. **Early signal:** MG ruling pass rejects the row; the `CLASS` note column states the binding evidence per row, so a wrong row is one-line correctable. **Mitigation:** nothing is applied — no bib rows, no aliases land from this census; MG rules each addition (H8894 pattern).
- **Failure mode:** NCC tier over-read as identification (homonymous person/work headwords). **Early signal:** hit iast disagrees with the proposed expansion in list A. **Mitigation:** tiers are reported as registration signals with hit ids; expansions marked UNVERIFIED stay unverified until a scan/context check.
- **Failure mode:** local NCC clone drift (different `ncc.jsonl` HEAD) changes tiers. **Early signal:** provenance line + `n_records` in the header. **Mitigation:** script refuses nothing but records the clone HEAD; re-running against a newer clone is one command and the TSV diff is the audit.
- **Point of no return:** none in this pass — docs, one script, one TSV; PR-only route (foreign-owned repo, human merges). Rollback = close the PR.

## Reproduce

```bash
python3 pwg_ls/pwg_dhaval/abbrvwork/abbrv11_zn5_ncc_census.py \
    --ncc ~/Documents/GitHub/SanskritLexicography/HeadwordLists/works_catalogue/ncc.jsonl
```

_Dr. Mārcis Gasūns_
