#!/usr/bin/env python3
"""Spot-check the csl-guides PWG legend against the pref editions in this repo.

The machine legend `pwg_legend.json` is emitted by csl-guides from the PWG
front-matter Markdown (`pwgpref*.md`). Each legend row records the key, the
expansion and the source line (`pwgprefNN.md:<line>`). This script re-checks
that join here, in the repo that owns the source text:

  - the recorded file exists;
  - the key (or a documented normalization variant of it) occurs in that file;
  - whether it occurs at the recorded line.

The entry locus is the HEADWORD line (bold ``**KEY** = ...`` or plain
``KEY = ...`` at line start), kept in sync with reanchor_legend.py: a bare
substring mention inside another entry's expansion is not the locus
(first-substring-hit mis-anchored 7 keys at cross-reference lines until
14-12-2026). The summary also reports per-file drift and instrument-harm
metrics (headword hit vs naive substring hit) with denominators.

Deterministic: the sample is drawn with a fixed seed. Stdlib only.

Exit codes (`--check`): 0 = every row resolves to a file, 1 = a row points at
a missing file or its key cannot be found at all. Line drift is reported but
is not a failure: it means the legend was emitted from an older copy of the
pref file, not that the legend is wrong about a key.

Usage:
  python3 prefaces/spot_check_legend.py                 # summary + seeded sample
  python3 prefaces/spot_check_legend.py --check         # gate mode
  python3 prefaces/spot_check_legend.py --legend path/to/pwg_legend.json
"""
import argparse
import json
import os
import random
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
_LEGEND_REL = os.path.join('csl-guides', 'scripts', 'out', 'pwg_legend.json')
# worktrees live outside the GitHub/ estate root, so try the canonical clone too
_LEGEND_CANDIDATES = [
    os.environ.get('PWG_LEGEND'),
    os.path.join(HERE, '..', '..', _LEGEND_REL),
    os.path.expanduser(os.path.join('~', 'Documents', 'GitHub', _LEGEND_REL)),
]
DEFAULT_LEGEND = next((p for p in _LEGEND_CANDIDATES if p and os.path.exists(p)),
                     _LEGEND_CANDIDATES[1])


# Keep in sync with reanchor_legend.py (documented spelling variants).
DOCUMENTED_VARIANTS = {
    'Yaj. V.': ('Jaǵ. V.',),
}


def key_variants(key):
    """Yield the key and its documented normalization variants (in order)."""
    yield key
    bare = key.lstrip('\\')
    if bare != key:
        yield bare
    if ' oder ' in key:
        for part in key.split(' oder '):
            part = part.strip()
            if part:
                yield part
                yield part.lstrip('\\')
    # Documented transliteration variant (same table as reanchor_legend.py):
    # German «Jaǵ.» = Skt. «Yaj.» (J for y, ǵ for y before a/e/i).
    for variant in DOCUMENTED_VARIANTS.get(key, ()):
        yield variant


def first_source(row):
    return (row.get('sources') or '').split(',')[0].strip()


def read_pref(path):
    if not os.path.exists(path):
        return None
    with open(path, encoding='utf-8') as f:
        return f.read().splitlines()


def _headword_hit(lines, variant):
    """First line where `variant` is the entry headword, else None.

    Bold form ``**KEY** = ...`` (also ``**KEY ...`` when a qualifier
    follows inside the bold) or plain ``KEY = ...`` at line start.
    Starred entries print as ``**\\*KEY** = ...`` while their legend
    keys carry a leading backslash (``\\Mit.``) — both forms are tried.
    Keep in sync with reanchor_legend.py.
    """
    forms = [variant]
    if variant.startswith('\\'):
        forms.append(variant[1:])
    prefixes = []
    for form in forms:
        prefixes += ['**' + form + '**', '**' + form + ' ', form + ' =',
                     '**\\*' + form + '**', '**\\*' + form + ' ',
                     '\\*' + form + ' =']
    for i, line in enumerate(lines):
        if line.startswith(tuple(prefixes)):
            return i + 1
    return None


def locate_substring(lines, key):
    """Naive first-substring-hit line (pre-14-12-2026 instrument), else None."""
    for variant in key_variants(key):
        for i, line in enumerate(lines):
            if variant in line:
                return i + 1
    return None


def locate(lines, key):
    """Entry-locus line for the key or a variant, else None.

    Headword loci win over substring mentions in variant order; the
    substring scan is only a fallback. Keep in sync with
    reanchor_legend.py.
    """
    variants = list(key_variants(key))
    for variant in variants:
        hit = _headword_hit(lines, variant)
        if hit is not None:
            return hit
    for variant in variants:
        for i, line in enumerate(lines):
            if variant in line:
                return i + 1
    return None


