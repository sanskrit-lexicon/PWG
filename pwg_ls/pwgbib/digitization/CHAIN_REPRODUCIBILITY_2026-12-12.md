# pwgbib digitization chain: Python 3 port and reproducibility census

_Created: 12-12-2026 · Last updated: 12-12-2026_

W3 prerequisite for
[docs/ROADMAP_abbreviations_2026-12-09.md](https://github.com/sanskrit-lexicon/PWG/blob/main/docs/ROADMAP_abbreviations_2026-12-09.md):
the bibliography chain was Python 2 and its committed output could not be
re-derived on a current machine. This pass ports the chain and measures the
divergence between the originals and the committed files.

## What changed

Four scripts in
[`pwg_ls/pwgbib/digitization/`](https://github.com/sanskrit-lexicon/PWG/tree/main/pwg_ls/pwgbib/digitization)
are now Python 3, with no behavior change beyond the syntax:

| Script | Change |
|---|---|
| `cp1252-to-utf8.py` | `print` statement to function |
| `transcoder.py` | `unichr` to `chr` |
| `as_roman.py` | `print` statements to functions |
| `concat_roman.py` | `print` statements to functions, `exit` to `sys.exit` |

[`verify_chain.py`](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwgbib/digitization/verify_chain.py)
regenerates the whole chain in a temporary directory and compares every output
with the committed copy, against a frozen baseline (`chain_baseline.json`).
It exits non-zero when the divergence changes in either direction.

```
python3 verify_chain.py           # check
python3 verify_chain.py --update  # rewrite the baseline after a reviewed change
python3 verify_chain.py --report  # show every divergent line
```

## Census (12-12-2026)

The chain runs end-to-end. Before the curation overlay, the committed files
were **not** reproducible from the originals:

| File | Divergent lines | Nature |
|---|---|---|
| `pwgbib1_utf8.txt` | 1 | original says `BHAT4T4A`, committed utf8 says `BHAT2T2A` (commit `574a990` edited the utf8 file, not the original) |
| `pwgbib23_utf8.txt` | 0 | reproducible |
| `pwgbib4_utf8.txt` | 0 | reproducible |
| `pwgbib1_roman.txt` | 2 | proofread after generation |
| `pwgbib23_roman.txt` | 6 | proofread after generation |
| `pwgbib4_roman.txt` | 10 | proofread after generation |
| `pwgbib14_roman.txt` | 28 | inherits the above plus direct curation |

## Why it diverges

Two distinct layers of hand work sit on top of the generated files.

**1. Proofreading of transcoder artifacts.** The AS-to-Roman transcoder
mis-handles several sequences, and the committed files carry the corrected
text: `Engliṣ` → `English` (`sh` was read as ṣ), `Yourn.` → `Journ.`,
`YAMES` → `JAMES`, `yali` → `jali`, `BṚUADDHARMA` → `BṚHADDHARMA`,
`cin` → `ein`, `Das4a` → `Daśa`, `S4ástrí` → `Śāstrí`,
`Nílakaṇṭha` → `Nīlakaṇṭha`, `Súrya` → `Sūrya`, `Sástri` → `Sāstri`.

**2. Curation applied directly to `pwgbib14_roman.txt`.** The concatenated
file is not a pure concatenation: codes were shortened
(`A Dict. Beng. and S. (HAUGHTON,)` → `HAUGHTON`), trailing commas dropped
(`Hindu Th. (WILSON,)` → `Hindu Th. (WILSON)`), alternatives collapsed
(`PRAB. oder PRABODH.` → `PRAB.`), and typos fixed (`GOBU.` → `GOBH.`,
`NIGH. Pa.` → `NIGH. PR.`, `MRCCH.` → `MṚCCH.`).

Neither layer exists in the cp1252 originals, so the originals are not the
source of truth today, and any row added to them would be lost from
`pwgbib14_roman.txt` on the next regeneration.

## Options (a human should decide)

1. **Declare `pwgbib14_roman.txt` canonical and retire regeneration.**
   Cheapest; loses the documented "fix the originals" property and the ability
   to regenerate.
2. **Reconcile the originals with the curated output.** Move the proofreading
   into the originals (where cp1252 can represent it), keep the curation as a
   documented post-pass script, then regenerate to byte-identity.
   _Recommended_ if the chain is expected to keep evolving: it restores one
   source of truth and keeps every change reviewable.
3. **Reverse-generate the originals from the final file.** Fast but discards
   the provenance of what was print and what was proofreading.

Until one is chosen, W3 additions are blocked: a new bibliography row cannot
be proven to survive regeneration.

## Resolution (12-12-2026)

MG ruled to proceed with option 2. Implementation:

- [`apply_curation.py`](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwgbib/digitization/apply_curation.py)
  applies a reviewed overlay after `concat_roman.py`.
- [`pwgbib14_curation.tsv`](https://github.com/sanskrit-lexicon/PWG/blob/main/pwg_ls/pwgbib/digitization/pwgbib14_curation.tsv)
  holds the 28 hand-curated lines as `<generated line>` → `<curated line>`.
  Rows are keyed by text, not by the `v.nnn` line id, because ids renumber when
  an entry is inserted; every row must apply exactly once or the run fails.
- `verify_chain.py` now asserts `pwgbib14_roman.txt` reproduces **exactly**
  (0 divergent lines) after the overlay; only the intermediate artifacts keep
  the frozen baseline (1/0/0 utf8, 2/6/10 roman).

Adding a bibliography entry to the originals is now safe: it flows through the
chain into the final file unless an overlay row overrides its line, and an
overlay row that stops matching fails loudly instead of curating the wrong
line. The remaining intermediate-level proofreading (transcoder artifacts) is
documented above and does not affect the final output.

_Dr. Mārcis Gasūns_
