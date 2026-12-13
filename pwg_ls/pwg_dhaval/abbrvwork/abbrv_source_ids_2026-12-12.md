# Source identification: SAṂKṢIPTAS., MUIR, ST., VYĀḌI, TARKAS.

_Created: 12-12-2026 · Last updated: 13-12-2026_

Identification pass for four unmatched `<ls>` sources, a continuation of the
W2 head triage in
[abbrv_triage_2026-12-09.md](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwg_dhaval/abbrvwork/abbrv_triage_2026-12-09.md).
They sit below the fresh run's top-20, so the matcher can no longer help:
each row is either an alias of a print code, a missing bibliography row, or
an author quoted inside another source. Nothing here changes matching; the
proposed actions are listed at the end.

Counts are instances in the frozen 2016-17 extraction
([`pwg_ls2/p/lsextract_pwg.txt`](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls2/p/lsextract_pwg.txt));
the live fresh run is not committed per form, so live queue counts may
differ. The identifications do not depend on the counts.

Cross-check order: the PWG print list
([`pwgbib14_roman.txt`](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwgbib/digitization/pwgbib14_roman.txt))
first, then **NCC** (New Catalogus Catalogorum, Madras 1949-2019), then the
csl-pywork authority registry. NCC rows below were checked 12-12-2026 against
the NCC full text (volume/page/column given); NCC registers Sanskrit works and
authors, so an English work such as Muir's can only be checked negatively there.

## Summary

