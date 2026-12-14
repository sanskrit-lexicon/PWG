#!/usr/bin/env python3
"""V2 — uncovered-citation rank-frequency chart + H2 concentration stats (H8898).

Consumes the committed auto-generated coverage layer
(pwg_ls/pwg_ru_coverage/uncovered_sources.json — read-only input) and the
csl-observatory full-dictionary work-family counts (ls_counts_current.tsv,
optional; enables the subset->full-dictionary projection test), then emits:

  docs/viz/uncovered_rank.svg        log-log rank-frequency scatter, top-25
                                     labelled, top-decile boundary marked
  docs/viz/uncovered_rank.stats.json machine numbers (share, Gini, CI,
                                     projection correlation)

PWG-H2 claim (docs/PWG_RESEARCH_AGENDA.md): the top decile of the 463
truly-uncovered works covers >=40% of the uncovered occurrence mass, and the
concentration replicates on the full-dictionary <ls> mass.

Usage:
  python3 scripts/build_uncovered_rank.py            # build SVG + stats
  python3 scripts/build_uncovered_rank.py --check    # build to temp, byte-compare

All numbers derive from the two committed JSON/TSV inputs; nothing is
hand-measured. stdlib only.
"""
import argparse
import io
import json
import math
import os
import sys
import tempfile
import unicodedata as ud

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UNCOVERED = os.path.join(REPO, "pwg_ls", "pwg_ru_coverage", "uncovered_sources.json")
_LS_COUNTS_REL = os.path.join(
    "csl-observatory", "data", "pwg_scan_index_tracker",
    "ls_counts", "pwg_ls_counts_current.tsv")
LS_COUNTS_CANDIDATES = [
    os.path.join(os.path.dirname(REPO), _LS_COUNTS_REL),                       # sibling of the checkout
    os.path.join(os.path.expanduser("~"), "Documents", "GitHub", _LS_COUNTS_REL),  # shared GitHub/ checkout
]
LS_COUNTS = next((c for c in LS_COUNTS_CANDIDATES if os.path.exists(c)), None)
OUT_SVG = os.path.join(REPO, "docs", "viz", "uncovered_rank.svg")
OUT_STATS = os.path.join(REPO, "docs", "viz", "uncovered_rank.stats.json")
LABEL_TOP = 25


def nfd(s):
    return ud.normalize("NFD", s)


def wilson_ci(successes, total, z=1.959963984540054):
    """Wilson 95% CI for a proportion."""
    if total == 0:
        return (0.0, 0.0)
    p = successes / total
    d = 1 + z * z / total
    centre = (p + z * z / (2 * total)) / d
    half = z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total)) / d
    return (max(0.0, centre - half), min(1.0, centre + half))


def gini(values):
    """Gini coefficient of a distribution (0 = equal, 1 = maximally concentrated)."""
    v = sorted(values)
    n = len(v)
    if n == 0 or sum(v) == 0:
        return 0.0
    cum = 0.0
    weighted = 0.0
    for i, x in enumerate(v, 1):
        cum += x
        weighted += cum
    return (n + 1 - 2 * weighted / cum) / n


def top_decile_share(works):
    """(k, share, (lo, hi)) for the top 10% of works by occurrences."""
    total = sum(w["occurrences"] for w in works)
    k = max(1, int(len(works) * 0.1))
    top = sum(w["occurrences"] for w in works[:k])
    return k, top / total, wilson_ci(top, total)


def spearman(pairs):
    """Spearman rho for (x, y) pairs with average ranks and tie handling."""
    n = len(pairs)
    if n < 2:
        return None

    def ranks(vals):
        order = sorted(range(n), key=lambda i: vals[i])
        r = [0.0] * n
        i = 0
        while i < n:
            j = i
            while j + 1 < n and vals[order[j + 1]] == vals[order[i]]:
                j += 1
            avg = (i + j) / 2 + 1
            for t in range(i, j + 1):
                r[order[t]] = avg
            i = j + 1
        return r

    xs = ranks([p[0] for p in pairs])
    ys = ranks([p[1] for p in pairs])
    mx, my = sum(xs) / n, sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
    return num / den if den else None


