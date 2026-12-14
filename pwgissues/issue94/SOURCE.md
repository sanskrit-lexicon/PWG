# issue94 — source pointer for the large files in this folder

_Created: 14-12-2026 · Last updated: 14-12-2026_

Retroactive pointer under the snapshot policy in
[pwgissues/README.md](https://github.com/sanskrit-lexicon/PWG/blob/main/pwgissues/README.md)
(MG ruling 14-12-2026: pointers only; existing files untouched).

| File | Size | What it is |
|---|---|---|
| `lsexamine1.txt` | 29,965,214 B | `<ls>` examination extract |
| `lsexamine2.txt` / `lsexamine3.txt` | 15,205,330 B each | Successive examination extracts |
| `pw/lsexamine1_pw.txt` | ~3.5 MB | PW-side examination extract |

- **Canonical source:** `v02/pwg/pwg.txt` in
  [csl-orig](https://github.com/sanskrit-lexicon/csl-orig/tree/main/v02/pwg)
  (`git show <commit>:v02/pwg/pwg.txt` from a csl-orig clone).
- **Regeneration:** each extract sits beside its generator —
  `lsexamine1.py`, `lsexamine2.py`, `lsexamine3.py`, `lsextract_all.py`
  in this folder. Re-run against a fresh base copy; the `.txt` outputs
  are derived artifacts, not sources.

_Dr. Mārcis Gasūns_
