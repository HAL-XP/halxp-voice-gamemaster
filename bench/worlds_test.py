"""The world's memory shared by tables, in instances (no server, no network).

Alex, 14 Dec 2026: « un seul monde partagé » (what a group makes true on its table, the family table's GM knows), then « encapsuler la
mémoire du monde, pour qu'on puisse aussi avoir une autre instance du monde ». Two tables in Les Terres share the Dormants and the
chronicle; a third in a new instance shares nothing. Prints PASS/FAIL lines, ends with RESULT PASS or RESULT FAIL; exit code 0 or 1.
"""
import json
import os
import sys
import tempfile
from pathlib import Path

HOME = Path(tempfile.mkdtemp(prefix="dnd-worlds-"))
os.environ["DND_TABLES_DIR"] = str(HOME)          # before the import: the instances live under the test's own tables folder
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from server import worlds  # noqa: E402
from server.app import Table, WORLDS  # noqa: E402

results = {}


def check(name, ok, detail=""):
    results[name] = bool(ok)
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""), flush=True)


try:
    check("the instances live in the tables' folder", WORLDS.home == HOME / "mondes", str(WORLDS.home))
    # before 14 Dec 2026 each table kept its own Dormants: the shared world starts from the most advanced
    for tid, entries in (("a", 1), ("b", 3)):
        (HOME / tid / "characters").mkdir(parents=True)
        (HOME / tid / "monde_meta.json").write_text(json.dumps({"feu": entries, "mer": 0, "presages": [], "journal": [{"puissance": "feu"}] * entries}), encoding="utf-8")
    (HOME / "c" / "characters").mkdir(parents=True)
    for tid, name in (("a", "Table de famille"), ("b", "Table de Mathis"), ("c", "Table d'essai")):
        (HOME / tid / "characters" / "hero.json").write_text(json.dumps({"id": "hero", "nom": f"Héros {tid}", "niveau": 2}, ensure_ascii=False), encoding="utf-8")
    A = Table("a", {"name": "Table de famille"}, HOME / "a")
    check("the shared world took the most advanced table's Dormants", json.loads((HOME / "mondes" / "terres" / "monde_meta.json").read_text(encoding="utf-8"))["feu"] == 3)
    B = Table("b", {"name": "Table de Mathis"}, HOME / "b")
    check("two tables play in Les Terres by default", A.world_id == B.world_id == "terres" and A.chronicle.path == B.chronicle.path)
    for t in (A, B):
        t.cast = {s for s in [f"Héros {t.id}"]}
        t.state["adventure"] = "monde-ouvert"
        t.world.open("monde-ouvert")
        t.meta_on = t.meta.applies("monde-ouvert")
        t.meta.load()
    B.world_facts({"fait": "Haut-Corn est délivré de ses loups"})
    B.world_facts({"contrat_fait": "Le pont de corde"})
    prompt = A.system_prompt("monde-ouvert")
    check("what one table made true, the other table's GM reads", "Haut-Corn est délivré de ses loups" in prompt and "Table de Mathis" in prompt, prompt[prompt.find("CE QUI EST VRAI"):][:300])
    check("a contract done is in the chronicle with who did it", "Contrat « Le pont de corde » mené à bien par Héros b" in prompt)
    check("the GM is told how to state a fact", '"fait"' in prompt)
    B.world_facts({"fait": "Haut-Corn est délivré de ses loups"})
    check("the same fact said again is kept once", sum(f["fait"].startswith("Haut-Corn") for f in A.chronicle.facts()) == 1)
    A.meta.apply({"feu": 1, "raison": "essai A"})
    B.meta.apply({"mer": 2, "raison": "essai B"})          # B loaded before A moved it: it reads again before changing
    state = json.loads(B.meta.path.read_text(encoding="utf-8"))
    check("the Dormants move for both tables, neither undoing the other", state["feu"] == 4 and state["mer"] == 2, str({k: state[k] for k in ("feu", "mer")}))

    wid = WORLDS.create("Les Terres d'Emma")
    check("a new instance has an id and a name", wid == "les-terres-d-emma" and WORLDS.name(wid) == "Les Terres d'Emma" and WORLDS.exists(wid))
    worlds.choose(HOME / "c", wid)
    C = Table("c", {"name": "Table d'essai"}, HOME / "c")
    C.state["adventure"] = "monde-ouvert"
    C.world.open("monde-ouvert")
    C.meta_on = C.meta.applies("monde-ouvert")
    C.meta.load()
    other = C.system_prompt("monde-ouvert")
    check("a table in another instance reads none of it", C.world_id == wid and "table « Table de Mathis » : Haut-Corn" not in other and "(rien encore)" in other and "LES TERRES D'EMMA" in other,
          str([C.world_id, "Haut-Corn est délivré" in other, "LES TERRES D'EMMA" in other]))
    start = json.loads((ROOT / "data" / "meta_terres.json").read_text(encoding="utf-8"))["depart"]
    check("and its Dormants start where the world's content starts them", C.meta.s.get("feu") == start["feu"] and C.meta.path != A.meta.path, str(C.meta.s.get("feu")))
    check("the list of instances: the shared one first", [w["id"] for w in WORLDS.all()] == ["terres", wid])
    worlds.choose(HOME / "c", "nimporte-quoi")
    C.use_world()
    check("an unknown instance falls back to Les Terres", C.world_id == "terres")
finally:
    import shutil
    shutil.rmtree(HOME, ignore_errors=True)

bad = [k for k, v in results.items() if not v]
print(f"RESULT {'PASS' if not bad else 'FAIL'} {len(results) - len(bad)}/{len(results)}")
sys.exit(1 if bad else 0)
