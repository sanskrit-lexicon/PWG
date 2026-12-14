#!/usr/bin/env python3
# coding=utf-8
"""Reconcile the two PWG bibliography inventories (W3).

Inventories:
  pwgbib14_roman.txt (this repo)   2017 transcription of the printed
                                  abbreviation lists; consumed by abbrv4.py.
  pwgbib_input.txt   (csl-pywork)  living authority / tooltip registry with
                                  [Cologne Addition] rows.

Writes abbrvoutput/authority_crosswalk.tsv:
  code  pwgbib14_lineid  authority_id  authority_expansion  key_kind

key_kind is `exact` when the codes are identical and `normalized` when they
join only after abbrv4.normalize_abbrv (ambiguous normalized keys are skipped).
Prints summary counts, including how many unmatched <ls> instances from
abbrvoutput/matchcrefs.txt each inventory covers. Nothing is merged
automatically: the authority is a display registry, the pwgbib file is print
transcription, and the two provenances stay distinct.
"""
import argparse
import codecs
import os
import re
import sys

import abbrv4

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_PWGBIB = os.path.join(HERE, '../../pwgbib/digitization/pwgbib14_roman.txt')
# 14-12-2026 (bughunt N5): PWG_AUTHORITY (env) overrides the machine-specific
# fallback below, which stays only as the last resort for the box the script
# was written on. On any other clone, export PWG_AUTHORITY (or pass
# --authority) pointing at your csl-pywork pwgbib_input.txt; a missing file
# still exits 1 with a clean message.
DEFAULT_AUTHORITY = os.environ.get(
    'PWG_AUTHORITY',
    '/Users/mac/Documents/GitHub/csl-pywork/v02/distinctfiles/pwg/'
    'pywork/pwgauth/pwgbib_input.txt'
)
DEFAULT_MATCHREFS = os.path.join(HERE, 'abbrvoutput/matchcrefs.txt')
OUT = os.path.join(HERE, 'abbrvoutput/authority_crosswalk.tsv')


def read_pwgbib14(path):
    rows = {}
    with codecs.open(path, 'r', 'utf-8') as f:
        for line in f:
            m = re.match(r'^(\S+) <HI code="(.*?)">(.*)$', line.rstrip('\r\n'))
            if m and m.group(2) != 'None':
                rows[m.group(2)] = (m.group(1), m.group(3))
    return rows


def read_authority(path):
    rows = {}
    with codecs.open(path, 'r', 'utf-8') as f:
        for line in f:
            fields = line.rstrip('\r\n').split('\t')
            if len(fields) >= 4:
                rows[fields[1].strip()] = (fields[0], fields[3].strip())
    return rows


def read_unmatched(path):
    out = []
    with codecs.open(path, 'r', 'utf-8') as f:
        # 14-12-2026 (bughunt N6): a short @-row dies with file+line
        # context, not as a bare unpack ValueError.
        for ln, line in enumerate(f, 1):
            fields = line.rstrip('\r\n').split('@')
            if len(fields) < 3:
                print('%s line %d: expected >= 3 @-fields, got %d: %r'
                      % (path, ln, len(fields), line.rstrip('\r\n')))
                sys.exit(1)
            count, kind, ref = fields[:3]
            if kind == 'No Match':
                out.append((int(count), ref))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--pwgbib', default=DEFAULT_PWGBIB)
    ap.add_argument('--authority', default=DEFAULT_AUTHORITY)
    ap.add_argument('--matchrefs', default=DEFAULT_MATCHREFS)
    ap.add_argument('--out', default=OUT)
    args = ap.parse_args()
    if not os.path.exists(args.authority):
        print('authority file not found:', args.authority)
        return 1

    bib = read_pwgbib14(args.pwgbib)
    auth = read_authority(args.authority)

    norm_auth = {}
    collisions = set()
    for code in auth:
        key = abbrv4.normalize_abbrv(code)
        if key in norm_auth and norm_auth[key] != code:
            collisions.add(key)
        norm_auth.setdefault(key, code)
    for key in collisions:
        del norm_auth[key]

    rows = []
    for code in sorted(bib):
        lineid, text = bib[code]
        if code in auth:
            aid, exp = auth[code]
            rows.append((code, lineid, aid, exp, 'exact'))
        elif abbrv4.normalize_abbrv(code) in norm_auth:
            other = norm_auth[abbrv4.normalize_abbrv(code)]
            aid, exp = auth[other]
            rows.append((code, lineid, aid, exp, 'normalized'))
    for code in sorted(set(auth) - set(bib)):
        aid, exp = auth[code]
        rows.append((code, '', aid, exp, 'authority-only'))

    with codecs.open(args.out, 'w', 'utf-8') as f:
        f.write('# code\tpwgbib14_lineid\tauthority_id\tauthority_expansion\tkey_kind\n')
        for r in rows:
            f.write('\t'.join(r) + '\n')

    joined = [r for r in rows if r[4] != 'authority-only']
    real = [r for r in joined if '= ?' not in r[3]]
    print('pwgbib14 codes:', len(bib))
    print('authority codes:', len(auth))
    print('joined:', len(joined), '(exact %d, normalized %d)' % (
        sum(1 for r in joined if r[4] == 'exact'),
        sum(1 for r in joined if r[4] == 'normalized')))
    print('joined with a real expansion:', len(real))
    print('authority-only codes:', sum(1 for r in rows if r[4] == 'authority-only'))
    print('normalized-key collisions dropped:', len(collisions))

    if os.path.exists(args.matchrefs):
        unmatched = read_unmatched(args.matchrefs)
        total = sum(c for c, _ in unmatched)
        covered = sum(c for c, a in unmatched if a in auth)
        with_exp = sum(c for c, a in unmatched
                       if a in auth and '= ?' not in auth[a][1])
        print('unmatched instances:', total)
        print('  covered by authority code:', covered)
        print('  of those with a real expansion:', with_exp)
        print('  still uncovered:', total - covered)
    print('crosswalk ->', args.out)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
