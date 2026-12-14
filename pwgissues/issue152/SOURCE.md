# issue152 — source pointer for the large files in this folder

_Created: 14-12-2026 · Last updated: 14-12-2026_

Retroactive pointer under the snapshot policy in
[pwgissues/README.md](https://github.com/sanskrit-lexicon/PWG/blob/main/pwgissues/README.md)
(MG ruling 14-12-2026: pointers only; existing files untouched). Files
>= 100 KB in this folder:

| File | Size | What it is |
|---|---|---|
| `check_pwgNN_ALL.txt` | 229,453 B | check output table |
| `check_pwgNN_ALL_1.txt` | 229,453 B | check output table |
| `check_pwgRN_ALL_2.txt` | 115,613 B | check output table |
| `check_pwgRN_ALL.txt` | 115,244 B | check output table |
| `check_pwgRN_ALL_1.txt` | 115,149 B | check output table |
- **Canonical source** for text-derived files: `v02/pwg/pwg.txt` in
  [csl-orig](https://github.com/sanskrit-lexicon/csl-orig/tree/main/v02/pwg)
  (`git show <commit>:v02/pwg/pwg.txt` from a csl-orig clone).
- **Scripts in this folder:** `diff_to_changes_dict.py`, `digentry.py`, `generate_random.py`, `make_js_index.py`. The files above are their
  derived outputs, not sources; re-running the relevant script against
  a fresh base copy regenerates them.

_Dr. Mārcis Gasūns_
