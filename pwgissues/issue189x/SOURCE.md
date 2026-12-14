# issue189x — source pointer for the large files in this folder

_Created: 14-12-2026 · Last updated: 14-12-2026_

Retroactive pointer under the snapshot policy in
[pwgissues/README.md](https://github.com/sanskrit-lexicon/PWG/blob/main/pwgissues/README.md)
(MG ruling 14-12-2026: pointers only; existing files untouched). Files
>= 100 KB in this folder:

| File | Size | What it is |
|---|---|---|
| `dump_is_7.txt` | 983,706 B | analysis output/dump |
| `count1_is_7.txt` | 151,804 B | analysis output/dump |
| `abdiff_0_v1e.txt` | 140,850 B | analysis output/dump |
| `abdiff_1_v1e.txt` | 114,616 B | analysis output/dump |
- **Canonical source** for text-derived files: `v02/pwg/pwg.txt` in
  [csl-orig](https://github.com/sanskrit-lexicon/csl-orig/tree/main/v02/pwg)
  (`git show <commit>:v02/pwg/pwg.txt` from a csl-orig clone).
- **Scripts in this folder:** `abdiff.py`, `change_0_1.py`, `change_1_2.py`, `change_2_3.py`, `change_3_4.py`, `change_4_5.py`, `change_5_6.py`, `change_6_7.py`, `change_6_7_prep.py`, `compare1_is.py` (+4 more). The files above are their
  derived outputs, not sources; re-running the relevant script against
  a fresh base copy regenerates them.

_Dr. Mārcis Gasūns_
