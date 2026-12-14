# issue87fix — source pointer for the large files in this folder

_Created: 14-12-2026 · Last updated: 14-12-2026_

Retroactive pointer under the snapshot policy in
[pwgissues/README.md](https://github.com/sanskrit-lexicon/PWG/blob/main/pwgissues/README.md)
(MG ruling 14-12-2026: pointers only; existing files untouched). Files
>= 100 KB in this folder:

| File | Size | What it is |
|---|---|---|
| `lsfix2_spra_3.txt` | 473,970 B | `lsfix` link-target output table |
| `lsfix2_spra_0.txt` | 470,051 B | `lsfix` link-target output table |
| `lsfix2_sprb_0.txt` | 458,198 B | `lsfix` link-target output table |
| `lsfix2_sprb_1.txt` | 458,105 B | `lsfix` link-target output table |
| `lsfix2_sprd_4.txt` | 368,782 B | `lsfix` link-target output table |
| `lsfix2_sprd_5.txt` | 368,595 B | `lsfix` link-target output table |
| `lsfix2_sprd_6.txt` | 367,498 B | `lsfix` link-target output table |
- **Canonical source** for text-derived files: `v02/pwg/pwg.txt` in
  [csl-orig](https://github.com/sanskrit-lexicon/csl-orig/tree/main/v02/pwg)
  (`git show <commit>:v02/pwg/pwg.txt` from a csl-orig clone).
- **Scripts in this folder:** `dict_replace2.py`, `diff_to_changes_dict.py`, `digentry.py`, `lsfix2.py`, `lsfix2_parm.py`, `prep_spri.py`. The files above are their
  derived outputs, not sources; re-running the relevant script against
  a fresh base copy regenerates them.

_Dr. Mārcis Gasūns_
