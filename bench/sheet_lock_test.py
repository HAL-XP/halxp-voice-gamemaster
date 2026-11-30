"""No server needed: a sheet that follows the rules cannot have its level, class, species, background, saving throws, slots,
abilities or max hit points changed by hand through PUT /api/characters (Alex, 20 Nov: "il ne faudrait pas pouvoir changer de
niveau manuellement"). The level goes up by one, only to the level the GM granted in the game running; the table master's code
lets everything through; a new sheet is free; a subclass not chosen yet can be."""
import json, os, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ["DND_TTS"] = "off"
os.environ["DND_LIGHTS"] = "off"
os.environ.pop("DND_EDIT", None)
os.environ["DND_TABLE_CODE"] = "secret-test"
from fastapi.testclient import TestClient
from server import app as appmod

results = {}


def check(name, ok, detail=""):
    results[name] = bool(ok)
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""), flush=True)


base = {"nom": "Zora", "niveau": 3, "classe": "Guerrier", "sous_classe": "", "espece": "Humain", "historique": "Soldat", "sauvegardes": ["FOR", "CON"],
        "emplacements": {}, "caracteristiques": {"FOR": 16}, "modificateurs": {"FOR": 3}, "pv_max": 28, "maitrise": 2, "notes": "", "po": 10}
with tempfile.TemporaryDirectory() as tmp:
    t = appmod.table
    old_dir, old_state = t.char_dir, t.state
    t.char_dir = Path(tmp)
    t.state = {"started": False}
    try:
        c = TestClient(appmod.app)
        put = lambda body: c.put("/api/characters/zora", json=body).json()
        saved = lambda: json.loads((Path(tmp) / "zora.json").read_text(encoding="utf-8"))
        r = put({**base, "niveau": 8})
        check("a new sheet is free (creation)", saved()["niveau"] == 8)
        (Path(tmp) / "zora.json").write_text(json.dumps({**base, "id": "zora"}), encoding="utf-8")
        put({**base, "niveau": 7, "classe": "Magicien", "espece": "Elfe", "historique": "Sage", "sauvegardes": ["INT", "SAG"], "emplacements": {"1": 4},
             "caracteristiques": {"FOR": 20}, "pv_max": 90, "maitrise": 4, "notes": "mes notes", "sous_classe": "Maître de guerre"})
        s = saved()
        check("by hand: level, class, species, background, saves, slots, abilities, max HP and proficiency stay as they were",
              (s["niveau"], s["classe"], s["espece"], s["historique"], s["sauvegardes"], s["emplacements"], s["caracteristiques"], s["pv_max"], s["maitrise"])
              == (3, "Guerrier", "Humain", "Soldat", ["FOR", "CON"], {}, {"FOR": 16}, 28, 2), str(s))
        check("what the player may write still goes through: notes; a subclass not chosen yet", s["notes"] == "mes notes" and s["sous_classe"] == "Maître de guerre", str(s))
        put({**s, "sous_classe": "Champion"})
        check("a subclass once chosen stays", saved()["sous_classe"] == "Maître de guerre")
        t.state = {"started": True, "niveau": 4}
        put({**saved(), "niveau": 5, "pv_max": 50})
        check("two levels at once, even in a game: refused", saved()["niveau"] == 3 and saved()["pv_max"] == 28)
        put({**saved(), "niveau": 4, "pv_max": 36, "caracteristiques": {"FOR": 18}})
        check("one level, granted by the GM in the game running: the level and all that follows from it", (saved()["niveau"], saved()["pv_max"], saved()["caracteristiques"]) == (4, 36, {"FOR": 18}), str(saved()))
        put({**saved(), "niveau": 5})
        check("one level more than granted: refused", saved()["niveau"] == 4)
        t.state = {"started": False, "niveau": 5}
        put({**saved(), "niveau": 5})
        check("no game running: no level", saved()["niveau"] == 4)
        put({**saved(), "niveau": 9, "classe": "Druide", "_code": "faux"})
        check("a wrong master's code changes nothing", saved()["niveau"] == 4 and saved()["classe"] == "Guerrier")
        put({**saved(), "niveau": 9, "classe": "Druide", "_code": appmod.table_code()})
        check("the table master's code lets everything through, and is not written on the sheet", saved()["niveau"] == 9 and saved()["classe"] == "Druide" and "_code" not in saved(), str(saved()))
        put({**saved(), "po": 500, "pa": 9})
        check("the purse is not changed by hand (it stays 10 gold pieces)", saved()["po"] == 10 and "pa" not in saved(), str(saved()))
        t.state = {"started": True, "niveau": 10}
        put({**saved(), "niveau": 10, "po": 500})
        check("not even with a level taken", saved()["niveau"] == 10 and saved()["po"] == 10)
        t.keep_purses({"Zora": {"po": 42, "pa": 3, "pc": 0}})
        check("the GM's purse change still reaches the sheet", (saved()["po"], saved()["pa"]) == (42, 3), str(saved()))
        put({**saved(), "po": 7, "_code": appmod.table_code()})
        check("the table master's code changes the purse", saved()["po"] == 7)
        t.state = {"started": False}
        os.environ["DND_EDIT"] = "libre"
        put({**saved(), "niveau": 2})
        check("a table in free editing lets the level change", saved()["niveau"] == 2)
        os.environ.pop("DND_EDIT")
        # the table master's code (POST /api/unlock): a wrong one is refused and the answer never carries the code (7b82664 had moved
        # the route onto table_code(), which answered every POST with the code itself; caught by bench/edit_lock_test.py)
        wrong, right = c.post("/api/unlock", json={"code": "0000x"}), c.post("/api/unlock", json={"code": appmod.table_code()})
        check("a wrong master code is refused, the right one opens, and the code is never sent back",
              wrong.status_code == 403 and right.status_code == 200 and right.json() == {"ok": True} and appmod.table_code() not in wrong.text + right.text,
              f"{wrong.status_code} {right.status_code} {right.text[:60]}")
    finally:
        t.char_dir, t.state = old_dir, old_state

bad = [k for k, v in results.items() if not v]
print(f"RESULT {'PASS' if not bad else 'FAIL'} {len(results) - len(bad)}/{len(results)}")
sys.exit(1 if bad else 0)
