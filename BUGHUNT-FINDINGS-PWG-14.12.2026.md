# BUGHUNT-FINDINGS-PWG-14.12.2026

_Created: 14-12-2026 · Last updated: 14-12-2026_

One-repo bug hunt, day lane (`/bughunt` invoked in chat by MG), 14-12-2026.
Executor: GLM 5.3 Flash (`opencode/z-ai/glm-5.3-flash`). Focus: the delta since the
[05.11.2026 hunt](https://github.com/sanskrit-lexicon/PWG/blob/d0eb9222673a0b347844dc797243c62f88f43cb0/BUGHUNT-FINDINGS-PWG-05.11.2026.md) —
the abbreviation chain W1–W3 (`pwg_ls/pwg_dhaval/abbrvwork/`, first-time hunted),
`prefaces/spot_check_legend.py`, the `pwg_page_index.py` perf refactor (#258) — plus an
F1–F4 regression re-check and the standard gates. `pwgissues/` and `misc/` stay skipped
as data-giant/one-off archives per the standing scope convention.

Probe base note: the hunt started against local `main` (= #264, c21aec0) and was
**re-verified against `origin/main` d0eb922 (#288)** before landing; two findings that
existed at #264 were found already fixed upstream mid-hunt (recorded below as closed).
All line links pin to d0eb9222673a0b347844dc797243c62f88f43cb0.

**Elapsed: ~50 min wall.**

## Verdict

**1 HIGH — found AND fixed in-run** (N0, the nightly auto-fix HIGH ruling applies; day
mode, MG present). 2 MEDIUM, 3 LOW report-only. No committed secrets, no credential or
infra exposure — no GTD credential row owed. Two candidate findings from the #264 base
were dropped as already fixed upstream (#269, #276). The maintained critical path was
**red on `origin/main` before this PR** (the N0 parity gate failed on a fresh worktree);
after the in-run fix: **77/77 tests green, ruff clean**.

## Fixed in-run

### N0 — HIGH · viz byte-parity gate red by construction (wall-clock stamp in artifacts)

- [scripts/build_uncovered_rank.py](https://github.com/sanskrit-lexicon/PWG/blob/d0eb9222673a0b347844dc797243c62f88f43cb0/scripts/build_uncovered_rank.py) (old lines 241–242), artifacts [docs/viz/uncovered_rank.svg](https://github.com/sanskrit-lexicon/PWG/blob/d0eb9222673a0b347844dc797243c62f88f43cb0/docs/viz/uncovered_rank.svg) + [docs/viz/uncovered_rank.stats.json](https://github.com/sanskrit-lexicon/PWG/blob/d0eb9222673a0b347844dc797243c62f88f43cb0/docs/viz/uncovered_rank.stats.json), gate [tests/test_h2_concentration.py](https://github.com/sanskrit-lexicon/PWG/blob/d0eb9222673a0b347844dc797243c62f88f43cb0/tests/test_h2_concentration.py) `test_builder_parity_from_committed_inputs`

The builder stamped `datetime.date.today().isoformat()` into **both committed artifacts**
(SVG provenance footer + stats `generated` field) while the parity test demands the
committed SVG + stats be **byte-reproducible** from committed inputs. Consequence: the
gate passes only on the calendar day the artifacts are committed and **fails every day
after** — main has been red since #282 landed on 13-12 (7 PRs merged across a red
check; CI runs `pytest tests/ -v` per ci.yml, so every PR since shows it). Live
evidence on a fresh worktree off `origin/main` d0eb922:

```
$ python3 -m pytest tests/ -q
1 failed, 76 passed   # test_builder_parity_from_committed_inputs
$ python3 scripts/build_uncovered_rank.py && git diff docs/viz/
-…inputs: uncovered_sources.json + csl-observatory ls_counts_current.tsv · 2026-12-13
+…inputs: uncovered_sources.json + csl-observatory ls_counts_current.tsv · 2026-12-14
-  "generated": "2026-12-13",
+  "generated": "2026-12-14",
```

The **only** divergence is the stamp — the data itself reproduces exactly, so the fix
is confined to the stamp: it now tracks the committed input layer
(`d.get("regenerated", "snapshot")`, the same field the stats already use for
`"input"`), never the wall clock; the true generation date lives in git history.
Artifacts regenerated once with the fixed builder.

**Pin (same command both sides):** `python3 -m pytest tests/test_h2_concentration.py::test_builder_parity_from_committed_inputs -q`
— **fails on the pre-fix tree** (1 failed, quote above), **passes on the post-fix tree**
(1 passed; full suite 77 passed, ruff clean).

**Class verdict: INSTANCE.** Sibling sweep: `grep -rl 'datetime\|date.today' scripts/`
hits only this builder (+ its pyc); no other committed generator stamps wall-clock
output. If a second viz builder appears, it must inherit the input-layer stamp rule.

## Findings (ranked, report-only)

### N1 — MEDIUM · unguarded `Bibrec.d` KeyError on the two embedded-form fallback paths

- [abbrv4.py line 303](https://github.com/sanskrit-lexicon/PWG/blob/d0eb9222673a0b347844dc797243c62f88f43cb0/pwg_ls/pwg_dhaval/abbrvwork/abbrv4.py#L303) — `ŚKDR.`
- [abbrv4.py line 309](https://github.com/sanskrit-lexicon/PWG/blob/d0eb9222673a0b347844dc797243c62f88f43cb0/pwg_ls/pwg_dhaval/abbrvwork/abbrv4.py#L309) — `BENF. Chr.`

The `' im ŚKDR'` and `BENFEY*` fallbacks in `match_one` index `Bibrec.d[abbrv1]` raw,
while both alias paths in the same class validate first (`if abbrv1 not in Bibrec.d:
sys.exit(1)` with a named message). Any bibliography input lacking `ŚKDR.` or
`BENF. Chr.` (a trimmed/subset run, a future pwgbib14 edit) aborts the whole match run
with a bare `KeyError` and loses the malformed-input context. Live-probed on this base
(minimal bib without `ŚKDR.`):

```
$ python3 abbrv4.py probe_crefs.txt probe_bib.txt out.txt
  File ".../abbrv4.py", line 303, in match_one
    self.bibrec = Bibrec.d[abbrv1]
KeyError: 'ŚKDR.'
```

Ranked MEDIUM not HIGH: the frozen 2017 bibliography contains both codes (the
frozen-split test passes), so the crash needs input variation; failure is loud, not
silent corruption. Fix shape: mirror the alias-path guard (named message + `sys.exit(1)`),
or a shared `_bib_or_die(code)` helper. Fixable on request (day mode). Note: the
adjacent alias-data crash (`match_special_startswith` exiting on a non-code prefix
target) was already fixed in #269 by correcting `abbrvaliases.tsv`; these two code-side
sites are the remaining members of that crash class.

### N2 — MEDIUM · `IndexError` on `--authority` / `--authority-mode` flag without a value

- [abbrv4.py lines 401–417](https://github.com/sanskrit-lexicon/PWG/blob/d0eb9222673a0b347844dc797243c62f88f43cb0/pwg_ls/pwg_dhaval/abbrvwork/abbrv4.py#L401)

Manual argv parsing reads `argv[i+1]` for both flags and `argv[0..2]` positionals with
no arity check — a missing flag value or missing positional dies with a raw IndexError
traceback instead of a usage message. Same class as the 05.11 F2 (`--per 1`
ZeroDivisionError: CLI edge input crash). Live-probed on this base:

```
$ python3 abbrv4.py --authority
IndexError: list index out of range   # same for --authority-mode
```

Fix shape: argparse (the W3 script [abbrv6_authority_crosswalk.py](https://github.com/sanskrit-lexicon/PWG/blob/d0eb9222673a0b347844dc797243c62f88f43cb0/pwg_ls/pwg_dhaval/abbrvwork/abbrv6_authority_crosswalk.py) already uses it) or two
`len(argv)` guards. Fixable on request.

### N3 — LOW · `makeabbrv.sh` dead at steps 2–3; bare `python` in both drivers

- [makeabbrv.sh lines 12, 14](https://github.com/sanskrit-lexicon/PWG/blob/d0eb9222673a0b347844dc797243c62f88f43cb0/pwg_ls/pwg_dhaval/abbrvwork/makeabbrv.sh#L12) — `transcoder/as_roman.py` and `displayhtml.php` do not exist in `abbrvwork/` (probed missing; the 2017 layout had them)
- [makeabbrv.sh line 9](https://github.com/sanskrit-lexicon/PWG/blob/d0eb9222673a0b347844dc797243c62f88f43cb0/pwg_ls/pwg_dhaval/abbrvwork/makeabbrv.sh#L9) and [abbrv.sh lines 1–4](https://github.com/sanskrit-lexicon/PWG/blob/d0eb9222673a0b347844dc797243c62f88f43cb0/pwg_ls/pwg_dhaval/abbrvwork/abbrv.sh#L1) — bare `python` (works on this box where homebrew maps `python`→3.13; fails on python3-only boxes)

The 2017 driver is unwireable past step 1 (loud `can't open file` — same class as 05.11
F3, but a different lane that did not exist in that hunt's scope, so not a #257 sweep
miss). `abbrv.sh` (the current 0→3 chain) works as committed. LOW: legacy lane, loud
failure, documented steps live in the roadmap docs instead.

### N4 — LOW · ~190 lines of dead lookup tables in `clean_proper.py`

- [clean_proper.py line 32](https://github.com/sanskrit-lexicon/PWG/blob/d0eb9222673a0b347844dc797243c62f88f43cb0/pwg_ls/pwg_dhaval/abbrvwork/clean_proper.py#L32) — `starts = []` overwrites the 22-entry literal above it
- [clean_proper.py line 207](https://github.com/sanskrit-lexicon/PWG/blob/d0eb9222673a0b347844dc797243c62f88f43cb0/pwg_ls/pwg_dhaval/abbrvwork/clean_proper.py#L207) — `startpairs = []` overwrites the ~160-entry literal above it

The curated cleaning tables are built and immediately discarded, so `clean_special`
always returns the default. The disabling is inherited from the 02-28-2017 py2 original
(dated comment: "We'll adjust this later, perhaps"), so this is **not** a port
regression — the W1 byte-identical claim holds. Cost is misleading dead weight: the
per-row comments still claim behaviors ("so the (K.) won't be dropped") that no longer
exist, and any future editor "fixing" a row wastes the effort. LOW: report-only,
suggested action is deleting the dead literals or a docstring note.

### N5 — LOW · machine-specific default authority path in `abbrv6_authority_crosswalk.py`

- [abbrv6_authority_crosswalk.py lines 30–33](https://github.com/sanskrit-lexicon/PWG/blob/d0eb9222673a0b347844dc797243c62f88f43cb0/pwg_ls/pwg_dhaval/abbrvwork/abbrv6_authority_crosswalk.py#L30)

`DEFAULT_AUTHORITY` hardcodes `/Users/mac/Documents/GitHub/csl-pywork/...`. On any
other clone the script exits 1 with a clean message (graceful — probed the guard at
line 75), so this is a portability wart, not a crash. Suggested shape: `PWG_AUTHORITY`
env var or `--authority` made required.

### N6 — LOW · bare tuple-unpack `ValueError` on malformed `@`-TSV lines across the chain

Readers of the `abbrvoutput/*.txt` interchange format unpack fixed arities with no
defensive parse: [abbrv1.py line 47](https://github.com/sanskrit-lexicon/PWG/blob/d0eb9222673a0b347844dc797243c62f88f43cb0/pwg_ls/pwg_dhaval/abbrvwork/abbrv1.py#L47) / [line 20](https://github.com/sanskrit-lexicon/PWG/blob/d0eb9222673a0b347844dc797243c62f88f43cb0/pwg_ls/pwg_dhaval/abbrvwork/abbrv1.py#L20), [abbrv3.py line 63](https://github.com/sanskrit-lexicon/PWG/blob/d0eb9222673a0b347844dc797243c62f88f43cb0/pwg_ls/pwg_dhaval/abbrvwork/abbrv3.py#L63) / [line 34](https://github.com/sanskrit-lexicon/PWG/blob/d0eb9222673a0b347844dc797243c62f88f43cb0/pwg_ls/pwg_dhaval/abbrvwork/abbrv3.py#L34), the crefs load feeding [abbrv4.py](https://github.com/sanskrit-lexicon/PWG/blob/d0eb9222673a0b347844dc797243c62f88f43cb0/pwg_ls/pwg_dhaval/abbrvwork/abbrv4.py#L401) `Match.__init__`, and [abbrv6 line 62](https://github.com/sanskrit-lexicon/PWG/blob/d0eb9222673a0b347844dc797243c62f88f43cb0/pwg_ls/pwg_dhaval/abbrvwork/abbrv6_authority_crosswalk.py#L62). A blank line or an extra `@` field anywhere in a
hand-edited intermediate kills the stage with `ValueError: ... to unpack` and no line
number. LOW: the chain runs on frozen committed inputs; failure is loud.

## Closed mid-hunt (found at the #264 base, already fixed upstream by the landing base)

- **transcoder.py `unichr` py3 NameError** (latent — `as_roman1.xml` has zero `\uxxxx`
  entries, and `pwg_ls/` is ruff-excluded with F821 disabled, so no gate could catch
  it): fixed to `chr()` by **#276** (digitization chain py3 port).
- **alias-prefix `sys.exit(1)` on a non-code prefix target** (`DURGĀRCĀT` row): fixed
  by **#269** via alias-data correction.

## F1–F4 regression check (05.11 report, fixed in #257)

All four fixes verified present and effective on `origin/main` d0eb922:

- **F1** — the three malformed-data debug writes are single-argument formatted writes ([pwg_ls2/mbh/make_change_ls.py:251](https://github.com/sanskrit-lexicon/PWG/blob/d0eb9222673a0b347844dc797243c62f88f43cb0/pwg_ls2/mbh/make_change_ls.py#L251), hariv ×2 same).
- **F2** — `per < 2` guard present in [pwg_page_verify.py](https://github.com/sanskrit-lexicon/PWG/blob/d0eb9222673a0b347844dc797243c62f88f43cb0/pagecolumn/pwg_page_verify.py) `anchor_pages` before the division.
- **F3** — the repointed source paths **live-probed**: `verbs01/` + `verbs01a/` `../../csl-orig/v02/{pwg,mw}/…` and `../../MWS/mwverbs/mwverbs1.txt` all resolve from the script dirs (first probe from the repo root falsely showed MISSING — the paths are CWD-relative to the script dir).
- **F4** — `mwpreverb = '?'` bound in the mismatch handler in [verbs01a/preverb1.py](https://github.com/sanskrit-lexicon/PWG/blob/d0eb9222673a0b347844dc797243c62f88f43cb0/verbs01a/preverb1.py).

## What verified GREEN on the landing base (evidence actually run)

- **Test suite:** `python3 -m pytest tests/ -q` → **77 passed** after the N0 fix (1 failed / 76 passed before it). 9 new abbrv-pipeline tests pin the frozen match split (4786 matched / 312,682 instances; 4535 missed / 31,547).
- **Lint:** `ruff check .` → **All checks passed**. Caveat: `pwg_ls/` is excluded by policy with F821 undefined-names disabled — the N1/N2 sites are invisible to every automated gate by design, which is why they survived the W1–W3 landings.
- **Perf refactor #258 cleared:** the `<L>`-prefix and `[Page`-substring gates in [pwg_page_index.py](https://github.com/sanskrit-lexicon/PWG/blob/d0eb9222673a0b347844dc797243c62f88f43cb0/pagecolumn/pwg_page_index.py) are semantically exact — `HEADER_RE` is anchored `^<L>` and `PAGEBREAK_RE` requires the literal `[Page`; no page-span drop is possible. The commit's byte-identical claim is consistent with this analysis.
- **`spot_check_legend.py` read clean:** deterministic seeded sample, None-safe file cache, `--check` fails only on MISSING_FILE/MISSING_KEY, line drift deliberately non-fatal (documented).
- **Matcher fallbacks added #269–#272 (`~N`, `~P`, authority period-fallback) read clean:** every new `Bibrec.d`/`NORM_INDEX`/`AUTH_INDEX` lookup is membership-guarded; the only unguarded sites are N1's two 2017-era paths.
- **Secrets sweep:** `(api_key|secret|password|token) = 'literal'` across the new abbrvwork scripts + spot_check_legend → **no hits**.
- **Wrong-CWD abbrv3 probe:** fails **loud** (`ModuleNotFoundError: transcoder`) from every probed directory — the CWD-relative coupling (`sys.path.append('../../…')` + `transcoder_set_dir('')`) is fragile but never silent; `as_roman1.xml` sits beside the scripts, so the documented invocation works.

## Disposition

Per the auto-fix fence (MG ruling 26-09-2026): the **HIGH N0 was auto-fixed in-run**
with the pinned failing-before/passing-after test; **MEDIUM/LOW (N1–N6) are
report-only** — day mode: say «fix N1-N2» (or name numbers) and they land as a follow-up
fix PR. No HIGH credential/infra finding → **no GTD row owed**. Residue ledger: N1–N6
are recorded above with fix shapes; nothing else was deferred without a row.

_Dr. Mārcis Gasūns_
