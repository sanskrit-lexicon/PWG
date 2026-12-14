# issue86fix — source pointer for the large files in this folder

_Created: 14-12-2026 · Last updated: 14-12-2026_

Retroactive pointer under the snapshot policy in
[pwgissues/README.md](https://github.com/sanskrit-lexicon/PWG/blob/main/pwgissues/README.md)
(MG ruling 14-12-2026: pointers only; existing files untouched). Files
>= 100 KB in this folder:

| File | Size | What it is |
|---|---|---|
| `lsfix2_pwg2_0_r1.txt` | 461,128 B | `lsfix` link-target output table |
| `lsfix2_pwg_2_r1.txt` | 454,682 B | `lsfix` link-target output table |
| `lsfix2_pwg_1_r1.txt` | 454,421 B | `lsfix` link-target output table |
| `lsfix2_pwg2_0.txt` | 444,892 B | `lsfix` link-target output table |
| `change_pwg_2.txt` | 255,060 B | `updateByLine` change file |
| `change_pwg_1.txt` | 122,216 B | `updateByLine` change file |
- **Canonical source** for text-derived files: `v02/pwg/pwg.txt` in
  [csl-orig](https://github.com/sanskrit-lexicon/csl-orig/tree/main/v02/pwg)
  (`git show <commit>:v02/pwg/pwg.txt` from a csl-orig clone).
- **Scripts in this folder:** `dict_replace2.py`, `diff_to_changes_dict.py`, `digentry.py`, `lsfix2.py`, `lsfix2_parm.py`, `lsfix2_r1.py`, `lsfix2_r2.py`. The files above are their
  derived outputs, not sources; re-running the relevant script against
  a fresh base copy regenerates them.

_Dr. Mārcis Gasūns_
