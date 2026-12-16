"""Split up, then join again in the open world (DND-e38, docs/plan_separer_rejoindre.html, Alex 15 Dec 2026), no server, no network.

Each character of a world instance keeps its own place on the map, its own day and what it knows (mondes/<id>/persos.json); the day
moves on every table, the books or not; bastion turns follow the character's own day (never twice for two tables). Old campaigns give
their place to characters that have none. Prints PASS/FAIL lines, ends with RESULT PASS or RESULT FAIL; exit code 0 or 1."""
import asyncio
import json
import os
import sys
import tempfile
from pathlib import Path

HOME = Path(tempfile.mkdtemp(prefix="dnd-splitjoin-"))
os.environ.update({"DND_TABLES_DIR": str(HOME / "tables"), "DND_CHARS": str(HOME / "famille"), "DND_ACCOUNTS": "on", "DND_TABLES": "multi",
                   "DND_TTS": "off", "DND_LIGHTS": "off"})
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from server import app as srv  # noqa: E402
from server.app import Table, WORLDS  # noqa: E402

results = {}


def check(name, ok, detail=""):
    results[name] = bool(ok)
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""), flush=True)


T = HOME / "tables"
ALEX, MATHIS = 1, 2


def sheet(tid, cid, nom, compte, **more):
    srv.write_sheet(T / tid / "characters" / f"{cid}.json", {"id": cid, "nom": nom, "compte": compte, "classe": "Guerrier", "niveau": 3, **more})


def begin(t: Table, names, campaign=None) -> list[str]:
    """What Table.start does for the world, without a GM."""
    t.cast, t.campaign = set(names), campaign
    t.state = {"started": True, "scene": "", "combat": None, "hp": {}, "adventure": "monde-ouvert", "jour": (campaign or {}).get("jour") or 0}
    t.world.open("monde-ouvert", (campaign or {}).get("monde"))
    t.use_world()
    t.migrate_positions()
    return t.join_world(list(names), start=True)


def rec(t: Table, cid, compte):
    return t.roster.get(f"{compte}/{cid}") or {}


def at(r, mid="terres"):
    return ((r.get("cartes") or {}).get(mid) or {}).get("groupe")


