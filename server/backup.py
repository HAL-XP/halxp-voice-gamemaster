"""Copies of what a table cannot lose: its character sheets and its campaigns (the story so far, the game in progress).

A copy is taken when a game starts and when it ends, and by hand with `python -m server.backup`. Each copy is a dated
folder under runtime/sauvegardes/ (never committed) and, when DND_BACKUP_DIR names a folder, a second one there, meant to
sit on another disk. Nothing is ever moved or deleted from the table's own files; only the oldest copies are pruned.
"""
import datetime as dt
import os
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KEEP = 60


def sources(char_dir: Path, shared: Path | None = None) -> list[Path]:
    """The folders a table owns: its sheets, and its campaigns next to them; and the shared sheets its stubs stand for (DND-e38: one sheet
    per character, server/sheets.py), when given."""
    return [p for p in (char_dir, char_dir.parent / "campaigns", shared) if p and p.is_dir()]


def snapshot(char_dir: Path, why: str = "manuel", shared: Path | None = None) -> list[Path]:
    """Copy the table's sheets and campaigns. Returns the folders written (empty when there was nothing to copy)."""
    found = sources(char_dir, shared)
    if not found or not any(any(src.rglob("*.json")) for src in found):
        return []
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S") + "-" + "".join(c for c in why if c.isalnum())[:20]
    homes = [ROOT / "runtime" / "sauvegardes"] + ([Path(os.environ["DND_BACKUP_DIR"])] if os.environ.get("DND_BACKUP_DIR") else [])
    written = []
    for home in homes:
        try:
            dest = home / stamp
            for src in found:
                shutil.copytree(src, dest / src.name, dirs_exist_ok=True)
            written.append(dest)
            old = sorted(p for p in home.iterdir() if p.is_dir() and p.name[:8].isdigit())[:-KEEP]
            for p in old:                     # only folders this module named, and only the oldest
                shutil.rmtree(p, ignore_errors=True)
        except OSError as e:                  # a full or missing disk must never stop a game
            print(f"sauvegarde impossible dans {home} : {e}", file=sys.stderr)
    return written


if __name__ == "__main__":
    chars = Path(os.environ["DND_CHARS"]) if os.environ.get("DND_CHARS") else ROOT / "data" / "characters"
    for folder in snapshot(chars, sys.argv[1] if len(sys.argv) > 1 else "manuel") + snapshot(ROOT / "data" / "essai" / "characters", "essai"):
        print("copie :", folder, "|", sum(1 for _ in folder.rglob("*.json")), "fichiers")
