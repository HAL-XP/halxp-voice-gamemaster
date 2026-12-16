"""No server: who may roll what, now (Table.roll_gate, DND-efo; docs/etude_des.html, Alex 14 Dec 2026: « Oui, les choix recommandés »).
A roll the table does not expect is refused before the GM hears it, told on that player's screen only; its 3D throw is never shown
to the others. Asked rolls (by the GM or by the table's own rules), the attacks of one's own turn and one damage roll after each pass;
a lock by the table master or the GM closes everything but what is asked. Since DND-pbq (Alex, 15 Dec 2026: « pas le code
finalement, pour que le MJ puisse arbitrer, mais le [TOUCHE], oui »), the damage roll after an attack opens only when the GM
declares it a hit with [TOUCHE] (or asks the damage himself with [JET]); the code compares nothing to an AC.
Usage: python bench/dice_gate_test.py"""
import asyncio, json, os, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ["DND_TTS"] = "off"
os.environ["DND_LIGHTS"] = "off"
from server.app import Table, dice_locks
from server.brain import parse_line

results = {}


def check(name, ok, detail=""):
    results[name] = bool(ok)
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""), flush=True)


SHEETS = {
    "golgoth": {"id": "golgoth", "nom": "Golgoth", "niveau": 2, "classe": "Barbare", "modificateurs": {"FOR": 3, "DEX": 1},
                "attaques": [{"nom": "Hache à deux mains", "bonus": "+5", "degats": "1d12+3 tranchant"}, {"nom": "Hachette", "bonus": "+5", "degats": "1d6+3 tranchant"}],
                "capacites_liste": [{"nom": "Rage"}, {"nom": "Attaque téméraire"}], "capacites": "Ressources de Barbare : rages : 2, dégâts de rage : +2"},
    "roland": {"id": "roland", "nom": "Roland", "niveau": 5, "classe": "Guerrier", "attaques": [{"nom": "Épée longue", "bonus": "+6", "degats": "1d8+3 tranchant"}],
               "capacites_liste": [{"nom": "Attaque supplémentaire"}, {"nom": "Fougue"}]},
    "lysa": {"id": "lysa", "nom": "Lysa", "niveau": 3, "classe": "Roublarde",
             "attaques": [{"nom": "Dague", "bonus": "+5", "degats": "1d4+3 perforant"}, {"nom": "Hachette", "bonus": "+5", "degats": "1d6+3 tranchant"}]},
}
roll = lambda who, jet, r=10, de="d20", bonus=5: {"qui": who, "jet": jet, "de": de, "resultat": r, "bonus": bonus, "total": r + bonus}
FIGHT = lambda tour, rnd=1: {"round": rnd, "tour": tour, "initiative": [{"nom": n, "init": 10, "pj": True} for n in ("Golgoth", "Roland", "Lysa")]}


def table(folder, combat=None, jets=None, turn=10):
    t = Table(folder=folder)
    t.turn_no = turn
    t.state.update({"started": True, "combat": combat, "jets": [dict(j) for j in jets or []]})
    t.answered = {}
    return t


class Screen:
    """A connected screen: what the server sent it."""
    def __init__(self):
        self.got = []

    async def send_json(self, m):
        self.got.append(m)


