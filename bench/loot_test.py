"""No server needed: the treasure budget of a chapter (the rulebook's hoard, by tier of play), the count the table keeps of what the
GM hands out (coins, magic items, everyday objects), and containers that are scenery unless their note says what they hold."""
import asyncio, json, os, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ["DND_TTS"] = "off"
os.environ["DND_LIGHTS"] = "off"
from server import engines, treasure
from server.app import Table

results = {}


def check(name, ok, detail=""):
    results[name] = bool(ok)
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""), flush=True)


low, mid = [{"niveau": 3}] * 4, [{"niveau": 6}] * 3
b, c = treasure.budget(low), treasure.budget(mid)
check("levels 1 to 4: one hoard of 500 gold pieces, three magic items at most", b["po"] == 500 and b["magiques"] == 3 and b["poche"] == 10, str(b))
check("levels 5 to 10: one hoard of 4400 gold pieces, three magic items at most", c["po"] == 4400 and c["magiques"] == 3 and c["poche"] == 90, str(c))
check("the tiers of the book end at levels 4, 10, 16 and 20", [treasure.tier([{"niveau": n}])[2] for n in (4, 5, 10, 11, 16, 17, 20)] == [500, 4400, 4400, 36000, 36000, 330000, 330000])
check("the magic items of the four tiers add up to a hundred", sum(sum(v) for v in treasure.AWARDED.values()) == 100 and [sum(v) for v in treasure.AWARDED.values()] == [11, 34, 30, 25])
check("a purse counts in gold pieces", abs(treasure.gold({"po": 3, "pa": 12, "pc": 50}) - 4.7) < 1e-9)
check("a chest without a note is scenery, one with a note holds what it says, a door says nothing",
      treasure.thing_note("coffre", "") == ". Décor : rien d'utile dedans" and treasure.thing_note("coffre", "la recette") == ". la recette" and treasure.thing_note("porte", "") == "")

with tempfile.TemporaryDirectory() as tmp:
    folder = Path(tmp)
    for name in ("Roland", "Corvin"):
        (folder / f"{name.lower()}.json").write_text(json.dumps({"id": name.lower(), "nom": name, "niveau": 2, "po": 10, "pa": 0, "pc": 0, "inventaire": []}), encoding="utf-8")
    t = Table()
    t.char_dir, t.cast = folder, set()
    full = t.system_prompt("essai-la-cave-du-fanal")
    check("the budget is part of the GM's instructions", "# BUTIN" in full and "environ 500 pièces d'or" in full and "3 objets magiques au plus" in full)
    check("every container of the maps the GM reads is either described or marked as scenery",
          "Décor : rien d'utile dedans" in (sheets := "\n".join(t.board.place_sheet(p) for p in t.board._all_maps())) and "coffre de la patronne » (coffre, fermé) en [" in sheets.replace("verrouillé", "fermé"))

    t.notes_due = []
    t.keep_purses({"Roland": {"po": 10, "pa": 0, "pc": 0}})
    check("a purse sent again unchanged gives nothing", t.given["po"] == 0 and not t.notes_due, str(t.given))
    t.keep_purses({"Roland": {"po": 30, "pa": 5, "pc": 0}, "Corvin": {"po": 30, "pa": 0, "pc": 0}})
    check("forty gold pieces and five silver shared out: counted once, and the GM is told", abs(t.given["po"] - 40.5) < 1e-9 and len(t.notes_due) == 1 and "40 pièces d'or sur environ 500" in t.notes_due[0], str(t.notes_due))
    t.keep_purses({"Roland": {"po": 20, "pa": 5, "pc": 0}, "Corvin": {"po": 40, "pa": 0, "pc": 0}})
    check("coins passed from one character to another gain nothing", abs(t.given["po"] - 40.5) < 1e-9, str(t.given))
    t.keep_purses({"Corvin": {"po": 5, "pa": 0, "pc": 0}})
    check("coins spent give no room for more", abs(t.given["po"] - 40.5) < 1e-9, str(t.given))

    t.notes_due = []
    t.keep_loot({"Roland": [{"nom": "Potion de soins", "fiche": "Potion of Healing", "qte": 2}, {"nom": "Corde", "qte": 1}]})
    check("two potions and a rope: two magic items, one everyday object", t.given["magiques"] == 2 and t.given["ordinaires"] == 1, str(t.given))
    t.keep_loot({"Roland": [{"nom": "Potion de soins", "qte": -1}], "Corvin": [{"nom": "Potion de soins", "fiche": "Potion of Healing", "qte": 1}]})
    check("a potion handed to a friend gains nothing", t.given["magiques"] == 2, str(t.given))
    t.keep_loot({"Corvin": [{"nom": "Potion de soins", "qte": -1}]})
    check("a potion drunk gives no room for more", t.given["magiques"] == 2, str(t.given))
    t.notes_due = []
    t.keep_loot({"Corvin": [{"nom": "Sac sans fond", "fiche": "Bag of Holding", "qte": 1}]})
    told = [n for n in t.notes_due if n.startswith("(butin")]
    check("a third magic item: the GM is told the budget is reached", t.given["magiques"] == 3 and len(told) == 1 and "3 objets magiques sur 3 au plus" in told[0] and "Budget atteint : plus aucun objet magique" in told[0], str(told))
    bag = json.loads((folder / "corvin.json").read_text(encoding="utf-8"))["inventaire"]
    check("the objects are still written on the sheet as before", [i["nom"] for i in bag] == ["Sac sans fond"] and bag[0]["genre"] == "magique", str(bag))
    t.keep_loot({"Roland": [{"nom": f"Babiole {i}", "qte": 1} for i in range(4)]})
    check("past two everyday objects per character, the GM is told to stop", "plus d'objet ordinaire sur les fiches" in t.notes_due[-1], t.notes_due[-1])



async def game():
    """A whole turn through the table itself, with a written GM: what it hands out comes back to it in the next message."""
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        (folder / "characters").mkdir()
        (folder / "characters" / "roland.json").write_text(json.dumps({"id": "roland", "nom": "Roland", "niveau": 2, "po": 10, "pa": 0, "pc": 0, "inventaire": []}), encoding="utf-8")
        engines.Script.lines, engines.Script.heard = [
            '[MJ] La cave.\n[CARTE] {"lieu": "taverne"}\n[ETAT] {"scene": "La cave"}',
            '[MJ] Le coffre cède.\n[ETAT] {"argent": {"Roland": {"po": 50, "pa": 0, "pc": 0}}, "butin": {"Roland": [{"nom": "Potion de soins", "fiche": "Potion of Healing", "qte": 1}]}}',
            "[MJ] Bien."], []
        t = Table(folder=folder)
        await t.start("essai-la-cave-du-fanal")
        await t.play("J'ouvre le coffre.", "Roland")
        await t.play("Je regarde autour.", "Roland")
        last = engines.Script.heard[-1]
        check("in a real turn, the count reaches the GM with the next message of the table",
              "(butin, pour toi seul : donné dans ce chapitre 40 pièces d'or sur environ 500, 1 objet magique sur 3 au plus" in last, last[-900:])
        check("a new game starts its count again", (await t.reset(), await t.start("essai-la-cave-du-fanal"), t.given)[2] == treasure.fresh(), str(t.given))
        await t.reset()


os.environ["DND_ENGINE"] = "script"
asyncio.run(game())
print(f"RESULT {'PASS' if all(results.values()) else 'FAIL'} {sum(results.values())}/{len(results)}")
