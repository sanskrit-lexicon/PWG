# issue125fix — source pointer for the large files in this folder

_Created: 14-12-2026 · Last updated: 14-12-2026_

Retroactive pointer under the snapshot policy in
[pwgissues/README.md](https://github.com/sanskrit-lexicon/PWG/blob/main/pwgissues/README.md)
(MG ruling 14-12-2026: pointers only; existing files untouched). Files
>= 100 KB in this folder:

| File | Size | What it is |
|---|---|---|
| `lsfix2_pwg_0_0.txt` | 298,780 B | `lsfix` link-target output table |
| `lsfix2_pwg_2.txt` | 291,630 B | `lsfix` link-target output table |
| `lsfix2_pwg_1.txt` | 288,398 B | `lsfix` link-target output table |
| `lsfix2_pwg_0.txt` | 285,110 B | `lsfix` link-target output table |
| `change_pwg_2.txt` | 218,893 B | `updateByLine` change file |
| `change_pwg_1.txt` | 113,143 B | `updateByLine` change file |
- **Canonical source** for text-derived files: `v02/pwg/pwg.txt` in
  [csl-orig](https://github.com/sanskrit-lexicon/csl-orig/tree/main/v02/pwg)
  (`git show <commit>:v02/pwg/pwg.txt` from a csl-orig clone).
- **Scripts in this folder:** `dict_replace2.py`, `diff_to_changes_dict.py`, `digentry.py`, `lsfix2.py`, `lsfix2_parm.py`. The files above are their
  derived outputs, not sources; re-running the relevant script against
  a fresh base copy regenerates them.

_Dr. Mārcis Gasūns_
