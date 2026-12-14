"""No tracked text file carries a UTF-8 BOM.

Bughunt 14-12-2026 V6: the changefile contract mandates UTF-8 no BOM and the
post-write hook enforces it for agent writes only — nothing guarded the repo
itself. Census 14-12-2026: 0 of 3,223 tracked text files carry a BOM, so this
gate is strict with no allowlist. BOM only: full decode is deliberately NOT
checked here (the cp1252-era originals are legitimately non-UTF-8).
"""
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
BOM = b"\xef\xbb\xbf"
TEXT_SUFFIXES = (".txt", ".tsv", ".md", ".py", ".sh", ".yml", ".yaml", ".xml", ".json", ".csv")


def _tracked_text_files():
    out = subprocess.run(["git", "-C", str(REPO), "ls-files"],
                         capture_output=True, text=True, check=True).stdout.splitlines()
    for rel in out:
        if rel.endswith(TEXT_SUFFIXES):
            yield REPO / rel


def test_no_tracked_text_file_starts_with_bom():
    bad = []
    for path in _tracked_text_files():
        with open(path, "rb") as f:
            if f.read(3) == BOM:
                bad.append(path.relative_to(REPO).as_posix())
    assert not bad, "%d tracked text file(s) start with a UTF-8 BOM: %s" % (len(bad), bad[:10])