async def main():
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        (folder / "characters").mkdir()
        for k, s in SHEETS.items():
            (folder / "characters" / f"{k}.json").write_text(json.dumps(s, ensure_ascii=False), encoding="utf-8")

        # outside a fight
        t = table(folder)
        check("a test nobody asked for is refused (21:18:38: « Personne ne t'a demandé ce test »)", t.roll_gate("Golgoth", roll("Golgoth", "Test de Dextérité"))["key"] == "server.dice_not_asked")
        check("an initiative outside an ask is refused", t.roll_gate("Golgoth", roll("Golgoth", "Initiative"))["key"] == "server.dice_not_asked")
        check("a die of the tray nobody asked for is refused", t.roll_gate("Golgoth", roll("Golgoth", "Jet de d6", de="d6"))["key"] == "server.dice_not_asked")
        check("a damage roll outside a fight, unasked, is refused", t.roll_gate("Golgoth", roll("Golgoth", "Dégâts, Hache à deux mains", de="1d12"))["key"] == "server.dice_not_asked")
        check("a Hit Die during a rest passes", t.roll_gate("Golgoth", roll("Golgoth", "Dé de vie, repos court", de="d12")) is None)
        t = table(folder, jets=[{"qui": "Golgoth", "jet": "Test de Survie", "de": "d20", "t": 9}])
        check("the test the GM asked passes", t.roll_gate("Golgoth", roll("Golgoth", "Test de Survie")) is None)
        check("a second throw for that same request does not", t.roll_gate("Golgoth", roll("Golgoth", "Test de Survie"))["key"] == "server.dice_not_asked")
        t = table(folder, jets=[{"qui": "Golgoth", "jet": "Test de Survie", "de": "d20", "t": 9}])
        check("a d20 does not answer a damage request, nor damage a d20 request", t.roll_gate("Golgoth", roll("Golgoth", "Dégâts, Hache", de="1d12")) is not None)
        t = table(folder, jets=[{"qui": "Lysa", "jet": "Discrétion", "de": "d20", "t": 9, "regle": "discretion", "contre": [["Garde", 12]]}])
        check("a check the table's own rules ask (a sneaking walk's Stealth) passes", t.roll_gate("Lysa", roll("Lysa", "Test de Discrétion")) is None)
        t = table(folder, jets=[{"qui": "Lysa", "jet": "Athlétisme (DD 12) : monter par la gouttière", "de": "d20", "t": 9, "regle": "lien"}])
        check("a climb's check the map asks passes", t.roll_gate("Lysa", roll("Lysa", "Test d'Athlétisme")) is None)

        # in a fight
        t = table(folder, combat=FIGHT("Golgoth"))
        check("on another's turn, an attack is refused", t.roll_gate("Roland", roll("Roland", "J'attaque Loup avec Épée longue"))["key"] == "server.dice_not_turn")
        check("on its own turn, a first attack passes", t.roll_gate("Golgoth", roll("Golgoth", "J'attaque Loup un avec Hache à deux mains")) is None)
        why = t.roll_gate("Golgoth", roll("Golgoth", "Dégâts, Hache à deux mains", de="1d12"))
        check("its damage waits for the GM's verdict (DND-pbq)", why and why["key"] == "server.dice_wait_gm" and len(t.state["coups"]["attente"]) == 1, str(why))
        check("[TOUCHE] touche true: the tally opens one damage roll", t.take_hit({"qui": "Golgoth", "cible": "Loup un", "touche": True, "critique": False})
              and t.state["coups"]["degats"] == 1 and t.state["coups"]["attente"] == [] and not t.state["coups"]["critique"], str(t.state.get("coups")))
        check("then its damage", t.roll_gate("Golgoth", roll("Golgoth", "Dégâts, Hache à deux mains", de="1d12")) is None)
        check("not a second damage for the same attack (16 Nov: Mains brûlantes twice; tonight the musket twice)", t.roll_gate("Golgoth", roll("Golgoth", "Dégâts, Hache à deux mains", de="1d12"))["key"] == "server.dice_no_damage")
        why = t.roll_gate("Golgoth", roll("Golgoth", "J'attaque Loup un avec Hache à deux mains, désavantage"))
        check("one attack per action: the second is refused (21:37:11)", why and why["key"] == "server.dice_attacks_done" and why["params"]["n"] == 1, str(why))
        check("the screens are told the tally", t.state["coups"]["attaques"] == 1 and t.state["coups"]["max"] == 1 and t.state["coups"]["degats"] == 0, str(t.state.get("coups")))
        check("a test on one's own turn, unasked, is refused", t.roll_gate("Golgoth", roll("Golgoth", "Test d'Athlétisme"))["key"] == "server.dice_not_asked")
        t = table(folder, combat=FIGHT("Golgoth"))
        t.roll_gate("Golgoth", roll("Golgoth", "J'attaque Loup un avec Hache à deux mains", r=1))
        check("a natural 1: the GM is told it is a miss to declare (a hint, he arbitrates)", any("1 naturel" in n and "[TOUCHE]" in n for n in t.rule_notes), str(t.rule_notes))
        t.take_hit({"qui": "Golgoth", "cible": "Loup un", "touche": False})
        check("[TOUCHE] touche false: no damage, the attack is judged", t.roll_gate("Golgoth", roll("Golgoth", "Dégâts, Hache à deux mains", de="1d12"))["key"] == "server.dice_no_damage"
              and t.state["coups"]["attente"] == [], str(t.state.get("coups")))

        # the GM's verdict (DND-pbq)
        check("[TOUCHE] is read like the other JSON tags", parse_line('[TOUCHE] {"qui": "Golgoth", "cible": "Loup un", "touche": true, "critique": true}')
              == {"kind": "hit", "hit": {"qui": "Golgoth", "cible": "Loup un", "touche": True, "critique": True}} and parse_line('[TOUCHE] {"touche": true}') is None)
        t = table(folder, combat=FIGHT("Golgoth"))
        t.roll_gate("Golgoth", roll("Golgoth", "Attaque, Hache à deux mains", r=20))
        check("a natural 20: the GM is told it is a critical hit to declare", any("20 naturel" in n and '"critique": true' in n for n in t.rule_notes), str(t.rule_notes))
        t.take_hit({"qui": "Golgoth", "touche": "oui", "critique": True})
        check("[TOUCHE] critique true: the screens are told the damage is a critical hit", t.state["coups"]["critique"] == 1 and t.state["coups"]["degats"] == 1, str(t.state.get("coups")))
        t.roll_gate("Golgoth", roll("Golgoth", "Dégâts, Hache à deux mains", de="2d12"))
        check("the critical damage thrown closes it", t.state["coups"]["critique"] == 0 and t.state["coups"]["degats"] == 0, str(t.state.get("coups")))
        t = table(folder, combat=FIGHT("Roland"))
        t.roll_gate("Roland", roll("Roland", "Attaque, Épée longue", r=15)); t.roll_gate("Roland", roll("Roland", "Attaque, Épée longue", r=4))
        t.take_hit({"qui": "Roland", "touche": False}); t.take_hit({"qui": "Roland", "touche": True})
        check("two attacks, two verdicts in order: one damage roll open", t.state["coups"]["degats"] == 1 and t.state["coups"]["attente"] == [], str(t.state.get("coups")))
        t = table(folder, combat=FIGHT("Golgoth"))
        t.roll_gate("Golgoth", roll("Golgoth", "Attaque, Hache à deux mains"))
        t.state["jets"] = [{"qui": "Golgoth", "jet": "Dégâts, Hache à deux mains", "de": "1d12", "t": 10}]
        check("a damage roll the GM asks himself passes (his verdict) and judges the attack", t.roll_gate("Golgoth", roll("Golgoth", "Dégâts, Hache à deux mains", de="1d12")) is None
              and t.state["coups"]["attente"] == [], str(t.state.get("coups")))
        t = table(folder, combat=FIGHT("Golgoth"))
        t.roll_gate("Golgoth", roll("Golgoth", "Je lance Trait de feu sur Loup"))
        check("a spell attack: its damage waits for [TOUCHE] too", t.roll_gate("Golgoth", roll("Golgoth", "Dégâts, Trait de feu", de="1d10"))["key"] == "server.dice_wait_gm")
        t.take_hit({"qui": "Golgoth", "cible": "Loup", "touche": True})
        check("then opens on the GM's hit", t.roll_gate("Golgoth", roll("Golgoth", "Dégâts, Trait de feu", de="1d10")) is None)
        check("a hit the GM declares with no attack waiting still opens one (he arbitrates)", t.take_hit({"qui": "Golgoth", "touche": True}) and t.state["coups"]["degats"] == 1)
        check("a [TOUCHE] for a character off its turn changes nothing (the GM asks that damage with [JET])", not t.take_hit({"qui": "Roland", "touche": True}))
        t = table(folder, combat=FIGHT("Golgoth"), turn=10)
        t.roll_gate("Golgoth", roll("Golgoth", "Attaque, Hache à deux mains", r=12))
        t.rule_notes = []
        t.turn_no = 11; t.remind_unjudged()
        check("the message that carries the attack reminds nothing", t.rule_notes == [], str(t.rule_notes))
        t.turn_no = 12; t.remind_unjudged()
        check("the next table message reminds the GM of the unjudged attack", len(t.rule_notes) == 1 and "[TOUCHE]" in t.rule_notes[0] and "total 17" in t.rule_notes[0], str(t.rule_notes))
        t.turn_no = 13; t.remind_unjudged()
        check("once", len(t.rule_notes) == 1, str(t.rule_notes))
        t = table(folder, combat=FIGHT("Roland"))
        check("Extra Attack: two attacks pass", t.roll_gate("Roland", roll("Roland", "Attaque, Épée longue")) is None and t.roll_gate("Roland", roll("Roland", "Attaque, Épée longue")) is None)
        check("a third does not", t.roll_gate("Roland", roll("Roland", "Attaque, Épée longue"))["key"] == "server.dice_attacks_done")
        t.turn_words("Roland", "J'utilise Fougue !")
        check("« J'utilise Fougue » (Action Surge): two more", t.roll_gate("Roland", roll("Roland", "Attaque, Épée longue")) is None and t.roll_gate("Roland", roll("Roland", "Attaque, Épée longue")) is None
              and t.roll_gate("Roland", roll("Roland", "Attaque, Épée longue")) is not None, str(t.state.get("coups")))
        t = table(folder, combat=FIGHT("Lysa"))
        check("two Light weapons: a bonus-action attack after the first", t.roll_gate("Lysa", roll("Lysa", "Attaque, Dague")) is None and t.roll_gate("Lysa", roll("Lysa", "Attaque, Hachette")) is None
              and t.roll_gate("Lysa", roll("Lysa", "Attaque, Dague")) is not None)
        t = table(folder, combat=FIGHT("Golgoth"))
        t.state["combat"] = {**FIGHT("Golgoth"), "round": 1}
        t.roll_gate("Golgoth", roll("Golgoth", "Attaque, Hache à deux mains"))
        t.state["combat"] = FIGHT("Golgoth", rnd=2)
        t.sync_coups()
        check("a new turn starts the tally again", t.roll_gate("Golgoth", roll("Golgoth", "Attaque, Hache à deux mains")) is None)
        t = table(folder, combat={**FIGHT("Golgoth"), "fini": "Golgoth"})
        check("a turn the player ended is over", t.roll_gate("Golgoth", roll("Golgoth", "Attaque, Hache à deux mains"))["key"] == "server.dice_not_turn")
        t = table(folder, combat=FIGHT("Golgoth"), jets=[{"qui": "Roland", "jet": "Attaque, Épée longue", "de": "d20", "t": 9}])
        check("an opportunity attack the GM asks on another's turn passes", t.roll_gate("Roland", roll("Roland", "Attaque, Épée longue")) is None)
        t = table(folder, combat=FIGHT("Golgoth"), jets=[{"qui": "Roland", "jet": "Sauvegarde de Constitution (DD 10)", "de": "d20", "t": 9, "regle": "concentration", "dd": 10}])
        check("a Concentration save posed by the table passes, off its turn", t.roll_gate("Roland", roll("Roland", "Sauvegarde de Constitution")) is None)
        t = table(folder, combat=FIGHT("Golgoth"), jets=[{"qui": "Golgoth", "jet": "Jet de sauvegarde contre la mort", "de": "d20", "t": 9, "regle": "mort"}])
        check("a death save posed by the table passes", t.roll_gate("Golgoth", roll("Golgoth", "Jet de sauvegarde contre la mort", bonus=0)) is None)
        t = table(folder, combat=FIGHT("Golgoth"), jets=[{"qui": "Golgoth", "jet": "Attaque, Hache à deux mains", "de": "d20", "t": 9}])
        check("the attack the GM asks on its turn counts in the tally (the sheet's attack after it is refused)", t.roll_gate("Golgoth", roll("Golgoth", "Attaque, Hache à deux mains contre Loup un")) is None
              and t.roll_gate("Golgoth", roll("Golgoth", "J'attaque Loup un avec Hache à deux mains"))["key"] == "server.dice_attacks_done")
        t = table(folder, combat=FIGHT("Golgoth"))
        check("a superiority die in a fight passes", t.roll_gate("Roland", roll("Roland", "Manœuvre, Riposte", de="d8")) is None)
        check("a spell attack on its own turn passes", t.roll_gate("Golgoth", roll("Golgoth", "Je lance Trait de feu sur Loup")) is None)

        # locks
        check("locks: names, everybody, or open", dice_locks(["numegonov"]) == ["numegonov"] and dice_locks(["*"]) == ["*"] and dice_locks("tous") == ["*"] and dice_locks([]) == [] and dice_locks(None) == [])
        t = table(folder, combat=FIGHT("Golgoth"))
        t.state["des_bloques"] = ["Golgoth"]
        check("a locked player's attack on its own turn is refused", t.roll_gate("Golgoth", roll("Golgoth", "Attaque, Hache à deux mains"))["key"] == "server.dice_locked")
        t.state["jets"] = [{"qui": "Golgoth", "jet": "Sauvegarde de Force", "de": "d20", "t": 10}]
        check("a roll the GM asks of a locked player passes, for that roll only", t.roll_gate("Golgoth", roll("Golgoth", "Sauvegarde de Force")) is None
              and t.roll_gate("Golgoth", roll("Golgoth", "Sauvegarde de Force"))["key"] == "server.dice_locked")
        t.state["des_bloques"] = ["*"]
        check("« lock all » locks the others too", t.roll_gate("Lysa", roll("Lysa", "Test de Perception"))["key"] == "server.dice_locked")

        # Reckless Attack, Rage
        t = table(folder, combat=FIGHT("Golgoth"))
        check("« J'utilise Attaque téméraire » on its turn: kept for this turn", t.turn_words("Golgoth", "J'utilise Attaque téméraire") and t.state["temeraire"].get("Golgoth") == t.state["coups"]["tour"], str(t.state.get("temeraire")))
        check("« J'entre en rage »: Rage on its token", t.turn_words("Golgoth", "J'entre en rage !") and "Rage" in t.state["etats"]["Golgoth"], str(t.state.get("etats")))
        check("not for a character without the feature", not t.turn_words("Lysa", "J'utilise Attaque téméraire"))
        t2 = table(folder, combat=FIGHT("Roland"))
        check("nor off its turn", not t2.turn_words("Golgoth", "J'entre en rage"))

        # the refusal goes to that player's screen only; an accepted roll's throw is replayed by the others, a refused one by nobody
        t = table(folder, combat=FIGHT("Golgoth"))
        mine, other = Screen(), Screen()
        t.clients = {mine, other}
        t.devices = {mine: {"seat": ["Golgoth"]}, other: {"seat": ["Roland"]}}
        t.held_throws = {"golgoth": ({"type": "throw", "who": "Golgoth", "dice": [{"d": 20, "v": 3}]}, mine, __import__("time").time())}
        why = t.roll_gate("Golgoth", roll("Golgoth", "Test d'Athlétisme"))
        await t.refuse("Golgoth", why, roll("Golgoth", "Test d'Athlétisme"))
        check("refused: the message reaches the player's screen only", [m.get("key") for m in mine.got] == ["server.dice_not_asked"] and other.got == [], f"{mine.got} {other.got}")
        check("refused: its throw is shown nowhere", "golgoth" not in t.held_throws)
        check("refused: nothing in the history every screen gets on reload", not any(h.get("refused") for h in t.history))
        mine.got, other.got = [], []
        t.held_throws = {"golgoth": ({"type": "throw", "who": "Golgoth", "dice": [{"d": 20, "v": 17}]}, mine, __import__("time").time())}
        await t.release_throw("Golgoth")
        check("accepted: the others replay the throw, the thrower does not get it back", [m["type"] for m in other.got] == ["throw"] and mine.got == [], f"{mine.got} {other.got}")

    bad = [k for k, v in results.items() if not v]
    print(f"RESULT {'PASS' if not bad else 'FAIL'} {len(results) - len(bad)}/{len(results)}")
    sys.exit(1 if bad else 0)


asyncio.run(main())
