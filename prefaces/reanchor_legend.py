#!/usr/bin/env python3
"""Re-anchor the csl-guides pwg_legend.json keys to CURRENT preface lines (H6).

The legend's `sources` anchors were emitted 24-07-2026 and drifted (+2/+4 per
file) as the prefaces evolved; the 09-12-2026 census found 0/395 rows still at
their recorded line. This tool re-derives every anchor from the committed
preface pages — the same first-match semantics as spot_check_legend.py — and
writes the emit-ready map `prefaces/legend_anchors.json`:

    { "<key>": {"file": "pwgprefNN.md", "line": N, "match": "exact"|"variant"} }

Unresolvable keys (no file / no match) are listed under "unresolvable" with
their stale recorded source, never dropped silently. csl-guides' re-emit
consumes this map instead of re-searching.

Locate semantics (14-12-2026 correction): the entry locus is the HEADWORD
line — bold ``**KEY** = ...`` (pwgpref07-11, 16) or plain ``KEY = ...`` at
line start (pwgpref19). A bare substring mention inside another entry's
expansion is not the locus: first-substring-hit anchored 7 keys at
cross-reference lines (`Gild. Bibl.`, `H.`, `Lois.`, `N.`, `Trik.`,
`Z. d. d. m. G.`, `ÇKDr.`) before this correction. Substring-only hits
remain as a fallback, labelled match kind ``mention`` so consumers can
flag them instead of trusting them as entry loci.

`--check` rebuilds the map in memory and byte-compares it with the committed
file: ANY preface edit that moves a matched line trips the gate until the map
is re-anchored. No timestamps — pure content parity.

Usage:
  python3 prefaces/reanchor_legend.py            # (re)write legend_anchors.json
  python3 prefaces/reanchor_legend.py --check    # gate: 0 = committed map current
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'legend_anchors.json')
_LEGEND_REL = os.path.join('csl-guides', 'scripts', 'out', 'pwg_legend.json')
_LEGEND_CANDIDATES = [
    os.environ.get('PWG_LEGEND'),
    os.path.join(HERE, '..', '..', _LEGEND_REL),
    os.path.expanduser(os.path.join('~', 'Documents', 'GitHub', _LEGEND_REL)),
]
DEFAULT_LEGEND = next((p for p in _LEGEND_CANDIDATES if p and os.path.exists(p)),
                      _LEGEND_CANDIDATES[1])

# Documented spelling variants the exact key cannot reach by substring.
# German indological transliteration writes Skt. y as j (and ǵ for y before
# a/e/i): the preface prints «Jaǵ. V. = Jaǵurveda.» (pwgpref09.md:15), while
# the legend key is the body form «Yaj. V.» whose recorded expansion is
# already «Jaǵurveda.»; the authority file agrees (YAJ. V. = YAJURVEDA,
# pwgbib_input.txt 1.140). Same entry, two transliteration conventions.
DOCUMENTED_VARIANTS = {
    'Yaj. V.': ('Jaǵ. V.',),
}


def key_variants(key):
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
    for variant in DOCUMENTED_VARIANTS.get(key, ()):
        yield variant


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


def locate(lines, key):
    """(1-based line, match kind) for the key or a variant, else (None, None).

    Headword loci win over substring mentions in variant order (see the
    module docstring); the substring fallback is labelled ``mention``.
    """
    variants = list(key_variants(key))
    for vi, variant in enumerate(variants):
        hit = _headword_hit(lines, variant)
        if hit is not None:
            return hit, ('exact' if vi == 0 else 'variant')
    for variant in variants:
        for i, line in enumerate(lines):
            if variant in line:
                return i + 1, 'mention'
    return None, None


def derive(legend_path, prefdir=HERE):
    with open(legend_path, encoding='utf-8') as f:
        legend = json.load(f)
    rows = legend['rows']
    cache = {}
    anchors = {}
    unresolvable = []
    for row in rows:
        src = (row.get('sources') or '').split(',')[0].strip()
        fname = src.partition(':')[0]
        lines = cache.setdefault(fname, read_pref(os.path.join(prefdir, fname)))
        if lines is None:
            unresolvable.append({'key': row['key'], 'reason': 'missing_file', 'recorded': src})
            continue
        hit, kind = locate(lines, row['key'])
        if hit is None:
            unresolvable.append({'key': row['key'], 'reason': 'missing_key', 'recorded': src})
            continue
        anchors[row['key']] = {'file': fname, 'line': hit, 'match': kind}
    return {
        'legend': 'csl-guides/scripts/out/pwg_legend.json',
        'keys_total': len(rows),
        'anchored': len(anchors),
        'unresolvable': unresolvable,
        'anchors': anchors,
    }


def io_open(path):
    if not os.path.exists(path):
        return None
    with open(path, encoding='utf-8') as f:
        return f.read()


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--legend', default=DEFAULT_LEGEND)
    ap.add_argument('--check', action='store_true')
    args = ap.parse_args()

    if args.check and not os.path.exists(args.legend):
        # legend input unavailable (e.g. CI has no sibling csl-guides
        # checkout): the gate is UNEVALUABLE here, not drifted — skip
        # loudly; the full enforcement runs wherever the legend lives.
        print('GATE SKIP: legend not found (%s) — cannot evaluate' % args.legend)
        return

    new = derive(args.legend)
    new_json = json.dumps(new, ensure_ascii=False, indent=2, sort_keys=True) + '\n'
    if args.check:
        committed = io_open(OUT)
        if committed is None:
            print('GATE FAIL: %s missing — run the tool without --check to anchor' % OUT)
            sys.exit(1)
        if committed != new_json:
            print('GATE FAIL: committed legend_anchors.json is stale vs current '
                  'prefaces/legend — re-run without --check to re-anchor')
            sys.exit(1)
        print('GATE OK: %d/%d keys anchored, %d unresolvable — map current'
              % (new['anchored'], new['keys_total'], len(new['unresolvable'])))
        return
    with open(OUT, 'w', encoding='utf-8', newline='') as f:
        f.write(new_json)
    print('anchored %d/%d keys; %d unresolvable -> %s'
          % (new['anchored'], new['keys_total'], len(new['unresolvable']),
             os.path.relpath(OUT, os.path.dirname(HERE))))
    for u in new['unresolvable']:
        print('  unresolvable: %s (%s, recorded %s)' % (u['key'], u['reason'], u['recorded']))


if __name__ == '__main__':
    main()
