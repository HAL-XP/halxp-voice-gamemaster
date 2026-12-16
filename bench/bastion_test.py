"""Bastions (DMG 2024, chapter 8; DND-1a0), without a server: the rules data, who may have which facility, a sheet saved by a screen
that cannot touch the table's part, bastion turns with the orders carried out at home and the Maintain order with an event away, every
event's dice, the GM's [BASTION] lines, and the days of travel that count.
Usage: python bench/bastion_test.py"""
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from server import bastion
from server.brain import parse_line

results = {}


def check(name, ok, detail=""):
    results[name] = bool(ok)
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""), flush=True)


R = bastion.Rules(ROOT / "data" / "bastion.json")
check("the rules load: 29 special facilities, 11 events, a turn every 7 days", len(R.facilities) == 29 and len(R.data["evenements"]) == 11 and R.turn == 7,
      f"{len(R.facilities)} facilities")
cover = sorted((e["de"], e["a"]) for e in R.data["evenements"])
check("the events cover 1 to 100 with no gap", cover[0][0] == 1 and cover[-1][1] == 100 and all(a[1] + 1 == b[0] for a, b in zip(cover, cover[1:])), str(cover))
check("every facility has a level, a space, hirelings and names in both languages",
      all(f.get("niveau") in (5, 9, 13, 17) and f.get("espace") in R.data["espaces"] and f.get("employes") and f.get("fr") and f.get("en") for f in R.facilities.values()),
      str([f["id"] for f in R.facilities.values() if f.get("niveau") not in (5, 9, 13, 17) or f.get("espace") not in R.data["espaces"]]))
orders = set(R.data["ordres"])
check("every option belongs to an order its facility has", all(o.get("ordre") in orders and o.get("ordre") in f.get("ordres", []) for f in R.facilities.values() for o in f.get("options") or []),
      str([(f["id"], o.get("id"), o.get("ordre")) for f in R.facilities.values() for o in f.get("options") or [] if o.get("ordre") not in f.get("ordres", [])][:5]))
check("facilities by level: 2 at 5, 4 at 9, 5 at 13, 6 at 17, none before", [R.allowed(n) for n in (4, 5, 8, 9, 13, 16, 17, 20)] == [0, 2, 2, 4, 5, 5, 6, 6])
texts = json.dumps(R.data, ensure_ascii=False)
check("never « D&D 5.5 » in the data", "5.5" not in texts.replace("1,5", ""))