def load_uncovered():
    d = json.load(io.open(UNCOVERED, encoding="utf-8"))
    works = sorted(d["uncovered"], key=lambda w: -w["occurrences"])
    return d, works


def load_full_counts():
    """abbrev -> full-dictionary <ls> count (work-family), observatory current table."""
    if not LS_COUNTS:
        return {}
    out = {}
    with io.open(LS_COUNTS, encoding="utf-8") as f:
        header = f.readline()
        for line in f:
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 2:
                continue
            total, abbrev = parts[0], parts[1]
            if abbrev in ("NUMBER", "UNKNOWN", ""):
                continue
            try:
                out[nfd(abbrev)] = (abbrev, int(total))
            except ValueError:
                continue
    return out


def esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def build_svg(works, stats):
    """Log-log scatter, 900x420. x = rank, y = occurrences (both log10)."""
    W, H = 900, 420
    L, R, T, B = 60, 30, 40, 50
    n = len(works)
    pts = [(w["abbr"], w["occurrences"]) for w in works]
    total = sum(w["occurrences"] for w in works)
    occmax = max(o for _, o in pts)
    k = stats["top_decile_k"]

    # rank 1 at LEFT
    def xy2(rank, occ):
        x = L + (math.log10(rank)) / math.log10(n) * (W - L - R)
        y = H - B - math.log10(occ) / math.log10(occmax) * (H - T - B)
        return x, y

    s = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" '
         'viewBox="0 0 %d %d" font-family="monospace" font-size="11">' % (W, H, W, H),
         '<rect width="100%" height="100%" fill="#fdfdfb"/>',
         '<text x="%d" y="20" font-weight="bold">PWG uncovered &lt;ls&gt; citations: rank-frequency (log-log), %d works / %d occurrences</text>' % (L, n, total),
         '<text x="%d" y="34" fill="#555">subset: RU/EN article corpus (uncovered_sources.json, %s) — H2: top decile = %.1f%% (Wilson %s)</text>'
         % (L, stats["input"], stats["top_decile_share"] * 100, stats["top_decile_ci"])]
    # axes
    s.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#333"/>' % (L, H - B, W - R, H - B))
    s.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#333"/>' % (L, T, L, H - B))
    for t in (1, 10, 100):
        x = L + math.log10(t) / math.log10(n) * (W - L - R)
        s.append('<line x1="%.0f" y1="%d" x2="%.0f" y2="%d" stroke="#ddd"/>' % (x, T, x, H - B))
        s.append('<text x="%.0f" y="%d" text-anchor="middle" fill="#555">%d</text>' % (x, H - B + 14, t))
    for t in (1, 10, 100):
        y = H - B - math.log10(t) / math.log10(occmax) * (H - T - B)
        s.append('<line x1="%d" y1="%.0f" x2="%d" y2="%.0f" stroke="#ddd"/>' % (L, y, W - R, y))
        s.append('<text x="%d" y="%.0f" text-anchor="end" fill="#555">%d</text>' % (L - 6, y + 4, t))
    s.append('<text x="%d" y="%d" fill="#555">rank (log)</text>' % (W - R - 60, H - B + 30))
    s.append('<text x="12" y="%d" fill="#555" transform="rotate(-90 12 %d)">occurrences (log)</text>' % (H // 2, H // 2))
    # top-decile boundary
    xb = L + math.log10(k) / math.log10(n) * (W - L - R)
    s.append('<line x1="%.0f" y1="%d" x2="%.0f" y2="%d" stroke="#b00" stroke-dasharray="4 3"/>' % (xb, T, xb, H - B))
    s.append('<text x="%.0f" y="%d" fill="#b00">top decile (n=%d) = %.1f%%</text>' % (xb + 6, T + 12, k, stats["top_decile_share"] * 100))
    # points
    for rank, (abbr, occ) in enumerate(pts, 1):
        x, y = xy2(rank, occ)
        color = "#b00" if rank <= k else "#266"
        s.append('<circle cx="%.1f" cy="%.1f" r="2.4" fill="%s"/>' % (x, y, color))
    # labels for top N (alternate above/below to reduce overlap)
    for rank, (abbr, occ) in enumerate(pts[:LABEL_TOP], 1):
        x, y = xy2(rank, occ)
        dy = -6 if rank % 2 else 14
        s.append('<text x="%.1f" y="%.1f" text-anchor="middle" font-size="10" fill="#222">%s (%d)</text>'
                 % (x, y + dy, esc(abbr), occ))
    # provenance
    s.append('<text x="%d" y="%d" fill="#777" font-size="10">builder: scripts/build_uncovered_rank.py (stdlib) · inputs: uncovered_sources.json + csl-observatory ls_counts_current.tsv · %s</text>'
             % (L, H - 8, stats["generated"]))
    s.append('</svg>')
    return "\n".join(s) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="build to temp and byte-compare committed outputs")
    args = ap.parse_args()

    d, works = load_uncovered()
    full = load_full_counts()

    k, share, ci = top_decile_share(works)
    occs = [w["occurrences"] for w in works]
    stats = {
        "works": len(works),
        "uncovered_occurrences_in_list": sum(occs),
        "occurrences_uncovered_total": d["occurrences_uncovered"],
        "top_decile_k": k,
        "top_decile_share": round(share, 4),
        "top_decile_ci": [round(ci[0], 4), round(ci[1], 4)],
        "h2_claim_ge_40pct": bool(share >= 0.40 and ci[0] >= 0.34),
        "gini": round(gini(occs), 4),
        "top10": [{"abbr": w["abbr"], "occurrences": w["occurrences"]} for w in works[:10]],
    }

    # projection: article-subset rank vs full-dictionary count
    pairs, joined = [], 0
    for rank, w in enumerate(works, 1):
        hit = full.get(nfd(w["abbr"]))
        if hit is not None:
            joined += 1
            pairs.append((rank, hit[1]))
    stats["projection_join"] = {"joined_of": [joined, len(works)]}
    if len(pairs) >= 10:
        rho = spearman(pairs)
        stats["projection_spearman_rho_subsetrank_vs_fulldictcount"] = round(rho, 4) if rho is not None else None
        stats["projection_top10_fulldict_counts"] = [
            full.get(nfd(w["abbr"]), (None, None))[1] for w in works[:10]]
    else:
        stats["projection_spearman_rho_subsetrank_vs_fulldictcount"] = None

    # Deterministic stamp: track the committed input layer, never the wall
    # clock. A date.today() stamp here made the byte-parity gate (test
    # test_builder_parity_from_committed_inputs) fail every day after the
    # artifacts were committed; the true generation date lives in git history.
    stats["generated"] = str(d.get("regenerated", "snapshot"))
    stats["input"] = "committed %s" % d.get("regenerated", "snapshot")

    svg = build_svg(works, stats)
    js = json.dumps(stats, ensure_ascii=False, indent=2, sort_keys=True) + "\n"

    if args.check:
        ok = True
        checks = [(OUT_SVG, svg)]
        if LS_COUNTS:
            # stats carry the projection block, which needs the observatory
            # counts; compare only where that input exists (CI: SVG only)
            checks.append((OUT_STATS, js))
        else:
            print("stats skipped: csl-observatory ls_counts not available here")
        for path, content in checks:
            committed = io.open(path, encoding="utf-8").read() if os.path.exists(path) else ""
            same = committed == content
            print("%-40s %s" % (os.path.relpath(path, REPO), "OK" if same else "DIFF"))
            ok = ok and same
        sys.exit(0 if ok else 1)

    os.makedirs(os.path.dirname(OUT_SVG), exist_ok=True)
    io.open(OUT_SVG, "w", encoding="utf-8", newline="").write(svg)
    io.open(OUT_STATS, "w", encoding="utf-8", newline="").write(js)
    print("top decile (n=%d): %.1f%% of %d occurrences (Wilson %.1f-%.1f%%)" % (
        k, share * 100, sum(occs), ci[0] * 100, ci[1] * 100))
    print("gini: %.3f" % gini(occs))
    if "projection_spearman_rho_subsetrank_vs_fulldictcount" in stats:
        print("projection Spearman rho (subset rank vs full-dict count): %s over %d/%d joined"
              % (stats["projection_spearman_rho_subsetrank_vs_fulldictcount"], joined, len(works)))
    print("wrote:", os.path.relpath(OUT_SVG, REPO), os.path.relpath(OUT_STATS, REPO))


if __name__ == "__main__":
    main()
