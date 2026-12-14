# issue174 — source pointer for the large files in this folder

_Created: 14-12-2026 · Last updated: 14-12-2026_

Retroactive pointer under the snapshot policy in
[pwgissues/README.md](https://github.com/sanskrit-lexicon/PWG/blob/main/pwgissues/README.md)
(MG ruling 14-12-2026: pointers only; existing files untouched).

| File | Size | What it is |
|---|---|---|
| `pwg_fixed.txt` | 51,707,120 B | Full-text PWG snapshot with issue174's fixes applied |
| `changes_safe.txt` | 19,103,927 B | Generated change file (738 abbreviations, 102,565 wraps) |

- **Canonical source:** `v02/pwg/pwg.txt` in
  [csl-orig](https://github.com/sanskrit-lexicon/csl-orig/tree/main/v02/pwg)
  (regenerate a base copy with
  `git show <commit>:v02/pwg/pwg.txt` from a csl-orig clone).
- **Exact-commit pin:** none by content — `pwg_fixed.txt`
  (blob `3d815b165780a215c4af8c257120580ddedb786d`) matches no csl-orig
  blob (`git log --all --find-object` empty): it is a locally modified
  snapshot, produced by the numbered scripts in this folder
  (`01_audit_global.py` … `08_markup_fix.py`); `changes_safe.txt` is the
  output of `03_safewrap.py`.
- To reproduce: take a base `pwg.txt` from csl-orig, apply this folder's
  scripts in number order.

_Dr. Mārcis Gasūns_
