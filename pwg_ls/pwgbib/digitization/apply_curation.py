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

Engine renumbering (bughunt 14-12-2026 O1, MG: go): every line of the final
file carries a leading `v.nnn` sequence id derived from the volume's line
positions, so K insertion rows into a volume renumber ALL subsequent lines of
that volume. Instead of carrying one noisy 1:1 row per shifted line (the
re-derived overlay had ~200 of them after 15 insertions), apply() renumbers
passthrough lines in place: an insertion whose committed id equals the
anchor's committed id + 1 increments that volume's shift; every later
passthrough of the same volume is emitted with id+shift; 1:1 payloads keep
their committed text unchanged. Any id that does not fit this model (a payload
id, or a shifted id, out of step with the accumulated shift) fails the run
loudly — the overlay never silently renumbers beyond the model.

--derive rebuilds the overlay from the committed file.  Structure comes from
difflib run over ID-STRIPPED lines (O1b): the `v.nnn` ids renumber under
insertions, so diffing raw lines fragments one logical cascade into fake
replace+insert block pairs.  Each differing block is then re-aligned
content-first: committed lines match their id-stripped-equal generated
partners under the shift model and are suppressed (the engine renumbers
them); an unmatched committed line is an INSERTION (anchored on the last
consumed generated line) when its generated neighbour still has a partner
downstream in the block, otherwise it REPLACES that neighbour in place.  It
refuses (fail-closed, never silently) when the committed file LOSES lines
the chain generates (curation cannot drop generated lines — that divergence
belongs in the reviewed originals), when an insertion would sit before the
first generated line (no anchor exists), when a key/anchor is not unique in
the generated stream, or when a committed id is out of step with the shift
model.

Usage:
    python3 apply_curation.py <generated> <curation.tsv> <output>
    python3 apply_curation.py --derive <generated> <committed> <curation.tsv>
"""

import difflib
import sys

INSERT_MARK = "+"
import re

ID_RE = re.compile(r"^(\d+)\.(\d{3}) ")


def _parse_id(line):
    """Leading `v.nnn` id of a final-file line → (vol, seq) or (None, None)."""
    m = ID_RE.match(line)
    if not m:
        return None, None
    return m.group(1), int(m.group(2))


def _bump_shift(inserted_line, shifts):
    """One inserted ENTRY advances its volume's committed sequence by one."""
    vol, seq = _parse_id(inserted_line)
    if vol is not None and seq != 0:
        shifts[vol] = shifts.get(vol, 0) + 1


def _renumber(line, shift):
    """Emit the line with its leading id advanced by `shift`.

    Seq-0 rows (`v.000` page/volume-note markers) are shift-INVARIANT: the
    committed bibliography numbers them 0 regardless of inserted entries
    (probed 14-12: committed `[Page…]` rows carry v.000 throughout), so only
    entry rows (seq > 0) renumber.
    """
    if not shift:
        return line
    m = ID_RE.match(line)
    if not m or int(m.group(2)) == 0:
        return line
    return "%s.%03d %s" % (m.group(1), int(m.group(2)) + shift, line[m.end():])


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
    shifts = {}  # volume -> accumulated inserted-entry count at this position
    for n, line in enumerate(gen, 1):
        vol, seq = _parse_id(line)
        if line in rows:
            used[line] = n
            payload = rows[line]
            pvol, pseq = _parse_id(payload)
            if pvol is not None and vol is not None and seq != 0:
                if pvol != vol or pseq != seq + shifts.get(vol, 0):
                    raise SystemExit(
                        "overlay row for line %d carries committed id %s.%03d but the "
                        "shift model says %s.%03d (gen seq %d + shift %d) — the committed "
                        "numbering is out of step with the insertions; re-derive the overlay"
                        % (n, pvol, pseq, pvol, seq + shifts.get(vol, 0), seq, shifts.get(vol, 0)))
            out.append(payload)
        else:
            out.append(_renumber(line, shifts.get(vol, 0) if vol else 0))
        for ins in inserts.get(line, ()):
            ivol, iseq = _parse_id(ins)
            used_ins.setdefault(line, 0)
            used_ins[line] += 1
            if ivol is None or vol is None or ivol != vol:
                raise SystemExit(
                    "insertion anchored at line %d must carry the anchor volume's id "
                    "(got %r)" % (n, ins[:80]))
            expected = seq + shifts.get(ivol, 0) + 1
            if iseq != expected:
                raise SystemExit(
                    "insertion after line %d carries committed id %s.%03d but the shift "
                    "model says %s.%03d — re-derive the overlay" % (n, ivol, iseq, ivol, expected))
            shifts[ivol] = shifts.get(ivol, 0) + 1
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


