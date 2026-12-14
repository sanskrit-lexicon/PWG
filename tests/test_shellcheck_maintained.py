"""shellcheck gate for the maintained shell surface.

Bughunt 14-12-2026 V4: H7788 fixed SC2164 at 19 sites by hand; this gate keeps
the maintained *.sh files shellcheck-error-clean. The maintained set is the
walk of every *.sh outside the declared-py2/archive prefixes (mirrors
tests/test_repo_py_compile.py); today that is pwg_ls2/ramayana0's redo driver.
Skipped on boxes without the shellcheck binary (CI wiring via a shellcheck
action is deferred in the ledger — the local gate is the pin).
"""
import shutil
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]

DECLARED_PREFIXES = (
    "misc/", "pwgissues/", "downloads/", "web/",
    "pwg_ls/pwg_dhaval/abbrvwork_v0/", "pwg_ls/pwg_dhaval/abbrvwork/",
    "pwg_ls1/", "pwg_ls/", "verbs01/", "verbs01a/",
)

pytestmark = pytest.mark.skipif(shutil.which("shellcheck") is None, reason="shellcheck not installed")


def test_maintained_shell_scripts_shellcheck_clean():
    sh_files = []
    for path in sorted(REPO.rglob("*.sh")):
        if {"__pycache__", ".git"} & set(path.parts):
            continue
        rel = path.relative_to(REPO).as_posix()
        if not rel.startswith(DECLARED_PREFIXES):
            sh_files.append(str(path))
    assert sh_files, "maintained .sh walk came up empty — prefixes over-match?"
    proc = subprocess.run(["shellcheck", "-S", "error", *sh_files],
                          capture_output=True, text=True)
    assert proc.returncode == 0, proc.stdout + proc.stderr
