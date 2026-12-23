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

## Supplement — second lane, 14-12-2026 evening

Second `/bughunt` invocation in chat by MG, after the morning lane had landed and the
N1–N6 fix chain (#292, #296, #298, #299, #301) had merged. This lane (same executor)
re-verified that fix chain at the then-HEAD `13414d9` and hunted the one
recently-changed surface no report had covered: `pwg_ls/pwgbib/digitization/` — the
chain #276 ported to Python 3, which the live `abbrv3` imports from. Rebased onto
`origin/main` `ab80ecc` (#303, docs-only) before landing; all findings re-confirmed
unaffected. Probe base for line links below: `13414d923ba945fe2b3ba28fb53f88d415094224`.

### Fix-chain verification (N0–N6 at `13414d9`)

All six fixes present and effective; suite grew 77 → **87 passed**, ruff clean:

- **N1** — both embedded-form fallbacks membership-guarded ([abbrv4.py:304](https://github.com/sanskrit-lexicon/PWG/blob/13414d923ba945fe2b3ba28fb53f88d415094224/pwg_ls/pwg_dhaval/abbrvwork/abbrv4.py#L304), `:308`).
- **N2** — flag-arity guard exits 2 with a usage message ([abbrv4.py:405](https://github.com/sanskrit-lexicon/PWG/blob/13414d923ba945fe2b3ba28fb53f88d415094224/pwg_ls/pwg_dhaval/abbrvwork/abbrv4.py#L405)), positional check at `:426`.
- **N3** — `makeabbrv.sh` is now a dated tombstone with the steps commented and a pointer to `abbrv.sh`.
- **N4** — dead `starts`/`startpairs` literals gone (`grep '^starts = ' clean_proper.py` → no hits).
- **N5** — `PWG_AUTHORITY` env override present ([abbrv6_authority_crosswalk.py:37](https://github.com/sanskrit-lexicon/PWG/blob/13414d923ba945fe2b3ba28fb53f88d415094224/pwg_ls/pwg_dhaval/abbrvwork/abbrv6_authority_crosswalk.py#L37)).
- **N6** — file+line contextual errors in [abbrv1.py:56](https://github.com/sanskrit-lexicon/PWG/blob/13414d923ba945fe2b3ba28fb53f88d415094224/pwg_ls/pwg_dhaval/abbrvwork/abbrv1.py#L56) and [abbrv3.py:70](https://github.com/sanskrit-lexicon/PWG/blob/13414d923ba945fe2b3ba28fb53f88d415094224/pwg_ls/pwg_dhaval/abbrvwork/abbrv3.py#L70).

### S1 — HIGH · chain reproducibility gate red on main since 13-12 (#281), and wired into nothing

- Gate: [verify_chain.py](https://github.com/sanskrit-lexicon/PWG/blob/13414d923ba945fe2b3ba28fb53f88d415094224/pwg_ls/pwgbib/digitization/verify_chain.py) · baseline: [chain_baseline.json](https://github.com/sanskrit-lexicon/PWG/blob/13414d923ba945fe2b3ba28fb53f88d415094224/pwg_ls/pwgbib/digitization/chain_baseline.json) (untouched since #276) · introducers: #281 (+13 rows to `pwgbib1_roman.txt`) and #285 (+2), both also rewriting `pwgbib14_roman.txt`.

The gate's own contract: regenerate the cp1252 → utf8 → roman chain in a temp dir,
compare every output; the intermediates keep a frozen divergence baseline, but the
**final file "must reproduce exactly"** after the curation overlay. Live run on
committed inputs (evidence):

```
$ python3 verify_chain.py
pwgbib1_roman.txt        diff lines 17 (baseline  2) CHANGED
pwgbib14_roman.txt       diff lines 235 (baseline  0) CHANGED
exit=1
```

The arithmetic nails the mechanism: baseline divergence for `pwgbib1_roman.txt` was 2;
#281+#285 inserted exactly 15 rows into the committed (hand-curated, derived) input →
17. For the final file, [apply_curation.py](https://github.com/sanskrit-lexicon/PWG/blob/13414d923ba945fe2b3ba28fb53f88d415094224/pwg_ls/pwgbib/digitization/apply_curation.py)
maps generated→curated lines **1:1, keyed by exact generated text**, with a line-count
invariant and a fail-on-unused-row guard — it **cannot express row insertions**, and the
[pwgbib14_curation.tsv](https://github.com/sanskrit-lexicon/PWG/blob/13414d923ba945fe2b3ba28fb53f88d415094224/pwg_ls/pwgbib/digitization/pwgbib14_curation.tsv)
overlay (30 lines) was never re-derived, so regeneration lacks the W3 rows and every
line after the first insertion diverges (the 235-line shift cascade).

Aggravator: `grep -rn verify_chain tests/ .github/` → **no hits**. The gate is a
standalone script wired into neither the pytest suite nor CI, so main has been red
against its own reproducibility contract since 13-12 with CI green — and the morning
lane's standard gates (this report, above) didn't run it either, which is how it
survived yesterday's hunt. This is the N0 class (parity gate red) in its worse variant:
silent, because nothing executes the check.

**Fix shape (recommended):** give the overlay anchor-based add-row semantics (keep
text-keying — the `v.nnn` ids renumber on insert), re-derive the overlay from committed
vs regenerated, re-baseline `pwgbib1_roman.txt` 2 → 17 via `verify_chain.py --update`,
then wire `verify_chain.py` into `tests/` so it cannot rot again. The weaker alternative
(bare `--update` accepting a 235-line divergence on the *final* file) guts the gate's
contract. Either way this rewrites provenance metadata of the published bibliography —
**MG's data ruling, not self-fixed in this lane**; GTD `@DO` row minted this pass.

**Class verdict: INSTANCE** — sibling sweep: every other gate in this repo is a pytest
test under `tests/` (wired into CI); `verify_chain.py` is the only standalone,
un-wired gate.

### S2 — MEDIUM · four Python-2-only scripts survive inside the directory #276 declared py3-ported

`python3 -m py_compile` over the digitization dir (evidence; ✔ = compiles):

| script | result | defect |
|---|---|---|
| [roman_as.py](https://github.com/sanskrit-lexicon/PWG/blob/13414d923ba945fe2b3ba28fb53f88d415094224/pwg_ls/pwgbib/digitization/roman_as.py) | SyntaxError (`:18`) | py2 `print` statements — and [CLAUDE.md](https://github.com/sanskrit-lexicon/PWG/blob/main/CLAUDE.md) documents it as a **live** converter ("Live AS↔Roman converters: `as_roman.py` and `roman_as.py`") |
| [traninvert.py](https://github.com/sanskrit-lexicon/PWG/blob/13414d923ba945fe2b3ba28fb53f88d415094224/pwg_ls/pwgbib/digitization/traninvert.py) | SyntaxError | py2 `print` + `unichr` (`:17`); the digitization `readme.md` documents it as the generator of `roman_as.xml` |
| [tranwork.py](https://github.com/sanskrit-lexicon/PWG/blob/13414d923ba945fe2b3ba28fb53f88d415094224/pwg_ls/pwgbib/digitization/tranwork.py) | SyntaxError | same shape (`:16`, `:18`) |
| [check_as_ea.py](https://github.com/sanskrit-lexicon/PWG/blob/13414d923ba945fe2b3ba28fb53f88d415094224/pwg_ls/pwgbib/digitization/check_as_ea.py) | SyntaxError (`:18`) | py2 parenthesized-lambda; **plus** a latent `iteritems()` `AttributeError` at [`:30`](https://github.com/sanskrit-lexicon/PWG/blob/13414d923ba945fe2b3ba28fb53f88d415094224/pwg_ls/pwgbib/digitization/check_as_ea.py#L30) that surfaces the moment parsing is fixed (probe: the script dies at parse before `check_ea` can run) |
| transcoder.py, as_roman.py, concat_roman.py, apply_curation.py, verify_chain.py, pwgbib14_apply_fixups.py, cp1252-to-utf8.py | ✔ | py3-clean — #276's port is real, it just stopped short |

Why every gate missed it: `pwg_ls/` is ruff-excluded by policy, and `verify_chain.py`
exercises only the romanization direction (`as_roman.py`, py3-clean) — the reverse
converter and the three 2017 utilities are executed by no test, no lint, no gate.

**Class verdict: CLASS**, sibling sweep recorded (whole-repo py_compile over the
ruff-excluded dirs): `abbrvwork_v0/*` (12 files — the declared py2 archive, per the N3
tombstone; not findings), `abbrvwork/{abbrv,parsepw,stdabbrv,abbrv_orig,pwgls}.py`
(documented py2-dead by the same tombstone; not new), `pwg_ls1/pwgauth/{pwgbib_input,bibrec}.py`
([ruff.toml](https://github.com/sanskrit-lexicon/PWG/blob/13414d923ba945fe2b3ba28fb53f88d415094224/ruff.toml)
declares `pwg_ls1/` "Python 2"; not new). The **new** instances of the class are exactly
the four digitization files above. Fix shape: mechanical py3 port (~30 lines total —
`print()`, `unichr`→`chr`, `iteritems`→`items`, lambda de-parenthesized), `py_compile`
+ one smoke run each; fixable on request (day mode). A "PARSEABLE-BUT" sweep
(`iteritems`/`unichr` residues in scripts that do compile) returned empty — no
AttributeError-class stragglers beyond `check_as_ea.py`'s line 30.

### What verified GREEN (supplement scope)

- **No wall-clock stamps** in any chain script (`grep date.today|datetime.now|time.time` → no hits) — the N0 class does not recur here.
- The **exercised half** of the chain reproduces within known divergence: `pwgbib23` 6/6, `pwgbib4` 10/10, utf8 outputs 0–1/1 — unchanged from baseline; only the two files the W3 commits touched diverged.
- Secrets sweep over the new surface: no hits.

### Disposition (supplement)

**S1 (HIGH) not self-fixed in this lane**: the repair rewrites published-bibliography
provenance metadata and carries a genuine two-shape fork (overlay extension vs contract
weakening) — GTD `@DO` row minted this pass linking this report; say «fix S1» to have
the recommended shape landed as its own lane after the ruling. **S2 (MEDIUM)
report-only** — say «fix S2». No credential/infra exposure found; no other GTD rows owed.

## Optimisation ledger (post-fix observations, 14-12 evening lane)

Candidates surfaced by this session's evidence, ranked by value/cost. Advisory — none
block; each is executable on request.

### O1 — overlay id-renumber noise: renumber in the engine, not in the data (MEDIUM, ~1-2 h)

The re-derived overlay carries **251 rows, of which ~200 exist only to renumber** `v.nnn`
ids after the 15 W3 insertions (the text-keyed format forces one row per shifted line).
Each future addition to the curated volume files re-derives a bigger noisy overlay.
Structural fix: store insertions with their intended ids and have `apply_curation` shift
subsequent generated ids programmatically per volume — the overlay shrinks to ~43 rows
(28 curations + 15 insertions) and becomes human-reviewable again. Gate stays the pin.

### O2 — repo-wide py3 parse gate: kill the py2-residue class everywhere (SMALL, ~30 min)

S2's four strays were invisible because `pwg_ls/` is ruff-excluded and only
`digitization/` got a parse test. One `tests/test_repo_py_compile.py` walking every
non-archive `*.py` (exempt list: `misc/`, `pwgissues/`, `abbrvwork_v0/`) would surface
the ~7 remaining py2-only strays in `abbrvwork/` and `pwg_ls1/pwgauth/` for a one-time
sweep or explicit exemption — the class dies repo-wide.

### O3 — verify_chain fingerprint is order-blind on non-empty diffs (SMALL, ~15 min)

`fingerprint()` hashes `sorted(pairs)` — a line scramble inside an intermediate's
KNOWN-divergence set would pass. Add an order-sensitive hash alongside (`--update`
refreshes; the final file at diff-0 is already sequence-exact, so this hardens only the
intermediates). Found while repairing S1; deliberately out of that lane's scope.

### O4 — main-tree hygiene sweep: prevent the next 598-commit drift (SMALL, ~1 h)

This box's Veche clone sat 598 commits behind with uncommitted staged rows for ~2 days,
wedging every unattended landing fleet-wide (30 launchd REDs). The pieces exist
(worktree-ttl sweep, launchd liveness) but nothing alerts on «shared main tree
behind > N or dirty > 1 day». A small sweep + launchd row closes the recurrence.

**DONE same day (O4 landed, GLM 5.3 Flash, fresh lane):** hourly launchd lane
`com.gasyoun.uprava-main-tree-hygiene` (Uprava PR [#9359](https://github.com/gasyoun/Uprava/pull/9359),
merged) sweeps every shared main tree under `~/Documents/GitHub`: RED on behind > 20
commits, detached HEAD, no origin default, tracked-dirty > 24h; untracked scratch never
red; fetch-fail = AMBER. Digest family `~/DataLake/Veche/digests/main_tree_hygiene_<date>.md`
+ `_latest` (keep 14, H8511 lake). Runner = git-archive bootstrap of fetched origin/main
(H6330 lesson, fail-closed 4 pre-merge — verified live). Registry rows landed in-pass:
writer contracts (H2696 false-positive ×2), launchd manifest (170 tasks), sentinels lane
roles (producer, H7151). **First live run 19:41 MSK: 106 green / 15 yellow / 18 RED** —
top wedges: Veche detached HEAD (claim-held by H8968, untouched), Systema-Sanscriticum
behind=54 dirty=3 ahead=2 (watcher repo — production), deepseek-harness behind=31730,
SanskritGrammar behind=53 ahead=1, kosha behind=24 dirty, and a 7-repo family
(agranovsky/bakhtin/chukovsky/milchin/rozental/slopotron/vinogradov + gdrive-to-markdown)
with 25-55-day-old dirty tracked files. LANDERS: nothing lands via a lander — no
registration owed (the lane writes only lake digests + its own log).

### O5 — the real matcher lever is authority-data curation, not code (MG-owned, csl-pywork)

Post-W3 the residual top-20 is authority-bound: 18 `?` placeholder rows + 2 tentative
(roadmap docs). Every curated `?` row in csl-pywork unlocks real expansions into the
match files; more matcher aliases buy nothing there (W4/W5 measured this).

### O6 — small hygiene cluster (each ≤15 min)

- `CHANGELOG.md`'s `[Unreleased]` comment says direct bullets are hook-blocked
  (H3355 era) — today's six lanes all appended directly; the hook is dead or the
  comment lies. Re-wire or fix the comment.
- `as_roman1.xml` (abbrvwork, used by the live `abbrv3`) vs `as_roman.xml`
  (digitization chain): two diverging copies of the transcoding map — single-source.
- `abbrv3`'s CWD-relative coupling (`sys.path.append('../../…')` +
  `transcoder_set_dir('')`) — fragile-but-loud; pathlib-relative imports would make the
  chain runnable from anywhere.

## Validators / linters / evals ledger (14-12, MG question in chat)

What exists now: pytest 100 (parse gates O2 + digitization + chain gate wired into CI + frozen
abbrv splits + pref/abbr parity baselines + pagecolumn + prefaces + updateByLine), ruff
(maintained dirs), `verify_chain.py` (data chain), changelog-lint, org `data-validate` pilot,
pre-commit. Candidates, ranked by mission value:

### V1 — change-file validator (HIGH, core mission, ~2 h)
`updateByLine.py` changefiles (`ins`/`del`/`;` grammar, UTF-8 no BOM) have no input gate: a
correction PR with a wrong line number or mangled format lands broken. A validator that
dry-runs a changefile against the target file and reports unmatched line numbers / bad
directives / BOM would catch correction errors pre-merge. Extend `tests/test_updatebyline.py`.

### V2 — matcher-code drift gate (HIGH, cheap — the pattern already exists)
The abbrv chain measures `<ls>` matches but nothing pins "no NEW unknown codes appear".
`pref_abbr_parity_baseline.json` already pioneered the committed-baseline pattern — extend it:
fresh-run misses diffed against the frozen baseline, new unknown code → CI red until reviewed.

### V3 — minimal-ruff for legacy dirs (MEDIUM, ~30 min)
`pwg_ls*`, `verbs01*` get NO ruff today, which is how `unichr`-class NameErrors survived.
Run ruff with only E9+F821 (syntax + undefined names) over the excluded dirs — style stays
off, the crash classes stay on. Complements the O2 parse gate (which covers syntax only).

### V4 — shellcheck for *.sh (MEDIUM, ~30 min)
H7788 fixed SC2164 at 19 sites by hand — shellcheck in pre-commit/CI systematizes it
(redo.sh lanes, makeabbrv.sh, drivers).

### V5 — periodic fresh-run matcher eval (MEDIUM, ~1 h + a lane)
`abbrv9_fresh_run.py` exists as a one-shot census; scheduled weekly with drift-vs-previous
reporting it becomes a continuous matcher-health eval (costs one launchd row + a registry row).

### V6 — UTF-8/no-BOM gate (SMALL, ~15 min)
The changefile contract mandates UTF-8 no BOM; the post-write hook enforces it for agent
writes only. A tiny CI validator over tracked .txt/.tsv/.md pins it repo-wide.

### V7 — transcoder non-involution baseline (SMALL, ~45 min)
roman→as→roman is not guaranteed involutive; measure the fixed-point set on a sample and
freeze it chain_baseline-style — map edits then show their asymmetry delta instead of
surfacing as silent output drift.

### V8 — page-marker continuity validator (LOW, ~1 h)
`[Page…]` markers monotonic per volume, gaps beyond a known set → flag: catches scan-drop
errors in future csl-orig ingests. Nice-to-have.

### V8 status (23-12-2026 lane, GLM 5.3 Flash `opencode/z-ai/glm-5.3-flash`; MG: «close tech debt»): LANDED as gate

The naive «monotonic per volume» reading was measured first and is FALSE for this corpus:
all 473 non-monotonic transitions live inside rev sections — float-L Nachtrag entries
(`14148.004`) anchored at the body-end column whose bodies cite pages BACKWARD
(`[<ab>vgl.</ab> [Page1-0010]]`). The real invariant: the NORMAL (integer-L) stream is per
volume perfectly monotonic with exactly ONE forward gap (vol 5, columns 938–940 skipped —
the homonym-3 "a" block starts at col 0941 after col 0937), one cross-volume
`[PageV+1-0001]` boundary marker per volume transition, every volume starting at column 1,
and the 636 rev entries pinned by per-volume anchor-column histograms.
`scripts/validate_page_markers.py` enforces exactly that (report-all-errors, exit 0/1;
structure frozen in `tests/fixtures/page_marker_baseline.json`, regenerate after review
with `--update-baseline`; 16 pins in `tests/test_page_markers.py` incl. a live sibling
gate that skips in CI). Live-probed: exit 0 on csl-orig `pwg.txt` @
sha256:39ba1f78493f2e3b (54,603,996 bytes); hand-injected drop / unknown-gap /
missing-known-gap / anchor-drift / boundary-shape probes all trip the gate by name.
**158 passed**, ruff clean.


### O1b status (14-12 late lane): measured, designed, implementation owed

The re-derived 216-row overlay decomposes (measured by content-strip + committed-position
classification, this lane): **74 cascade-reclassifiable** rows (difflib's raw opcode pairing
around each insertion boundary emits fake replace pairs — gen `HĀR.` ↔ com `HEM. YOGAŚ.`
when HEM. YOGAŚ. is merely inserted before HĀR.), ~30 boundary junk of the same family not
caught by the first pass, **~28 legacy hand-curations** (semantically load-bearing), and the
remainder genuine content diffs. The fix is a **content-first derive alignment**: inside each
replace block, match committed lines to id-stripped-equal generated partners one-to-one
under the shift model, suppress those (the engine renumbers), treat unmatched committed
lines as insertions anchored on the preceding generated line, and refuse unmatched
generated tails (content dropped). **IMPLEMENTED same day, fresh cold lane (O1b landed):** the sketch's
walk-ordering trap turned out to sit one level higher — difflib itself must run on
**id-stripped** lines (raw ids renumber under insertions, so raw-line diffing fragments one
logical cascade into fake replace+insert block pairs; the first attempt's unit fixtures
exposed exactly this). Structure = difflib over stripped lines; events carved per block
content-first: (a) id-stripped-equal partner under the shift model → suppressed (engine
renumbers); (b) unmatched committed line whose generated neighbour still has a downstream
partner → INSERTION anchored on the last consumed line; (c) otherwise → REPLACEMENT in
place, id slot validated as apply() will; unconsumed generated tail → refuse (content
lost). RCA-grade pins added for each measured family: cascade-insertion-collapse,
insertion+replacement mixed, replacement-in-place, page-row invariance, id-drift refusal,
in-block loss refusal. **Result: overlay 216 → 43 rows (28 1:1 + 15 insertions)** — the
28 survivors are exactly the load-bearing hand-curations (code fixes, `Yourn. as.`→
`Journ. as.`, `BHAT4T4A`→`BHAṬṬA`); zero junk rows. Gate re-verified exit 0, final diff 0,
suite **121 passed**, ruff clean.

### O4 follow-up sweep (14-12 late lane): the 18 REDs resolved per class

The first hygiene-census run surfaced 18 RED shared main trees; MG ruled «go» on the
rescue pass. Per-class outcomes:

- **kosha — LANDED**: 3 real unpushed commits (09–11-12, eval/nlp: ACL metrics uplift,
  multi-label WSD, sanskrit_util canonicalization) cherry-picked clean onto fresh main,
  PR [gasyoun/kosha#793](https://github.com/gasyoun/kosha/pull/793) merged (admin — base
  branch policy). ffsync's `skip-unpushed` refusal was correct: the tree carried work,
  not drift.
- **SanskritGrammar — RESOLVED at PR [gasyoun/SanskritGrammar#1282](https://github.com/gasyoun/SanskritGrammar/pull/1282)**:
  the 13-day-old basis-tuple commit (P-02 Yartseva) met an upstream SCHEMA change
  (53 commits decomposed categories into pair-level rows + id_crosswalk + legacy
  archive). The rebase turned out FAITHFUL, not domain-hostile: P-02's own roadmap row
  prescribes the basis tuple «for all three pairs», and upstream already carries old
  category judgments as note-column provenance («not carried as a verdict»). The 9
  tuples were carried in exactly that shape onto 42 pair-level rows + 15 legacy rows,
  verdict columns untouched. **67/67 contrastive tests pass**; the only full-suite
  failure (Whitney-generator) fails identically on the unmodified tree — pre-existing
  missing local corpus, unrelated. Auto-merge armed (required gates run); the hourly
  ffsync lossless heal then reconciles the shared tree via byte-identical twins.
- **deepseek-harness — DE-RISKED**: the shared tree had sat on `feat/goal-subgoals`
  (11 coherent commits, 24-10) for 7 weeks. Branch pushed to the fork
  (`gasyoun/deepseek-harness`, 42688e3720); the shared tree returned to master and
  ff-merged to origin tip. Upstream PR impossible from gasyoun (no CreatePullRequest
  rights on the upstream org) — fork-only rescue.
- **8 beaverbeard book repos — BLOCKED, @DECIDE filed**: the identical SKILL.md edits
  (opencode/autoinvoke=false) are 25–55 days stale vs upstream frontmatter rewrites,
  and gasyoun has no push rights on beaverbeard. Fresh minimal metadata patches were
  built and verified against current upstream content (apply clean); landing awaits the
  access ruling. GTD @DECIDE minted (Veche).
- **Veche detached HEAD + Systema-Sanscriticum (behind=54, dirty=3, ahead=2, prod)** —
  untouched by design: claim-held / production; heal legs exist, ruling stays with MG.

### V2 status (15-12-2026 lane, Muse Ember 1.1 Free `opencode/muse-ember-1.1-free`; MG: go): LANDED as gate

The identity half of the frozen split is now pinned: `tests/test_matcher_drift_gate.py`
runs the default no-authority abbrv4 match over the committed `sortedcrefs.txt` and
diffs the missed clean-ref set (4,174 unique codes, 0 duplicates measured) against
`tests/fixtures/matcher_drift_baseline.json`. New unknown code → red until matched or
accepted after review; a code that starts matching → red until its row is retired.
Both directions live-probed by name (synthetic `BRANDNEW.` / retired `A`); a synthetic
unit pin locks the drift helper. The fresh-run surface (live `pwg.txt` from csl-orig)
stays with V5's scheduled eval — it is not committed input and cannot gate CI here.
O5 (18 `?` authority placeholders in csl-pywork) is untouched by design: data curation,
not matcher code.

### V5 status (15-12-2026 lane, Muse Ember 1.1 Free `opencode/muse-ember-1.1-free`; MG: go): tooling LANDED, lane registration in Uprava

`abbrv9_fresh_run.py` now emits a drift snapshot (`--json-out`: pwg.txt size +
sha256 prefix, stage counts, sorted unknown-code sets print-only and
verified-authority) and compares two snapshots (`--compare PREV
--compare-out VERDICT.json`): RED + exit 1 on new unknown codes, YELLOW on text
movement / retired codes / count deltas, GREEN when identical. Authority
residual is the primary set when both snapshots carry one. Live-probed over
csl-orig `pwg.txt` @ 39ba1f78493f (54,603,996 bytes): ~7 s end-to-end,
804,017 `<ls>`, 4,350 unique forms, 2,562 authority-unknown codes seeded to
`~/DataLake/Uprava/digests/pwg_fresh_eval_previous.json` and re-compared GREEN.
The weekly launchd registration (plist + runner + manifest/roles rows) lands
in Uprava as the second leg; install/load is gated on this tooling merging
here first (runner archives origin/main, so a pre-merge lane would fail
closed on the missing flags by design).

_Dr. Mārcis Gasūns_

## Acceptance — morning 15-12-2026 (night machinery + reconcile verification)

Night machinery verified by live probes and one fresh census snapshot:

- **kosha #794 MERGED overnight** (auto-merge 22:49): MG's human W1
  branded-complete tick is verbatim on origin; the shared tree reconciled
  (c6ab322ad, dirty 0, ahead 0; a 71h-old stale 0-byte index.lock removed
  per the H7980 predicate).
- **SanskritGrammar GREEN since 14-12 late evening**: reset to origin/main
  (34365ed1 = squash of #1282), dirty 0, ahead 0.
- **Systema-Sanscriticum reconciled 15-12 morning**: 12.2h stale lock
  removed per H7980; reset to origin/main (c284e6bf = squash of #4842);
  the 3 changelog-queue deletions restored from origin (35 files present).
- **Veche — deferred on contention by design**: the drain-always lanes
  (oxalpha/deepseek/glm) mint and push through the shared tree
  continuously (an H9011 push observed in flight during two probes);
  reconcile filed as GTD @DO for a drain-quiet window.
- **Census arc: 18 RED (14-12 20:01) → 15 RED (15-12 06:53), runner rc=0 —
  the first green exit** (109 green / 15 yellow / 15 red). Remaining REDs
  sit outside this sweep's arc: MWderivations (behind=22), claude-config
  (behind=38), Veche (drains), a relanding worktree, the 8-repo
  beaverbeard family (612–1333h dirty, access ruling pending), and 3
  metadoctest sandboxes without an origin default.
- **Dependabot HIGH identified and routed**: symfony/yaml unbounded
  recursion (single YAML doc crashes the process) on the Systema default
  branch, alert #46, no fix PR open — @DECIDE minted for MG with a
  recommended composer bump.
- **Fleet freeze stayed lifted**: drain-always lanes observed live and
  landing all morning (live process probes, not logs).

### Afternoon arc — 15-12 (follow-ups per «go» / «yes, go»)

- **Dependabot HIGH #46 CLOSED by merge**: MG «yes» → [Systema
  #4843](https://github.com/gasyoun/Systema-Sanscriticum/pull/4843) merged
  (symfony/yaml v7.4.24→v7.4.26, composer.lock-only, audit clean). Both red
  checks proven base debt: the changelog-gate complaint self-repaired
  (v1.90.69 tag landed; lint SUCCESS on main), and the 14 CI test errors
  traced to e67ffb10 (Livewire sweep fix carried by #4842) referencing
  `App\Support\RecallContext` without committing the class — a broken CI
  window [22:04 14-12 → 12:02 15-12], closed by 7c8378de inside #4847.
  **Recurring pattern**: 7c8378de's message says «вернуть НЕДОСТАЮЩИЙ
  RecallContext» — the class was lost once before; sweep-detected Livewire
  fixes must carry their classes.
- **Veche reconciled by automation**: a 20-min shell-action automation with
  the twin-proof protocol caught a drain-quiet window, ff'd main to origin
  tip, preserved hub state in stashes («restore only by owners»); GTD ZJZ
  resolved with evidence, automation deleted after success.
- **csl-standards reconciled**: stale lane branch `ai-state-h6447-51527`
  pushed to origin (unique H6447 commit preserved), .ai_state stashed,
  main ff (707ece1).
- **Uprava 2473-file residue**: the corrupt 07:18 fleet-wide rewrite sweep
  (mangled provenance strings; '[main,master]'→'[main,main]' workflows) sat
  uncommitted in the hub tree; the MSI-lane recovery pass discarded it;
  origin verified clean (AGENTS.md / H009 / workflows untouched — corruption
  never landed).
- **Census at day close**: 18 RED (14-12 first run) → ~11 projected; the
  remainder is the 8 beaverbeard repos (access ruling pending), 3 no-origin
  scratch sandboxes, and Uprava-relanding-49555 (ZEW, OxAlpha).


### Evening arc — 15-12 (interactive rulings)

- **Three interactive verdicts (MG)**: beaverbeard push GRANTED; Veche healer
  re-armed; session wrap after.
- **beaverbeard**: the grant is not yet live (SSH push probe denied to gasyoun
  18:2x; no collaborator invites on the account; no local beaverbeard creds) —
  the invite from the beaverbeard account is MG's credentials step. All 8 fresh
  SKILL.md patches (`opencode/autoinvoke: "false"`, frontmatter-only, upstream
  formatting untouched) were rebuilt against current origin tips and armed with
  a one-shot landing script (`~/DataLake/PWG/beaverbeard_landing/land.sh`:
  invite-accept → push-probe → PR → squash-merge → stash stale edit by-owner →
  ff tree; aborts cleanly while denied). GTD `ZJB` resolved with the ruling;
  agent `@DO ZL9` carries the landing (~15 min after the invite).
- **Veche treadmill quantified**: drains push ~30 commits/h against the RED
  threshold (behind > 20) — one-off heals decay in under an hour; behind was 51
  by 18:2x. `veche-quiet-reconcile-v3` re-armed (20-min quiet-window + H7980
  lock predicate + twin-proof reset, first fire 18:47, expires 22:00).
- **claude-config re-RED**: the corrupt 07:18 fleet-sweep residue confirmed by
  workflow fingerprint (7 `[main, main]` hits); a lane went live mid-pass
  (procs 0→2, the H5711-drain resume) — left untouched, residue stays for its
  owner.
- **Stray `./origin/main/` in Uprava**: GONE (removed by another actor) —
  `git log origin/main` pathspec healed; the moot @DECIDE narrative closed.
- **Census**: 14 RED at 17:57 (8 beaverbeard + Veche + claude-config +
  Uprava-relanding-49555 + 3 scratch sandboxes); projection after the invite +
  landing ≈ 5.

_Dr. Mārcis Gasūns_
