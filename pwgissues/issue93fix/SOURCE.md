# issue93fix — source pointer for the large files in this folder

_Created: 14-12-2026 · Last updated: 14-12-2026_

Retroactive pointer under the snapshot policy in
[pwgissues/README.md](https://github.com/sanskrit-lexicon/PWG/blob/main/pwgissues/README.md)
(MG ruling 14-12-2026: pointers only; existing files untouched). Files
>= 100 KB in this folder:

| File | Size | What it is |
|---|---|---|
| `nala/change_pwg_1a.txt` | 255,186 B | `updateByLine` change file |
| `nala/lsfix_0.txt` | 116,911 B | `lsfix` link-target output table |
| `nala/lsfix_1.txt` | 116,252 B | `lsfix` link-target output table |
| `nala/change_pwg_1.txt` | 112,126 B | `updateByLine` change file |
- **Canonical source** for text-derived files: `v02/pwg/pwg.txt` in
  [csl-orig](https://github.com/sanskrit-lexicon/csl-orig/tree/main/v02/pwg)
  (`git show <commit>:v02/pwg/pwg.txt` from a csl-orig clone).
- **Scripts in this folder:** none at this level (see subfolders). The files above are their
  derived outputs, not sources; re-running the relevant script against
  a fresh base copy regenerates them.

_Dr. Mārcis Gasūns_
