# issue74 — source pointer for the large files in this folder

_Created: 14-12-2026 · Last updated: 14-12-2026_

Retroactive pointer under the snapshot policy in
[pwgissues/README.md](https://github.com/sanskrit-lexicon/PWG/blob/main/pwgissues/README.md)
(MG ruling 14-12-2026: pointers only; existing files untouched). Files
>= 100 KB in this folder:

| File | Size | What it is |
|---|---|---|
| `M_all_0.txt` | 1,270,379 B | derived output |
| `change_1.txt` | 1,118,907 B | `updateByLine` change file |
| `linksort1_3.txt` | 485,407 B | link-expansion/sort output |
| `linksort1_0a.txt` | 382,350 B | link-expansion/sort output |
| `linksort1_0.txt` | 382,340 B | link-expansion/sort output |
| `link_change_0_ok.txt` | 260,792 B | link-expansion/sort output |
| `link_change_0a_ok.txt` | 260,792 B | link-expansion/sort output |
| `pwgbib_input.txt` | 230,699 B | derived output |
| `change_3.txt` | 182,357 B | `updateByLine` change file |
- **Canonical source** for text-derived files: `v02/pwg/pwg.txt` in
  [csl-orig](https://github.com/sanskrit-lexicon/csl-orig/tree/main/v02/pwg)
  (`git show <commit>:v02/pwg/pwg.txt` from a csl-orig clone).
- **Scripts in this folder:** `diff_to_changes_dict.py`, `digentry.py`, `link_change.py`, `link_change_a.py`, `linksort.py`, `linksort_debug.py`, `linksorta.py`, `lsextract_all.py`, `make_change.py`, `make_change_a.py` (+5 more). The files above are their
  derived outputs, not sources; re-running the relevant script against
  a fresh base copy regenerates them.

_Dr. Mārcis Gasūns_
