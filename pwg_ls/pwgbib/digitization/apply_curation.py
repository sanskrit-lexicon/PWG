"""Apply the reviewed curation overlay to the generated pwgbib14_roman.txt.

The 2017 pipeline proofread and curated the concatenated bibliography by hand,
so the cp1252 originals alone cannot reproduce the committed file.  Rather than
losing that work or laundering it into the originals, the hand changes are kept
as an overlay applied after concat_roman.py.

Overlay format
--------------

One row per curated line, tab-separated, keyed by GENERATED text (the `v.nnn`
ids are sequence numbers and renumber whenever an entry is inserted in a
volume, so they must never be keys):

    <generated line>\t<curated line>

    a 1:1 replacement: the generated line is emitted as the curated line.

    <generated anchor>\t+<curated line>

    an INSERTION (bughunt 14-12-2026 S1, MG ruled the add-row shape in chat):
    the curated line does not exist in the generated stream at all (W3 added
    works to the hand-curated volume files); it is emitted immediately AFTER
    the unique generated line named in the first field. Several `+` rows may
    share one anchor and apply in overlay file order. Matching is exact and
    every row must apply exactly once, so an overlay row that stops matching
    (because its source line changed) fails the run instead of silently
    curating the wrong line.

--derive rebuilds the overlay from the committed file; it aligns the generated
and committed line sequences (difflib), turns differing line pairs into 1:1
rows and committed-only lines into `+` insertion rows anchored on the last
matching generated line before them. It refuses (fail-closed, never silently)
when the committed file LOSES lines the chain generates (curation cannot drop
generated lines — that divergence belongs in the reviewed originals), when an
insertion would sit before the first generated line (no anchor exists), or
when a key/anchor is not unique in the generated stream.

Usage:
    python3 apply_curation.py <generated> <curation.tsv> <output>
    python3 apply_curation.py --derive <generated> <committed> <curation.tsv>
"""

import difflib
import sys

INSERT_MARK = "+"


def read_lines(path):
    with open(path, encoding="utf-8") as f:
        return [x.rstrip("\n") for x in f]


def read_curation(path):
    """Parse the overlay into (replacements, insertions).

    replacements: {generated line: curated line} — 1:1, unique keys.
    insertions:   {anchor: [curated lines]} — ordered, repeatable anchors.
    """
    rows = {}
    inserts = {}
    with open(path, encoding="utf-8") as f:
        for lineno, line in enumerate(f, 1):
            line = line.rstrip("\n")
            if not line or line.startswith("#"):
                continue
            parts = line.split("\t")
            if len(parts) != 2:
                raise SystemExit("curation line %d: expected 2 tab fields, got %d" % (lineno, len(parts)))
            key, payload = parts
            if payload.startswith(INSERT_MARK):
                inserts.setdefault(key, []).append(payload[len(INSERT_MARK):])
            else:
                if key in rows:
                    raise SystemExit("curation line %d: duplicate source line" % lineno)
                rows[key] = payload
    return rows, inserts


def apply(generated, curation_path, output):
    rows, inserts = read_curation(curation_path)
    gen = read_lines(generated)
    out = []
    used = {}
    used_ins = {}
    for n, line in enumerate(gen, 1):
        if line in rows:
            used[line] = n
            out.append(rows[line])
        else:
            out.append(line)
        for ins in inserts.get(line, ()):
            used_ins.setdefault(line, 0)
            used_ins[line] += 1
            out.append(ins)
    unused = sorted(set(rows) - set(used))
    if unused:
        for line in unused:
            print("UNUSED overlay row: %s" % line[:120])
        raise SystemExit("%d overlay rows no longer match their source line" % len(unused))
    missing = sorted(set(inserts) - set(used_ins))
    if missing:
        for line in missing:
            print("UNUSED insertion anchor: %s" % line[:120])
        raise SystemExit("%d insertion anchors no longer match their source line" % len(missing))
    with open(output, "w", encoding="utf-8") as f:
        for line in out:
            f.write(line + "\n")
    n_ins = sum(len(v) for v in inserts.values())
    print("%d lines written to %s (%d curated, %d inserted)" % (len(out), output, len(used), n_ins))


def _check_unique(gen, keys, what):
    seen = {}
    for line in gen:
        if line in keys:
            seen[line] = seen.get(line, 0) + 1
    dup = sorted(k for k, n in seen.items() if n > 1)
    if dup:
        raise SystemExit("%s line is not unique, cannot key the overlay: %s" % (what, dup[0][:120]))


def derive(generated, committed, curation_path):
    gen = read_lines(generated)
    com = read_lines(committed)
    sm = difflib.SequenceMatcher(None, gen, com, autojunk=False)
    events = []  # (kind, key, payload) in committed order
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        if tag == "delete":
            raise SystemExit(
                "committed file LOSES %d generated line(s) starting %r; "
                "the overlay cannot drop generated lines — fix the chain or review the originals"
                % (i2 - i1, gen[i1][:120]))
        if tag == "insert":
            if i1 == 0:
                raise SystemExit(
                    "committed file starts with %d line(s) the chain does not generate; "
                    "the add-row overlay anchors AFTER an existing generated line and "
                    "cannot express a leading insertion" % (j2 - j1))
            anchor = gen[i1 - 1]
            for j in range(j1, j2):
                events.append(("insert", anchor, com[j]))
            continue
        # replace: pair the overlap per line; committed leftovers are
        # insertions after the last paired generated line.
        pair = min(i2 - i1, j2 - j1)
        for k in range(pair):
            g, c = gen[i1 + k], com[j1 + k]
            if g != c:
                events.append(("row", g, c))
        if j2 - j1 > pair:
            anchor = gen[i1 + pair - 1]
            for j in range(j1 + pair, j2):
                events.append(("insert", anchor, com[j]))
    keys = {k for kind, k, _ in events if kind == "row"}
    anchors = {k for kind, k, _ in events if kind == "insert"}
    _check_unique(gen, keys, "source")
    _check_unique(gen, anchors, "anchor")
    with open(curation_path, "w", encoding="utf-8") as f:
        f.write("# pwgbib14_roman.txt curation overlay: <generated line>\\t<curated line>\n")
        f.write("# rows whose payload starts with '+' INSERT after the anchor line\n")
        f.write("# derived from the committed file vs the regenerated chain; review every row.\n")
        for kind, k, payload in events:
            if kind == "insert":
                f.write("%s\t%s%s\n" % (k, INSERT_MARK, payload))
            else:
                f.write("%s\t%s\n" % (k, payload))
    n_ins = sum(1 for kind, _, _ in events if kind == "insert")
    print("%d curated lines written to %s (%d 1:1, %d insertions)" % (len(events), curation_path, len(events) - n_ins, n_ins))


if __name__ == "__main__":
    argv = sys.argv[1:]
    if argv and argv[0] == "--derive":
        derive(argv[1], argv[2], argv[3])
    else:
        apply(argv[0], argv[1], argv[2])
