"""Census of the printed abbreviation lists (prefaces OCR) vs pwgbib14_roman.txt.

W3 of docs/ROADMAP_abbreviations_2026-12-09.md: find abbreviation entries that
the printed volumes list but the bibliography transcription does not carry.

The two sides use different orthographies: the print OCR follows the 19th
century German transliteration (â, ç, ǵ, ń, j for y), pwgbib14_roman is the
AS-derived standard romanization.  Matching therefore compares a diacritic-free
skeleton in tiers:

  A  exact skeleton of the code or of the line head
  B  exact skeleton after dropping parenthetical qualifiers
  C  the print key is a unique prefix of a bibliography entry
  D  fuzzy proposal only (difflib ratio >= 0.85) - never a match

Only A-C count as matched.  D rows and unmatched rows are review material: a
missing bibliography row is added only after the printed scan confirms it.

Usage (from anywhere):
    python3 abbrv9_pref_census.py [--tsv out.tsv]
"""

import argparse
import collections
import difflib
import glob
import os
import re
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
BIB = os.path.join(ROOT, "pwg_ls", "pwgbib", "digitization", "pwgbib14_roman.txt")

# 19th c. German print orthography -> standard romanization.  Applied to the
# print side only: the bibliography is already standard.
PRINT_TRANS = str.maketrans({
    "â": "ā", "Â": "Ā", "î": "ī", "Î": "Ī", "û": "ū", "Û": "Ū",
    "ç": "ś", "Ç": "Ś", "ǵ": "j", "Ǵ": "J", "ń": "ṅ", "Ń": "ṅ",
    "ḱ": "k", "j": "y", "J": "Y",
})
# The same table without j -> y: old German j is ambiguous (Journal, Jaimini
# keep j; Yajurveda, Yogatattva do not).
PRINT_TRANS_NO_J = str.maketrans({
    "â": "ā", "Â": "Ā", "î": "ī", "Î": "Ī", "û": "ū", "Û": "Ū",
    "ç": "ś", "Ç": "Ś", "ǵ": "j", "Ǵ": "J", "ń": "ṅ", "Ń": "ṅ",
    "ḱ": "k",
})
# The 2017 bibliography transcription sometimes kept the print orthography.
BIB_FOLD = str.maketrans({
    "Ç": "Ś", "ç": "ś", "Â": "Ā", "â": "ā",
    "Î": "Ī", "î": "ī", "Û": "Ū", "û": "ū",
})


def skeleton(s, print_side=False, j_to_y=True):
    """Diacritic-free, case- and punctuation-insensitive comparison key."""
    s = s.strip().replace("\\*", "").lstrip("*")
    if print_side:
        s = s.translate(PRINT_TRANS if j_to_y else PRINT_TRANS_NO_J)
    else:
        s = s.translate(BIB_FOLD)
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = s.lower()
    return re.sub(r"[\s.,;:\-—–'’\"()\[\]]+", "", s)


def strip_qualifiers(s):
    return re.sub(r"\([^)]*\)", "", s).strip()


def read_print_keys():
    rows = []
    for path in sorted(glob.glob(os.path.join(ROOT, "prefaces", "pwgpref*.md"))):
        m = re.search(r"pwgpref(\d+)\.md$", path)
        if not m or not (7 <= int(m.group(1)) <= 19):
            continue
        rel = os.path.relpath(path, ROOT)
        with open(path, encoding="utf-8") as f:
            for lineno, line in enumerate(f, 1):
                m = re.match(r"^\*\*(.+?)\*\*\s*=\s*(.*)$", line.rstrip("\n"))
                if not m:
                    continue
                for alt in re.split(r"\*\*\s*oder\s*\*\*", m.group(1)):
                    rows.append((alt.strip().replace("\\*", ""), "%s:%d" % (rel, lineno)))
    return rows


def read_bib():
    rows = []
    with open(BIB, encoding="utf-8") as f:
        for lineno, line in enumerate(f, 1):
            m = re.search(r'<HI code="([^"]*)">(.*)$', line)
            if not m:
                continue
            code, rest = m.group(1), m.group(2)
            head = rest.split("=", 1)[0].strip()
            rows.append((code, head, lineno))
    return rows


def build_index(bib):
    """skeleton -> [(code, tier_source, lineno)] with qualifier-free aliases."""
    idx = collections.defaultdict(list)
    for code, head, lineno in bib:
        for text, kind in ((code, "code"), (head, "head")):
            idx[skeleton(text)].append((code, kind, lineno))
            bare = strip_qualifiers(text)
            if bare and bare != text:
                idx[skeleton(bare)].append((code, kind + "-bare", lineno))
            # "X. oder Y." entries serve both print keys
            for part in re.split(r"\s+oder\s+", text):
                if part != text:
                    idx[skeleton(part)].append((code, kind + "-alt", lineno))
    return idx


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--tsv", help="write the full census here")
    args = ap.parse_args(argv)

    print_keys = read_print_keys()
    bib = read_bib()
    idx = build_index(bib)
    all_keys = sorted(idx)

    rows = []
    for key, ref in print_keys:
        variants = []
        for j_to_y in (True, False):
            sk = skeleton(key, print_side=True, j_to_y=j_to_y)
            if sk and sk not in variants:
                variants.append(sk)
        sk = variants[0]
        match, tier = None, None
        for v in variants:
            if v in idx:
                match, tier = idx[v][0], "A"
                break
        if match is None:
            for v in variants:
                bare = skeleton(strip_qualifiers(key), print_side=True,
                                j_to_y=(v == skeleton(key, print_side=True)))
                if bare and bare in idx:
                    match, tier = idx[bare][0], "B"
                    break
        if match is None:
            pref = [k for k in all_keys if k.startswith(sk) and len(sk) >= 4]
            if len(pref) == 1 and len(idx[pref[0]]) == 1:
                match, tier = idx[pref[0]][0], "C"
        fuzzy = ""
        if match is None:
            close = difflib.get_close_matches(sk, all_keys, n=1, cutoff=0.85)
            if close:
                fuzzy = idx[close[0]][0][0]
        rows.append((key, ref, match[0] if match else "", tier or ("D" if fuzzy else ""), fuzzy))

    counts = collections.Counter(tier or "UNMATCHED" for _, _, _, tier, _ in rows)
    print("%d print keys; bibliography entries %d" % (len(rows), len(bib)))
    for tier in ("A", "B", "C", "D", "UNMATCHED"):
        print("  %-9s %4d" % (tier, counts.get(tier, 0)))

    if args.tsv:
        with open(args.tsv, "w", encoding="utf-8") as f:
            f.write("print_key\tpref_ref\ttier\tbib_code\tfuzzy_proposal\n")
            for key, ref, match, tier, fuzzy in rows:
                f.write("%s\t%s\t%s\t%s\t%s\n" % (key, ref, tier, match, fuzzy))
        print("census written to", args.tsv)

    review = [r for r in rows if r[3] in ("", "D")]
    if review:
        print("\nreview rows (%d):" % len(review))
        for key, ref, match, tier, fuzzy in review:
            print("  %-38s %-22s %s" % (key, ref, ("fuzzy: " + fuzzy) if fuzzy else "no candidate"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