| Abbr. | Instances | Identity | Bibliography action | Confidence |
|---|---|---|---|---|
| `SAṂKṢIPTAS.` | 218 | Saṃkṣiptasāra, the 8-chapter grammar of Kramadīśvara (its Uṇādipariśiṣṭa is the Uṇādi-vṛtti PWG quotes) | add a print row with the title; the edition needs a scan | high |
| `MUIR, ST.` | 306 | Muir, Original Sanskrit Texts | exact alias to the existing `MUIR, Sanskr. Texts` (3.009) | certain |
| `VYĀḌI` | 209 | Vyāḍi, the ancient lexicographer (lost lexicon) | no row: he is quoted inside H.'s and AK.'s commentaries | high |
| `TARKAS.` | 191 | Tarkasaṃgraha of Annambhaṭṭa | print row added (#285); edition: Allahabad 1849 (Ballantyne) | high |

Only `MUIR, Sanskr. Texts` exists in the printed abbreviation list
([`pwgbib14_roman.txt`](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwgbib/digitization/pwgbib14_roman.txt));
the other three are Cologne additions whose authority rows are placeholders
(`c.199`, `c.227`, `c.048`).

## SAṂKṢIPTAS. = Saṃkṣiptasāra (Kramadīśvara)

PWG never cites it as an independent text: it is the container for the
Uṇādi-vṛtti.

- `UṆĀDIVṚ. im SAṂKṢIPTAS.` (entries 355014, 385688, 413020, 519956, 555846,
  808265) and `SAṂKṢIPTAS. ŚKDR.` (270648, 320669, 413020, 519956).
- `SAṂKṢIPTASĀRA, COLEBR. Misc. Ess. II, 46.` (223982) and a commentary
  `Titel eines Commentars zum Saṃkṣiptasāra` (333932) give the full name.
- Aufrecht, Catalogus Catalogorum, s.v. Saṃkṣiptasāra (quoted by the Cologne
  dictionary at <https://www.wisdomlib.org/definition/samkshiptasara>): a
  grammar in 8 chapters by Kramadīśvara with his own commentary; the
  Uṇādipariśiṣṭa is by Kramadīśvara; the school is called Rāsavata by
  Bharata on the Bhaṭṭikāvya.
- Manuscript witness: EAP781/1/1/174, Sanskrit and Prākrit grammar in 8
  chapters, author Kramadīśvara, 13th century
  (<https://eap.bl.uk/archive-file/EAP781-1-1-174>).
- NCC cross-check: **NCC XXXVII p. 93b** has the main entry ("gr. by
  Kramadīśvara, son of Cakrapāṇi and grandson of Śrīpati of Pūrvagrāma. A text
  of Jumara school, in 6 chs, has been amended in the C. Rasavatī of
  Jumaranandin. Hence it is called as Rāsavata ..."). The surrounding NCC
  volumes agree: XXXIX p. 284b (`Subantapāda` from the Saṃkṣiptasāra),
  XXXII p. 136a (`Vyākaraṇadurghaṭoddhāra` by Keśavadeva on Goyīcandra's C.
  on the Saṃkṣiptasāra), XIX p. 302b (`Bhāvārthadīpikā` by Maheśapañcānana).
  NCC's "6 chs" describes the Jumara-school text; Aufrecht's "8 chs" the
  work as a whole - same grammar, different recensions, no conflict with the
  identification.

So `SAṂKṢIPTAS.`, `SAṂKṢIPTASĀRA` (c.1586) and `SAṂKṢIPTAS. ŚKDR.` (c.1908)
all denote the same grammar; `ŚKDR.` only names the quoting compendium.

## MUIR, ST. = Muir, Original Sanskrit Texts

- The print row
  [`3.009`](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwgbib/digitization/pwgbib14_roman.txt)
  is `MUIR, Sanskr. Texts = Original Sanskrit Texts on the origin and
  progress of the Religion and Institutions of India ... By Y. MUIR.`
- `ST.` is simply *Sanskrit Texts*; the authority registry already carries
  `3.009a MUIR, ST. = MUIR, Sanskr. Texts ?` (tentative only because of the
  trailing `?`).
- Variants seen in the corpus: `MUIR, ST.`, `MUIR`, `MUIR, Sanskrit Texts`,
  `MUIR, Sanscrit Texts`, `J. MUIR`, `Y. MUIR`.
- NCC cross-check (negative by scope): NCC registers Sanskrit works and
  authors, not English books, so the *Original Sanskrit Texts* cannot appear
  there. What NCC does list are Muir's Sanskrit works - `Mānasadharmadīpikā`
  (XX p. 131a), `Mataparīkṣā` (XVIII p. 88b, under `Jān Myūr` VII p. 240b),
  `Vyavahārāloka` (XXXII p. 131a), `Śarmapaddhati` (XXXIII p. 170b). The PWG
  print row stays the authority for this abbreviation.

This is a pure alias case: no bibliography row is missing.

## VYĀḌI = the lexicographer Vyāḍi (lost lexicon)

- The print code `H.` is Hemacandra's Abhidhānacintāmaṇi (`1.116`) and `AK.`
  is the Amarakośa (`1.010`).
- PWG cites `VYĀḌI zu H. 210`, `VYĀḌI beim Schol. zu H. 104`,
  `VYĀḌI bei BHAR. zu AK.`, `VYĀḌI und RABHASA bei UJJVAL`,
  `VYĀḌI im Comm. zu H.`.
- Aufrecht/NCC s.v. Vyāḍi (Cologne: <https://www.wisdomlib.org/definition/vyadi>):
  a lexicographer before the 5th century C.E. whose work is not traceable;
  he is quoted by Hemacandra in the Abhidhānacintāmaṇi, by Rāyamukuṭa and
  Maheśvara on the Amarakośa, by Ujjvaladatta and others. His lexicon is
  commonly taken to be the Utpalinīkośa
  (<https://github.com/sanskrit-kosha/kosha/blob/master/utpalini_vyadi/orig/utpalini.txt>).
- NCC cross-check: **NCC XXXII p. 145a-146a** registers four distinct Vyāḍis.
  The lexicographer row is the one PWG cites: "a Lexicographer (before 500
  C.E.). q. in Ṛkprātiśākhya ... by Hemacandra in Abhidhānacintāmaṇi, Oxf.
  185b; by Maheśvara in Viśvaprakāśa ... Medinīkara, Ujjvaladatta, Rāyamukuṭa,
  Bhānujī in their C. on Amarakośa, Oxf. 182b; Śivarāma on Vāsavadattā ...".
  The other rows (grammarian alias Dākṣāyaṇa, medical author, Buddhist
  Vyāḍipāda/Vyāḍala) are different persons and do not bear on the PWG
  citation. No edition of the lexicon is listed.

VYĀḌI is therefore an author quoted *inside* H. and the AK. commentaries,
not an edition PWG could have used. There is no honest bibliography row to
add, and no page to link to.

## TARKAS. = Tarkasaṃgraha (Annambhaṭṭa)

- Cited sections in PWG: 1-22, 25-27, 29, 31, 32, 37-46, 48-59 (maximum 59).
- These are exactly the kind of numbers of the Tarkasaṃgraha's continuous
  section numbering; e.g. §19, §26, §29, §45, §46, §48, §49, §51 and §59 are
  established sections of the text
  (<https://nithinpalal.com/granthalaya/tarkasangraha>,
  <http://gretil.sub.uni-goettingen.de/gretil/1_sanskr/6_sastra/3_phil/nyaya/antsdi_u.htm>).
- PWG cites it beside `BHĀṢĀP.` (Bhāṣāpariccheda) and `TATTVAS.`, i.e. the
  Nyāya-Vaiśeṣika primers.
- `TARKASAM̃GR.` (18 instances in the frozen extraction) is the same work
  under a fuller spelling and should be unified with it.
- NCC cross-check: NCC registers the Tarkasaṃgraha of Annambhaṭṭa as a work
  with a large commentary tradition - `Annambhaṭṭa` alone returns 70 NCC
  entries (e.g. `Tarkaprakāśinī` by Caṇḍeśvara, `Bālagādādharī` or `Dīpikā`
  by Annambhaṭṭa himself on his own Tarkasaṃgraha, `Śeṣārthapūraṇī`,
  `Padārthasāgara`). The identification of the work is therefore solid; the
  section numbering still belongs to one edition and needs the scan.

The edition is the Allahabad 1849 one, Ballantyne's: the PW/PWKVN sibling
preface records `Tarkas. = Tarkasaṁgraha, Allahabad 1849 (Roth)`, and the 1849
Allahabad imprint is Ballantyne's edition of the text
(<https://catalog.hathitrust.org/Record/011531001>, scan
<https://archive.org/details/lecturesonnyyap00annagoog>). The authority rows
carry it (csl-pywork#119). The section numbers still need checking against
that scan: the book runs to 59 pages, so a page-vs-section reading has to be
ruled out before sections are cited.

## Author-only candidates (13-12-2026)

The `VYĀḌI` display question generalizes: which source codes name a person and
nothing else? Census over the current verified-authority run (`abbrv4.py
--authority-mode verified`; `sortedcrefs.txt` and `pwgbib14_roman.txt` of
13-12-2026), counts = unmatched instances.

Already author-shaped entries (the expansion is a person):
`AGNISV.` = AGNISVĀMIN, `AMARAD.` = AMARADATTA, `ANNAM̃BH.` = ANNAM̃BHAṬṬA,
`BAUDH.` = BAUDHĀYANA, `DRĀHY.` = DRĀHYĀYAṆA, `DURGAD.` = DURGĀDĀSA,
`GOVINDABH.` = GOVINDABHAṬṬA, `KĀLID.` = KĀLIDĀSA, `KĀTY.` = KĀTYĀYANA,
`KOS.` = KOSEGARTEN, `LOIS.` = LOISELEUR DESLONGCHAMPS,
`MĀDHAVAK.` = MĀDHAVAKĀRA, `MALLIN.` = MALLINĀTHA, `SĀY.` = SĀYAṆA,
`ST.` = STENZLER (print list); `BURN.` = Eugène BURNOUF, `HEM.` = HEMACANDRA,
`LANGL.` = Alexandre Langlois, `VĀCASP.` = VĀCASPATI,
`YAVANEŚV.` = YAVANEŚVARA (authority).

Bare surnames still `= ?` in the authority, person plausibly named by the
string:

| code | instances | referent |
|---|---:|---|
| `VĀMANA` | 118 | Vāmana |
| `KAṆ.` | 79 | Kaṇāda |
| `WEBER` | 42 | Albrecht Weber |
| `HALL.` | 40 | Fitzedward Hall |
| `HAUGHT` | 40 | Haughton |
| `STENZLER` | 34 | A. F. Stenzler |
| `KERN` | 28 | H. Kern |
| `LASSEN` | 26 | Christian Lassen |
| `HĀLA` | 24 | Hāla |
| `GOLD` | 20 | Goldstücker |
| `DURGA` | 18 | Durgācārya |
| `FOUCAUX` | 17 | É. Foucaux |
| `TROYER` | 16 | Anthony Troyer |
| `WESTERGAARD` | 13 | N. L. Westergaard |
| `BROCKHAUS` | 11 | Hermann Brockhaus |
| `BHARATA` | 11 | Bharata |
| `PĀṆINI` | 9 | Pāṇini |
| `WIND` | 9 | Windisch |
| `BOPP` | 8 | Franz Bopp |
| `PISCHEL` | 7 | Richard Pischel |
| `BALLANTYNE` | 7 | J. R. Ballantyne |
| `SCHIEFNER` | 6 | Anton Schiefner |
| `ROTH` | 6 | Rudolf Roth |
| `MANU` | 6 | Manu |
| `KÖPPEN` | 6 | K. F. Köppen |
| `KAṆĀDA` | 5 | Kaṇāda |
| `SCHLEGEL` | 5 | A. W. Schlegel |

Unresolved strings that may be authors but carry no evidence yet: `ŚR.` (18),
`TR` (15), `BALA` (6), `VĪR.` (5), `SĀH.` (5). `Ind` (21) is Weber's Indische
Studien and `MACK. Coll.` (69) the Mackenzie Collection - works, not authors.

### Still unsure, and how sister dictionaries can settle it (13-12-2026)

The table above settles the *person* behind each string, never the work. Three
groups remain:

- **Bare surname, work unnamed** - every row of the table.
- **Homograph risk** - `MANU` may be Manusmṛti (a text, cited by chapter and
  verse) rather than the author; `BHARATA` the Nāṭyaśāstra or Bhārata;
  `KAṆ.` and `KAṆĀDA` are two codes for Kaṇāda, yet PWG's own
  `pwgpref09.md` also has `Kân. = Kânakja in Haeb. Chrest.`; `DURGA` is not
  `DURGAD.` (= Durgādāsa) and `VĀMANA` is not `VĀMANA-P.` (the Purāṇa).
- **No evidence at all** - `ŚR.` (18), `TR` (15), `BALA` (6), `VĪR.` (5),
  `SĀH.` (5).

Comparing with the sister dictionaries is the cheapest solver, because they
share the sigla vocabulary and often carry the same siglum with a qualifier
that names the work:

- **PWG itself spells the qualifier somewhere**: `WEBER, RĀMAT. UP.` (35
  instances), `WESTERGAARD, Radd. III.` (4), `HAUGHTON, A Dict. BENG. and S.`
  (2), `PISCHEL, de Gramm. prācr.`, `ROTH, Zur L. u. G. d. W.`, `SĀH. D.`
  (Sāhityadarpaṇa). The qualified sibling usually names the work behind the
  bare form.
- **PW carries the same abbreviations with expansions** in `pwpref*`:
  `Kan. = Kanâda's Vaiçeshikadarçana in der Bibl. ind.`,
  `Vâmana = Vâmana's Kâvjâlaṁkâravṛtti, Ausg. von Cappeller`,
  `Weber, Lit.` (21 `<ls>` in `pw.txt`). PW is also the dictionary that
  settled `Tarkas. = Tarkasaṁgraha, Allahabad 1849 (Roth)`.
- **The Cologne authority registry is shared** by all dictionaries, so one
  verified expansion serves every one of them.

A hit in another dictionary is a proposal, not proof: `WEBER` is
`WEBER, Lit.` in one place and `WEBER, RĀMAT. UP.` in another, and the same
surname can denote different works in different dictionaries. The PWG
citation context (neighbouring sources, chapter/verse shape) has to confirm
before an authority row is written.

Author-only picture: only `VYĀḌI` is author-only on evidence (lost lexicon,
quoted inside the H. and AK. commentaries); the other bare surnames should
first be tied to a work. The display policy should therefore treat
author-only as the fallback for the `VYĀḌI` class, not as the default.

## Measured alias batch (12-12-2026)

The `MUIR, ST` family is now in `abbrvaliases.tsv` as four prefix rows
(`MUIR, ST`; `MUIR, Sanskrit Texts`; `MUIR, Sanscrit Texts`;
`MUIR, Sanskr Texts` → `MUIR, Sanskr. Texts`). On the frozen fixture
(`sortedcrefs.txt` + `pwgbib14_roman.txt`) the split moves from
5,064 records / 313,347 instances matched (4,257 / 30,882 missed) to
**5,076 / 313,405** matched (4,245 / 30,824 missed): 12 records and 58
instances recovered, every one a `MUIR` variant, and 0 previously matched
row changed. The committed `matchcrefs*.txt` were regenerated in the same
pass; that regeneration also folds in the #272 matcher changes, which had
not been re-emitted into the committed outputs (313,337 → 313,405 instances
overall).

## Next

1. NCC first: run every remaining identification row through the full NCC
   text (the NCC corpus used by A68; online mirror
   <https://vmlt.in/ncc/search>) before the csl-pywork registry. Volume/page
   cite the hit, or record the negative for works outside NCC's scope.
2. Alias batch: `MUIR, ST.` (and the `MUIR` variants) to `MUIR, Sanskr.
   Texts`, measured on the frozen fixture and listed in the review file
   (done 12-12-2026, see *Measured alias batch*).
3. Print rows for `TARKAS.` and `SAṂKṢIPTAS.` through the cp1252 originals
   and `concat_roman.py` (done #285); the `TARKAS.` edition is Allahabad 1849
   (Ballantyne) - check the section numbers against its scan.
4. Authority registry (csl-pywork): `c.048 TARKAS.` is filled; `c.088`,
   `c.1436`, `c.2348` (the Tarkasaṃgraha spellings) carry the edition in
   csl-pywork#119; `c.199 SAṂKṢIPTAS.` and `c.227 VYĀḌI` were filled in #118.
5. Author-only display: only `VYĀḌI` qualifies on evidence; tie the other
   bare surnames to a work first (see *Still unsure*).

_Dr. Mārcis Gasūns_
