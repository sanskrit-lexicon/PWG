"""Apply the historical code/display curation to a fresh concat_roman.py output.

concat_roman.py reproduces pwgbib14_roman.txt from the three roman sources
EXCEPT for 16 hand-curated rows (code attributes and OCR fixes: Yourn.->Journ.,
GOBU.->GOBH., MRCCH.->MR.CCH., trailing commas dropped, variant codes selected)
that live only in the committed 2016-17 output. This script re-applies that
curation deterministically after any future concat regeneration:

    python3 concat_roman.py pwgbib14_roman.txt
    python3 pwgbib14_apply_fixups.py pwgbib14_roman.txt pwgbib14_code_fixups.json

Keys are lineid-stripped line contents; a control proof (unmodified sources +
fixups == the committed pre-H8894 pwgbib14_roman.txt) is recorded in
../pwg_dhaval/abbrvwork/abbrv_w3_additions_H8894_2026-12-13.md.
"""
import io, json, re, sys

strip_id = lambda l: re.sub(r'^[\d.]+ ', '', l)

def main():
    path, fixpath = sys.argv[1], sys.argv[2]
    fixmap = json.load(io.open(fixpath, encoding="utf-8"))
    lines = io.open(path, encoding="utf-8").read().splitlines()
    out, n = [], 0
    for l in lines:
        cb = strip_id(l)
        if cb in fixmap:
            l = l[:len(l) - len(cb)] + fixmap[cb]
            n += 1
        out.append(l)
    io.open(path, "w", encoding="utf-8", newline="").write("\n".join(out) + "\n")
    print("fixups applied:", n)

if __name__ == "__main__":
    main()