def recorded_line(src):
    """Recorded 1-based line from a `pwgprefNN.md:<line>` source, else None.

    Multi-source rows join entries with `;` (e.g. `Ratnam.`:
    `pwgpref10.md:47;pwgpref16.md:53`) — the first entry's line is the
    recorded anchor for the first source file.
    """
    token = src.partition(':')[2].split(';')[0].split(',')[0].strip()
    return int(token) if token.isdigit() else None


def classify(row, prefdir, cache):
    src = first_source(row)
    fname, _, lnum = src.partition(':')
    lines = cache.setdefault(fname, read_pref(os.path.join(prefdir, fname)))
    if lines is None:
        return 'MISSING_FILE', src, None
    hit = locate(lines, row['key'])
    if hit is None:
        return 'MISSING_KEY', src, None
    recorded = recorded_line(src)
    if recorded == hit and row['key'] in lines[hit - 1]:
        return 'AT_LINE', src, hit
    if row['key'] in lines[hit - 1]:
        return 'DRIFT', src, hit
    return 'VARIANT', src, hit


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--legend', default=DEFAULT_LEGEND, help='pwg_legend.json path')
    ap.add_argument('--prefaces-dir', default=HERE, help='directory with pwgpref*.md')
    ap.add_argument('--seed', type=int, default=42, help='sample seed (deterministic)')
    ap.add_argument('--sample', type=int, default=12, help='sample size for the table')
    ap.add_argument('--check', action='store_true', help='exit 1 on MISSING_FILE/MISSING_KEY')
    args = ap.parse_args()

    with open(args.legend, encoding='utf-8') as f:
        legend = json.load(f)
    rows = legend['rows']
    cache = {}

    results = [(row, *classify(row, args.prefaces_dir, cache)) for row in rows]
    counts = {}
    for _, status, _, _ in results:
        counts[status] = counts.get(status, 0) + 1
    deltas = {}
    per_file_deltas = defaultdict(list)
    harm = []
    located = 0
    for row, status, src, hit in results:
        recorded = recorded_line(src)
        if status in ('DRIFT', 'VARIANT') and hit is not None and recorded is not None:
            deltas[hit - recorded] = deltas.get(hit - recorded, 0) + 1
            per_file_deltas[src.partition(':')[0]].append(hit - recorded)
        if hit is not None:
            located += 1
            fname = src.partition(':')[0]
            naive = locate_substring(cache[fname], row['key'])
            if naive is not None and naive != hit:
                harm.append((row['key'], src, naive, hit))
    texts = {fname: '\n'.join(lines) for fname, lines in cache.items()
             if lines is not None}
    expansion_hit = 0
    expansion_base = 0
    for row, _status, src, _hit in results:
        fname = src.partition(':')[0]
        if fname in texts:
            expansion_base += 1
            if (row.get('expansion') or '') in texts[fname]:
                expansion_hit += 1

    print(f'legend: {args.legend}')
    print(f'rows: {len(rows)}  ' + '  '.join(f'{k}={v}' for k, v in sorted(counts.items())))
    print('line deltas (actual - recorded): '
          + ', '.join(f'{d:+d} x{n}' for d, n in sorted(deltas.items(), key=lambda x: -x[1])[:6]))
    print('per-file drift (modal shift; at-modal / rows with a numeric delta):')
    for fname in sorted(per_file_deltas):
        file_deltas = per_file_deltas[fname]
        modal, modal_n = Counter(file_deltas).most_common(1)[0]
        print(f'  {fname}: modal={modal:+d} at-modal={modal_n}/{len(file_deltas)}')
    print(f'instrument harm (naive substring hit != headword locus): '
          f'{len(harm)}/{located} located rows')
    for key, src, naive, hit in harm[:10]:
        print(f'  {key} {src}: substring={naive} headword={hit}')
    print(f'expansion verbatim in recorded file: {expansion_hit}/{expansion_base} '
          f'rows with an existing source file')
    print(f'\nseeded sample (seed={args.seed}, n={args.sample}):')
    print('| key | source | status | actual line |')
    print('|---|---|---|---|')
    for row, status, src, hit in random.Random(args.seed).sample(results, min(args.sample, len(results))):
        print(f"| {row['key']} | {src} | {status} | {hit if hit is not None else '—'} |")

    bad = counts.get('MISSING_FILE', 0) + counts.get('MISSING_KEY', 0)
    if args.check and bad:
        print(f'\nFAIL: {bad} row(s) do not resolve', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
