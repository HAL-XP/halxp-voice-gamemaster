"""Several tables on one server.

The family table is the server's own: its addresses, its files and its settings are what they always were. When the
server is started with DND_TABLES=multi, more tables can be made. Each has its own address (/t/<id>/...), its own folder
(data/tables/<id>/: characters, campaigns, custom items, journals), its own rules and its own model, and none sees another.

The list of tables and their settings is kept in a small SQLite file (data/tables/registre.sqlite). A table's game lives
in memory only while it is used.
"""
import json
import os
import re
import secrets
import sqlite3
import unicodedata
from contextvars import ContextVar
from pathlib import Path

from . import names

MULTI = os.environ.get("DND_TABLES") == "multi"
OWN_SYSTEMS: set[str] = set()          # the family's own light rules systems (server/prive/), set by server/app.py
ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{2,50}$")
RULES = ("srd", "books")
current: ContextVar = ContextVar("table")          # the table a request is about


class Registry:
    def __init__(self, home: Path, make):
        """`home`: the folder of the tables. `make(tid, settings, folder)` builds the game object of one table."""
        self.home, self.make = home, make
        self.live: dict[str, object] = {}

    def _db(self) -> sqlite3.Connection:
        self.home.mkdir(parents=True, exist_ok=True)
        db = sqlite3.connect(self.home / "registre.sqlite")
        db.execute("create table if not exists tables (id text primary key, nom text not null, reglages text not null, cree text not null default current_timestamp)")
        return db

    def list(self) -> list[dict]:
        with self._db() as db:
            return [{"id": i, **names.settings({"name": n, **json.loads(r)}), "created": c, "active": i in self.live} for i, n, r, c in db.execute("select id, nom, reglages, cree from tables order by cree, id")]

    def settings(self, tid: str) -> dict | None:
        if not ID_RE.match(tid or ""):
            return None
        with self._db() as db:
            row = db.execute("select nom, reglages from tables where id = ?", (tid,)).fetchone()
        return names.settings({"name": row[0], **json.loads(row[1])}) if row else None

    def create(self, name: str, rules: str = "srd", engine: str | None = None, model: str | None = None, effort: str | None = None,
               systeme: str | None = None, atelier: int | None = None) -> dict:
        name = " ".join(str(name or "").split())[:60]
        if not name:
            raise ValueError("une table a besoin d'un nom")
        rules = names.RULES.get(rules, rules)
        if rules not in RULES:
            raise ValueError(f"règles inconnues : {rules!r}")
        slug = re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFD", name).encode("ascii", "ignore").decode().lower()).strip("-")[:30] or "table"
        tid = f"{slug}-{secrets.token_hex(3)}"
        if systeme not in (None, "", "dnd5", "pf2", *OWN_SYSTEMS):
            raise ValueError(f"système inconnu : {systeme!r}")
        # a Pathfinder table says so (Alex, 4 Dec 2026: the rules are chosen before the tables); without it, a table plays D&D
        # atelier: an account's own workshop, where its characters are made before any table (Alex, 13 Dec 2026)
        chosen = {k: v for k, v in {"rules": rules, "engine": engine, "model": model, "effort": effort, "systeme": systeme if systeme == "pf2" or systeme in OWN_SYSTEMS else None,
                                    "atelier": atelier}.items() if v}
        with self._db() as db:
            db.execute("insert into tables (id, nom, reglages) values (?, ?, ?)", (tid, name, json.dumps(chosen, ensure_ascii=False)))
        (self.home / tid / "characters").mkdir(parents=True, exist_ok=True)
        return {"id": tid, "name": name, **chosen}

    def get(self, tid: str):
        """The game object of a table, built the first time it is asked for; None when no such table exists."""
        if tid in self.live:
            return self.live[tid]
        chosen = self.settings(tid)
        if chosen is None:
            return None
        self.live[tid] = self.make(tid, chosen, self.home / tid)
        return self.live[tid]


class Current:
    """Stands where the single table used to stand: every attribute is the one of the table the request is about."""
    def __init__(self, default):
        object.__setattr__(self, "_default", default)

    def _table(self):
        return current.get(self._default)

    def __getattr__(self, name):
        return getattr(self._table(), name)

    def __setattr__(self, name, value):
        setattr(self._table(), name, value)


def prefixed(app, registry: Registry):
    """ASGI wrapper: /t/<id>/anything is `anything` asked of that table. Other addresses are the family table's, as always."""
    async def wrapped(scope, receive, send):
        if scope["type"] in ("http", "websocket") and scope.get("path", "").startswith("/t/"):
            tid, _, rest = scope["path"][3:].partition("/")
            found = registry.get(tid) if MULTI else None
            if found is None:
                if scope["type"] == "websocket":
                    await send({"type": "websocket.close", "code": 4404})
                else:
                    await send({"type": "http.response.start", "status": 404, "headers": [(b"content-type", b"text/plain; charset=utf-8")]})
                    await send({"type": "http.response.body", "body": "Cette table n'existe pas.".encode("utf-8")})
                return
            scope = dict(scope, path="/" + rest, raw_path=("/" + rest).encode("utf-8"))
            token = current.set(found)
            try:
                await app(scope, receive, send)
            finally:
                current.reset(token)
            return
        await app(scope, receive, send)
    return wrapped
