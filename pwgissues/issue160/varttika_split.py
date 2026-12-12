#!/usr/bin/env python3
# coding=utf-8
"""Split Vārttika references out of composite <ls> tags (W4, issue160).

In v1e a Vārttika citation is nested inside the Pāṇini tag::

    <ls>P. 7,4,60, <is n="Vārttika">Vārtt.</is> 1</ls>

The house form is one tag per source (precedent in the same text:
``<ls>P. 6,1,79</ls>, <ls>Vārtt. 2</ls>``)::

    <ls>P. 7,4,60</ls>, <ls>Vārtt. 1</ls>

This script censuses every such site, classifies it, and writes an
``updateByLine.py`` change file for the mechanically safe shapes.  Nothing is
edited in place; applying the change file to a pristine base is the caller's
step.

Usage::

    python3 split_varttika.py --pwg-text path/to/pwg.txt [--census out.txt]
                              [--change change_varttika_1.txt]

Shapes handled mechanically: exactly one ``<is n="Vārttika">Vārtt.</is>`` per
``<ls>``, a prefix that is plain text, and a suffix that is empty or a bare
number sequence (``1``, ``2. 3``, ``3.``).
Everything else is reported as a named irreducible and left untouched.
"""

import argparse
import collections
import re
import sys

IS = '<is n="Vārttika">Vārtt.</is>'
LS_RE = re.compile(r"<ls([^>]*)>(.*?)</ls>")
NUM_RE = re.compile(r"[0-9]+(?:\. [0-9]+)*\.?")


def classify(attrs, body):
    """Return (shape, reason) where reason is None for a safe split."""
    if body.count("<is") > 1:
        return "multi-is", "more than one <is> in the tag"
    pre, post = body.split(IS, 1)
    pre = pre.rstrip()
    post = post.strip()
    if "<" in pre or ">" in pre:
        return "pre-markup", "markup before the Vārttika reference"
    if post and not NUM_RE.fullmatch(post):
        if pre:
            return "post-other", "text after the Vārttika number: %r" % post
        return "unwrap", None  # bare Vārttika with a cross-reference
    if pre:
        return "split", None
    return "unwrap", None


def split_tag(attrs, body):
    pre, post = body.split(IS, 1)
    pre = pre.rstrip(" ,")
    post = post.strip()
    vartt_tail = (" " + post) if post else ""
    if not pre:
        return "<ls%s>Vārtt.%s</ls>" % (attrs, vartt_tail)
    return "<ls%s>%s</ls>, <ls>Vārtt.%s</ls>" % (attrs, pre, vartt_tail)


def process_line(line):
    """Return (new_line, [(shape, reason, matched_text)])."""
    sites = []
    out = []
    pos = 0
    for m in LS_RE.finditer(line):
        attrs, body = m.group(1), m.group(2)
        if IS not in body:
            continue
        shape, reason = classify(attrs, body)
        sites.append((shape, reason, m.group(0)))
        if reason is None:
            out.append((m.start(), m.end(), split_tag(attrs, body)))
    if not out:
        return line, sites
    new = []
    last = 0
    for start, end, repl in out:
        new.append(line[last:start])
        new.append(repl)
        last = end
    new.append(line[last:])
    return "".join(new), sites


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--pwg-text", required=True)
    ap.add_argument("--census")
    ap.add_argument("--change")
    args = ap.parse_args(argv)

    shapes = collections.Counter()
    manual = []
    change_lines = []
    nchanged = 0
    nsplit = 0
    with open(args.pwg_text, encoding="utf-8", errors="replace") as f:
        for lineno, line in enumerate(f, 1):
            line = line.rstrip("\n")
            if IS not in line:
                continue
            if line.count("<ls") != line.count("</ls>"):
                shapes["multi-line-ls"] += 1
                manual.append((lineno, "multi-line-ls", "unbalanced <ls> on the line"))
                continue
            new, sites = process_line(line)
            for shape, reason, matched in sites:
                shapes[shape] += 1
                if reason is not None:
                    manual.append((lineno, shape, "%s | %s" % (reason, matched[:120])))
            if new != line:
                nchanged += 1
                nsplit += sum(1 for s, r, _ in sites if r is None)
                change_lines.append("; line %d" % lineno)
                change_lines.append("%d old %s" % (lineno, line))
                change_lines.append(";")
                change_lines.append("%d new %s" % (lineno, new))
                change_lines.append(";" + "-" * 51)

    safe = sum(n for s, n in shapes.items() if s in ("split", "unwrap"))
    print("%d Vārttika <ls> sites: %d safe, %d manual"
          % (sum(shapes.values()), safe, sum(shapes.values()) - safe))
    for shape, n in shapes.most_common():
        print("  %-14s %5d" % (shape, n))

    if args.census:
        with open(args.census, "w", encoding="utf-8") as f:
            f.write("# Vārttika <ls> census\ntotal\t%d\nsafe\t%d\n" % (sum(shapes.values()), safe))
            for shape, n in shapes.most_common():
                f.write("%s\t%d\n" % (shape, n))
            f.write("\n# named irreducibles\n")
            for lineno, shape, text in manual:
                f.write("%d\t%s\t%s\n" % (lineno, shape, text))
        print("census written to", args.census)

    if args.change:
        with open(args.change, "w", encoding="utf-8") as f:
            f.write("\n".join(change_lines) + ("\n" if change_lines else ""))
        print("%d lines changed (%d sites) -> %s" % (nchanged, nsplit, args.change))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
