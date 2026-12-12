"""Apply the reviewed curation overlay to the generated pwgbib14_roman.txt.

The 2017 pipeline proofread and curated the concatenated bibliography by hand,
so the cp1252 originals alone cannot reproduce the committed file.  Rather than
losing that work or laundering it into the originals, the hand changes are kept
as an overlay applied after concat_roman.py.

Overlay format, one row per curated line:

    <generated line>\t<curated line>

Rows are keyed by the generated text, not by line id: the `v.nnn` ids are
sequence numbers and renumber whenever an entry is inserted in a volume.
Matching is exact and every row must apply exactly once, so an overlay row
that stops matching (because its source line changed) fails the run instead of
silently curating the wrong line.

Usage:
    python3 apply_curation.py <generated> <curation.tsv> <output>
    python3 apply_curation.py --derive <generated> <committed> <curation.tsv>

--derive rebuilds the overlay from the committed file; it refuses when the two
inputs do not have the same line count.
"""

import sys


def read_lines(path):
    with open(path, encoding="utf-8") as f:
        return [x.rstrip("\n") for x in f]


def read_curation(path):
    rows = {}
    with open(path, encoding="utf-8") as f:
        for lineno, line in enumerate(f, 1):
            line = line.rstrip("\n")
            if not line or line.startswith("#"):
                continue
            parts = line.split("\t")
            if len(parts) != 2:
                raise SystemExit("curation line %d: expected 2 tab fields, got %d" % (lineno, len(parts)))
            if parts[0] in rows:
                raise SystemExit("curation line %d: duplicate source line" % lineno)
            rows[parts[0]] = parts[1]
    return rows


def apply(generated, curation_path, output):
    rows = read_curation(curation_path)
    out = []
    used = {}
    for n, line in enumerate(read_lines(generated), 1):
        if line in rows:
            used[line] = n
            out.append(rows[line])
        else:
            out.append(line)
    unused = sorted(set(rows) - set(used))
    if unused:
        for line in unused:
            print("UNUSED overlay row: %s" % line[:120])
        raise SystemExit("%d overlay rows no longer match their source line" % len(unused))
    with open(output, "w", encoding="utf-8") as f:
        for line in out:
            f.write(line + "\n")
    print("%d lines written to %s (%d curated)" % (len(out), output, len(used)))


def derive(generated, committed, curation_path):
    gen = read_lines(generated)
    com = read_lines(committed)
    if len(gen) != len(com):
        raise SystemExit("line count differs: generated %d, committed %d" % (len(gen), len(com)))
    rows = []
    for g, c in zip(gen, com):
        if g != c:
            rows.append((g, c))
    seen = set()
    for g, _ in rows:
        if g in seen:
            raise SystemExit("source line is not unique, cannot key the overlay: %s" % g[:120])
        seen.add(g)
    with open(curation_path, "w", encoding="utf-8") as f:
        f.write("# pwgbib14_roman.txt curation overlay: <generated line>\\t<curated line>\n")
        f.write("# derived from the committed file vs the regenerated chain; review every row.\n")
        for g, c in rows:
            f.write("%s\t%s\n" % (g, c))
    print("%d curated lines written to %s" % (len(rows), curation_path))


if __name__ == "__main__":
    argv = sys.argv[1:]
    if argv and argv[0] == "--derive":
        derive(argv[1], argv[2], argv[3])
    else:
        apply(argv[0], argv[1], argv[2])
