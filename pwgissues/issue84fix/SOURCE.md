# issue84fix — source pointer for the large files in this folder

_Created: 14-12-2026 · Last updated: 14-12-2026_

Retroactive pointer under the snapshot policy in
[pwgissues/README.md](https://github.com/sanskrit-lexicon/PWG/blob/main/pwgissues/README.md)
(MG ruling 14-12-2026: pointers only; existing files untouched). Files
>= 100 KB in this folder:

| File | Size | What it is |
|---|---|---|
| `lsfix3_chkidx_pwg_2.txt` | 1,187,078 B | `lsfix` link-target output table |
| `lsfix3_pwg_2.txt` | 1,104,131 B | `lsfix` link-target output table |
| `lsfix2_pwg_1.txt` | 1,091,675 B | `lsfix` link-target output table |
| `lsfix2_pwg_2.txt` | 1,085,817 B | `lsfix` link-target output table |
| `lsfix2_pwg_0.txt` | 1,075,010 B | `lsfix` link-target output table |
| `change_pwg_2.txt` | 987,458 B | `updateByLine` change file |
| `change_pwg_1.txt` | 168,898 B | `updateByLine` change file |
- **Canonical source** for text-derived files: `v02/pwg/pwg.txt` in
  [csl-orig](https://github.com/sanskrit-lexicon/csl-orig/tree/main/v02/pwg)
  (`git show <commit>:v02/pwg/pwg.txt` from a csl-orig clone).
- **Scripts in this folder:** `chkidx.py`, `dict_replace2.py`, `diff_to_changes_dict.py`, `digentry.py`, `generate_random.py`, `lsfix2.py`, `lsfix2_parm.py`, `lsfix3.py`. The files above are their
  derived outputs, not sources; re-running the relevant script against
  a fresh base copy regenerates them.

_Dr. Mārcis Gasūns_
