#!/usr/bin/env python3
"""Spot-check the csl-guides PWG legend against the pref editions in this repo.

The machine legend `pwg_legend.json` is emitted by csl-guides from the PWG
front-matter Markdown (`pwgpref*.md`). Each legend row records the key, the
expansion and the source line (`pwgprefNN.md:<line>`). This script re-checks
that join here, in the repo that owns the source text:

  - the recorded file exists;
  - the key (or a documented normalization variant of it) occurs in that file;
  - whether it occurs at the recorded line.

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


def locate(lines, key):
    """First 1-based line containing the key or a variant, else None."""
    for variant in key_variants(key):
        for i, line in enumerate(lines):
            if variant in line:
                return i + 1
    return None


def classify(row, prefdir, cache):
    src = first_source(row)
    fname, _, lnum = src.partition(':')
    lines = cache.setdefault(fname, read_pref(os.path.join(prefdir, fname)))
    if lines is None:
        return 'MISSING_FILE', src, None
    hit = locate(lines, row['key'])
    if hit is None:
        return 'MISSING_KEY', src, None
    recorded = int(lnum) if lnum.isdigit() else None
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
    for row, status, src, hit in results:
        if status in ('DRIFT', 'VARIANT') and hit is not None:
            recorded = int(src.partition(':')[2]) if src.partition(':')[2].isdigit() else 0
            deltas[hit - recorded] = deltas.get(hit - recorded, 0) + 1

    print(f'legend: {args.legend}')
    print(f'rows: {len(rows)}  ' + '  '.join(f'{k}={v}' for k, v in sorted(counts.items())))
    print('line deltas (actual - recorded): '
          + ', '.join(f'{d:+d} x{n}' for d, n in sorted(deltas.items(), key=lambda x: -x[1])[:6]))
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
