"""Re-run the pwgbib digitization chain and compare it with the committed files.

The chain is: cp1252 originals -> utf8 -> roman (AS transcoder) -> pwgbib14_roman.

The committed roman files were proofread and curated by hand after they were
generated (2017), so the chain does NOT reproduce them byte-for-byte.  This
script makes that divergence measurable instead of silent: it regenerates in a
temporary directory and compares every output with the committed copy.

The final file is compared after the reviewed curation overlay
(pwgbib14_curation.tsv) is applied, so pwgbib14_roman.txt must reproduce
exactly; only the intermediate artifacts keep a frozen baseline
(chain_baseline.json) of known divergence.  The script exits 1 when a
divergence changes in either direction, so an accidental edit of an original
or a script is caught immediately.

Usage:
    python3 verify_chain.py            # check against the baseline
    python3 verify_chain.py --update   # rewrite the baseline (after a reviewed change)
    python3 verify_chain.py --report   # human-readable diff of every file
    python3 verify_chain.py --emit-generated DIR   # also copy the regenerated
                                       # pre-curation outputs into DIR (for
                                       # apply_curation.py --derive)
"""

import difflib
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
BASELINE = os.path.join(HERE, "chain_baseline.json")

VOLUMES = ["1", "23", "4"]
OUTPUTS = (
    ["pwgbib%s_utf8.txt" % v for v in VOLUMES]
    + ["pwgbib%s_roman.txt" % v for v in VOLUMES]
    + ["pwgbib14_roman.txt"]
)
INPUTS = (
    ["pwgbib%s_orig.txt" % v for v in VOLUMES]
    + ["as_roman.xml", "transcoder.py", "as_roman.py", "cp1252-to-utf8.py", "concat_roman.py",
       "apply_curation.py", "pwgbib14_curation.tsv"]
)
FINAL = "pwgbib14_roman.txt"
CURATED = "pwgbib14_curated.txt"


def run(cmd, cwd):
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if proc.returncode != 0:
        sys.stderr.write(proc.stdout + proc.stderr)
        raise SystemExit("step failed: %s" % " ".join(cmd))


def regenerate(workdir):
    for name in INPUTS:
        shutil.copy(os.path.join(HERE, name), workdir)
    for v in VOLUMES:
        run([sys.executable, "cp1252-to-utf8.py", "pwgbib%s_orig.txt" % v, "pwgbib%s_utf8.txt" % v], workdir)
        run([sys.executable, "as_roman.py", "pwgbib%s_utf8.txt" % v, "pwgbib%s_roman.txt" % v], workdir)
    run([sys.executable, "concat_roman.py", FINAL], workdir)
    run([sys.executable, "apply_curation.py", FINAL, "pwgbib14_curation.tsv", CURATED], workdir)


def diff_pairs(committed_path, generated_path):
    with open(committed_path, encoding="utf-8") as f:
        committed = f.read().splitlines()
    with open(generated_path, encoding="utf-8") as f:
        generated = f.read().splitlines()
    pairs = []
    sm = difflib.SequenceMatcher(None, committed, generated, autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        left = committed[i1:i2]
        right = generated[j1:j2]
        for n in range(max(len(left), len(right))):
            pairs.append([left[n] if n < len(left) else None,
                          right[n] if n < len(right) else None])
    return pairs


def fingerprint(pairs):
    # O3 (bughunt 14-12): the sorted hash is order-blind — a line scramble
    # inside a known-divergence set would pass. The seq hash pins order too.
    # The final file at diff-0 is already sequence-exact; this hardens the
    # intermediates' frozen-divergence baselines.
    payload = json.dumps(sorted(pairs), ensure_ascii=False, sort_keys=True)
    seq_payload = json.dumps(pairs, ensure_ascii=False)
    return {
        "n": len(pairs),
        "sha256": hashlib.sha256(payload.encode("utf-8")).hexdigest(),
        "seq_sha256": hashlib.sha256(seq_payload.encode("utf-8")).hexdigest(),
    }


def collect(emit_dir=None):
    workdir = tempfile.mkdtemp(prefix="pwgbib_chain_")
    try:
        regenerate(workdir)
        if emit_dir:
            # bughunt 14-12-2026 S1: hand the regenerated (pre-curation)
            # outputs to apply_curation.py --derive; the emitted
            # pwgbib14_roman.txt is the concat output BEFORE the overlay.
            os.makedirs(emit_dir, exist_ok=True)
            for name in OUTPUTS:
                shutil.copy(os.path.join(workdir, name), os.path.join(emit_dir, name))
        result = {}
        for name in OUTPUTS:
            generated = CURATED if name == FINAL else name
            result[name] = diff_pairs(os.path.join(HERE, name), os.path.join(workdir, generated))
        return result
    finally:
        shutil.rmtree(workdir, ignore_errors=True)


def main(argv):
    update = "--update" in argv
    report = "--report" in argv
    emit_dir = None
    if "--emit-generated" in argv:
        i = argv.index("--emit-generated")
        if i + 1 >= len(argv):
            raise SystemExit("--emit-generated requires a directory argument")
        emit_dir = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
    result = collect(emit_dir)

    if update:
        baseline = {name: fingerprint(pairs) for name, pairs in result.items()}
        with open(BASELINE, "w", encoding="utf-8") as f:
            json.dump(baseline, f, indent=1, sort_keys=True)
            f.write("\n")
        print("baseline written to", BASELINE)
        return 0

    with open(BASELINE, encoding="utf-8") as f:
        baseline = json.load(f)

    status = 0
    for name in OUTPUTS:
        now = fingerprint(result[name])
        was = baseline.get(name)
        same = was == now
        if not same:
            status = 1
        print("%-24s diff lines %2d (baseline %2s) %s"
              % (name, now["n"], was["n"] if was else "-",
                 "OK" if same else "CHANGED"))
        if report or not same:
            for left, right in result[name]:
                print("  - %s" % left)
                print("  + %s" % right)
    return status


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
