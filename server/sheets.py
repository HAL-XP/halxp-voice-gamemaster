"""One sheet per character, read and written by every table it sits at (Alex, 15 Dec 2026, DND-e38: « Une seule fiche »).

Before, each table kept its own copy of a character and every write was copied to the owner's other tables (the last one written
won; the family table, outside the tables' folder, was left out; two games at once overwrote each other). Now a character that
belongs to an account lives in ONE file:

    <tables home>/persos/<account id>/<character id>.json

and each table where it sits keeps, in its characters folder, only a stub that says which sheet it is:

    {"fiche": "<account id>/<character id>", "id": ..., "compte": ..., "nom": ...}

Why per account and not per world instance: a character is its player's (Alex, 4 Dec 2026) and may go to tables of several
instances, the family table included; where it stands and on which day is per instance (server/worlds.py, Roster). Two players
may each have a « Brune »: the account is part of the key. A sheet nobody owns yet (made by the master, or kept for a Google
address) stays a whole file in its table's folder, as before; it moves to the store the moment it gets an owner.

Only with accounts and several tables (online); the family PC without accounts keeps whole files, untouched.
A whole file with an owner found at a table (written before 15 Dec 2026) is read as it is; the first write moves it to the store and
turns every copy of the same character at the other tables into a stub (tools/one_sheet.py does it for all at once, merging copies).
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Callable, Iterable

KEY = "fiche"
_ID = re.compile(r"^[a-z0-9][a-z0-9_-]{0,40}$")


def is_stub(d) -> bool:
    return isinstance(d, dict) and isinstance(d.get(KEY), str) and "/" in d[KEY] and len(d) <= 6


def _read(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


class Store:
    def __init__(self, home: Path, on: Callable[[], bool] = lambda: True):
        """`home`: the tables' folder (the store is its "persos" folder). `on()`: whether sheets are shared (accounts and several tables)."""
        self.home, self.on = home, on

    @property
    def root(self) -> Path:
        return self.home / "persos"

    def key(self, sheet: dict) -> str | None:
        """"<account>/<id>" for a sheet with an owner, None for one nobody owns."""
        owner, cid = sheet.get("compte"), str(sheet.get("id") or "")
        if owner in (None, "", 0) or not _ID.match(cid) or not re.fullmatch(r"[A-Za-z0-9_-]{1,40}", str(owner)):
            return None
        return f"{owner}/{cid}"

    def canonical(self, key: str) -> Path:
        owner, cid = key.split("/", 1)
        return self.root / owner / f"{cid}.json"

    # ---- reading ----------------------------------------------------------------------------------------------------
    def load(self, path: Path) -> dict | None:
        """The sheet a table's file stands for: the shared one for a stub, the file itself otherwise. None when unreadable."""
        d = _read(path)
        if not is_stub(d):
            return d if isinstance(d, dict) else None
        got = _read(self.canonical(d[KEY]))
        return got if isinstance(got, dict) else None

    def files(self, char_dir: Path) -> list[tuple[Path, dict]]:
        """(table file, sheet) for every character of a table, by file name."""
        out = []
        for p in sorted(char_dir.glob("*.json")) if char_dir.is_dir() else []:
            s = self.load(p)
            if s is not None:
                out.append((p, s))
        return out

    def sheets(self, char_dir: Path) -> list[dict]:
        return [s for _, s in self.files(char_dir)]

    def stub_key(self, path: Path) -> str | None:
        d = _read(path)
        return d[KEY] if is_stub(d) else None

    # ---- writing ----------------------------------------------------------------------------------------------------
    def save(self, path: Path, sheet: dict, elsewhere: Iterable[Path] = ()) -> Path:
        """Writes the sheet a table's file stands for. With an owner (and sharing on): the shared file, and a stub at the table; the
        whole copies of the same character at the other tables (`elsewhere`: their files of the same name) become stubs too.
        Returns the file written."""
        text = json.dumps(sheet, ensure_ascii=False, indent=1)
        key = self.key(sheet) if self.on() else None
        if not key:          # nobody's yet (or a stub whose sheet the master gave away by address): a whole file at this table
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
            return path
        target = self.canonical(key)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
        stub = self.stub(sheet, key)
        for p in [path, *elsewhere]:
            if p.resolve() != path.resolve():
                d = _read(p)
                if not isinstance(d, dict) or is_stub(d) or self.key({**d, "id": d.get("id") or p.stem}) != key:
                    continue          # another player's character with the same id, or already a stub
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(json.dumps(stub, ensure_ascii=False) + "\n", encoding="utf-8")
        return target

    @staticmethod
    def stub(sheet: dict, key: str) -> dict:
        return {KEY: key, "id": sheet.get("id"), "compte": sheet.get("compte"), "nom": sheet.get("nom", "")}

    def tables_of(self, key: str, homes: Iterable[Path]) -> list[Path]:
        """The table files (stubs) that stand for this shared sheet, in these characters folders."""
        cid = key.split("/", 1)[1]
        return [p for h in homes for p in [h / f"{cid}.json"] if p.exists() and self.stub_key(p) == key]

    def of_account(self, owner) -> list[dict]:
        """Every shared sheet of an account."""
        folder = self.root / str(owner)
        return [s for s in (_read(p) for p in sorted(folder.glob("*.json"))) if isinstance(s, dict)] if folder.is_dir() else []


class Locks:
    """A character plays in one game at a time (Alex, 15 Dec 2026, DND-e38: « Le joueur le reprend »): {sheet key: {"table", "nom", "depuis"}}
    in <tables>/parties.json, read again before each change. The lock drops by itself when the other table has no screen open (the
    tables check it: server/app.py, Table.held_elsewhere)."""

    def __init__(self, path: Path):
        self.path = path

    def all(self) -> dict[str, dict]:
        got = _read(self.path)
        return {k: v for k, v in got.items() if isinstance(v, dict)} if isinstance(got, dict) else {}

    def update(self, changes: dict[str, dict | None]) -> None:
        every = self.all()
        for k, v in changes.items():
            if v is None:
                every.pop(k, None)
            else:
                every[k] = v
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(every, ensure_ascii=False, indent=1), encoding="utf-8")
        tmp.replace(self.path)
