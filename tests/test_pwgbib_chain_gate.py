"""CI wiring for the pwgbib chain reproducibility gate.

Bughunt 14-12-2026 S1: verify_chain.py — the gate whose contract is that
pwgbib14_roman.txt reproduces exactly from committed inputs — was a standalone
script wired into nothing, so it sat RED on main for a day (the W3 commits
changed the curated inputs without re-deriving the overlay) while CI stayed
green. This test executes the gate on every pytest run; a divergence change
now fails CI instead of rotting silently.
"""
import subprocess
import sys
from pathlib import Path

DIG = Path(__file__).resolve().parents[1] / "pwg_ls" / "pwgbib" / "digitization"


def test_pwgbib_chain_reproduces():
    proc = subprocess.run([sys.executable, "verify_chain.py"],
                          cwd=str(DIG), capture_output=True, text=True)
    assert proc.returncode == 0, proc.stdout + proc.stderr
