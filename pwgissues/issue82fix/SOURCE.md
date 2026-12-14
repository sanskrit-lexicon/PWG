# issue82fix — source pointer for the large files in this folder

_Created: 14-12-2026 · Last updated: 14-12-2026_

Retroactive pointer under the snapshot policy in
[pwgissues/README.md](https://github.com/sanskrit-lexicon/PWG/blob/main/pwgissues/README.md)
(MG ruling 14-12-2026: pointers only; existing files untouched).

| File | Size | What it is |
|---|---|---|
| `lsfix2_all_1.txt` | 1,344,686 B | `lsfix2` link-target output table |
| `lsfix2_0.txt` / `lsfix2_1.txt` / `lsfix2_2.txt` | ~1.34 MB each | `lsfix2` output tables |

- **Canonical source:** `v02/pwg/pwg.txt` in
  [csl-orig](https://github.com/sanskrit-lexicon/csl-orig/tree/main/v02/pwg).
- **Regeneration:** `lsfix2.py` (with `dict_replace2.py`,
  `diff_to_changes_dict.py`) in this folder, run against a base copy
  (`git show <commit>:v02/pwg/pwg.txt`). Derived outputs, not sources.

_Dr. Mārcis Gasūns_