def _strip_id(line):
    """Line with its leading `v.nnn` id removed (id-free content key)."""
    return ID_RE.sub("", line, count=1)


def _align_replace(gen, com, i1, i2, j1, j2, shifts, events):
    """Content-first alignment of one replace block (bughunt 14-12 O1b).

    Walk the committed block in order against the generated block:

    (a) a committed line whose id-stripped content equals an unused generated
        line's, same volume, id valid under the accumulated shift (or both
        seq 0) — MATCHED: suppressed, the engine renumbers it;
    (b) an unmatched committed line whose generated neighbour (next unused)
        still has an id-stripped partner later in the committed block —
        INSERTION of new content, anchored on the last consumed generated
        line (or the block's predecessor); the shift advances;
    (c) otherwise — REPLACEMENT of the generated neighbour in place, its id
        slot validated exactly as apply() will check it.

    Fail-closed: a generated line left unconsumed after the walk means the
    committed file lost content — refuse.
    """
    g_block = gen[i1:i2]
    c_block = com[j1:j2]
    stripped_g = [_strip_id(g) for g in g_block]
    stripped_c = [_strip_id(c) for c in c_block]
    gi = 0        # next unconsumed index in g_block
    anchor_i = -1  # gen index of last consumed line; -1 = block predecessor
    for j, c in enumerate(c_block):
        cvol, cseq = _parse_id(c)
        hit = None
        for k in range(gi, len(g_block)):
            gvol, gseq = _parse_id(g_block[k])
            if (gvol is not None and gvol == cvol
                    and stripped_g[k] == stripped_c[j]
                    and (cseq == gseq == 0 or cseq == gseq + shifts.get(gvol, 0))):
                hit = k
                break
        if hit is not None:
            gi = hit + 1
            anchor_i = hit
            continue
        if gi >= len(g_block) or stripped_g[gi] in stripped_c[j + 1:]:
            # insertion of new content
            if anchor_i < 0:
                if i1 == 0:
                    raise SystemExit(
                        "committed file starts with %r; the add-row overlay anchors "
                        "AFTER an existing generated line and cannot express a leading "
                        "insertion" % c[:120])
                anchor = gen[i1 - 1]
            else:
                anchor = g_block[anchor_i]
            events.append(("insert", anchor, c))
            _bump_shift(c, shifts)
            continue
        # replacement in place — validate the id slot as apply() will
        g = g_block[gi]
        gvol, gseq = _parse_id(g)
        if gvol is None or cvol is None or gvol != cvol:
            raise SystemExit(
                "committed line %r cannot replace generated line %r: volumes differ"
                % (c[:120], g[:120]))
        if cseq != 0 and cseq != gseq + shifts.get(gvol, 0):
            raise SystemExit(
                "committed id %s.%03d is out of step with the shift model "
                "(%s.%03d + %d) at the replacement of %r — re-derive the overlay"
                % (cvol, cseq, gvol, gseq, shifts.get(gvol, 0), g[:120]))
        events.append(("row", g, c))
        anchor_i = gi
        gi += 1
    if gi < len(g_block):
        raise SystemExit(
            "committed file LOSES %d generated line(s) inside a replace block "
            "starting %r; the overlay cannot drop generated lines — fix the "
            "chain or review the originals" % (len(g_block) - gi, g_block[gi][:120]))


def derive(generated, committed, curation_path):
    gen = read_lines(generated)
    com = read_lines(committed)
    # Structure from difflib over ID-STRIPPED lines (O1b): raw ids renumber
    # under insertions, so raw-line blocks fragment one logical cascade into
    # fake replace+insert pairs.  Events are carved content-first per block.
    gen_s = [_strip_id(x) for x in gen]
    com_s = [_strip_id(x) for x in com]
    sm = difflib.SequenceMatcher(None, gen_s, com_s, autojunk=False)
    shifts = {}  # volume -> accumulated insertions, mirrored from apply()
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
                _bump_shift(com[j], shifts)
            continue
        _align_replace(gen, com, i1, i2, j1, j2, shifts, events)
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