book = ROOT / "data" / "livres" / "dmg2024.txt"
if book.exists():          # the book's own words since 16 Dec 2026 (DND-ndwx): every English rules text of 12 words or more has six words in a row of the book (its OCR garbles some lines)
    import re
    norm = lambda t: re.sub(r"[^a-z0-9 ]", "", re.sub(r"\s+", " ", t.lower().replace("-\n", "")))
    B = norm(book.read_text(encoding="utf-8"))
    english = []
    def walk(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if (k == "en" or k.endswith("_en")) and isinstance(v, str):
                    english.append(v)
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    walk(R.data)
    long = [t for t in english if len(norm(t).split()) >= 12]
    ours = [t for t in long if not any(" ".join(norm(t).split()[i:i + 6]) in B for i in range(len(norm(t).split()) - 5))]
    check(f"the {len(long)} English rules texts are the book's words (six words in a row found in it)", not ours, "; ".join(c[:60] for c in ours[:3]))

fac = lambda name: R.facility(name)
study, smithy, barrack, garden = fac("Étude arcanique"), fac("Forge"), fac("Caserne"), fac("Jardin")
check("facilities are found by French or English name", study and smithy and barrack and garden and fac("Arcane Study") is study)

wizard = {"nom": "Ysolde", "classe": "Magicien", "niveau": 5, "po": 500}
fighter = {"nom": "Brac", "classe": "Guerrier", "niveau": 5, "po": 50}
check("an arcane study wants an arcane focus: a wizard yes, a fighter no", bastion.qualifies(wizard, study) and not bastion.qualifies(fighter, study))
level9 = next(f for f in R.facilities.values() if f["niveau"] == 9 and not f.get("prerequis_code"))
check("a level 9 facility is not for a level 5 character", not bastion.qualifies(wizard, level9) and bastion.qualifies({**wizard, "niveau": 9}, level9))

# a sheet saved by a screen
before = {**fighter, "bastion": {"nom": "Le Fortin", "installations": [], "basiques": [], "ordres": {}, "remparts": False,
                                  "etat": {**bastion.fresh_state(), "defenseurs": 3, "stock": ["Épée"]}}}
sheet = json.loads(json.dumps(before))
sheet["bastion"]["etat"] = {"defenseurs": 99, "stock": ["Dragon"]}
sheet["bastion"]["remparts"] = True
sheet["bastion"]["installations"] = ["etude_arcanique", smithy["id"], barrack["id"], garden["id"]]
sheet["bastion"]["basiques"] = [{"type": "chambre", "espace": "vaste"}, {"type": "cuisine", "espace": "spacieux"}, {"type": "salon", "espace": "exigu"}]
sheet["bastion"]["ordres"] = {smithy["id"]: smithy["options"][0]["id"], garden["id"]: "nimportequoi"}
bastion.clean(R, sheet, before)
b = sheet["bastion"]
check("a screen cannot change the table's part (defenders, storage) nor build walls", b["etat"]["defenseurs"] == 3 and b["etat"]["stock"] == ["Épée"] and b["remparts"] is False, str(b["etat"]))
check("only facilities the character may have, as many as the level gives", b["installations"] == [smithy["id"], barrack["id"]], str(b["installations"]))
check("past the two free basic facilities, the GM adds them", len(b["basiques"]) == 2)
check("orders only for facilities the bastion has, with options they have", b["ordres"] == {smithy["id"]: smithy["options"][0]["id"]}, str(b["ordres"]))
gone = {**fighter}
bastion.clean(R, gone, before)
check("a screen that does not know bastions never removes one", gone.get("bastion", {}).get("nom") == "Le Fortin")

# a turn at home: the orders are carried out
recruit = next((o for o in barrack.get("options") or [] if o.get("defenseurs")), None)
check("the barrack recruits defenders (a number the table can apply)", recruit is not None, str(barrack.get("options")))
home = {**wizard, "bastion": {"nom": "La Tour", "installations": [study["id"], barrack["id"]], "basiques": [], "ordres": {}, "etat": bastion.fresh_state()}}
focus = next(o for o in study["options"] if o.get("produit_fr") and isinstance(o.get("jours"), int) and o["jours"] <= 7 and not o.get("niveau_min"))
home["bastion"]["ordres"] = {study["id"]: focus["id"], barrack["id"]: recruit["id"]}
rng = random.Random(4)
lines = bastion.turn(R, home, 7, True, rng)
st = home["bastion"]["etat"]
check("at home, orders are carried out: the item is made and stored, defenders join", focus["produit_fr"] in st["stock"] and st["defenseurs"] == recruit["defenseurs"], " ".join(lines))
check("orders are for one turn", home["bastion"]["ordres"] == {} and st["tour"] == 1)
check("the GM is told, and the sheet keeps it in its journal", lines and "ordres exécutés" in lines[0] and st["journal"])
long_ = next(((f, o) for f in R.facilities.values() for o in f.get("options") or [] if o.get("produit_fr") and isinstance(o.get("jours"), int) and o["jours"] > 7 and not o.get("niveau_min") and not o.get("po")
              and bastion.qualifies({**wizard, "niveau": 20}, f)), None)
if long_:
    f, o = long_
    slow = {**wizard, "niveau": 20, "bastion": {"nom": "x", "installations": [f["id"]], "basiques": [], "ordres": {f["id"]: o["id"]}, "etat": bastion.fresh_state()}}
    bastion.turn(R, slow, 7, True, rng)
    w = slow["bastion"]["etat"]["travaux"]
    check(f"a long work ({o['fr']}, {o['jours']} days) is begun, then finished on a later turn", w and o["produit_fr"] not in slow["bastion"]["etat"]["stock"], str(w))
    for d in range(14, 7 + int(o["jours"]) + 14, 7):
        bastion.turn(R, slow, d, False, rng)
    check("... and lands in storage when its days are done", o["produit_fr"] in slow["bastion"]["etat"]["stock"], str(slow["bastion"]["etat"]))
poor = {**fighter, "po": 0, "niveau": 9}
priced = next(((f, o) for f in R.facilities.values() for o in f.get("options") or [] if isinstance(o.get("po"), int) and o["po"] > 0 and bastion.qualifies({**poor, "niveau": 20}, f) and not o.get("niveau_min")), None)
if priced:
    f, o = priced
    poor["niveau"] = 20
    poor["bastion"] = {"nom": "x", "installations": [f["id"]], "basiques": [], "ordres": {f["id"]: o["id"]}, "etat": bastion.fresh_state()}
    out = bastion.turn(R, poor, 7, True, rng)
    check(f"an order the purse cannot pay ({o['fr']}, {o['po']} po) is not begun", poor["po"] == 0 and "Rien n'est commencé" in out[0], out[0])

# away: the Maintain order and an event
away = {**fighter, "po": 0, "bastion": {"nom": "Le Fortin", "installations": [smithy["id"], barrack["id"]], "basiques": [], "ordres": {}, "etat": {**bastion.fresh_state(), "defenseurs": 4}}}
out = bastion.turn(R, away, 7, False, random.Random(1))
check("away, the bastion keeps itself and an event is rolled", "Entretenir" in out[0] and "au d100" in out[0], out[0])


class Fixed(random.Random):
    """Dice that give a chosen d100 first, then ordinary dice."""
    def __init__(self, first, seed=0):
        super().__init__(seed)
        self.first = first

    def randint(self, a, b):
        if self.first is not None and b == 100:
            v, self.first = self.first, None
            return v
        return super().randint(a, b)


seen = {}
for e in R.data["evenements"]:
    s = json.loads(json.dumps(away))
    s["po"] = 0
    out = bastion.event(R, s, 7, Fixed(e["de"]))
    seen[e["en"]] = (out, s)
    check(f"event « {e['fr']} » ({e['de']}-{e['a']}) is told with its dice", out and e["fr"] in out[0], (out or [""])[0][:160])
out, s = seen["Friendly Visitors"]
check("friendly visitors pay 100 to 600 gp into the purse", 100 <= s["po"] <= 600, str(s["po"]))
out, s = seen["Attack"]
check("an attack costs defenders on the 1s of 6d6 (never below zero)", 0 <= s["bastion"]["etat"]["defenseurs"] <= 4, out[0])
out, s = seen["Refugees"]
check("refugees pay and stay", 100 <= s["po"] <= 600 and 2 <= s["bastion"]["etat"]["refugies"] <= 8)
out, s = seen["Treasure"]
check("a treasure lands in storage", any(x.startswith("Trésor") for x in s["bastion"]["etat"]["stock"]))
nobody = json.loads(json.dumps(away))
nobody["bastion"]["etat"]["defenseurs"] = 0
out = bastion.event(R, nobody, 7, Fixed(next(e["de"] for e in R.data["evenements"] if e["en"] == "Attack")))
check("an attack on a bastion with no defenders shuts a facility for the next turn", nobody["bastion"]["etat"]["fermees"], out[0])
shut = next(iter(nobody["bastion"]["etat"]["fermees"]))
nobody["bastion"]["ordres"] = {shut: R.facilities[shut]["options"][0]["id"]} if R.facilities[shut].get("options") else {}
if nobody["bastion"]["ordres"]:
    out = bastion.turn(R, nobody, 14, True, random.Random(2))
    check("a shut facility cannot carry out its order", "fermée" in out[0], out[0])

# the GM's lines
ev = parse_line('[BASTION] {"qui": "Brac", "po": -300}')
check("a [BASTION] line of the GM is read", ev == {"kind": "bastion", "patch": {"qui": "Brac", "po": -300}}, str(ev))
s = json.loads(json.dumps(away))
s["po"] = 500
bastion.gm(R, s, {"qui": "Brac", "po": -300, "defenseurs": 2, "stock": ["Lettre"], "remparts": True}, 7, random.Random(3))
check("the GM settles coins, defenders, storage, walls", s["po"] == 200 and s["bastion"]["etat"]["defenseurs"] == 6 and "Lettre" in s["bastion"]["etat"]["stock"] and s["bastion"]["remparts"])
out = bastion.gm(R, s, {"aide": 3}, 7, random.Random(5))
check("help sent: the table rolls the defenders' dice and pays the reward", out and "aide envoyée" in out[0], str(out))
check("the prompt section shows the bastion and the next turn", "« Le Fortin »" in bastion.prompt_section(R, [s], 9) and "prochain au jour 14" in bastion.prompt_section(R, [s], 9))
check("no section for a party without bastions", bastion.prompt_section(R, [{"nom": "x", "niveau": 3}], 0) == "")

# days of travel that count (server/app.py Table.travel_days)
from server.app import Table
check("days walked: on the road, then the rest of it on arrival", Table.travel_days({}, {"route": "r1", "jour": 1, "jours": 3}) == 1
      and Table.travel_days({"route": "r1", "jour": 1, "jours": 3}, {"route": "r1", "jour": 2, "jours": 3}) == 1
      and Table.travel_days({"route": "r1", "jour": 2, "jours": 3}, {"lieu": "baie"}) == 1 and Table.travel_days({"lieu": "a"}, {"lieu": "b"}) == 0)

# the plan of a bastion (server/bastion_map.py)
import os
import tempfile
from collections import deque
from server import bastion_map
os.environ["DND_ART"] = "off"          # the sketch is the picture: nothing leaves the PC
for level, facs in ((5, ["etude_arcanique", "caserne"]), (9, ["etude_arcanique", "caserne", "bibliotheque", "forge"]),
                    (17, ["etude_arcanique", "caserne", "bibliotheque", "forge", "menagerie", "salle_guerre"])):
    b = {"nom": "La Tour", "basiques": [{"type": "chambre", "espace": "exigu"}, {"type": "cuisine", "espace": "spacieux"}], "installations": facs}
    rooms = bastion_map.rooms_of(R, b)
    plan = bastion_map.layout(rooms)
    g = plan["grille"]
    start = tuple(plan["entree"])
    seen, todo = {start}, deque([start])
    while todo:
        x, y = todo.popleft()
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < plan["cols"] and 0 <= ny < plan["rows"] and g[ny][nx] == "." and (nx, ny) not in seen:
                seen.add((nx, ny)); todo.append((nx, ny))
    big_enough = all((p["box"][2] - p["box"][0] + 1) * (p["box"][3] - p["box"][1] + 1) >= p["taille"] ** 2 for p in plan["pieces"])
    every = all(all(g[y][x] == "." and (x, y) in seen for y in range(p["box"][1], p["box"][3] + 1) for x in range(p["box"][0], p["box"][2] + 1)) for p in plan["pieces"])
    check(f"level {level}: every room ({len(rooms)}) has its squares, all reached from the entrance through its doorway", len(plan["pieces"]) == 8 and sorted(p["id"] for p in plan["pieces"] if p["id"] != "vide") == sorted(r["id"] for r in rooms)
          and not plan["en_trop"] and big_enough and every,
          " / ".join(g))
b5 = {"basiques": [{"type": "chambre", "espace": "exigu"}], "installations": ["etude_arcanique", "caserne"]}
b9 = {**b5, "installations": ["etude_arcanique", "caserne", "forge", "bibliotheque"]}
p5, p9 = (bastion_map.layout(bastion_map.rooms_of(R, b)) for b in (b5, b9))
check("the castle does not move as it fills: same footprint, the rooms already there keep their place", (p5["cols"], p5["rows"]) == (p9["cols"], p9["rows"])
      and [p["box"] for p in p5["pieces"][:3]] == [p["box"] for p in p9["pieces"][:3]] and p9["pieces"][3]["id"] == "forge")
walled = bastion_map.layout(bastion_map.rooms_of(R, b5), True)
corner = lambda p: p["grille"][2][2]
check("towers and curtain wall come with the defensive walls bought", corner(p5) == "." and corner(walled) == "#"
      and bastion_map.signature(R, b5) != bastion_map.signature(R, {**b5, "remparts": True}))
with tempfile.TemporaryDirectory() as tmp:
    sheet = {"id": "test-ysolde", "nom": "Ysolde", "niveau": 5, "bastion": {"nom": "La Tour des Brumes", "basiques": [{"type": "chambre", "espace": "exigu"}],
                                                                           "installations": ["etude_arcanique", "caserne"]}}
    got = bastion_map.build(R, sheet, Path(tmp) / "maps", Path(tmp) / "art", "essai")
    m = json.loads((Path(tmp) / "maps" / f"{got['carte']}.json").read_text(encoding="utf-8"))
    check("the plan is a map: its picture, its grid, a zone per room, the entrance", got["carte"] == "bastion_test_ysolde" and (Path(tmp) / "art" / "essai_test-ysolde.jpg").exists()
          and len(m["grille"]) == m["rows"] and "étude arcanique" in m["zones"] and m["arrivee"] == "entrée" and m["image"] == "bastions/essai_test-ysolde.jpg", str(got))
    check("its signature follows the rooms", got["sig"] == bastion_map.signature(R, sheet["bastion"]) != bastion_map.signature(R, {**sheet["bastion"], "installations": ["caserne"]}))
    sheet["bastion"]["etat"] = {"plan": {"carte": got["carte"]}}
    line = bastion.plan_line(sheet, Path(tmp) / "maps")
    check("the GM is told the plan's place and its zones", '"lieu": "bastion_test_ysolde"' in line and "caserne" in line, line[:200])

failed = [k for k, v in results.items() if not v]
print(f"\n{len(results) - len(failed)}/{len(results)} passed" + (f"; failed: {failed}" if failed else ""))
sys.exit(1 if failed else 0)
