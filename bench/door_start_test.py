"""Bench of a live game of 18 Dec 2026 (DND-kj16), on the real map of the great hall of Hautemure: the three characters started on
the great doors, one tap sent one of them out into the courtyard, and when it went back in, the board turned to the hall without it.
  - coming into a place, the party stands inside the room, together, never on a way out nor next to one (Board._enter, _inside_near);
  - a token on the doors that is tapped or nudged stays in the hall: only taking the way out moves it to the courtyard (Board.climb);
  - the GM turns the board back to the hall because Bram's player said he goes back: Bram comes along (Board.apply back=, rejoin);
    the GM only following the other group moves nobody; the GM putting Bram next to Cyd brings him too;
  - while the party is split, the GM's note says who is where, and where the speaker stands (Board.split_line);
  - the words that say « I go back » (Table.GOING_BACK).
No server, no model. Usage: python bench/door_start_test.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from server import rules                      # noqa: E402
from server.tactical import Board             # noqa: E402

HALL, YARD = "grande_salle_de_hautemure", "basse_cour_de_hautemure"
ok = fail = 0


def check(name, cond, more=""):
    global ok, fail
    if cond:
        ok += 1
    else:
        fail += 1
        print("FAIL", name, more)


def at(b, name):
    place = b.where(name)
    with b._at(place):
        t = b.tokens[name.lower()]
        return place, (t["x"], t["y"])


def fresh():
    b = Board(ROOT / "data", ROOT / "web" / "art")
    b.reset([{"id": "a", "nom": "Aria"}, {"id": "b", "nom": "Bram"}, {"id": "c", "nom": "Cyd"}])
    b.apply({"lieu": HALL})
    return b


# 1. the start: inside the hall, together, off the great doors
b = fresh()
doors = next(k for k in b.links() if k["nom"] == "grandes portes")
door_cells = set(doors["cells"])
exits = b._by_exits()
spots = {n: at(b, n)[1] for n in ("Aria", "Bram", "Cyd")}
check("the great doors are [9,14] and [10,14]", door_cells == {(9, 14), (10, 14)}, str(door_cells))
check("nobody starts on a way out nor next to one", not any(s in exits for s in spots.values()), str(spots))
check("they start near the doors' zone, inside", all(abs(x - 9) <= 3 and 9 <= y <= 13 for x, y in spots.values()), str(spots))
check("they start together", max(max(abs(a[0] - c[0]), abs(a[1] - c[1])) for a in spots.values() for c in spots.values()) <= 2, str(spots))
check("no way out within reach of any of them", all(not b.reachable(n) for n in spots), str({n: b.reachable(n) for n in spots}))
b.apply({"pions": [{"nom": "Le roi", "type": "seigneur", "pres_de": "Cyd"}, {"nom": "Le chapelain", "pres_de": "Le roi"}]})
check("the GM's people stand by them", b.where("Le roi") == HALL and b.where("Le chapelain") == HALL)

# a room too small to keep off the squares next to the ways out: at least off the ways out themselves
small = Board(ROOT / "data", ROOT / "web" / "art")
small.reset([{"id": str(i), "nom": f"Pj{i}"} for i in range(12)])
small.apply({"lieu": HALL})
check("twelve characters: all in the hall, none on the doors", all(small.where(f"Pj{i}") == HALL and at(small, f"Pj{i}")[1] not in door_cells for i in range(12)))

# 2. a token on the doors, tapped or nudged: it stays in the hall
b = fresh()
k = b.tokens["bram"]
k["x"], k["y"] = 9, 14
b.move_player("Bram", 9, 14)                 # a tap: a "move" onto the square it stands on
check("a tap on Bram on the doors leaves him in the hall", at(b, "Bram") == (HALL, (9, 14)), str(at(b, "Bram")))
b.move_player("Bram", 10, 14)                # a nudge along the doors
check("a nudge along the doors leaves him in the hall", at(b, "Bram") == (HALL, (10, 14)) and not b.levels, str(at(b, "Bram")))
b.move_player("Bram", 9, 13)
check("and he walks back in", at(b, "Bram") == (HALL, (9, 13)))
far = fresh()
check("the doors out of reach cannot be taken", not far.climb("Bram", doors["i"])["ok"] and far.where("Bram") == HALL)

# taking the doors on purpose: walked up to them, then through
r = b.climb("Bram", doors["i"])
check("walked to the doors, Bram goes out into the courtyard", r.get("ok") and r.get("moved") and b.where("Bram") == YARD, str(r))
check("the others stay in the hall", b.where("Aria") == HALL and b.where("Cyd") == HALL)
check("the GM plays the hall where most of them stand", b.place == HALL and set(b.levels) == {YARD}, str((b.place, list(b.levels))))

# 3. the party split: who is where, and where the speaker stands
note = b.note("Aria")
check("the note says the party is split, who is where", f"groupe séparé : `{HALL}` : Aria, Cyd ; `{YARD}` : Bram" in note, note[-400:])
check("the note forbids playing the absent one there", "ne fais ni parler, ni agir, ni entendre" in note)
check("Aria speaks from the place played: nothing more", "parle depuis" not in note)
b.apply({"lieu": YARD})                         # the GM follows Bram
check("the GM follows Bram: nobody moves", b.place == YARD and b.where("Aria") == HALL and b.where("Bram") == YARD)
note = b.note("Aria")
check("Aria speaks from the hall while the courtyard is shown: said", f"Aria parle depuis `{HALL}`, pas depuis `{YARD}`" in note, note[-400:])
together = fresh().note("Aria")
check("no split line when they are together", "groupe séparé" not in together)

# 4. Bram goes back in: the GM turns to the hall, Bram comes along
b.apply({"lieu": HALL}, back="Bram")
place, spot = at(b, "Bram")
others = [at(b, n)[1] for n in ("Aria", "Cyd")]
check("Bram is back in the hall", place == HALL and b.place == HALL, str((place, b.place)))
check("next to the party", min(max(abs(spot[0] - o[0]), abs(spot[1] - o[1])) for o in others) <= 2, str((spot, others)))
check("not on the doors nor next to them", spot not in b._by_exits(), str(spot))
check("the courtyard, empty of the party, is left", not b.levels and YARD in b.kept, str(list(b.levels)))
check("the GM is told", any("Bram revient auprès du groupe" in a for a in b.alerts), str(b.alerts))
check("the screens show one place again", not b.public().get("ailleurs"))

# the GM switches to follow the other group, no word of going back: nobody moves (Board.apply without back)
b = fresh()
b.tokens["bram"]["x"], b.tokens["bram"]["y"] = 9, 13
b.climb("Bram", doors["i"])
b.apply({"lieu": YARD})
b.apply({"lieu": HALL})
check("the GM cutting back to the hall alone moves nobody", b.where("Bram") == YARD and b.place == HALL)
# the GM puts Bram next to Cyd while he stands in the courtyard: he has come back
b.apply({"pions": [{"nom": "Bram", "pres_de": "Cyd"}]})
check("the GM puts Bram next to Cyd: he is in the hall", b.where("Bram") == HALL and not b.levels, str((b.where("Bram"), list(b.levels))))
# back= for somebody already on the place played: nothing happens
spot = at(b, "Bram")
b.apply({"lieu": HALL}, back="Bram")
check("back= for one already there changes nothing", at(b, "Bram") == spot)
# the GM turns to the courtyard because Aria goes out to Bram (said): Aria comes along
b = fresh()
b.tokens["bram"]["x"], b.tokens["bram"]["y"] = 9, 13
b.climb("Bram", doors["i"])
b.apply({"lieu": YARD}, back="Aria")
check("Aria goes to Bram in the courtyard", b.where("Aria") == YARD and b.where("Cyd") == HALL and b.place == YARD, str((b.where("Aria"), b.place)))

# 5. the words of going back (server/app.py Table.GOING_BACK)
from server.app import Table                  # noqa: E402
said = {"Euh, je retourne lire la page avec les noms, c'est des choses que je faisais, non ?": True, "Je rejoins les autres dans la salle": True,
        "je retourne là-bas": True, "I go back inside": True, "On revient vers le château": True,
        "Ouah !": False, "Je retourne la table": False, "Je suis fatigué": False, "Je les suis de loin": True, "Qu'est-ce que vous pouvez nous dire d'autre ?": False}
for text, want in said.items():
    check(f"going back heard in « {text} »: {want}", bool(Table.GOING_BACK.search(rules.fold(text))) == want)

print(f"door start: {ok} ok, {fail} failed")
sys.exit(1 if fail else 0)
