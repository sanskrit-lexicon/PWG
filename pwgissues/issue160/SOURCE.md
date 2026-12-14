# issue160 — source pointer for the large file in this folder

_Created: 14-12-2026 · Last updated: 14-12-2026_

Retroactive pointer under the snapshot policy in
[pwgissues/README.md](https://github.com/sanskrit-lexicon/PWG/blob/main/pwgissues/README.md)
(MG ruling 14-12-2026: pointers only; existing files untouched).

| File | Size | What it is |
|---|---|---|
| `change_varttika_1.txt` | 2,658,656 B | `updateByLine` change file (Vārttika `<ls>` splitting) |

- **Canonical source:** `v02/pwg/pwg.txt` in
  [csl-orig](https://github.com/sanskrit-lexicon/csl-orig/tree/main/v02/pwg).
- **Regeneration:** `varttika_split.py` in this folder, run against a
  base copy (`git show <commit>:v02/pwg/pwg.txt`). Derived output, not a
  source (the split itself landed via #277/#278).

_Dr. Mārcis Gasūns_
