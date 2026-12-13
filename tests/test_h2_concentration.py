"""H2 concentration functions + builder parity (H8898, PWG-H2).

The builder (scripts/build_uncovered_rank.py) must stay byte-reproducible
from the committed inputs; the stats functions must behave on known fixtures.
"""
import importlib.util
import io
import os
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
BUILDER = REPO / "scripts" / "build_uncovered_rank.py"

spec = importlib.util.spec_from_file_location("build_uncovered_rank", BUILDER)
b = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b)


def test_wilson_ci_known_values():
    # p=0.5, n=100 -> Wilson 95% CI ~ [0.404, 0.596]
    lo, hi = b.wilson_ci(50, 100)
    assert 0.40 < lo < 0.41 and 0.59 < hi < 0.60
    # degenerate totals
    assert b.wilson_ci(0, 0) == (0.0, 0.0)


def test_gini_known_values():
    assert b.gini([]) == 0.0
    assert b.gini([0, 0, 0]) == 0.0
    assert b.gini([5, 5, 5, 5]) == pytest.approx(0.0)
    assert b.gini([1, 1, 1, 7]) == pytest.approx(0.45)  # (n+1-2*W/cum)/n: (5-3.2)/4
    assert b.gini([7, 1, 1, 1]) == pytest.approx(0.45)  # order-independent
    assert b.gini([10, 0, 0, 0]) == pytest.approx(0.75)


def test_top_decile_share():
    works = [{"occurrences": o} for o in [50] + [1] * 9]  # 10 works, top 1 = 50/59
    k, share, ci = b.top_decile_share(works)
    assert k == 1
    assert share == pytest.approx(50 / 59)
    assert ci[0] > 0.5  # 50/59 = 0.847, Wilson lower bound well above


def test_spearman_sign():
    # perfect positive: y = x
    assert b.spearman([(1, 1), (2, 2), (3, 3)]) == pytest.approx(1.0)
    # perfect negative
    assert b.spearman([(1, 3), (2, 2), (3, 1)]) == pytest.approx(-1.0)
    assert b.spearman([(1, 1)]) is None


def test_builder_parity_from_committed_inputs():
    """--check must pass: committed SVG + stats are byte-reproducible."""
    import subprocess
    import sys
    r = subprocess.run(
        [sys.executable, str(BUILDER), "--check"], capture_output=True, text=True,
        timeout=120)
    assert r.returncode == 0, r.stdout + r.stderr
