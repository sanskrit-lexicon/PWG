# pwgissues/ — snapshot policy

_Created: 14-12-2026 · Last updated: 14-12-2026_

_Ruling (MG, 14-12-2026 interactive): **pointers only** — history is left
untouched; from now on, new issue folders must not store full-dictionary
snapshots._

## Why

`pwgissues/` is 339MB of the tracked tree (62%), much of it unique
full-text snapshots of `pwg.txt` (`issue174/pwg_fixed.txt` alone is 50MB).
Identical blobs cost nothing extra in the git pack, but unique snapshots
inflate every clone and checkout — and every one of them is regenerable.

## Rule for new issue folders

- **Reference the canonical text, don't copy it.** Record the source as
  `csl-orig v02/pwg/pwg.txt @ <commit>` (see the snapshot-out workflow in
  the [pipeline operator manual](https://github.com/sanskrit-lexicon/PWG/blob/main/docs/PIPELINE_MANUAL.md)):
  `git show <commit>:v02/pwg/pwg.txt > snapshot.txt` locally, patch the
  snapshot, validate, deliver the change file.
- Store only what cannot be regenerated: change files, scripts, indexes,
  and the analysis outputs that are the issue's actual evidence.
- If a snapshot must be kept for reproducibility, keep a pointer/readme in
  the issue folder naming the exact source commit and the regeneration
  command, instead of the snapshot body itself.

Existing folders are **not** rewritten: the archive stays as committed
(no history rewrite, no bulk deletion). This policy is forward-looking.

_Dr. Mārcis Gasūns_
