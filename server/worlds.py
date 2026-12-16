"""The world's memory, shared by tables, in instances (Alex, 14 Dec 2026: « un seul monde partagé », then « il faudrait encapsuler la
mémoire du monde, pour qu'on puisse aussi avoir une autre instance du monde »).

What a world remembers: how awake the two Dormants are (server/meta.py's state) and its chronicle, the facts every game master of a
table in that world reads (« Haut-Corn est délivré de ses loups », a contract done and by whom). A group's own journey (where it
stands on the map, what it knows) stays in its campaign: two groups are not in the same place.

Every table plays in « Les Terres » (the shared instance, id DEFAULT) unless it was made for another instance or its master picked one
in Settings; a new instance starts fresh (the Dormants asleep, no chronicle). Files: <tables folder>/mondes/<id>/info.json (its name),
monde_meta.json, chronique.json. A table's choice: <table folder>/monde.json, like its GM's model (choix_mj.json)."""
from __future__ import annotations

import datetime as dt
import json
import re
import shutil
import unicodedata
from pathlib import Path

DEFAULT = "terres"
DEFAULT_NAME = "Les Terres"
KEEP_FACTS, SHOWN_FACTS = 300, 40


def slug(name: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFD", str(name or "")).encode("ascii", "ignore").decode().lower()).strip("-")
    return s[:30]


class Instances:
    def __init__(self, tables_home: Path):
        self.home = tables_home / "mondes"

    def folder(self, wid: str) -> Path:
        wid = wid if re.fullmatch(r"[a-z0-9][a-z0-9-]{0,29}", wid or "") else DEFAULT
        return self.home / wid

    def exists(self, wid: str) -> bool:
        return wid == DEFAULT or (self.home / wid / "info.json").exists()

    def name(self, wid: str) -> str:
        if wid == DEFAULT:
            return DEFAULT_NAME
        try:
            return json.loads((self.home / wid / "info.json").read_text(encoding="utf-8")).get("nom") or wid
        except (OSError, ValueError):
            return wid

    def all(self) -> list[dict]:
        found = [DEFAULT] + sorted(p.parent.name for p in self.home.glob("*/info.json") if p.parent.name != DEFAULT)
        return [{"id": w, "nom": self.name(w)} for w in found]

    def create(self, name: str) -> str:
        """A new instance of the world, from nothing. Returns its id (an existing one of the same name is reused)."""
        name = " ".join(str(name or "").split())[:40]
        wid = slug(name)
        if not wid:
            raise ValueError("un monde a besoin d'un nom")
        if wid == DEFAULT:
            return DEFAULT
        folder = self.home / wid
        if not (folder / "info.json").exists():
            folder.mkdir(parents=True, exist_ok=True)
            (folder / "info.json").write_text(json.dumps({"nom": name, "cree": dt.date.today().isoformat()}, ensure_ascii=False) + "\n", encoding="utf-8")
        return wid

    def meta_file(self, wid: str, seeds: list[Path] = ()) -> Path:
        """The Dormants' state of an instance. The first time the shared one is asked for, it takes the most advanced of the tables'
        own (before 14 Dec 2026 each table kept its own), so nothing the family lived is lost."""
        path = self.folder(wid) / "monde_meta.json"
        if wid == DEFAULT and not path.exists():
            def weight(p: Path) -> int:
                try:
                    d = json.loads(p.read_text(encoding="utf-8"))
                    return len(d.get("journal") or []) + len(d.get("presages") or [])
                except (OSError, ValueError, AttributeError):
                    return -1
            best = max((p for p in seeds if p.exists()), key=weight, default=None)
            if best is not None and weight(best) > 0:
                path.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(best, path)
        return path

    def chronicle(self, wid: str) -> "Chronicle":
        return Chronicle(self.folder(wid) / "chronique.json")

    def roster(self, wid: str) -> "Roster":
        return Roster(self.folder(wid) / "persos.json")


class Roster:
    """Where each character of a world instance stands, on which day, what it knows of the map, and the game it plays in now (Alex,
    15 Dec 2026, DND-e38: split up and join again in the open world). File: mondes/<id>/persos.json, {key: record}, read again
    before each change (several tables write). The key: "<account>/<id>" for a character with an owner (server/sheets.py),
    "<table>:<id>" for one nobody owns.

    A record: {"nom", "portrait", "compte", "jour": the character's own day,
               "cartes": {world map id: {"groupe": {"lieu"} or {"route", "de", "a", "jour", "jours"}, "connu": {"lieux", "routes", "cartes"}}},
               "carte": the world map it was last on, "partie": {"table", "nom", "depuis"} while it plays, "table", "table_nom": its last table}"""

    def __init__(self, path: Path):
        self.path = path

    def all(self) -> dict[str, dict]:
        try:
            got = json.loads(self.path.read_text(encoding="utf-8"))
            return {k: v for k, v in got.items() if isinstance(v, dict)} if isinstance(got, dict) else {}
        except (OSError, ValueError):
            return {}

    def get(self, key: str) -> dict | None:
        return self.all().get(key)

    def update(self, changes: dict[str, dict]) -> dict[str, dict]:
        """Merge these records' fields into the file (a field set to None is removed). Returns the whole roster."""
        every = self.all()
        for key, fields in changes.items():
            rec = dict(every.get(key) or {})
            for k, v in fields.items():
                if v is None:
                    rec.pop(k, None)
                else:
                    rec[k] = v
            every[key] = rec
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(every, ensure_ascii=False, indent=1), encoding="utf-8")
        tmp.replace(self.path)
        return every


