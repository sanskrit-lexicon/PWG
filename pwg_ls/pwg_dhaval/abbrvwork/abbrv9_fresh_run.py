#!/usr/bin/env python3
# coding=utf-8
"""Fresh abbreviation-chain run over the CURRENT v1e text (W2/W4 measurement).

The committed abbrvoutput/ snapshot is a 2016-17 scrape of the old AS-script
pwg.xml. This runner replays the same chain - abbrv0 scrape, abbrv1
segregation, abbrv3 clean+count, abbrv4 match - over the canonical
csl-orig pwg.txt, whose <ls> bodies are already roman, so the AS->roman
transcode stage is the identity here and is skipped (measured, not assumed:
the match rate below is the evidence).

Extraction replicates abbrv0 post-#270 semantics on the txt surface:
every <ls> in an entry body, inner text with child tags unwrapped
(itertext: <is n="Vārttika">Vārtt.</is> survives), key1/lnum from the
<L> metaline. The <ls n="..."> attribute (split citations) is dropped,
exactly as the XML scrape dropped it.

Usage::

    python3 abbrv9_fresh_run.py --pwg-text ~/Documents/GitHub/csl-orig/v02/pwg/pwg.txt
    python3 abbrv9_fresh_run.py --pwg-text ... --authority ~/Documents/GitHub/csl-pywork/v02/distinctfiles/pwg/pywork/pwgauth/pwgbib_input.txt
    python3 abbrv9_fresh_run.py --pwg-text ... --json-out snap.json --compare prev.json --compare-out verdict.json

Writes abbrv_w5_fresh_<date>.md. Read-only over every input; never writes
abbrvoutput/.

V5 (bughunt 14-12-2026): ``--json-out`` writes a drift snapshot (text
fingerprint, stage counts, sorted unknown-code sets — print-only, plus
the verified-authority residual when ``--authority`` is given);
``--compare PREV`` diffs against a previous snapshot: RED (exit 1) when
NEW unknown codes appear, YELLOW when the text moved, codes retired, or
counts moved, GREEN when identical. The weekly launchd lane
(Uprava-registered) drives these flags; defaults above are unchanged.

Detection metrics (acl-uplift shape 2, 15-12-2026): every run also emits
``detection_metrics`` per match stage/tier with stated denominators
(unique cleaned forms and proper instances), coverage (type- and
instance-weighted), a weak-stage harm share, a longest-prefix shadow
disagreement count, and (with ``--authority``) a measured
authority-reattribution harm against the print-only assignment.
Reporting only: the frozen-split counts, the V2 unknown-identity gate
and the V5 RED/YELLOW/GREEN verdict are unchanged hard gates
(two-gates principle). Coverage is NOT recall — no adjudicated gold
seed for matcher correctness exists yet, so detection
precision/recall/F0.5 are not computed (see the metrics doc).
"""
import argparse
import datetime
import hashlib
import html
import json
import os
import re
from collections import Counter

import abbrv1
import abbrv4
from clean_proper import clean_one_properref

HERE = os.path.dirname(os.path.abspath(__file__))
PWGBIB = os.path.join(HERE, "../../pwgbib/digitization/pwgbib14_roman.txt")
USAGE = os.path.join(HERE, "abbrvoutput", "pwgbib14_usage.txt")

META_RE = re.compile(r"^<L>([^<]+)<pc>([^<]*)<k1>([^<]*)<k2>([^<]*?)(?:<h>([^<]*))?$")
LS_RE = re.compile(r"<ls(?:\s[^>]*)?>(.*?)</ls>")
TAG_RE = re.compile(r"<[^>]+>")
USAGE_RE = re.compile(r'^(?P<state>UNUSED|USED)\s+(?P<lineid>\S+)\s+<HI code="(?P<code>[^"]+)"')

# Committed abbrvoutput/ snapshot after #270 (frozen-split test numbers).
FROZEN = {
    "ls_rows": 413925, "proper": 344229, "unique": 9321,
    "matched_records": 5064, "matched_instances": 313347,
    "missed_records": 4257, "missed_instances": 30882,
    "used_codes": 398,
}


def inner_text(body):
    """itertext() semantics on a txt fragment: unwrap tags, keep text."""
    return html.unescape(TAG_RE.sub("", body))


