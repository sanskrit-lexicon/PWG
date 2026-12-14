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

from conftest import REPO, tracked_files

DECLARED_PREFIXES = (
    "misc/", "pwgissues/", "downloads/", "web/",
    "pwg_ls/pwg_dhaval/abbrvwork_v0/", "pwg_ls/pwg_dhaval/abbrvwork/",
    "pwg_ls1/", "pwg_ls/", "verbs01/", "verbs01a/",
)

pytestmark = pytest.mark.skipif(shutil.which("shellcheck") is None, reason="shellcheck not installed")


def test_maintained_shell_scripts_shellcheck_clean():
    # Tracked files only (conftest.tracked_files): this gate walked the
    # filesystem and went live-red in a dirty shared tree (untracked
    # pywork/*.sh) while CI stayed green — 14-12-2026 drain.
    sh_files = [str(REPO / rel) for rel in tracked_files(".sh")
                if not rel.startswith(DECLARED_PREFIXES)]
    assert sh_files, "maintained .sh walk came up empty — prefixes over-match?"
    proc = subprocess.run(["shellcheck", "-S", "error", *sh_files],
                          capture_output=True, text=True)
    assert proc.returncode == 0, proc.stdout + proc.stderr


def test_tracked_walk_ignores_untracked_files():
    """Pin: an untracked *.sh in the tree never enters the gate's walk."""
    try:
        subprocess.run(["git", "ls-files"], cwd=REPO, check=True,
                       capture_output=True)
    except Exception:
        pytest.skip("git unavailable — tracked_files falls back to rglob")
    probe = REPO / ".gate-probe-untracked.sh"
    try:
        probe.write_text("#!/bin/sh\ntrue\n", encoding="utf-8")
        assert ".gate-probe-untracked.sh" not in tracked_files(".sh")
    finally:
        probe.unlink(missing_ok=True)
