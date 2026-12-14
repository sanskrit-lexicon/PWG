# issue104fixa — source pointer for the large files in this folder

_Created: 14-12-2026 · Last updated: 14-12-2026_

Retroactive pointer under the snapshot policy in
[pwgissues/README.md](https://github.com/sanskrit-lexicon/PWG/blob/main/pwgissues/README.md)
(MG ruling 14-12-2026: pointers only; existing files untouched). Files
>= 100 KB in this folder:

| File | Size | What it is |
|---|---|---|
| `lsfix_0.txt` | 503,219 B | `lsfix` link-target output table |
| `lsfix_1.txt` | 501,954 B | `lsfix` link-target output table |
| `lsfix_2.txt` | 501,934 B | `lsfix` link-target output table |
- **Canonical source** for text-derived files: `v02/pwg/pwg.txt` in
  [csl-orig](https://github.com/sanskrit-lexicon/csl-orig/tree/main/v02/pwg)
  (`git show <commit>:v02/pwg/pwg.txt` from a csl-orig clone).
- **Scripts in this folder:** `dict_replace.py`, `diff_to_changes_dict.py`, `digentry.py`, `lsfix.py`, `lsfix_parm.py`. The files above are their
  derived outputs, not sources; re-running the relevant script against
  a fresh base copy regenerates them.

_Dr. Mārcis Gasūns_
