# CLAUDE.md

_Created: 06-05-2026 · Last updated: 28-12-2026 (tech-debt drain: W605 invalid-escape sweep + gate, changelog queue flushed; prev 23-12-2026 V8 page-marker continuity gate; prev 15-12-2026 V2 gate + V5 fresh-run drift tooling, tech-debt drain truth-pass 14-12; prev H8662 01-12-2026, Y6Y 08-11-2026, H5885 09-10-2026)_

Recent state (as of 14-12-2026): per-repo `handoffs/` holds H5465+H5466 (moved in
from Uprava, MG 24-09-2026 — PWG handoffs live here, #239); the H5465
execution record (#241) is merged and closed 24-09, and the kosha side
landed there as `pwg-ls-additions-215` (kosha #645) — nothing pending;
`pwgissues/issue240/` is a pointer dir — artifacts live in csl-observatory
(#240); the Zenodo concept-DOI badge in `readme.md` pins
`10.5281/zenodo.22170439` (#244). Since 18-10: H7274 verified-no-change
freshness pass (#252), the org `data-validate` CI gate pilot (#247), the
changelog duplicate-entry guard (#248), a PD comparison-doc link repoint
(#251), and SC2164 `cd` guards at 19 sites (H7788, #254). v1.0.3 cut
30-11-2026 (`CHANGELOG.md` + `CITATION.cff`, Zenodo concept DOI unchanged).
On 14-12-2026 the two-lane bughunt report landed at the repo root —
[`BUGHUNT-FINDINGS-PWG-14.12.2026.md`](https://github.com/sanskrit-lexicon/PWG/blob/main/BUGHUNT-FINDINGS-PWG-14.12.2026.md):
N0 HIGH fixed in-run, N1–N6 + S1/S2 fixed as follow-ups (#292–#301,
#306–#307), O1/O1b curation-overlay engine renumbering landed (#313, #315;
overlay 251 → 43 rows), validators V1/V3/V4/V6 gates landed (#310, #312),
V2 matcher-drift gate landed 15-12-2026 (identity pin over the 4,174
unknown codes; regenerate via `tests/test_matcher_drift_gate.py --update`),
V5 fresh-run drift tooling landed 15-12-2026 (`abbrv9_fresh_run.py
--json-out/--compare` snapshot verdicts; weekly launchd registration in
Uprava). V8 page-marker continuity gate landed 23-12-2026
(`scripts/validate_page_markers.py` + frozen
`tests/fixtures/page_marker_baseline.json`: the normal integer-L stream is
per-volume monotonic with exactly ONE known gap — vol 5, cols 938–940; all
473 non-monotonic transitions are float-L rev-section back-references,
pinned by per-volume anchor histograms; regenerate after review with
`--update-baseline`). Remaining from the ledger: O5 authority curation only
(MG-owned data in csl-pywork).
Same-day tech-debt drain: repo gates walk git-tracked files only
(`tests/conftest.py` `tracked_files`), `abbrv3.py` resolves its transcoder
from its own script dir (any CWD), V7 transcoder non-involution baseline
pinned — see [CHANGELOG.md](https://github.com/sanskrit-lexicon/PWG/blob/main/CHANGELOG.md).
On 28-12-2026 the stale `changelog_queue/` fragments (14 files, 13-12→16-12,
never promoted) were flushed verbatim into the `[Unreleased]` bullets and the
directory deleted — the next `/cut-release` would have re-promoted them as
duplicate bullets; org-deployed CI action-pin SHA residual → Uprava GTD.
Same-day: 207 invalid escape sequences (ruff W605) across 15 `pwg_ls2/` files
were fixed by raw-string spelling (every file AST-identical to its parent),
`W605` added to `ruff.toml` (CI lint) and a maintained-surface compile gate
added in `tests/test_repo_py_compile.py` — 159 tests.

**PWG** is the correction and enrichment layer for the large Petersburger
Wörterbuch (Böhtlingk & Roth, 1855–1875). Primary input is
`../pwgxml/pwg.xml` (sibling checkout, not tracked here; the old
`sanskrit-lexicon/pwgxml` GitHub repo no longer exists — verified 13-09-2026).
This repo does **not** hold the canonical
digitised source — that is
[csl-orig `v02/pwg/`](https://github.com/sanskrit-lexicon/csl-orig/tree/main/v02/pwg).

Landing page: [sanskrit-lexicon.github.io/PWG](https://sanskrit-lexicon.github.io/PWG/).
Repo map, `<ls>` program, and scan-link conventions:
[readme.md](https://github.com/sanskrit-lexicon/PWG/blob/main/readme.md).

## What to run

Obtain `pwg.xml` (from the parent of this checkout) if missing. The old
Cologne 2013 zip download
(`…/PWGScan/2013/downloads/pwgxml.zip`) is dead (404, verified
13-09-2026). Current source: `pwg.xml` is regenerated from
[csl-orig `v02/pwg/`](https://github.com/sanskrit-lexicon/csl-orig/tree/main/v02/pwg)
(`pwg.txt` + `pwgheader.xml`) via
[`make_xml.py`](https://github.com/sanskrit-lexicon/csl-pywork/blob/main/v02/makotemplates/pywork/make_xml.py),
per the
[correction workflow](https://github.com/sanskrit-lexicon/csl-corrections/blob/main/docs/correction-workflow.md) —
or reuse an existing sibling copy.

Apply a change file (never edit `pwg.xml` in place). There is **no**
repo-root `updateByLine.py` — each workdir carries a copy. Run from that
directory. Examples:
[pwg_ls2/ak/updateByLine.py](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls2/ak/updateByLine.py),
[misc/greek/updateByLine.py](https://github.com/sanskrit-lexicon/PWG/blob/main/misc/greek/updateByLine.py).

```sh
python updateByLine.py <input_file> <changefile> <output_file>
```

```
1234 old exact original line text
1234 new exact replacement line text
```

`ins` / `del` / `;` comments. UTF-8, no BOM.

Literary-source abbreviation pipeline — run from
[pwg_ls/pwg_dhaval/abbrvwork/](https://github.com/sanskrit-lexicon/PWG/tree/main/pwg_ls/pwg_dhaval/abbrvwork):
`sh makeabbrv.sh`. Sequential scripts in that folder:
[abbrv0.py](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwg_dhaval/abbrvwork/abbrv0.py)
→ [abbrv1.py](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwg_dhaval/abbrvwork/abbrv1.py)
→ [abbrv2.py](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwg_dhaval/abbrvwork/abbrv2.py)
→ [abbrv3.py](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwg_dhaval/abbrvwork/abbrv3.py)
→ [abbrv4.py](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwg_dhaval/abbrvwork/abbrv4.py).
Bibliography match file:
[pwg_ls/pwgbib/digitization/pwgbib14_roman.txt](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwgbib/digitization/pwgbib14_roman.txt).

`makeabbrv.sh` still calls sibling `transcoder/as_roman.py` and
`php displayhtml.php`. Those two files are **not** in current
`abbrvwork/`. Live AS↔Roman converters:
[as_roman.py](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwgbib/digitization/as_roman.py)
and
[roman_as.py](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwgbib/digitization/roman_as.py),
driven by
[as_roman.xml](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwgbib/digitization/as_roman.xml)
/
[roman_as.xml](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwgbib/digitization/roman_as.xml).
A nested `transcoder/` copy exists only under
[abbrvwork_v0/transcoder/](https://github.com/sanskrit-lexicon/PWG/tree/main/pwg_ls/pwg_dhaval/abbrvwork_v0/transcoder).
`displayhtml.php` is not in this repository. Current
[abbrv3.py](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwg_dhaval/abbrvwork/abbrv3.py)
imports `transcoder` from `../../pwgbib/digitization` and uses local
[as_roman1.xml](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwg_dhaval/abbrvwork/as_roman1.xml).

JavaScript literary-source indexes: copies of `make_js_index.py` live under
[pwgissues/issueNNN/](https://github.com/sanskrit-lexicon/PWG/tree/main/pwgissues)
(not at repo root). Run from the issue folder.

Link-target / scan work: a `<ls>` abbreviation becomes a click-through to
the scanned PDF page. Per-source folders live under
[pwg_ls2/](https://github.com/sanskrit-lexicon/PWG/tree/main/pwg_ls2);
each GitHub issue gets `pwgissues/issueNNN/` (analysis) + `issueNNNfix/`
(scripts). `readme.txt` in those folders is a run log, not a spec.

Full correction sequence (snapshot → apply → regenerate → validate):
[csl-corrections/docs/correction-workflow.md](https://github.com/sanskrit-lexicon/csl-corrections/blob/main/docs/correction-workflow.md).

## Tests and lint

Run from the repo root — no install step beyond `pytest` / `ruff`:

```sh
python3 -m pytest tests/ -v   # 159 smoke tests (active pipeline + gates, ~16 s)
ruff check .                  # config: ruff.toml, legacy Python-2 dirs excluded
```

Scope and fixture provenance: [tests/README.md](https://github.com/sanskrit-lexicon/PWG/blob/main/tests/README.md).
CI: `ci.yml` (smoke tests), `data-validate.yml` (org reusable-gate pilot),
`changelog-lint.yml`.

## Do not

- Edit `../pwgxml/pwg.xml` directly.
- Commit or push [csl-orig](https://github.com/sanskrit-lexicon/csl-orig).
  Queue via
  [`/cologne-correction-queue`](https://github.com/gasyoun/claude-config/blob/main/commands/cologne-correction-queue.md).
- Recopy the org issue-label table into this file. Issues #89 and #99 are
  administrative noise — skip them in triage.

## Primer

[SANSKRIT_CONTEXT_PRIMER.md](https://github.com/gasyoun/github-spine/blob/main/SANSKRIT_CONTEXT_PRIMER.md).

Issues use the Cologne taxonomy — see
[`/cologne-issue-runbook`](https://github.com/gasyoun/claude-config/blob/main/commands/cologne-issue-runbook.md).
PWG uses org projects **1–4** (MWS is the exception with 5–8).

_Dr. Mārcis Gasūns_
