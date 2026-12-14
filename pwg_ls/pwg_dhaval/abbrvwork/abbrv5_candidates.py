#!/usr/bin/env python3
# coding=utf-8
"""Propose match candidates for unmatched <ls> abbreviations (W2 review aid).

Reads abbrvoutput/sortedcrefs.txt and pwgbib14_roman.txt, re-uses the matching
in abbrv4.py so already-matched rows are skipped, and writes one proposal per
line for each unmatched abbreviation:

  count  ref_roman  ref_as  method  proposal  bib_lineid

method: normalized-exact | prefix | contained | levenshtein-1 | levenshtein-2
Nothing is applied automatically: accepted rows are curated by hand into
abbrvaliases.tsv (exact/prefix) or become bibliography additions (W3).
"""
import codecs
import os

import abbrv4
import levenshtein

HERE = os.path.dirname(os.path.abspath(__file__))
BIB = os.path.join(HERE, '../../pwgbib/digitization/pwgbib14_roman.txt')
SORTED = os.path.join(HERE, 'abbrvoutput/sortedcrefs.txt')
OUT = os.path.join(HERE, 'abbrvoutput/candidates.tsv')

MAXLEV = 3  # distance ceiling passed to levenshtein1 (returns -1 above it)


def main():
    abbrv4.Bibrec.d.clear()
    with codecs.open(SORTED, 'r', 'utf-8') as f:
        crefs = [x.rstrip('\r\n').split('@') for x in f]
    bibrecs = abbrv4.init_bibrecs(BIB)
    recs = abbrv4.match(crefs, bibrecs)
    codes = sorted(abbrv4.Bibrec.d)
    normed = [(c, abbrv4.normalize_abbrv(c)) for c in codes]
    norm = {}
    for c, n in normed:
        norm.setdefault(n, c)
    # Indexes for the prefix/contained scans below (both emit only when
    # exactly one code matches, so bucket order cannot affect output):
    # prefix codes by their first 4 normalized chars (a match needs
    # len(n) >= 4 and cn.startswith(n)); contained codes by normalized
    # length (a match needs 4 <= len(cn) <= len(n)).
    pref_index = {}
    cont_index = {}
    for c, cn in normed:
        if len(cn) >= 4:
            pref_index.setdefault(cn[:4], []).append((c, cn))
            cont_index.setdefault(len(cn), []).append((c, cn))
    rows = []
    unmatched = 0
    for rec in recs:
        if rec.bibrec is not None:
            continue
        unmatched += 1
        ref = rec.a
        n = abbrv4.normalize_abbrv(ref)
        proposals = []
        if n in norm:
            proposals.append(('normalized-exact', norm[n]))
        pref = []
        if len(n) >= 4:
            pref = [c for c, cn in pref_index.get(n[:4], ())
                    if cn.startswith(n)]
        if len(pref) == 1:
            proposals.append(('prefix', pref[0]))
        cont = [c for ln in range(4, len(n) + 1)
                for c, cn in cont_index.get(ln, ()) if cn in n]
        if len(cont) == 1:
            proposals.append(('contained', cont[0]))
        best = []
        for c, cn in normed:
            if abs(len(cn) - len(n)) > 1:
                continue
            d = levenshtein.levenshtein1(n, cn, MAXLEV)
            if d != -1:
                best.append((d, c))
        for d, c in sorted(best)[:2]:
            proposals.append(('levenshtein-%d' % d, c))
        for method, prop in proposals:
            rows.append((int(rec.c), ref, rec.b, method, prop,
                         abbrv4.Bibrec.d[prop].lineid))
    with codecs.open(OUT, 'w', 'utf-8') as f:
        f.write('# count\tref_roman\tref_as\tmethod\tproposal\tbib_lineid\n')
        for r in rows:
            f.write('\t'.join(str(x) for x in r) + '\n')
    print(len(rows), 'proposals for', unmatched, 'unmatched refs ->', OUT)


if __name__ == '__main__':
    main()