class Chronicle:
    """The facts of a world, from every table that plays in it, the latest last. Read again before each change: several tables write."""

    def __init__(self, path: Path):
        self.path = path

    def facts(self) -> list[dict]:
        try:
            got = json.loads(self.path.read_text(encoding="utf-8"))
            return [f for f in got if isinstance(f, dict) and f.get("fait")] if isinstance(got, list) else []
        except (OSError, ValueError):
            return []

    def add(self, fact: str, **where) -> bool:
        fact = " ".join(str(fact or "").split())[:240]
        if not fact:
            return False
        facts = self.facts()
        if any(f.get("fait") == fact for f in facts[-50:]):          # said again (another table, a later turn): once
            return False
        facts.append({"fait": fact, "date": dt.date.today().isoformat(), **{k: v for k, v in where.items() if v}})
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(facts[-KEEP_FACTS:], ensure_ascii=False, indent=1), encoding="utf-8")
        return True

    def section(self, world_name: str, table_name: str = "") -> str:
        """For the GM: the latest facts of the world, and how to add one."""
        facts = self.facts()[-SHOWN_FACTS:]
        lines = [f"# CE QUI EST VRAI DANS LE MONDE « {world_name.upper()} » (toutes les tables qui y jouent)", "",
                 "Ce monde est partagé : d'autres tables y jouent avec d'autres groupes. Ce qui suit s'y est passé, chez elles ou ici ; c'est vrai pour "
                 "tout le monde. Un lieu délivré reste délivré, un PNJ mort reste mort, un contrat fait n'est plus à prendre (les gens en parlent, ils "
                 "savent qui l'a fait). Ne raconte pas ce qui ne concerne pas le groupe ; sers-t'en en rumeur, en souvenir d'un PNJ, en conséquence.", ""]
        lines += [f"- {f['date']}" + (f", table « {f['table']} »" if f.get("table") else "") + f" : {f['fait']}" for f in facts] or ["(rien encore)"]
        lines += ["", "Quand le groupe change durablement le monde (un lieu délivré ou détruit, un PNJ important mort ou sauvé, une faction gagnée ou "
                  "perdue, un objet célèbre pris), écris-le en une phrase courte : `[MONDE] {\"fait\": \"Haut-Corn est délivré de ses loups par Brune et Tao\"}`. "
                  "Au plus deux ou trois par séance, seulement ce qui compte pour les autres tables ; jamais un détail de combat."]
        return "\n".join(lines)


def chosen(table_folder: Path) -> str:
    try:
        return json.loads((table_folder / "monde.json").read_text(encoding="utf-8")).get("monde") or DEFAULT
    except (OSError, ValueError, AttributeError):
        return DEFAULT


def choose(table_folder: Path, wid: str) -> None:
    table_folder.mkdir(parents=True, exist_ok=True)
    (table_folder / "monde.json").write_text(json.dumps({"monde": wid}) + "\n", encoding="utf-8")
