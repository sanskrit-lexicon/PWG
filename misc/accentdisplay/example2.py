#!/usr/bin/env python3
"""example2 — the same spellings in two fonts, two mark orders.

Readme contract (misc/accentdisplay/readme.txt):

    example2: Longer list of spellings compared in two fonts:
      In adhishila font, use the order-preserving slp1_deva2.xml transcoding
      In siddhanta font, use the order-adjusting slp1_deva3.xml transcoding.
         When accent(s) precede M or H, the transcoding rules generate
         unicode code point sequence so that M or H code point precedes the
         accent(s) code points.

The two columns therefore differ in ONE variable: the order of the tone marks
relative to anusvara/visarga/candrabindu.  Both columns use the same accent
code points (0951 svarita, 0952 anudatta, a8eb udatta), so a glyph difference
between the columns is a rendering effect, not an encoding effect.

Self-check (runs on every invocation, exit code 1 on failure):
  * no accent code point may immediately precede a mark code point in deva3;
  * deva2 must violate that rule on at least one row, else the exhibit is
    vacuous and proves nothing;
  * deva2 and deva3 must be permutations of each other (no code point lost).

Usage:
    python3 example2.py example2.txt example2.html
    python3 example2.py --gen-rows ../../../csl-orig/v02/pwg/pwg.txt
"""
from __future__ import annotations

import argparse
import os
import re
import sys
import unicodedata

import transcoder

HERE = os.path.dirname(os.path.abspath(__file__))
transcoder.transcoder_set_dir(HERE)

# Devanagari post-vocalic marks and Vedic tone marks (see module docstring).
MARK_CP = {0x0900, 0x0901, 0x0902, 0x0903}
ACCENT_CP = {0x0951, 0x0952, 0x1CE0, 0xA8EB}

PAYLOAD_RE = re.compile(r"^\s*;\s*x\s*=\s*(.+?)\s*$")
BODY_RE = re.compile(r"\{#(.*?)#\}")
CENSUS_RE = re.compile(r"([\\/^]+)([MH~]+)")

STYLE = """<!DOCTYPE html>
<html>
<head>
<title>example2 — accent order in two fonts</title>
<meta charset="UTF-8">
<style>
@font-face {
 src: url(fonts/siddhanta.ttf); /* relative to this css file */
 font-family: siddhanta_deva;
}
.siddhanta {color: teal; font-family:siddhanta_deva; font-size: 22px}
@font-face {
 src: url(fonts/Adishila.ttf); /* relative to this css file */
 font-family: adhishila_deva;
}
.adhishila {color: blue; font-family:adhishila_deva; font-size: 22px}
.slp1 {font-family: monospace; color: #333}
.codepoint {font-size: 10px; font-family:Sans-Serif; color: #666}
.moved {background: #fff6d5}
table {border-collapse: collapse}
td, th {border-bottom: 1px solid #ddd; padding: 2px 6px; vertical-align: top}
</style>
</head>
<body>
<p><b>example2</b> — identical accent code points, two mark orders.
<span class="adhishila">adhishila / slp1_deva2 (order-preserving)</span>
against
<span class="siddhanta">siddhanta / slp1_deva3 (order-adjusting)</span>.
Rows tinted yellow are where the order actually differs; rows that stay white
prove deva3 does not touch cases it has no business touching.</p>
"""


def cps(s):
    return " ".join("%04X" % ord(ch) for ch in s)


def names(s):
    out = []
    for ch in s:
        try:
            out.append(unicodedata.name(ch))
        except ValueError:
            out.append("U+%04X" % ord(ch))
    return out


def order_violations(s):
    """Indices where an accent code point immediately precedes a mark."""
    return [i for i in range(len(s) - 1)
            if ord(s[i]) in ACCENT_CP and ord(s[i + 1]) in MARK_CP]


def transcode(slp1):
    d2 = transcoder.transcoder_processString(slp1, "slp1", "deva2")
    d3 = transcoder.transcoder_processString(slp1, "slp1", "deva3")
    return d2, d3


def read_rows(path):
    """`; x = <slp1>` rows; every other `;` comment and blank line is skipped."""
    rows = []
    with open(path, encoding="utf-8") as fh:
        for n, line in enumerate(fh, 1):
            line = line.rstrip("\r\n")
            if not line.strip() or (line.lstrip().startswith(";")
                                    and not PAYLOAD_RE.match(line)):
                continue
            m = PAYLOAD_RE.match(line)
            if not m:
                raise SystemExit("line %d is not a `; x = ...` row: %s" % (n, line))
            rows.append(m.group(1))
    return rows