async def main():
    for tid in ("table-alex", "table-mathis", "livres"):
        (T / tid / "characters").mkdir(parents=True)
    (HOME / "famille").mkdir()
    sheet("table-alex", "tao", "Tao", ALEX)
    sheet("table-alex", "brune", "Brune", MATHIS)
    A = Table("table-alex", {"name": "Table d'Alex", "rules": "srd"}, T / "table-alex")
    begin(A, ["Tao", "Brune"])
    r = rec(A, "brune", MATHIS)
    check("1. a game in the open world writes where each character stands, its day, what it knows, and its table",
          at(r) == {"lieu": "brumesel"} and r.get("jour") == 0 and "terres" in r["cartes"]["terres"]["connu"]["cartes"] and r.get("table") == "table-alex",
          json.dumps(r, ensure_ascii=False)[:300])
    check("   in its world instance's own file", (T / "mondes" / "terres" / "persos.json").exists())
    A.world.apply({"voyage": {"vers": "Haut-Corn"}})
    A.world.apply({"jour": 2})
    await A.pass_days(2)
    A.positions_keep()
    r = rec(A, "tao", ALEX)
    check("2. a journey moves every character of the game: place and day (a table without the books: the day moves too)",
          at(r) == {"lieu": "hautcorn"} and r.get("jour") == 2 and A.state.get("jour") == 2, json.dumps({"at": at(r), "jour": r.get("jour"), "state": A.state.get("jour")}))
    await A.bastion_line({"jours": 1})
    check("   « du temps passe » ([BASTION] jours) moves the day on a table without bastions, with no word about bastions",
          rec(A, "tao", ALEX).get("jour") == 3 and not any("bastion" in n for n in A.notes_due), str(A.notes_due))

    # ---- bastion turns on the character's own day ----
    told = []
    srv.bastion.turn = lambda rules, sh, day, present, rng: told.append((sh.get("nom"), day)) or [f"tour de {sh.get('nom')}"]
    L = Table("livres", {"name": "Table des livres", "rules": "books"}, T / "livres")
    sheet("livres", "ysolde", "Ysolde", ALEX, bastion={"nom": "Tour"})
    L.roster.update({f"{ALEX}/ysolde": {"nom": "Ysolde", "jour": 6, "cartes": {"terres": {"groupe": {"lieu": "brumesel"}, "connu": {}}}}})
    L._owners = lambda: [(T / "livres" / "characters" / "ysolde.json", srv.read_sheet(T / "livres" / "characters" / "ysolde.json"))]
    begin(L, ["Ysolde"])
    check("3. at the start the table takes the character's own day (6)", L.day_exact() == 6, str(L.day_exact()))
    told.clear()
    await L.pass_days(2)
    check("   two days later (6 → 8) its bastion turn falls once, on its own clock", [n for n, _ in told] == ["Ysolde"], str(told))
    told.clear()
    await L.pass_days(2)
    check("   and not again before day 14", told == [], str(told))

    # ---- old campaigns: a character with no place takes the last one it played ----
    (T / "table-mathis" / "campaigns").mkdir(parents=True)
    (T / "table-mathis" / "campaigns" / "les-terres.json").write_text(json.dumps({"id": "les-terres", "nom": "Les Terres", "aventure": "monde-ouvert", "jour": 9,
        "monde": {"monde": "terres", "groupe": {"lieu": "claviere"}, "connu": {"lieux": ["claviere"], "routes": ["col-claviere"], "cartes": ["terres"]}},
        "seances": [{"etat_fin": {"joueurs": ["Galen"]}}]}, ensure_ascii=False), encoding="utf-8")
    sheet("table-mathis", "galen", "Galen", MATHIS)
    M = Table("table-mathis", {"name": "Table de Mathis", "rules": "srd"}, T / "table-mathis")
    begin(M, ["Galen"])
    r = rec(M, "galen", MATHIS)
    check("4. a character of a game begun before 15 Dec 2026 takes its last campaign's place and day",
          at(r) == {"lieu": "claviere"} and r.get("jour") == 9 and "col-claviere" in r["cartes"]["terres"]["connu"]["routes"], json.dumps(r, ensure_ascii=False)[:300])
    check("   and the group with it, on its day", M.world.party == {"lieu": "claviere"} and M.day_exact() == 9, str([M.world.party, M.day_exact()]))
    await M.reset()

    # ---- split up, travel apart, join again (the plan's story: Mathis and Alex at one table; Mathis goes his own way for 3 days) ----
    class Screen:
        def __init__(self):
            self.got = []

        async def send_json(self, m):
            self.got.append(m)

    def seat(t: Table, names, account):
        ws = Screen()
        t.clients.add(ws)
        t.devices[ws] = {"seat": list(names), "id": f"ecran-{account}", "account": account}
        srv.registry.live[t.id] = t
        return ws

    A.clients, A.devices = set(), {}
    sa, sb = seat(A, ["Tao"], ALEX), seat(A, ["Brune"], MATHIS)
    A.lock()
    check("5. a game locks its characters (one game at a time)", srv.LOCKS.all().get(f"{MATHIS}/brune", {}).get("table") == "table-alex")
    await A.part_ways("Brune", by_gm=True)
    r = rec(A, "brune", MATHIS)
    check("6. « Partir de mon côté »: Brune leaves the game where and when the group is, the group stays",
          "Brune" not in A.cast and at(r) == {"lieu": "hautcorn"} and r.get("jour") == 3 and A.world.party == {"lieu": "hautcorn"}, json.dumps([sorted(A.cast), at(r), r.get("jour")]))
    check("   her screen is offered her own table; the GM gets a note; the lock is gone",
          any(m.get("type") == "parti" and m.get("nom") == "Brune" for m in sb.got) and any("Brune quitte le groupe à Haut-Corn, jour 3, et part de son côté" in n for n in A.rule_notes)
          and f"{MATHIS}/brune" not in srv.LOCKS.all(), str(A.rule_notes[-1:]))
    (T / "perso-mathis" / "characters").mkdir(parents=True)
    srv.write_sheet(T / "perso-mathis" / "characters" / "brune.json", srv.read_sheet(T / "table-alex" / "characters" / "brune.json"))
    P = Table("perso-mathis", {"name": "Table perso de Mathis", "rules": "srd"}, T / "perso-mathis")
    sp = seat(P, ["Brune"], MATHIS)
    begin(P, ["Brune"])
    P.lock()
    check("7. on her own table she starts where and when she was, with what the group knew",
          P.world.party == {"lieu": "hautcorn"} and P.day_exact() == 3 and set(A.world.known["routes"]) <= set(P.world.known["routes"]), str([P.world.party, P.day_exact()]))
    held = A.held_elsewhere({"Brune"})
    check("8. while she plays there, Alex's table cannot take her", [h["table"] for h in held] == ["Table perso de Mathis"], str(held))
    for goal, d in (("Pas des Bornes", 2), ("Hautemure", 1)):
        P.world.apply({"voyage": {"vers": goal}})
        P.world.apply({"arrive": True})
        await P.pass_days(d)
        P.positions_keep()
    await A.pass_days(1)
    check("   she walks 3 days to Hautemure (day 6) while Alex's table plays one day (day 4)",
          at(rec(P, "brune", MATHIS)) == {"lieu": "hautemure"} and rec(P, "brune", MATHIS)["jour"] == 6 and A.day_exact() == 4)
    known_there = set(P.world.known["lieux"])
    await P.reset()
    check("   her game ended: the lock is gone", f"{MATHIS}/brune" not in srv.LOCKS.all())
    A.rule_notes = []
    sb.got.clear()
    A.devices[sb]["seat"] = ["Brune"]
    await A.join("Brune")
    notes = " ".join(A.rule_notes)
    check("9. « Route faite, jours ajoutés »: she joins from Hautemure, 3 days of known road added to her day (6 + 3 = 9)",
          "par la route depuis Hautemure : 3 jours" in notes, notes[:400])
    check("   « Jour le plus avancé »: the table moves to day 9, Tao waited 5 days (free time told to the GM)",
          A.day_exact() == 9 and "jour 9" in notes and "Tao a attendu 5 jours" in notes, str(A.day_exact()))
    check("   what each knew of the map is the group's", known_there <= set(A.world.known["lieux"]))
    check("   both stand at Haut-Corn on day 9, Brune playing here again", at(rec(A, "brune", MATHIS)) == {"lieu": "hautcorn"} and rec(A, "tao", ALEX)["jour"] == 9
          and srv.LOCKS.all().get(f"{MATHIS}/brune", {}).get("table") == "table-alex")
    others = A.world_view().get("autres") or []
    check("10. the world map shows the other characters of the world, greyed at their place", any(o["nom"] == "Galen" and o["lieu"] == "Clavière" and o["point"] for o in others)
          and not any(o["nom"] in ("Tao", "Brune") for o in others), str(others))
    # « Le reprendre »: her own table wants her back while Alex's plays with her
    begin(P, ["Brune"])
    check("11. her own table now finds her playing at Alex's", [h["table"] for h in P.held_elsewhere({"Brune"})] == ["Table d'Alex"])
    await A.taken_back("Brune", P.label)
    srv.LOCKS.update({f"{MATHIS}/brune": None})
    check("    « Le reprendre »: she leaves Alex's game, its GM learns it with the next message, the screen there unticks her",
          "Brune" not in A.cast and any("l'a repris pour jouer à la table « Table perso de Mathis »" in n for n in A.rule_notes)
          and any(m.get("type") == "seat" and m.get("refused") == ["Brune"] for m in sb.got), str(A.rule_notes[-1:]))
    P.lock({"Brune"})
    A.clients.clear()
    srv.write_sheet(T / "perso-mathis" / "characters" / "tao.json", srv.read_sheet(T / "table-alex" / "characters" / "tao.json"))
    srv.LOCKS.update({f"{ALEX}/tao": {"table": "table-alex", "nom": "Table d'Alex"}})
    check("12. a lock drops by itself when its table has no screen open (Tao, at Alex's table nobody looks at, brought to Mathis's)", P.held_elsewhere({"Tao"}) == [] and f"{ALEX}/tao" not in srv.LOCKS.all())


try:
    asyncio.run(main())
finally:
    import shutil
    shutil.rmtree(HOME, ignore_errors=True)

bad = [k for k, v in results.items() if not v]
print(f"RESULT {'PASS' if not bad else 'FAIL'} {len(results) - len(bad)}/{len(results)}")
sys.exit(1 if bad else 0)
