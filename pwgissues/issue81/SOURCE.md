# issue81 — source pointer for the large files in this folder

_Created: 14-12-2026 · Last updated: 14-12-2026_

Retroactive pointer under the snapshot policy in
[pwgissues/README.md](https://github.com/sanskrit-lexicon/PWG/blob/main/pwgissues/README.md)
(MG ruling 14-12-2026: pointers only; existing files untouched).

| File | Size | What it is |
|---|---|---|
| `change_1.txt` | 2,584,568 B | `updateByLine` change file (BHĀG. P. link splitting) |
| `bhagp_standard_2.txt` / `bhagp_standard_3.txt` | ~1.79 MB each | BHĀG. P. standardization outputs |
| `link_prelim2_1.txt` | 1,508,619 B | Preliminary link-expansion output |
| `link_prelim2_0.txt` / `link_prelim2_0a.txt` | ~1.13 MB each | Preliminary link-expansion outputs |

- **Canonical source:** `v02/pwg/pwg.txt` in
  [csl-orig](https://github.com/sanskrit-lexicon/csl-orig/tree/main/v02/pwg).
- **Regeneration:** `link_change.py` / `link_expand.py` and helpers in
  this folder, run against a base copy
  (`git show <commit>:v02/pwg/pwg.txt`). Derived outputs, not sources.

_Dr. Mārcis Gasūns_
