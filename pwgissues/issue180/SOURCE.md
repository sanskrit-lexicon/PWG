# issue180 — source pointer for the large files in this folder

_Created: 14-12-2026 · Last updated: 14-12-2026_

Retroactive pointer under the snapshot policy in
[pwgissues/README.md](https://github.com/sanskrit-lexicon/PWG/blob/main/pwgissues/README.md)
(MG ruling 14-12-2026: pointers only; existing files untouched).

| File | Size | What it is |
|---|---|---|
| `compare_meta_base_0b_0c.txt` | 6,390,652 B | Pairwise metaline comparison, versions 0b–0c |
| `compare_meta_base_0c_0d.txt` | 6,390,655 B | Pairwise metaline comparison, versions 0c–0d |
| `compare_meta_base_0d_0m.txt` | 6,390,655 B | Pairwise metaline comparison, versions 0d–0m (byte-identical to the 0c–0d file) |
| `alignv1c/compare_meta.txt` | ~6.4 MB | Same comparison family, alignv1c subfolder |
| `diff_pwg_0_1.txt` | ~1.9 MB | Pairwise diff, versions 0–1 (same family) |

- **Canonical source:** the versioned PWG texts in
  [csl-orig](https://github.com/sanskrit-lexicon/csl-orig/tree/main/v02/pwg)
  (`git show <commit>:v02/pwg/pwg.txt` from a csl-orig clone).
- **Regeneration:** the comparison/change scripts in `alignab/`
  (`change_0*.py`) and this folder derive these artifacts from the named
  version pair; they are outputs, not sources.

_Dr. Mārcis Gasūns_