def extract_refs(text_path):
    """[(ls_body, key1, lnum)] for every <ls> in an entry body, plus counters."""
    refs = []
    stats = Counter()
    key1 = lnum = None
    with open(text_path, encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.rstrip("\n")
            m = META_RE.match(line)
            if m:
                lnum, key1 = m.group(1), m.group(3)
                stats["entries"] += 1
                continue
            if line.startswith("<LEND>"):
                key1 = lnum = None
                continue
            if line.startswith("<L>"):
                stats["unparsed_metaline"] += 1
                continue
            for hit in LS_RE.finditer(line):
                stats["ls_total"] += 1
                raw = hit.group(0)
                if raw.startswith("<ls "):
                    stats["ls_with_n_attr"] += 1
                if "<" in hit.group(1):
                    stats["ls_with_nested_tag"] += 1
                if lnum is None:
                    stats["ls_outside_entries"] += 1
                    continue
                refs.append((inner_text(hit.group(1)), key1, lnum))
    stats["ls_extracted"] = len(refs)
    return refs, stats


def clean_count(proper):
    """abbrv3.occurrence without the AS transcode: [(clean, key1, lnum, count)]."""
    counts = {}
    first = {}
    for text, key1, lnum in proper:
        clean = clean_one_properref(text, key1, lnum)
        counts[clean] = counts.get(clean, 0) + 1
        first.setdefault(clean, (key1, lnum))
    return [(clean, first[clean][0], first[clean][1], n) for clean, n in counts.items()]


def match_run(crefs, bibrecs, keep_auth=False):
    """Run abbrv4.match over [(clean, key1, lnum, count)]; return (recs, matched, missed)."""
    for rec in bibrecs:
        rec.used = False
    if not keep_auth:
        abbrv4.AUTH_INDEX.clear()
    rows = [(clean, clean, str(n)) for clean, _, _, n in crefs]
    recs = abbrv4.match(rows, bibrecs)
    matched = [r for r in recs if r.bibrec is not None or r.authrec is not None]
    missed = [r for r in recs if r.bibrec is None and r.authrec is None]
    return recs, matched, missed


# Match-type -> precision-risk tier (acl-uplift shape 2, 15-12-2026).
# Tier order follows abbrv4.match_one precedence: identity against the
# bibliography code list first, then reviewed aliases/normalization,
# then prefix/weak heuristics, then the opt-in authority registry.
TIER_OF = {
    "=": "exact", "=!": "exact",
    "=N": "normalized", "~": "normalized", "~N": "normalized",
    "=RN": "normalized",
    "~P": "weak", "=1": "weak", "~2": "weak", "~!": "weak",
    "=A": "authority", "~A": "authority", "~AP": "authority",
}


def assigned_code(rec):
    """Bibliography/authority code a Match rec was assigned to, or None."""
    if rec.bibrec is not None:
        return rec.bibrec.code
    if rec.authrec is not None:
        return rec.authrec.code
    return None


def shadow_prefix_code(form, bib_codes):
    """Longest token-boundary prefix of ``form`` that is a bib code.

    Independent of abbrv4 precedence: the candidate the longest-prefix
    stage alone would assign. Disagreement with the assigned code marks
    refs whose attribution precedence silently decides (ambiguity mass).
    """
    tokens = form.split(" ")
    for end in range(len(tokens), 0, -1):
        cand = " ".join(tokens[:end]).rstrip(",")
        if cand in bib_codes:
            return cand
    return None


def detection_metrics(recs, bib_codes=None):
    """Field-standard reporting over Match recs, denominators stated.

    Returns totals (unique cleaned forms = records, proper instances),
    per-type and per-tier records+instances, type/instance coverage,
    the weak-tier share of matched instances (harm-risk mass; roadmap
    fence: a wrong source match is worse than no match), and — when
    ``bib_codes`` is given — longest-prefix shadow disagreement over
    print-matched recs. Coverage is not recall: without an adjudicated
    gold seed, precision/recall/F0.5 are honestly not computable.
    """
    by_type = {}
    by_tier = {}

    def bump(table, key, n):
        cell = table.setdefault(key, {"records": 0, "instances": 0})
        cell["records"] += 1
        cell["instances"] += n

    total_instances = 0
    matched_records = matched_instances = 0
    print_matched_records = print_matched_instances = 0
    shadow_records = shadow_instances = 0
    for r in recs:
        n = int(r.c)
        total_instances += n
        label = r.type or "miss"
        bump(by_type, label, n)
        tier = TIER_OF.get(r.type, "miss" if r.type is None else "other")
        bump(by_tier, tier, n)
        if r.bibrec is not None or r.authrec is not None:
            matched_records += 1
            matched_instances += n
        if bib_codes is not None and r.bibrec is not None:
            print_matched_records += 1
            print_matched_instances += n
            shadow = shadow_prefix_code(r.a, bib_codes)
            if shadow is not None and shadow != r.bibrec.code:
                shadow_records += 1
                shadow_instances += n
    total = len(recs)
    weak_instances = by_tier.get("weak", {}).get("instances", 0)
    out = {
        "total_records": total,
        "total_instances": total_instances,
        "matched_records": matched_records,
        "matched_instances": matched_instances,
        "missed_records": total - matched_records,
        "missed_instances": total_instances - matched_instances,
        "coverage_records": (matched_records / total) if total else 0.0,
        "coverage_instances": (
            matched_instances / total_instances) if total_instances else 0.0,
        "by_type": by_type,
        "by_tier": by_tier,
        "weak_share_of_matched_instances": (
            weak_instances / matched_instances) if matched_instances else 0.0,
    }
    if bib_codes is not None:
        out["shadow_disagreement"] = {
            "records": shadow_records,
            "instances": shadow_instances,
            "of_print_matched_records": print_matched_records,
            "of_print_matched_instances": print_matched_instances,
        }
    return out


def reattribution_harm(print_recs, other_recs):
    """Refs whose assigned code changed between print-only and a later run.

    Measured, not assumed: print precedence claims authority never
    re-attributes a print match; this counts violations (records and
    instances) over refs matched in both runs.
    """
    before = {r.a: assigned_code(r) for r in print_recs}
    records = instances = compared_records = compared_instances = 0
    for r in other_recs:
        code_before = before.get(r.a)
        code_after = assigned_code(r)
        if code_before is not None and code_after is not None:
            compared_records += 1
            compared_instances += int(r.c)
            if code_before != code_after:
                records += 1
                instances += int(r.c)
    return {
        "changed_records": records,
        "changed_instances": instances,
        "of_matched_in_both_records": compared_records,
        "of_matched_in_both_instances": compared_instances,
    }


def run_fresh(text_path, authority_path=None):
    """Full replay; returns a dict of everything the report renders."""
    refs, xstats = extract_refs(text_path)
    _, proper = abbrv1.segregatepurenumbers(refs)
    crefs = clean_count(proper)
    abbrv4.Bibrec.d.clear()
    bibrecs = abbrv4.init_bibrecs(PWGBIB)
    recs, matched, missed = match_run(crefs, bibrecs)
    out = {
        "extract": xstats,
        "proper": len(proper),
        "improper": len(refs) - len(proper),
        "unique": len(crefs),
        "matched_records": len(matched),
        "matched_instances": sum(int(r.c) for r in matched),
        "missed_records": len(missed),
        "missed_instances": sum(int(r.c) for r in missed),
        "used_codes": sum(1 for b in bibrecs if b.used),
        "types": Counter(r.type for r in matched),
        "detection": detection_metrics(recs, set(abbrv4.Bibrec.d)),
        "detection_auth": None,
        "auth": None,
        "recs": recs,
        "crefs": crefs,
    }
    if authority_path:
        ncoll, nskip = abbrv4.load_authority(authority_path, verified_only=True)
        _, amatched, amissed = match_run(crefs, bibrecs, keep_auth=True)
        by_class = Counter()
        auth_types = ("=A", "~A", "~AP")
        for r in amatched:
            if r.type in auth_types:
                by_class[abbrv4.authority_class(r.authrec.text)] += int(r.c)
        out["auth_recs"] = [
            r for r in amatched if r.bibrec is not None or r.authrec is not None
        ] + amissed
        auth_detection = detection_metrics(out["auth_recs"],
                                           set(abbrv4.Bibrec.d))
        auth_detection["reattribution_harm"] = reattribution_harm(
            recs, out["auth_recs"])
        out["detection_auth"] = auth_detection
        out["auth"] = {
            "codes": len(abbrv4.AUTH_INDEX),
            "matched_records": len(amatched),
            "matched_instances": sum(int(r.c) for r in amatched),
            "missed_records": len(amissed),
            "missed_instances": sum(int(r.c) for r in amissed),
            "auth_instances": sum(int(r.c) for r in amatched if r.type in auth_types),
            "by_class": by_class,
            "collisions": ncoll, "skipped": nskip,
        }
        abbrv4.AUTH_INDEX.clear()
    return out


def unused_codes(path=USAGE):
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            m = USAGE_RE.match(line)
            if m and m.group("state") == "UNUSED":
                rows.append((m.group("lineid"), m.group("code")))
    return rows


def per_code_table(result, rows):
    """For each UNUSED (lineid, code): forms naming it, instances matched to it."""
    recs = result["recs"]
    out = []
    for lineid, code in rows:
        naming = [r for r in recs if code in r.a]
        matched_here = sum(int(r.c) for r in recs
                           if r.bibrec is not None and r.bibrec.lineid == lineid)
        out.append({
            "code": code,
            "unique_naming": len(naming),
            "instances_naming": sum(int(r.c) for r in naming),
            "matched_instances": matched_here,
        })
    return out


def file_fingerprint(text_path):
    h = hashlib.sha256()
    size = 0
    with open(text_path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            size += len(chunk)
            h.update(chunk)
    return size, h.hexdigest()[:12]


def _unknown_codes(recs):
    return sorted({r.a for r in recs
                   if r.bibrec is None and r.authrec is None})


def snapshot(result, text_path):
    """JSON-serializable drift snapshot of one fresh run (V5 weekly eval)."""
    size, sha = file_fingerprint(text_path)
    return {
        "pwg_text_size": size,
        "pwg_text_sha256_12": sha,
        "counts": {
            "ls_extracted": result["extract"]["ls_extracted"],
            "proper": result["proper"],
            "improper": result["improper"],
            "unique": result["unique"],
            "matched_records": result["matched_records"],
            "matched_instances": result["matched_instances"],
            "missed_records": result["missed_records"],
            "missed_instances": result["missed_instances"],
            "used_codes": result["used_codes"],
        },
        "unknown_codes": _unknown_codes(result["recs"]),
        "unknown_codes_authority": (
            _unknown_codes(result["auth_recs"]) if "auth_recs" in result else None),
        "detection": result.get("detection"),
        "detection_authority": result.get("detection_auth"),
    }


_COUNT_KEYS = ("ls_extracted", "proper", "improper", "unique",
               "matched_records", "matched_instances", "missed_records",
               "missed_instances", "used_codes")


def compare_snapshots(previous, current):
    """Drift verdict between two snapshots (V5).

    The primary unknown set is the verified-authority residual when both
    snapshots carry one, else the print-only set. RED: new unknown codes
    (the matcher regressed against the current text). YELLOW: the text
    fingerprint moved, codes retired, or stage counts moved. GREEN:
    identical fingerprint and unknown set.
    """
    if (previous.get("unknown_codes_authority") is not None
            and current.get("unknown_codes_authority") is not None):
        primary = "unknown_codes_authority"
    else:
        primary = "unknown_codes"
    prev_codes = set(previous.get(primary) or [])
    cur_codes = set(current.get(primary) or [])
    added = sorted(cur_codes - prev_codes)
    retired = sorted(prev_codes - cur_codes)
    text_moved = (previous.get("pwg_text_sha256_12")
                  != current.get("pwg_text_sha256_12"))
    deltas = {}
    for key in _COUNT_KEYS:
        delta = (int(current.get("counts", {}).get(key, 0))
                 - int(previous.get("counts", {}).get(key, 0)))
        if delta:
            deltas[key] = delta
    if added:
        verdict = "RED"
    elif retired or text_moved or deltas:
        verdict = "YELLOW"
    else:
        verdict = "GREEN"
    return {
        "verdict": verdict,
        "primary_set": primary,
        "added_codes": added,
        "retired_codes": retired,
        "text_moved": text_moved,
        "count_deltas": deltas,
    }


def detection_lines(det, label):
    """Markdown detection-metrics section (acl-uplift shape 2).

    Denominators are stated on every row family; coverage is labelled
    coverage, never recall — no adjudicated gold seed exists yet.
    """
    lines = [
        f"## Detection metrics ({label})",
        "",
        f"Denominators: {det['total_records']:,} unique cleaned forms; "
        f"{det['total_instances']:,} proper instances. "
        f"Coverage (matched share, NOT recall): "
        f"{det['matched_records']:,}/{det['total_records']:,} forms "
        f"({det['coverage_records']:.4%}); "
        f"{det['matched_instances']:,}/{det['total_instances']:,} instances "
        f"({det['coverage_instances']:.4%}).",
        "",
        "| tier | records | instances | share of proper instances |",
        "|---|---|---|---|",
    ]
    for tier in ("exact", "normalized", "weak", "authority", "miss", "other"):
        cell = det["by_tier"].get(tier)
        if not cell:
            continue
        share = (cell["instances"] / det["total_instances"]
                 if det["total_instances"] else 0.0)
        lines.append(
            f"| {tier} | {cell['records']:,} | {cell['instances']:,} "
            f"| {share:.4%} |")
    lines += [
        "",
        f"Weak-tier (prefix/first-word/embedded) mass: "
        f"{det['by_tier'].get('weak', {}).get('instances', 0):,} instances = "
        f"{det['weak_share_of_matched_instances']:.4%} of matched instances "
        f"(harm-risk mass under the roadmap fence: a wrong source match "
        f"is worse than no match).",
    ]
    shadow = det.get("shadow_disagreement")
    if shadow:
        lines += [
            f"Longest-prefix shadow disagreement: {shadow['records']:,}/"
            f"{shadow['of_print_matched_records']:,} print-matched forms "
            f"({shadow['instances']:,}/"
            f"{shadow['of_print_matched_instances']:,} instances) where the "
            f"shadow candidate differs from the assigned code — attribution "
            f"precedence silently decides these; correctness unvalidated.",
        ]
    harm = det.get("reattribution_harm")
    if harm:
        lines += [
            f"Authority reattribution harm vs print-only: "
            f"{harm['changed_records']:,}/{harm['of_matched_in_both_records']:,} "
            f"forms ({harm['changed_instances']:,}/"
            f"{harm['of_matched_in_both_instances']:,} instances) changed "
            f"assigned code (measured; print precedence is a claim, this "
            f"is the check).",
        ]
    lines += [
        "",
        "Caveat: no adjudicated gold seed for matcher correctness exists, "
        "so detection precision/recall/F0.5 (the BEA-2019 reporting shape) "
        "are not computed here; exact-tier rows are identity matches "
        "against the bibliography code list, weaker tiers are unvalidated. "
        "The V2/V5 hard gates are unaffected (reporting only).",
        "",
    ]
    return lines


def render(result, text_path, date):
    x = result["extract"]
    size, sha = file_fingerprint(text_path)
    shown = text_path.replace(os.path.expanduser("~"), "~")
    lines = [
        f"# Fresh abbreviation-chain run - {date}",
        "",
        f"_Generated by `abbrv9_fresh_run.py` over `{shown}` "
        f"({size} bytes, sha256:{sha}..., csl-orig v02/pwg/pwg.txt)._",
        "",
        "Replay of abbrv0 (itertext scrape) -> abbrv1 -> abbrv3 (clean+count, "
        "AS transcode skipped: txt refs are roman) -> abbrv4 on the current "
        "canonical text. Read-only; committed abbrvoutput/ is untouched.",
        "",
        "| stage | fresh run | frozen snapshot (#270) |",
        "|---|---|---|",
        f"| `<ls>` occurrences extracted | {x['ls_extracted']:,}"
        f" (of {x['ls_total']:,} in entries; {x['ls_with_n_attr']:,} with `n=` attr dropped as in abbrv0;"
        f" {x['ls_with_nested_tag']:,} with nested tag) | {FROZEN['ls_rows']:,} |",
        f"| entries | {x['entries']:,} | - |",
        f"| proper / improper refs | {result['proper']:,} / {result['improper']:,} "
        f"| {FROZEN['proper']:,} / {FROZEN['ls_rows'] - FROZEN['proper']:,} |",
        f"| unique cleaned forms | {result['unique']:,} | {FROZEN['unique']:,} |",
        f"| matched records / instances | {result['matched_records']:,} / {result['matched_instances']:,}"
        f" | {FROZEN['matched_records']:,} / {FROZEN['matched_instances']:,} |",
        f"| missed records / instances | {result['missed_records']:,} / {result['missed_instances']:,}"
        f" | {FROZEN['missed_records']:,} / {FROZEN['missed_instances']:,} |",
        f"| bibliography codes used | {result['used_codes']} | {FROZEN['used_codes']} |",
        "",
        "Match types: " + ", ".join(f"`{t}` x{n}" for t, n in result["types"].most_common()) + ".",
        "",
    ]
    if result["auth"]:
        a = result["auth"]
        lines += [
            f"With `--authority` in verified mode ({a['codes']} codes; "
            f"{a['collisions']} collisions dropped, {a['skipped']} skipped): "
            f"matched {a['matched_records']:,} records / {a['matched_instances']:,} instances "
            f"({a['auth_instances']:,} of them authority `=A`/`~A`/`~AP`); "
            f"missed {a['missed_records']:,} / {a['missed_instances']:,}.",
            "",
        ]
    det = result.get("detection")
    if det:
        lines += detection_lines(det, "print-only")
    if result.get("detection_auth"):
        lines += detection_lines(result["detection_auth"],
                                 "verified-authority")
    lines += [
        "## The 23 UNUSED codes on current text",
        "",
        "Occurrences are post-clean unique forms naming the code and their instance counts;",
        "`matched to code` counts instances the matcher assigns to that bibliography code.",
        "",
        "| code | unique forms naming | instances naming | instances matched to code |",
        "|---|---|---|---|",
    ]
    for row in per_code_table(result, unused_codes()):
        lines.append(
            f"| `{row['code']}` | {row['unique_naming']} | {row['instances_naming']:,} "
            f"| {row['matched_instances']:,} |"
        )
    top_recs = result.get("auth_recs", result["recs"])
    top_missed = sorted(
        (r for r in top_recs if r.bibrec is None and r.authrec is None),
        key=lambda r: -int(r.c))[:20]
    heading = ("## Top 20 unmatched after verified authority (by instances)"
               if "auth_recs" in result else
               "## Top 20 unmatched cleaned forms (by instances)")
    lines += [
        "",
        heading,
        "",
        "| form | instances |",
        "|---|---|",
    ]
    for r in top_missed:
        lines.append(f"| `{r.a}` | {int(r.c):,} |")
    lines += ["", "_Dr. Mārcis Gasūns_", ""]
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pwg-text", required=True, help="csl-orig v02/pwg/pwg.txt")
    ap.add_argument("--authority", default=None, help="pwgbib_input.txt (verified mode)")
    ap.add_argument("--date", default=datetime.date.today().isoformat())
    ap.add_argument("--out", default=None)
    ap.add_argument("--json-out", default=None,
                    help="write the drift snapshot JSON here")
    ap.add_argument("--compare", default=None,
                    help="previous snapshot JSON to drift against")
    ap.add_argument("--compare-out", default=None,
                    help="write the compare verdict JSON here (needs --compare)")
    args = ap.parse_args()
    if args.compare_out and not args.compare:
        ap.error("--compare-out requires --compare")
    result = run_fresh(args.pwg_text, args.authority)
    out = args.out or os.path.join(HERE, f"abbrv_w5_fresh_{args.date}.md")
    with open(out, "w", encoding="utf-8") as f:
        f.write(render(result, args.pwg_text, args.date))
    print(f"wrote {out}: ls={result['extract']['ls_extracted']:,} "
          f"proper={result['proper']:,} unique={result['unique']:,} "
          f"matched={result['matched_records']:,}/{result['matched_instances']:,} "
          f"missed={result['missed_records']:,}/{result['missed_instances']:,} "
          f"used_codes={result['used_codes']}")
    if args.json_out or args.compare:
        snap = snapshot(result, args.pwg_text)
    if args.json_out:
        with open(args.json_out, "w", encoding="utf-8") as f:
            json.dump(snap, f, ensure_ascii=False, indent=2, sort_keys=True)
            f.write("\n")
        print(f"wrote snapshot {args.json_out}: "
              f"unknown={len(snap['unknown_codes']):,} "
              f"unknown_authority="
              f"{len(snap['unknown_codes_authority']) if snap['unknown_codes_authority'] is not None else '-'}")
    if args.compare:
        with open(args.compare, encoding="utf-8") as f:
            previous = json.load(f)
        verdict = compare_snapshots(previous, snap)
        if args.compare_out:
            with open(args.compare_out, "w", encoding="utf-8") as f:
                json.dump(verdict, f, ensure_ascii=False, indent=2, sort_keys=True)
                f.write("\n")
        print(f"drift {verdict['verdict']}: primary={verdict['primary_set']} "
              f"added={len(verdict['added_codes'])} "
              f"retired={len(verdict['retired_codes'])} "
              f"text_moved={verdict['text_moved']}")
        for code in verdict["added_codes"][:20]:
            print(f"  new unknown: {code}")
        for code in verdict["retired_codes"][:20]:
            print(f"  retired: {code}")
        return 1 if verdict["verdict"] == "RED" else 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
