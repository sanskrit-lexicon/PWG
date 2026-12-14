# PWG front-matter OCR — methods and citation

_Created: 24-07-2026 · Last updated: 14-12-2026_

This note documents how the **PWG** (`prefaces/`) front-matter editions were produced so they can be treated as citable research objects. Page inventory and reading notes live in [README.md](https://github.com/sanskrit-lexicon/PWG/blob/main/prefaces/README.md). Public index: [OCR'd prefaces](https://sanskrit-lexicon.github.io/csl-guides/dictionaries/ocr-prefaces). Operator manual: [Preface OCR pipeline](https://sanskrit-lexicon.github.io/csl-guides/dictionaries/preface-ocr-pipeline).

---

## What this is

Faithful Markdown OCR of the **Vorspann** of the *Sanskrit-Wörterbuch* (Otto Böhtlingk & Rudolph Roth, *Großes Petersburger Wörterbuch*), St. Petersburg, Kaiserliche Akademie der Wissenschaften, **1855–1875**, with English and Russian translations.

| Item | Value |
|---|---|
| Dictionary code | **PWG** |
| Repo | [sanskrit-lexicon/PWG](https://github.com/sanskrit-lexicon/PWG) |
| Source language | German (19th-c. orthography preserved) |
| Page count | **27** scan pages |
| Languages shipped | DE (source) · EN · RU |
| Consolidated editions | [pwgpref_all.de.md](https://github.com/sanskrit-lexicon/PWG/blob/main/prefaces/pwgpref_all.de.md) · [pwgpref_all.en.md](https://github.com/sanskrit-lexicon/PWG/blob/main/prefaces/pwgpref_all.en.md) · [pwgpref_all.ru.md](https://github.com/sanskrit-lexicon/PWG/blob/main/prefaces/pwgpref_all.ru.md) |
| GitHub Pages (EN) | https://sanskrit-lexicon.github.io/PWG/prefaces/pwgpref_all.en.md |
| Tracking notice | [PWG#210](https://github.com/sanskrit-lexicon/PWG/issues/210) |

---

## Scan source

| Field | Value |
|---|---|
| Cologne index | [pwgpref.html](https://sanskrit-lexicon.uni-koeln.de/scans/csldev/csldoc/build/dictionaries/prefaces/pwgpref.html) |
| Per-page HTML | `…/prefaces/pwgpref/pwgprefNN.html` (NN = 01–27) |
| Image base | `https://sanskrit-lexicon.uni-koeln.de/scans/csldev/csldoc/build/_images/` |
| Local mirrors | [scans/](scans/) (27 PNGs, e.g. `pwg1-0000--01.png` …) |
| Page order | **csldoc toctree order** (not lexical sort of image filenames; PWG had filename swaps between some Foreword/Abbreviations pages) |

Each per-page file carries YAML: `source_scan`, `source_page`, `volume`, `source_url`.

### Page inventory (summary)

| Vol. | Sections (NN) |
|---:|---|
| 1 | Title; Foreword 1–5; Abbreviations 1–5 (`01`–`11`) |
| 2 | Title; Addenda vol. 1–2; Foreword; Abbreviations additions (`12`–`16`) |
| 3 | Title; Foreword; Abbreviations additions (`17`–`19`) |
| 4 | Title; Foreword (`20`–`21`) |
| 5 | Title; Foreword parts 1–2 (`22`–`24`) |
| 6 | Title (`25`) |
| 7 | Title; Foreword final (`26`–`27`) |

Full table with links: [README.md § Contents](README.md#contents).

---

## OCR policy (engines A / B)

Production skill: **`/cologne-preface-ocr`** (Claude Code command; Codex twin available).

| Engine | Role | Mechanism |
|---|---|---|
| **A — Vision band OCR** | **Author** of canonical `pwgprefNN.md` | Native-resolution column/band crops (longest side ≲ ~1900 px); vision model → faithful transcription. Never OCR a full downsampled page (fabricates text). |
| **B — Tesseract crop-then-OCR** | **Audit only** on CDSL | Optional comparison layer; **must not** auto-overwrite Engine A. Useful for coverage/layout flags. |

Hard rule: Engine B text is never promoted into canonical pages without a human/vision re-check of the scan band. Bake-off evidence (A as gold): [PD COMPARISON_PWG_OCR_A_VS_B.md](https://github.com/sanskrit-lexicon/PD/blob/main/docs/COMPARISON_PWG_OCR_A_VS_B.md).

PD’s `feat/ocr-v2-pipeline` is a **sibling** pipeline for Deccan College PDF front matter — not a second author for CDSL PWG pages.

### Uncertainty markers

| Marker | Meaning |
|---|---|
| `[?]` | Uncertain reading (glyph/word) |
| `[illegible]` | Unreadable locus on the scan |

Digitizer running headers and the Cologne “Institute of Indology & Tamil Studies …” stamp/footer are **omitted** (not part of the printed book).

---

## Translation policy

- Source `.md` keeps 19th-c. German orthography in **prose** (*Theil, Litteratur, dass, citirt, …*).
- `.en.md` / `.ru.md` translate German prose scaffolding only.
- Left **verbatim** in all languages: personal names, work **titles** in expansions, years, and reference numbers.
- **Abbreviation keys (sigla):** aligned to the **human-edited body** `csl-orig/v02/pwg/pwg.txt` naming of the same works (H1569). OCR alone is not the authority for how a work is *named* in the legend. Every key rewrite is logged in the csl-guides change-log meta doc ([pwg_pref_key_body_align_changes.md](https://github.com/sanskrit-lexicon/csl-guides/blob/main/scripts/out/pwg_pref_key_body_align_changes.md)). Policy: [pref-body-naming-authority](https://github.com/sanskrit-lexicon/csl-guides/blob/main/docs/dictionaries/pref-body-naming-authority.md).
- On abbreviation lists and addenda, only headings, notes, and glosses such as “instead of … read …” are rendered in translation; keys follow the body-aligned source form.

---

## Legend store join (csl-guides UC-3)

`prefaces/` remains the **source of truth** for abbreviation expansions consumed by the
csl-guides machine legend store — PWG pref Markdown is authored/edited here; the legend
(`pwg_legend.json`) is a **read-only derivative** emitted by csl-guides and never
hand-edited. Naming authority for keys (siglum orthography) is the human-edited body
`csl-orig/v02/pwg/pwg.txt`, per the [pref-body-naming-authority](https://github.com/sanskrit-lexicon/csl-guides/blob/main/docs/dictionaries/pref-body-naming-authority.md)
policy referenced above (H1569) — the legend emit consumes that already-aligned key form,
it does not re-derive it.

| Surface | Path |
|---|---|
| This repo (authoritative source) | [`prefaces/pwgprefNN.md`](.) |
| Legend emit script (csl-guides) | [`scripts/pref_legend_emit.py`](https://github.com/sanskrit-lexicon/csl-guides/blob/main/scripts/pref_legend_emit.py) |
| Legend schema | [`scripts/legend.schema.json`](https://github.com/sanskrit-lexicon/csl-guides/blob/main/scripts/legend.schema.json) |
| Emitted legend (PWG) | [`scripts/out/pwg_legend.json`](https://github.com/sanskrit-lexicon/csl-guides/blob/main/scripts/out/pwg_legend.json) |
| Parity check | [`scripts/pref_legend_parity.py`](https://github.com/sanskrit-lexicon/csl-guides/blob/main/scripts/pref_legend_parity.py) |
| Site feed / UI | [`src/data/pref-legends.json`](https://github.com/sanskrit-lexicon/csl-guides/blob/main/src/data/pref-legends.json) · [Abbreviations & citations](https://sanskrit-lexicon.github.io/csl-guides/dictionaries/abbreviations-and-citations) |

**Scope ruling (R11, [PLAN](https://github.com/sanskrit-lexicon/PWG/blob/main/docs/PLAN_PWG_preface_enrichment_support_2026-07.md)):** PWG's
role in this join is thin — document it here and spot-check it (below); the emit pipeline,
schema, and parity gate are owned and regenerated in csl-guides (H1591). No bulk key
rewrites happen from this side unless a named handoff says so.

### Spot-check (24-07-2026 → verified 28-07-2026)

12 of 395 `pwg_legend.json` rows (every ~33rd row, deterministic stride) were checked
against the current `prefaces/pwgprefNN.md` at the row's `sources` locus:

| Key | Legend expansion matches source? | Note |
|---|---|---|
| `A Dict. Beng. and S.` | ✅ | — |
| `Bhânud.` | ✅ | — |
| `Durgad.` | ✅ | — |
| `Hort. beng.` | ✅ | — |
| `Kunt.` | ✅ content; ⚠ line drift | `sources` says `pwgpref09.md:47`, actual line 49 |
| `MBh.` | ✅ content; ⚠ line drift | `sources` says `pwgpref09.md:80`, actual line 82 |
| `Naigh.` | ✅ content; ⚠ line drift | `sources` says `pwgpref09.md:90`, actual line 92 |
| `RV.` | ✅ | — |
| `Skanda-P.` | ✅ | — |
| `Uṇ.` | ✅ | — |
| `Vârtt.` | ✅ | — |
| `avj.` | ✅ | — |

**Result: 12/12 keys and expansions match verbatim.** The 3 `pwgpref09.md` rows show a
**2-line source-locus drift**, not a content error: [#217](https://github.com/sanskrit-lexicon/PWG/pull/217)
(H1721, page-boundary OCR omissions) landed 28-07-2026 and inserted 2 net lines into
`pwgpref09.md` **above** line 47, after `pwg_legend.json` was generated (24-07-2026). Every
key/expansion pair still resolves correctly by content; only the cached `sources` line
numbers for rows below the insertion point are stale. This is expected staleness for a
point-in-time emit, not a join defect — flagged here so a future `pref_legend_emit.py`
re-run (owned by csl-guides, not in this handoff's scope) picks up current line numbers.

### Spot-check census (09-12-2026)

The 24-07 sample is extended to the full legend with the committed checker
[`prefaces/spot_check_legend.py`](https://github.com/sanskrit-lexicon/PWG/blob/main/prefaces/spot_check_legend.py)
(deterministic seed, stdlib only): all 395 rows of the 24-07-2026 `pwg_legend.json` were
re-checked against the current `pwgprefNN.md`.

| Status | Rows | Meaning |
|---|---|---|
| `AT_LINE` | 0 | key at the recorded `sources` line |
| `DRIFT` | 374 | key is in the file, line stale by a per-file constant (+2 for `pwgpref07/08/10/11/16`, +4 for `pwgpref09/19`) |
| `VARIANT` | 20 | key resolves after the documented normalization (`X oder Y` compound, leading `\`) |
| `MISSING_KEY` | 1 | `Yaj. V.` (`sources: pwgpref09.md:11`) occurs in no pref file |

No `MISSING_FILE` — every recorded source path exists. **Verdict:** keys and expansions
remain trustworthy; every `sources` line anchor is stale since the 24-07-2026 emit (a
csl-guides re-emit is owed), so consumers must look keys up by content, not by line
number. Gate: `python3 prefaces/spot_check_legend.py --check` (red on the one known
`Yaj. V.` row until it is resolved upstream).

**13-12-2026 addendum:** the one `MISSING_KEY` row is resolved as a documented spelling
variant, not a missing entry. The preface prints «Jaǵ. V. = Jaǵurveda.»
(`pwgpref09.md:15`; German `J` for Skt. `y`, `ǵ` for `y` before a/e/i), while the legend
key is the body form `Yaj. V.` whose recorded expansion is already `Jaǵurveda.`; the
authority file agrees (`YAJ. V. = YAJURVEDA`, `pwgbib_input.txt` 1.140). Both checkers
(`reanchor_legend.py`, `spot_check_legend.py`) now carry the documented variant, so the
census reads `VARIANT=21`, `MISSING_KEY=0`, and both gates are green.

**14-12-2026 addendum (acl-uplift, headword-locus correction):** the H6 re-anchor
([#283](https://github.com/sanskrit-lexicon/PWG/pull/283)) shared the census script's
first-substring-hit locator, and that instrument mis-anchors any key whose string is
first *mentioned* inside another entry's expansion. Re-running both committed checkers
with headword-preferred location (bold `**KEY** =` / plain `KEY =` at line start,
starred `**\*KEY** =` forms included; substring hits demoted to a labelled `mention`
fallback — 0 of 395 rows need it) against the same 24-07-2026 legend snapshot
(`generated: 2026-07-24`, sha256 `eda35dc402495567…`, denominator 395 rows):

| Metric (24-07 snapshot) | Value |
|---|---|
| Key resolution (`AT_LINE`+`DRIFT`+`VARIANT`) | 395/395 (`DRIFT=374`, `VARIANT=21`, `AT_LINE=0`, `MISSING_KEY=0`) |
| Line deltas (headword locus − recorded) | `+2` ×296, `+4` ×99 — no other values in 395/395 |
| Per-file modal shift, at-modal share | `pwgpref07` +2 (57/57), `pwgpref08` +2 (73/73), `pwgpref09` +4 (84/84), `pwgpref10` +2 (81/81, incl. the `;`-joined `Ratnam.` row), `pwgpref11` +2 (33/33), `pwgpref16` +2 (52/52), `pwgpref19` +4 (15/15) |
| Instrument harm (naive substring hit ≠ headword locus) | 7/395 located rows (1.8%) |
| Expansion verbatim in the recorded file | 395/395 rows with an existing source file |

The 7 harm rows are exactly the keys whose first substring hit is a cross-reference
mention; their committed anchors in `legend_anchors.json` (and, via the 13-12-2026
csl-guides re-emit, the live legend `sources`) pointed at the mentioning entry:
`Gild. Bibl.` `pwgpref08.md:14`→`:58`, `H.` `:31`→`:65`, `ÇKDr.` `:12`→`:29`,
`Lois.` `pwgpref09.md:14`→`:63`, `N.` `:35`→`:93`, `Trik.` `pwgpref10.md:35`→`:86`,
`Z. d. d. m. G.` `pwgpref11.md:19`→`:48`. The regenerated map anchors 395/395 keys at
their headword lines (`exact=386`, `variant=9`, `mention=0`, `unresolvable=[]`); both
gates pass against the 24-07 snapshot and against the 13-12-2026 re-emitted legend
(`spot_check --check` exit 0 there reads `AT_LINE=367`, `DRIFT=7` — the 7 corrections —
`VARIANT=21`). Caveat, stated rather than smoothed over: the headword locus is the
gold *definition* used here (the `**KEY** =` entry line); a key printed only as a
mention would fall back to substring location and be labelled `mention` in the map —
none of the 395 current keys does. Residual: csl-guides must re-vendor the corrected
map and re-emit `pwg_legend.json` for the 7 live `sources` values to move (GTD row in
Uprava, same pass as this change).

## Regeneration

Consolidated single-file editions are built from per-page files:

```text
cd prefaces
python build_combined.py
```

Edit `pwgprefNN.md` / `.en.md` / `.ru.md`, then re-run. Do not hand-edit `pwgpref_all.*` except via the builder.

---

## Provenance

| Field | Value |
|---|---|
| Workflow | `/cologne-preface-ocr` (vision author; optional Tesseract audit) |
| First landed (approx.) | 2026 H1 (see repo history for `prefaces/`) |
| Methods note | 24-07-2026 (H1558) |
| Agent attribution | Production path = Claude Code vision skill (default tier Fable 5 / Opus 4.8 fallback); commits may land under the maintainer account after agent runs — see [preface-ocr-pipeline](https://sanskrit-lexicon.github.io/csl-guides/dictionaries/preface-ocr-pipeline) |
| License of this repo’s digital work | CC-BY-SA-4.0 (see root [CITATION.cff](https://github.com/sanskrit-lexicon/PWG/blob/main/CITATION.cff) and [LICENSE](https://github.com/sanskrit-lexicon/PWG/blob/main/LICENSE)) |
| Printed source | Public-domain 19th-c. imprint; always cite the book as well as the OCR |

---

## How to cite

Cite **two layers** when you use these files: (1) the printed PWG, (2) this digital front-matter OCR.

### 1. Printed source (preferred-citation in CITATION.cff)

Böhtlingk, Otto, and Rudolph Roth. *Sanskrit-Wörterbuch*. St. Petersburg: Kaiserliche Akademie der Wissenschaften, 1855–1875.

### 2. Front-matter OCR edition (this directory)

Gasūns, Mārcis, and Cologne Digital Sanskrit Lexicon project contributors. 2026. “PWG front-matter OCR (title pages, forewords, abbreviation lists, addenda): German transcription with English and Russian translations.” In *sanskrit-lexicon/PWG*, `prefaces/`. https://github.com/sanskrit-lexicon/PWG/tree/main/prefaces · methods: https://github.com/sanskrit-lexicon/PWG/blob/main/prefaces/METHODS.md · English consolidated: https://sanskrit-lexicon.github.io/PWG/prefaces/pwgpref_all.en.md

#### BibTeX

```bibtex
@misc{pwg_pref_ocr_2026,
  author       = {Gasūns, Mārcis and Cologne Digital Sanskrit Lexicon project contributors},
  title        = {{PWG} front-matter {OCR}: German transcription with English and Russian translations},
  year         = {2026},
  howpublished = {GitHub repository \texttt{sanskrit-lexicon/PWG}, directory \texttt{prefaces/}},
  url          = {https://github.com/sanskrit-lexicon/PWG/tree/main/prefaces},
  note         = {Methods: https://github.com/sanskrit-lexicon/PWG/blob/main/prefaces/METHODS.md. Scan source: Cologne csldoc pwgpref. License of digital edition: CC-BY-SA-4.0.}
}
```

Root [CITATION.cff](https://github.com/sanskrit-lexicon/PWG/blob/main/CITATION.cff) points at both the printed book (`preferred-citation`) and this OCR package (`message` + `identifiers`). A Zenodo DOI may be added later when a release is cut; until then use the GitHub / Pages URLs above.

---

_Dr. Mārcis Gasūns_
