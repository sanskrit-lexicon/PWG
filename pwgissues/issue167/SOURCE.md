# issue167 — source pointer for the large files in this folder

_Created: 14-12-2026 · Last updated: 14-12-2026_

Retroactive pointer under the snapshot policy in
[pwgissues/README.md](https://github.com/sanskrit-lexicon/PWG/blob/main/pwgissues/README.md)
(MG ruling 14-12-2026: pointers only; existing files untouched). Files
>= 100 KB in this folder:

| File | Size | What it is |
|---|---|---|
| `checks_nir/check_pwg2a_ALL_0.txt` | 362,461 B | check output table |
| `lsfix2_pwg_1.txt` | 185,764 B | `lsfix` link-target output table |
| `checks_naigh/check_pwg2b_ALL_0.txt` | 158,489 B | check output table |
| `splits_nir/lsfix2_pwg_1.txt` | 133,639 B | `lsfix` link-target output table |
| `splits_nir/lsfix2_pwg_2.txt` | 131,585 B | `lsfix` link-target output table |
| `change_pwg_2.txt` | 109,328 B | `updateByLine` change file |
- **Canonical source** for text-derived files: `v02/pwg/pwg.txt` in
  [csl-orig](https://github.com/sanskrit-lexicon/csl-orig/tree/main/v02/pwg)
  (`git show <commit>:v02/pwg/pwg.txt` from a csl-orig clone).
- **Scripts in this folder:** `dict_replace2.py`, `diff_to_changes_dict.py`, `digentry.py`, `generate_random_naigh.py`, `generate_random_nir.py`, `lsfix2.py`, `lsfix2_parm.py`, `make_js_index_naigh.py`, `make_js_index_nir.py`. The files above are their
  derived outputs, not sources; re-running the relevant script against
  a fresh base copy regenerates them.

_Dr. Mārcis Gasūns_
