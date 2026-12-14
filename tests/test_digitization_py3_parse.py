"""Every script in pwg_ls/pwgbib/digitization must parse under Python 3.

Bughunt 14-12-2026 S2: four 2017 scripts (roman_as.py, traninvert.py,
tranwork.py, check_as_ea.py) survived the #276 py3 port as Python-2-only
syntax — py2 print statements, unichr(), the py2 parenthesized-lambda, a
latent iteritems(), and '\\uxxxx' inside non-raw docstrings (a hard py3
SyntaxError). The directory is ruff-excluded and verify_chain.py exercises
only the romanization direction, so this parse gate is the only automated
guard against the class regressing.
"""
import py_compile
from pathlib import Path

DIG = Path(__file__).resolve().parents[1] / "pwg_ls" / "pwgbib" / "digitization"


def test_digitization_scripts_parse_under_py3():
    scripts = sorted(DIG.glob("*.py"))
    # The full set as of the S2 port (11 scripts); a deleted or added script
    # shows up here so the guard is revisited rather than silently shrinking.
    assert len(scripts) >= 11, [p.name for p in scripts]
    for script in scripts:
        py_compile.compile(str(script), doraise=True)
