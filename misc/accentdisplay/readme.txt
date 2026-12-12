misc/accentdisplay — Vedic-accent glyph rendering test-bench

Offline test-bench: slp1 -> Devanagari through Jim Funderburk's FSM transcoder,
rendered in the siddhanta and Adishila fonts. No build system, no server, no
display step (displayhtml.php does not exist in this repo — PIPELINE_MANUAL
known trap 1).

FILES
  transcoder.py    FSM transcoder (2011-12, GPL, by Jim Funderburk)
  slp1_deva.xml    base slp1->deva FSM
  slp1_deva1.xml   2021 experiment (accent combinations, next=SKT)
  slp1_deva2.xml   current accent encoding, ORDER-PRESERVING marks
  slp1_deva3.xml   GENERATED from slp1_deva2.xml, ORDER-ADJUSTING marks
  make_deva3.py    generator + corpus census/guard for slp1_deva3.xml
  example2.py      example2 renderer + ordering self-check
  fonts/           siddhanta.ttf, Adishila.ttf, sanskr.ttf
  cases_issue5.md  specimen ledger: the accent cases, corpus census, and the
                   one question left open (canonical order inside an accent pair)

Run each example from this directory (the transcoder resolves its XML here).

example1: Display various spellings with 3 fonts (siddhanta, adhishila, default)
  python3 example1.py example1.txt example1.html

example2: Longer list of spellings compared in two fonts.
  In adhishila font, use the order-preserving slp1_deva2.xml transcoding.
  In siddhanta font, use the order-adjusting slp1_deva3.xml transcoding.
     When accent(s) precede M or H, the transcoding rules generate the
     unicode code point sequence so that M or H code point precedes the
     accent(s) code points.
  python3 example2.py example2.txt example2.html

  Both columns carry the same accent code points, so a glyph difference is a
  font difference, not an encoding one. Rows tinted in the HTML are the ones
  where the order actually differs; the four control rows must stay identical.
  The script self-checks on every run and exits non-zero if deva3 puts a tone
  mark before anusvara/visarga/candrabindu, if deva3 loses a code point, or if
  no deva2 row violates the rule (a vacuous exhibit).

example3: compare glyphs using siddhanta, adhishila (common conjuncts, MW grammar)
  python3 example3.py example3.txt example3.html

example3a: conjunct consonant frequency, VCP
  REF: https://github.com/sanskrit-lexicon/COLOGNE/issues/354
  python3 example3a.py example3a.txt example3a.html

example3b: variant of example3 (see the script header)
  python3 example3b.py example3b.txt example3b.html

deva3 maintenance (it is generated — do not hand-edit slp1_deva3.xml)
  python3 make_deva3.py                     # regenerate slp1_deva3.xml
  python3 make_deva3.py --measure <pwg.txt> # census of accent classes
  python3 make_deva3.py --check <pwg.txt>   # fail if a class escaped the set
  python3 example2.py --gen-rows <pwg.txt>  # re-derive example2.txt rows

HISTORY
  The 2021 notes tail that used to sit at the bottom of this readme (pwg.txt
  change scripts pasted from pwg_ls2/pratishakya) was moved to
  cases_issue5.md on 12-12-2026: the scripts belong to that folder, and three
  of them exist nowhere in this repo. The specimen lists were kept verbatim.
