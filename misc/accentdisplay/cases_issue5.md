# accentdisplay specimen ledger — the accent-order cases behind example2

_Created: 12-12-2026 · Last updated: 12-12-2026_

_Dr. Mārcis Gasūns_

Why this file exists: `readme.txt` used to end with a `--- rest of file for later
use` tail pasted from
[pwg_ls2/pratishakya](https://github.com/sanskrit-lexicon/PWG/tree/main/pwg_ls2/pratishakya) —
scripts (`changes_1.py`, `changes_2.py`, `changes_remark.py`, `updateByline.py`)
that live **there**, not here, plus three (`convert.py`, `convert1.py`,
`make_tooltip.py`) that exist nowhere in the repo. That tail was the landmine
[PIPELINE_MANUAL.md](https://github.com/sanskrit-lexicon/PWG/blob/main/docs/PIPELINE_MANUAL.md)
records as known trap №2 (retained PW notes misread as this folder's
documentation). The *specimen lists* inside it are the only part worth keeping —
they are the ground truth the ordering work was derived from — so they are kept
here verbatim, with the surrounding commands dropped.

## 1. Cases that displayed wrongly (accent run sits before the anudātta / visarga)

12 lines, 9 distinct spellings (`sva1^\H` and `ta\nva1^\H` appear twice), from
`changes_1.py` over `pwg.txt`:

```
; x = na\dya1^\H
; x = sva1^\H
; x = ta\nva1^\H
; x = pariva\rgya1^\H
; x = viSvE^rvI\ryE\3^\H
; x = pra\sva1^\H
; x = sva1^\H
; x = sarvA^sta\nva1^\H
; x = ru\da\tya1^\H
; x = vida\Tya1^\H
; x = ta\nva1^\H
```

The question the tail recorded against them: *«How to change slp1_deva1.xml so
these display properly?»* — i.e. the defect was in the transcoding, which is
what `slp1_deva3.xml` + `example2` now address.

## 2. Cases where the spelling was wrong (accent should precede `[MH]`)

15 lines from `changes_2.py` — these displayed acceptably but encoded the accent
*after* the mark, which is not the corpus convention:

```
; x = dU\Qya1^H\
; x = ruda\tya1^H\
; x = su\Bva1^H\
; x = azwaka\rRya1^H\
; x = asi^knyA^M\
; x = udraTA^nA^M\
; x = su\Bva1^H\
; x = sva1^H\
; x = su\Bva1^H\
; x = Da\rtAra^mo\Ryo\3^H\
; x = nApara^M\
; x = martya^M\
; x = ti\mraSca\mva1^H\
; x = manu\zyA\3^H\
; x = ta\nva1^H\
```

## 3. The two extra `[HM][\/^]` matches the Emacs census found

```
<L>28552<pc>3-0214<k1>tan<k2>tan<h>1
3-9218 4)
281980 old <ls>ṚV. 6, 46, 12.</ls> {#aM\Ho\yuva^sta\nva^stanvate\ vi#}
281980 new <ls>ṚV. 6, 46, 12.</ls> {#a\Mho\yuva^sta\nva^stanvate\ vi#}

<L>32023<pc>3-0515<k1>dama<k2>dama/<h>1
316133 old <ls n="ṚV.">1, 1, 8.</ls> <ls n="ṚV.">2, 2, 11.</ls> <ls n="ṚV.">4, 8, 3.</ls> <ls>VS. 8, 24.</ls> {#siM\Ho na dame^#}
316133 new <ls n="ṚV.">1, 1, 8.</ls> <ls n="ṚV.">2, 2, 11.</ls> <ls n="ṚV.">4, 8, 3.</ls> <ls>VS. 8, 24.</ls> {#si\Mho na dame^#}
```

## 4. Status on the current corpus (probed 12-12-2026)

Corpus: [csl-orig](https://github.com/sanskrit-lexicon/csl-orig) `v02/pwg/pwg.txt`
at commit `cf53a42` (2026-07 correction batch), 593,596 lines, 196,146 accented
`{#...#}` bodies. Census command:
`python3 misc/accentdisplay/make_deva3.py --measure pwg.txt`.

| Class | Occurrences | Reading |
|---|---|---|
| mark then accent (`[MH~]` followed by `[\/^]`) — §2 above | **0** | the spelling repair landed in the corpus; nothing left to fix at source |
| accent run then mark (`[\/^]+` then `[MH~]+`) | **2,478**, 11 distinct classes, max accent run **2** | correct spelling; the *display* question of §1 is a transcoding question, not a corpus one |

The 11 classes: `^H` 776 · `\M` 656 · `^M` 553 · `\H` 266 · `/M` 183 · `^~` 18 ·
`\~` 11 · `/H` 8 · `^\H` 5 · `/~H` 1 · `^\M` 1. `slp1_deva3.xml` encodes
exactly these — `make_deva3.py --check` fails if the corpus grows a class the
generated set does not cover.

## 5. What `example2` does with this

21 corpus-derived rows (two shortest tokens per class) plus 4 control rows, each
rendered twice: `slp1_deva2` for adhishila (order-preserving) and
`slp1_deva3` for siddhanta (order-adjusting). Both columns carry **identical**
accent code points (`0951` svarita, `0952` anudātta, `a8eb` udātta — the
2021 experiment recorded in `slp1_deva2.xml`), so a glyph difference is a font
difference, not an encoding difference. `example2.py` self-checks on every run:
no tone mark may precede a post-vocalic mark in deva3, deva3 must be a
permutation of deva2, and at least one deva2 row must violate the order rule —
otherwise the exhibit is vacuous.

## 6. Open question, deliberately not decided

Inside an accent run, SLP1 order is kept: `^\` becomes `0951` (svarita) then
`0952` (anudātta). Their canonical combining classes are 230 and 220, so Unicode
canonical reordering (NFC) would swap them to `0952 0951`. `slp1_deva1.xml`
emitted the same SLP1 order, and `example2` keeps it; whether the fonts and the
corpus prefer canonical order is a rendering question that needs a glyph check
on `fonts/siddhanta.ttf` and `fonts/Adishila.ttf`, not a code decision taken
silently here.

## References

- [sanskrit-lexicon/PWG issue 5](https://github.com/sanskrit-lexicon/pwg/issues/5) —
  the accent-code-point experiment recorded in `slp1_deva2.xml` (08-06-2021).
- [COLOGNE issue 354](https://github.com/sanskrit-lexicon/COLOGNE/issues/354) —
  conjunct-consonant frequency, the source of `example3a`.
- `transcoder.py` — Jim Funderburk's finite-state transcoder (2011-12, GPL),
  vendored here.