def self_check(rows):
    """Return (failures, stats). Pure function so tests can call it."""
    failures = []
    moved = 0
    deva2_violating = 0
    for slp1 in rows:
        d2, d3 = transcode(slp1)
        v3 = order_violations(d3)
        if v3:
            failures.append("deva3 still has accent before mark in %r" % slp1)
        if order_violations(d2):
            deva2_violating += 1
        if sorted(d2) != sorted(d3):
            failures.append("deva3 is not a permutation of deva2 for %r" % slp1)
        if d2 != d3:
            moved += 1
    if deva2_violating == 0:
        failures.append("negative control failed: deva2 never puts an accent "
                        "before a mark, so the two columns cannot differ")
    return failures, {"rows": len(rows), "reordered": moved,
                      "deva2_violating": deva2_violating}


def convert_text(rows, out_path):
    lines = []
    for slp1 in rows:
        d2, d3 = transcode(slp1)
        lines.append(slp1)
        lines.append("  deva2 (adhishila, order-preserving): %s" % d2)
        lines.append("    %s" % cps(d2))
        lines.append("  deva3 (siddhanta,  order-adjusting): %s" % d3)
        lines.append("    %s" % cps(d3))
        lines.append("  marks moved: %s" % ("yes" if d2 != d3 else "no"))
        lines.append("")
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines))
    return len(rows)


def convert_html(rows, out_path):
    parts = [STYLE, "<table>",
             "<tr><th>slp1</th><th>adhishila / deva2</th>"
             "<th>siddhanta / deva3</th><th>deva3 code points</th></tr>"]
    for slp1 in rows:
        d2, d3 = transcode(slp1)
        cls = " class='moved'" if d2 != d3 else ""
        parts.append(
            "<tr%s><td class='slp1'>%s</td>"
            "<td class='adhishila'>%s</td><td class='siddhanta'>%s</td>"
            "<td class='codepoint'>%s<br/>%s</td></tr>"
            % (cls, slp1, d2, d3, cps(d3), "<br/>".join(names(d3)))
        )
    parts.append("</table>")
    parts.append("</body>\n</html>")
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(parts) + "\n")
    return len(rows)


def gen_rows(corpus, per_class=2, maxlen=28):
    """Rows for the committed example2.txt: shortest tokens per measured class."""
    by_class = {}
    order = []
    with open(corpus, encoding="utf-8") as fh:
        for line in fh:
            for body in BODY_RE.findall(line):
                for m in CENSUS_RE.finditer(body):
                    key = (m.group(1), m.group(2))
                    ls = body.rfind(" ", 0, m.start()) + 1
                    le = body.find(" ", m.end())
                    le = len(body) if le == -1 else le
                    tok = body[ls:le].strip(".,;:()[]")
                    if not tok or len(tok) > maxlen:
                        continue
                    if key not in by_class:
                        by_class[key] = []
                        order.append(key)
                    if tok not in by_class[key] and len(by_class[key]) < per_class:
                        by_class[key].append(tok)
    out = []
    for key in sorted(order, key=lambda k: (k[1], k[0])):
        run, mark = key
        out.append("; class %s%s  (%d rows kept, shortest first)"
                   % (run, mark, len(by_class[key])))
        out.extend("; x = %s" % tok for tok in by_class[key])
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description="example2 accent-order test-bench")
    ap.add_argument("infile", nargs="?")
    ap.add_argument("outfile", nargs="?")
    ap.add_argument("--gen-rows", metavar="PWGTXT",
                    help="print corpus-derived `; x = ` rows to stdout")
    args = ap.parse_args(argv)

    if args.gen_rows:
        print("\n".join(gen_rows(args.gen_rows)))
        return 0
    if not args.infile or not args.outfile:
        ap.error("infile and outfile are required")

    rows = read_rows(args.infile)
    failures, stats = self_check(rows)
    if args.outfile.endswith(".txt"):
        convert_text(rows, args.outfile)
    elif args.outfile.endswith(".html"):
        convert_html(rows, args.outfile)
    else:
        ap.error("outfile must end with .txt or .html")

    print("%d cases, %d reordered, %d deva2 rows violate the order rule"
          % (stats["rows"], stats["reordered"], stats["deva2_violating"]))
    if failures:
        for f in failures:
            print("FAIL: " + f)
        return 1
    print("invariant PASS: deva3 never puts a tone mark before a post-vocalic mark")
    return 0


if __name__ == "__main__":
    sys.exit(main())
