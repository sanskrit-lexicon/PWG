# Vārttika adjudication (issue160, W4)

_Created: 12-12-2026 · Last updated: 12-12-2026_

Drains the 44 named irreducibles left by the Vārttika composite-split campaign
(PR #277, `change_varttika_1.txt`). The mechanical splitter handled 2120 safe
sites; this pass reads the remaining 44 (31 `multi-is`, 13 `post-other`) one by
one against the pinned v1e text and records a decision for each. Every row is
resolvable under the reading rule below; no row is left untouched.

## Reading rule

After a Vārttika token the next number is the vārttika's own number; anything
after it is the next Pāṇini address, written with PWG's usual continuation
shorthand (`p,s` under the current adhyāya, `s` under the current
adhyāya+pāda, a three-number sequence is a full address).

Evidence in the same text:

- The period-separated forms of the same shapes are attested throughout the
  text: 72 × `Vārtt. n. <one-number continuation>`, 30 × `Vārtt. n. <p,s
  continuation>` and 28 × `Vārtt. n. <full a,p,s address>`. The comma rows are
  these shapes with the period misprinted as a comma, so the first number stays
  the vārttika's number.
- The comma sequence can never be a vārttika list: after the first number the
  sequences are non-monotonic (`7,4,93`, `6,4,24`, `2,1,35`, …), and vārttikas
  are numbered in ascending order. Where a sequence is ascending (`2,3,13`,
  `3,71`) the tag is followed by a further dangling `Vārtt.`, which would have
  no sūtra to attach to under the list reading.
- Continuation shorthand is the text's own style, e.g.
  `<ls n="P. 6,">2,106</ls>` = P. 6,2,106, and in the same rows `176` after
  P. 6,1,37 = P. 6,1,176.

## Outcome

| artifact | contents |
|---|---|
| `change_varttika_2.txt` | 43 change transactions covering the 44 named tags |
| this ledger | one reading decision per named tag |

Census (`abbrv8_v1e_census.py --codes "Vārtt."`) over the pinned base and the
two applied stages:

| text | sites | matcher-miss |
|---|---|---|
| base `pwg.txt` (sha256 `430c910f…bb62166`) | 1947 | 25 |
| after `change_varttika_1.txt` | 2157 | 0 |
| after `change_varttika_2.txt` | 2203 | 0 |

`change_varttika_2.txt` is generated against the post-#1 text (line 73572 also
carries a #1 split in a neighbouring tag, so its `old` text includes it). For
the csl-orig queue the two campaigns are combined into one pristine-base change
file, because the monthly drain applies queued files in a single pass.

## Per-row decisions

One block per unique line (44 named tags on 43 lines; line 447490 carries two).
`was` is the named tag, `now` is its adjudicated replacement.

### 1. line 6511 · multi-is
- was: `<ls>P. 7,4,93, <is n="Vārttika">Vārtt.</is> 3. 1,2,48, <is n="Vārttika">Vārtt.</is></ls>`
  now: `<ls>P. 7,4,93</ls>, <ls>Vārtt. 3</ls>. <ls>P. 1,2,48</ls>, <ls>Vārtt.</ls>`

### 2. line 6680 · multi-is
- was: `<ls>P. 6,1,115, <is n="Vārttika">Vārtt.</is> 1. 7,4,67, <is n="Vārttika">Vārtt.</is> 2. 8,2,88, <is n="Vārttika">Vārtt.</is> 1. 8,2,37</ls>`
  now: `<ls>P. 6,1,115</ls>, <ls>Vārtt. 1</ls>. <ls>P. 7,4,67</ls>, <ls>Vārtt. 2</ls>. <ls>P. 8,2,88</ls>, <ls>Vārtt. 1</ls>. <ls>P. 8,2,37</ls>`

### 3. line 8741 · multi-is
- was: `<ls>P. 2,4,3, <is n="Vārttika">Vārtt.</is> 2. 6,4,114, <is n="Vārttika">Vārtt.</is> 3</ls>`
  now: `<ls>P. 2,4,3</ls>, <ls>Vārtt. 2</ls>. <ls>P. 6,4,114</ls>, <ls>Vārtt. 3</ls>`

### 4. line 16029 · post-other
- was: `<ls>P. (ed. Calc.) 1,4,65, <is n="Vārttika">Vārtt.</is> 3,3,106</ls>`
  now: `<ls>P. (ed. Calc.) 1,4,65</ls>, <ls>Vārtt. 3</ls>, <ls n="P. 1,">3,106</ls>`

### 5. line 22420 · multi-is
- was: `<ls n="P.">1,4,89, <is n="Vārttika">Vārtt.</is> 1,1,14, <is n="Kārikā">Kār.</is></ls>`
  now: `<ls n="P.">1,4,89</ls>, <ls>Vārtt. 1</ls>, <ls n="P. 1,">1,14</ls>, <ls>Kār.</ls>`

### 6. line 23384 · post-other
- was: `<ls>P. 7,3,69, <is n="Vārttika">Vārtt.</is> 2,1,35</ls>`
  now: `<ls>P. 7,3,69</ls>, <ls>Vārtt. 2</ls>, <ls n="P. 7,">1,35</ls>`

### 7. line 30221 · multi-is
- was: `<ls>P. 8,2,16, <is n="Vārttika">Vārtt.</is> 2. 4,2,36, <is n="Vārttika">Vārtt.</is> 4</ls>`
  now: `<ls>P. 8,2,16</ls>, <ls>Vārtt. 2</ls>. <ls>P. 4,2,36</ls>, <ls>Vārtt. 4</ls>`

### 8. line 40336 · post-other
- was: `<ls>P. 4,3,23, <is n="Vārttika">Vārtt.</is> 3. 4,3,8</ls>`
  now: `<ls>P. 4,3,23</ls>, <ls>Vārtt. 3</ls>. <ls>P. 4,3,8</ls>`

### 9. line 41209 · multi-is
- was: `<ls n="P.">5,3,5, <is n="Vārttika">Vārtt.</is> 1. 8,1,12, <is n="Vārttika">Vārtt.</is> 1</ls>`
  now: `<ls n="P.">5,3,5</ls>, <ls>Vārtt. 1</ls>. <ls>P. 8,1,12</ls>, <ls>Vārtt. 1</ls>`

### 10. line 49769 · multi-is
- was: `<ls>P. 2,1,4, <is n="Vārttika">Vārtt.</is> 2. 18, <is n="Vārttika">Vārtt.</is> 10</ls>`
  now: `<ls>P. 2,1,4</ls>, <ls>Vārtt. 2</ls>. <ls n="P. 2,1,">18</ls>, <ls>Vārtt. 10</ls>`

### 11. line 56893 · multi-is
- was: `<ls>P. 6,3,52, <is n="Vārttika">Vārtt.</is> 2. 7,2,99, <is n="Vārttika">Vārtt.</is> 3</ls>`
  now: `<ls>P. 6,3,52</ls>, <ls>Vārtt. 2</ls>. <ls>P. 7,2,99</ls>, <ls>Vārtt. 3</ls>`

### 12. line 58379 · multi-is
- was: `<ls>P. 1,1,36, <is n="Vārttika">Vārtt.</is> 2,3,13, <is n="Vārttika">Vārtt.</is> 1. 5,1,7, <is n="Vārttika">Vārtt.</is> 3</ls>`
  now: `<ls>P. 1,1,36</ls>, <ls>Vārtt. 2</ls>, <ls n="P. 1,">3,13</ls>, <ls>Vārtt. 1</ls>. <ls>P. 5,1,7</ls>, <ls>Vārtt. 3</ls>`

### 13. line 59076 · multi-is
- was: `<ls>P. 3,3,21, <is n="Vārttika">Vārtt.</is> 1. 4,1,49, <is n="Vārttika">Vārtt.</is> 4</ls>`
  now: `<ls>P. 3,3,21</ls>, <ls>Vārtt. 1</ls>. <ls>P. 4,1,49</ls>, <ls>Vārtt. 4</ls>`

### 14. line 61638 · multi-is
- was: `<ls>P. 5,2,37, <is n="Vārttika">Vārtt.</is> 1. 5,1,19, <is n="Kārikā">Kār.</is></ls>`
  now: `<ls>P. 5,2,37</ls>, <ls>Vārtt. 1</ls>. <ls>P. 5,1,19</ls>, <ls>Kār.</ls>`

### 15. line 64763 · post-other
- was: `<ls>P. 7,3,45, <is n="Vārttika">Vārtt.</is> 6. 6,1,88</ls>`
  now: `<ls>P. 7,3,45</ls>, <ls>Vārtt. 6</ls>. <ls>P. 6,1,88</ls>`

### 16. line 69754 · post-other
- was: `<ls>P. 3,2,178, <is n="Vārttika">Vārtt.</is> 1. 6,4,83</ls>`
  now: `<ls>P. 3,2,178</ls>, <ls>Vārtt. 1</ls>. <ls>P. 6,4,83</ls>`

### 17. line 72955 · post-other
- was: `<ls n="P.">3,1,48, <is n="Vārttika">Vārtt.</is> 7,4,93</ls>`
  now: `<ls n="P.">3,1,48</ls>, <ls>Vārtt. 7</ls>, <ls n="P. 3,">4,93</ls>`

### 18. line 72959 · post-other
- was: `<ls n="P.">3,1,48, <is n="Vārttika">Vārtt.</is> 7,4,93</ls>`
  now: `<ls n="P.">3,1,48</ls>, <ls>Vārtt. 7</ls>, <ls n="P. 3,">4,93</ls>`

### 19. line 73572 · post-other
- was: `<ls n="P.">7,2,13, <is n="Vārttika">Vārtt.</is> 7,4,29</ls>`
  now: `<ls n="P.">7,2,13</ls>, <ls>Vārtt. 7</ls>, <ls n="P. 7,">4,29</ls>`

### 20. line 74711 · multi-is
- was: `<ls>P. 6,1,94, <is n="Vārttika">Vārtt.</is> 2. 4,1,66, <is n="Vārttika">Vārtt.</is></ls>`
  now: `<ls>P. 6,1,94</ls>, <ls>Vārtt. 2</ls>. <ls>P. 4,1,66</ls>, <ls>Vārtt.</ls>`

### 21. line 111940 · post-other
- was: `<ls n="P.">1,4,1, <is n="Vārttika">Vārtt.</is> 2. fgg.</ls>`
  now: `<ls n="P.">1,4,1</ls>, <ls>Vārtt. 2. fgg.</ls>`

### 22. line 117291 · multi-is
- was: `<ls>P. 4,2,93, <is n="Vārttika">Vārtt.</is> 3,71, <is n="Vārttika">Vārtt.</is> 6,2,91</ls>`
  now: `<ls>P. 4,2,93</ls>, <ls>Vārtt. 3</ls>, <ls n="P. 4,2,">71</ls>, <ls>Vārtt. 6</ls>, <ls n="P. 4,">2,91</ls>`

### 23. line 119839 · post-other
- was: `<ls>P. 6,4,66, <is n="Vārttika">Vārtt.</is> 3,2,74</ls>`
  now: `<ls>P. 6,4,66</ls>, <ls>Vārtt. 3</ls>, <ls n="P. 6,">2,74</ls>`

### 24. line 140180 · multi-is
- was: `<ls>P. 5,1,20, <is n="Vārttika">Vārtt.</is> 7,3,15, <is n="Vārttika">Vārtt.</is></ls>`
  now: `<ls>P. 5,1,20</ls>, <ls>Vārtt. 7</ls>, <ls n="P. 5,">3,15</ls>, <ls>Vārtt.</ls>`

### 25. line 156509 · post-other
- was: `<ls>P. 6,1,176, <is n="Vārttika">Vārtt.</is> 2. 8,2,15</ls>`
  now: `<ls>P. 6,1,176</ls>, <ls>Vārtt. 2</ls>. <ls>P. 8,2,15</ls>`

### 26. line 207132 · multi-is
- was: `<ls>P. 5,1,58, <is n="Vārttika">Vārtt.</is> 6. 2,37, <is n="Vārttika">Vārtt.</is> 4</ls>`
  now: `<ls>P. 5,1,58</ls>, <ls>Vārtt. 6</ls>. <ls n="P. 5,">2,37</ls>, <ls>Vārtt. 4</ls>`

### 27. line 215240 · multi-is
- was: `<ls n="P. 2,">1,51, <is n="Vārttika">Vārtt.</is> 3. 5,1,58, <is n="Vārttika">Vārtt.</is> 2</ls>`
  now: `<ls n="P. 2,">1,51</ls>, <ls>Vārtt. 3</ls>. <ls>P. 5,1,58</ls>, <ls>Vārtt. 2</ls>`

### 28. line 228139 · post-other
- was: `<ls>P. 4,1,55, <is n="Vārttika">Vārtt.</is> 1—3</ls>`
  now: `<ls>P. 4,1,55</ls>, <ls>Vārtt. 1—3</ls>`

### 29. line 237248 · multi-is
- was: `<ls>P. 2,2,18, <is n="Vārttika">Vārtt.</is> 4 (<ab>eig.</ab> 5). 24, <is n="Vārttika">Vārtt.</is> 5</ls>`
  now: `<ls>P. 2,2,18</ls>, <ls>Vārtt. 4 (<ab>eig.</ab> 5)</ls>. <ls n="P. 2,2,">24</ls>, <ls>Vārtt. 5</ls>`

### 30. line 243743 · multi-is
- was: `<ls>P. 3,1,26, <is n="Vārttika">Vārtt.</is> 2. 8,4,68, <is n="Vārttika">Vārtt.</is> 1</ls>`
  now: `<ls>P. 3,1,26</ls>, <ls>Vārtt. 2</ls>. <ls>P. 8,4,68</ls>, <ls>Vārtt. 1</ls>`

### 31. line 255055 · multi-is
- was: `<ls>P. 8,2,6, <is n="Vārttika">Vārtt.</is> 3. 85, <is n="Vārttika">Vārtt.</is> 1</ls>`
  now: `<ls>P. 8,2,6</ls>, <ls>Vārtt. 3</ls>. <ls n="P. 8,2,">85</ls>, <ls>Vārtt. 1</ls>`

### 32. line 260002 · multi-is
- was: `<ls>P. 1,2,48, <is n="Vārttika">Vārtt.</is> 4,3, <is n="Vārttika">Vārtt.</is></ls>`
  now: `<ls>P. 1,2,48</ls>, <ls>Vārtt. 4</ls>, <ls n="P. 1,2,">3</ls>, <ls>Vārtt.</ls>`

### 33. line 299158 · post-other
- was: `<ls>P. 5,1,94, <is n="Vārttika">Vārtt.</is> 1. 2 und PAT.</ls>`
  now: `<ls>P. 5,1,94</ls>, <ls>Vārtt. 1. 2</ls> und <ls>PAT.</ls>`

### 34. line 315536 · multi-is
- was: `<ls>P. 8,2,6, <is n="Vārttika">Vārtt.</is> 1. 8,3,15, <is n="Vārttika">Vārtt.</is> 2</ls>`
  now: `<ls>P. 8,2,6</ls>, <ls>Vārtt. 1</ls>. <ls>P. 8,3,15</ls>, <ls>Vārtt. 2</ls>`

### 35. line 400353 · multi-is
- was: `<ls>P. 3,1,145, <is n="Vārttika">Vārtt.</is> 6,4,24, <is n="Vārttika">Vārtt.</is> 5</ls>`
  now: `<ls>P. 3,1,145</ls>, <ls>Vārtt. 6</ls>, <ls n="P. 3,">4,24</ls>, <ls>Vārtt. 5</ls>`

### 36. line 403101 · multi-is
- was: `<ls>P. 6,4,24, <is n="Vārttika">Vārtt.</is> 3. 3,1,26, <is n="Vārttika">Vārtt.</is> 4</ls>`
  now: `<ls>P. 6,4,24</ls>, <ls>Vārtt. 3</ls>. <ls>P. 3,1,26</ls>, <ls>Vārtt. 4</ls>`

### 37. line 411496 · multi-is
- was: `<ls>P. 6,1,37, <is n="Vārttika">Vārtt.</is> 2. 176, <is n="Vārttika">Vārtt.</is> 1. 8,2,15, <is n="Vārttika">Vārtt.</is> 1</ls>`
  now: `<ls>P. 6,1,37</ls>, <ls>Vārtt. 2</ls>. <ls n="P. 6,1,">176</ls>, <ls>Vārtt. 1</ls>. <ls>P. 8,2,15</ls>, <ls>Vārtt. 1</ls>`

### 38. line 423730 · multi-is
- was: `<ls>P. 1,1,58, <is n="Vārttika">Vārtt.</is> 2. 7,4,1, <is n="Vārttika">Vārtt.</is> 3. 93, <is n="Vārttika">Vārtt.</is> 1</ls>`
  now: `<ls>P. 1,1,58</ls>, <ls>Vārtt. 2</ls>. <ls>P. 7,4,1</ls>, <ls>Vārtt. 3</ls>. <ls n="P. 7,4,">93</ls>, <ls>Vārtt. 1</ls>`

### 39. line 442830 · multi-is
- was: `<ls>P. 6,4,120, <is n="Vārttika">Vārtt.</is> 3. 8,2,48, <is n="Vārttika">Vārtt.</is> 2</ls>`
  now: `<ls>P. 6,4,120</ls>, <ls>Vārtt. 3</ls>. <ls>P. 8,2,48</ls>, <ls>Vārtt. 2</ls>`

### 40. line 447490 · multi-is
- was: `<ls>P. 4,1,170, <is n="Vārttika">Vārtt.</is> 2. 158, <is n="Vārttika">Vārtt.</is> 2. 2,2,36, <is n="Vārttika">Vārtt.</is> 3. 3,16, <is n="Vārttika">Vārtt.</is> 1. 4,2,39, <is n="Vārttika">Vārtt.</is> 3</ls>`
  now: `<ls>P. 4,1,170</ls>, <ls>Vārtt. 2</ls>. <ls n="P. 4,1,">158</ls>, <ls>Vārtt. 2</ls>. <ls>P. 2,2,36</ls>, <ls>Vārtt. 3</ls>. <ls n="P. 2,">3,16</ls>, <ls>Vārtt. 1</ls>. <ls>P. 4,2,39</ls>, <ls>Vārtt. 3</ls>`
- was: `<ls n="P.">3,4,24. 6,1,208. 2,3,16, <is n="Vārttika">Vārtt.</is> 1. 4,2,39, <is n="Vārttika">Vārtt.</is> 2</ls>`
  now: `<ls n="P.">3,4,24. 6,1,208. 2,3,16</ls>, <ls>Vārtt. 1</ls>. <ls>P. 4,2,39</ls>, <ls>Vārtt. 2</ls>`

### 41. line 454457 · multi-is
- was: `<ls n="P. 6,">2,106, <is n="Vārttika">Vārtt.</is> 1. 165, <is n="Vārttika">Vārtt.</is></ls>`
  now: `<ls n="P. 6,">2,106</ls>, <ls>Vārtt. 1</ls>. <ls n="P. 6,2,">165</ls>, <ls>Vārtt.</ls>`

### 42. line 515256 · multi-is
- was: `<ls>P. 4,1,88, <is n="Vārttika">Vārtt.</is> 3. 5,1,28, <is n="Vārttika">Vārtt.</is> 1</ls>`
  now: `<ls>P. 4,1,88</ls>, <ls>Vārtt. 3</ls>. <ls>P. 5,1,28</ls>, <ls>Vārtt. 1</ls>`

### 43. line 557909 · multi-is
- was: `<ls n="P.">1,3,25, <is n="Vārttika">Vārtt.</is> 1. 8,4,2, <is n="Vārttika">Vārtt.</is> 1</ls>`
  now: `<ls n="P.">1,3,25</ls>, <ls>Vārtt. 1</ls>. <ls>P. 8,4,2</ls>, <ls>Vārtt. 1</ls>`

## Residuals (outside the named set)

Three further Vārttika composites use variant spellings that the census's
exact-string match never saw; they are not part of the named 44 and are left
untouched here:

- line 256597: `<ls>P. 7,1,39, <is>Vārtt.</is> 4</ls>`
- line 395863: `<ls>P. 3,1,85, <is n="Vārttika">Vārt.</is></ls>`
- line 493278: `<ls>UṆĀDIS. 2,57. <is>Vārtt</is> 1</ls>`

Tracked as a follow-up GTD row; the same reading rule applies.

## Verification

- `change_varttika_1.txt` on the base: 2042 transactions, all `new`; 2042
  changed lines, 0 unexpected (each changed line contained the Vārttika `<is>`
  and still contains `Vārtt.`); line count unchanged; no BOM.
- `change_varttika_2.txt` on the post-#1 text: 43 transactions, all `new`; 43
  changed lines, 0 unexpected; line count unchanged; no BOM.
- Every adjudicated tag keeps its numbers (multiset of digits unchanged), no
  resulting `<ls>` body mixes a Pāṇini address with a Vārttika/Kārikā source.
- Combined pristine-base change file applied in one pass reproduces the final
  text byte-for-byte (`cmp` identical).
- XML: `make_xml.py` → `All records parsed by ET`; `xmllint --noout --valid`
  rc=0 on the regenerated `pwg.xml`.
- The 3 residual lines were re-read after the change and still carry their
  variant composite markup.

Prepared by SubQ Savant 1.4 Free (opencode-go/subq-savant-1.4-free).

_Dr. Mārcis Gasūns_
