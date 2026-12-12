# split combined multiple links to separate links
# for pwg 

# pancar link target. Ref:
 https://github.com/sanskrit-lexicon/PWG/tree/master/pwgissues/issue137fix

linktarget_fixwork.txt  
used by jim to track the issue160 link split work.
 [copied from jim's local system as  of 11-09-2025
  /sanskrit-lexicon-scans/_jimnotes/linktarget_fixwork.txt]

Many comments in this github issue:
  https://github.com/sanskrit-lexicon/PWG/issues/160

============================================================
# Vārttika split against v1e (W4) - 12-12-2026

Base: csl-orig v02/pwg/pwg.txt (v1e as installed)
  sha256 430c910f8b0c9229d89ef1580b2385883ce5f4e2ee83dfc6ecb7d6251bb62166
  local csl-orig HEAD cf53a42; last commit touching pwg.txt: 8822922
The text is never edited in place from this repo: the change file is the
deliverable and csl-orig owns the text.

## What
In v1e a Vārttika citation is nested inside the Pāṇini tag:
  <ls>P. 7,4,60, <is n="Vārttika">Vārtt.</is> 1</ls>
House form, one tag per source (precedent in the same text):
  <ls>P. 6,1,79</ls>, <ls>Vārtt. 2</ls>

## Commands
python3 varttika_split.py --pwg-text path/to/pwg.txt \
    --census varttika_census.txt --change change_varttika_1.txt
python3 ../../pwg_ls2/01/updateByLine.py temp_pwg.txt change_varttika_1.txt temp_pwg_out.txt

## Census (12-12-2026)
2164 <ls> sites contain <is n="Vārttika">Vārtt.</is>
  safe   2120 = 2096 split + 24 unwrap
  manual   44 = 31 multi-is + 13 post-other
change file: 2042 lines changed (2.5 MB)

## Verification
updateByLine: 2042 change transactions, all type new, 0 ins/del.
diff base vs after: 2042 changed lines, 0 unexpected (every changed line
  contained the Vārttika <is> and still contains Vārtt.).
abbrv8 v1e census on the after text: matcher-miss 25 -> 0
  (Vārtt. row: 2157 sites, 0 miss).

## Named irreducibles
multi-is (31): one <ls> with 2+ <is> and interleaved P. refs, e.g. line 6511
  <ls>P. 7,4,93, <is n="Vārttika">Vārtt.</is> 3. 1,2,48, <is n="Vārttika">Vārtt.</is></ls>
  Which numbers belong to which source is a reading decision.
post-other (13): trailing text after the Vārttika number, e.g. line 72955
  <ls n="P.">3,1,48, <is n="Vārttika">Vārtt.</is> 7,4,93</ls>
  The trailing ref may be another P. locus or part of the Vārttika citation.

