"""Every Python file outside the declared py2 dirs must parse under Python 3.

Bughunt 14-12-2026 O2: S2's four strays were invisible because pwg_ls/ is
ruff-excluded and only digitization/ had a parse test. This gate walks the
whole repo; the excluded prefixes are exactly the dirs ruff.toml declares
Python-2 (dated in its comments) plus the declared archives — a new py2 file
ANYWHERE ELSE fails CI here instead of rotting until a bughunt finds it.
"""
import py_compile
import warnings
from pathlib import Path

from conftest import tracked_files

REPO = Path(__file__).resolve().parents[1]

#: Declared-py2 / archive prefixes — never walked. Each is declared by policy:
#: ruff.toml exclude comments (misc, pwg_ls, pwg_ls1, pwgissues, verbs01[a])
#: and the makeabbrv.sh N3 tombstone (abbrvwork py2 strays + abbrvwork_v0
#: py2 archive). KEEP THIS LIST EXACTLY AS WIDE AS THE DECLARATION — a new
#: dir added here must carry its own dated declaration in ruff.toml or a
#: tombstone note.
DECLARED_PY2_PREFIXES = (
    "misc/",
    "pwgissues/",
    "downloads/",
    "web/",
    "pwg_ls/pwg_dhaval/abbrvwork_v0/",
    "pwg_ls/pwg_dhaval/abbrvwork/",
    "pwg_ls1/",
    "pwg_ls/",
    "verbs01/",
    "verbs01a/",
)

SKIP_PARTS = {"__pycache__", ".git"}


def _maintained_py_files():
    # Tracked files only (conftest.tracked_files): untracked trees in a
    # working copy must not enter the gate — CI sees tracked files only.
    for rel in tracked_files(".py"):
        if SKIP_PARTS & set(Path(rel).parts):
            continue
        if rel.startswith(DECLARED_PY2_PREFIXES):
            continue
        yield rel, REPO / rel


def test_every_maintained_python_file_parses_under_py3():
    n = 0
    for rel, path in _maintained_py_files():
        # The gate's contract is hard SyntaxErrors; legacy-adjacent files may
        # emit benign invalid-escape SyntaxWarnings that are not ours to fix.
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            py_compile.compile(str(path), doraise=True)
        n += 1
    # The maintained surface is nonempty — guards against the walk silently
    # degenerating (e.g. a prefix typo excluding everything).
    assert n >= 40, "only %d files walked — DECLARED_PY2_PREFIXES over-matches" % n
