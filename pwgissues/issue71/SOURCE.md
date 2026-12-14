# issue71 — source pointer for the large files in this folder

_Created: 14-12-2026 · Last updated: 14-12-2026_

Retroactive pointer under the snapshot policy in
[pwgissues/README.md](https://github.com/sanskrit-lexicon/PWG/blob/main/pwgissues/README.md)
(MG ruling 14-12-2026: pointers only; existing files untouched).

| File | Size | What it is |
|---|---|---|
| `kathas_all_0.txt` | 1,550,315 B | Buffer extract: all `KATHĀS.` matches in pwg.txt (19,504 matches, header line) |
| `change_1.txt` | 1,407,350 B | `updateByLine` change file |

- **Canonical source:** `v02/pwg/pwg.txt` in
  [csl-orig](https://github.com/sanskrit-lexicon/csl-orig/tree/main/v02/pwg).
- **Regeneration:** `link_change.py` / `link_change_a.py` and helpers in
  this folder; the extract is a grep over a base copy
  (`git show <commit>:v02/pwg/pwg.txt`). Derived outputs, not sources.

_Dr. Mārcis Gasūns_
