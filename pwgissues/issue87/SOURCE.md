# issue87 — source pointer for the large files in this folder

_Created: 14-12-2026 · Last updated: 14-12-2026_

Retroactive pointer under the snapshot policy in
[pwgissues/README.md](https://github.com/sanskrit-lexicon/PWG/blob/main/pwgissues/README.md)
(MG ruling 14-12-2026: pointers only; existing files untouched). Files
>= 100 KB in this folder:

| File | Size | What it is |
|---|---|---|
| `lsmarkup/changes_2.txt` | 584,320 B | `updateByLine` change file |
| `lsmarkup/pwgbib_input.txt` | 231,042 B | derived output |
| `lsmarkup/lsother_all.txt` | 135,438 B | derived output |
- **Canonical source** for text-derived files: `v02/pwg/pwg.txt` in
  [csl-orig](https://github.com/sanskrit-lexicon/csl-orig/tree/main/v02/pwg)
  (`git show <commit>:v02/pwg/pwg.txt` from a csl-orig clone).
- **Scripts in this folder:** `digentry.py`, `generate_random.py`, `make_js_index.py`. The files above are their
  derived outputs, not sources; re-running the relevant script against
  a fresh base copy regenerates them.

_Dr. Mārcis Gasūns_
