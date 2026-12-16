"""No server: tonight's dice replayed through the table itself (Alex's online game of 14 Dec 2026, 21:33-21:37 Paris, Golgoth and
numegonov against the wolves of Haut-Corn; DND-efo). The players' messages are sent to Table.play exactly as the journal has them,
the old screen's extra throws included (three musket shots for one request, two damage throws, Golgoth's second attack from the
sheet); the GM is scripted with what it answered. What the GM hears must be one shot and one damage roll for numegonov, one attack
(and its damage) for Golgoth; the extra throws are refused on the thrower's screen only.
Since DND-pbq (Alex, 15 Dec 2026: « le [TOUCHE], oui, comme ça pas de dés inutiles »), the scripted GM writes [TOUCHE] where the real
one said « raté » or « touché »: numegonov's counted shot was a miss at 7, so its damage never reaches the GM (the real GM heard 16
and killed the wolf with it); Golgoth's hit opens its damage. A second run where the GM forgets [TOUCHE]: the damage waits for him,
and the next table message reminds him once.
Usage: python bench/dice_replay_test.py"""
import asyncio, json, os, re, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ["DND_TTS"] = "off"
os.environ["DND_LIGHTS"] = "off"
os.environ["DND_ENGINE"] = "script"
from server import engines
from server.app import Table

results = {}


def check(name, ok, detail=""):
    results[name] = bool(ok)
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""), flush=True)


GOLGOTH = {"id": "golgoth", "nom": "Golgoth", "niveau": 2, "classe": "Barbare", "modificateurs": {"FOR": 3, "DEX": 1, "CON": 2},
           "attaques": [{"nom": "Hache à deux mains", "bonus": "+5", "degats": "1d12+3 tranchant"}, {"nom": "Hachette", "bonus": "+5", "degats": "1d6+3 tranchant"},
                        {"nom": "Javeline", "bonus": "+5", "degats": "1d6+3 perforant"}],
           "capacites_liste": [{"nom": "Rage"}, {"nom": "Défense sans armure"}, {"nom": "Bottes d'arme"}, {"nom": "Sens du danger"}, {"nom": "Attaque téméraire"}],
           "capacites": "Barbare niveau 2 : Rage, Défense sans armure, Bottes d'arme, Sens du danger, Attaque téméraire"}
NUMEGONOV = {"id": "numegonov", "nom": "numegonov", "niveau": 2, "classe": "Rôdeur", "modificateurs": {"FOR": 0, "DEX": 3, "SAG": 2},
             "attaques": [{"nom": "Mousquet", "bonus": "+5", "degats": "1d12+3 perforant"}],
             "capacites_liste": [{"nom": "Ennemi juré"}, {"nom": "Sauvagerie martiale"}, {"nom": "Style de combat"}]}
FIGHT = {"round": 1, "tour": "numegonov", "initiative": [{"nom": "Loup un", "init": 21, "pj": False}, {"nom": "Loup sanguinaire", "init": 16, "pj": False},
                                                        {"nom": "numegonov", "init": 8, "pj": True}, {"nom": "Golgoth", "init": 5, "pj": True}]}
ASK = lambda who, jet, de="d20": "[JET] " + json.dumps({"qui": who, "jet": jet, "de": de}, ensure_ascii=False)
HIT = lambda who, cible, touche: "[TOUCHE] " + json.dumps({"qui": who, "cible": cible, "touche": touche, "critique": False}, ensure_ascii=False)
NEXT = lambda tour, rnd=1: "[ETAT] " + json.dumps({"combat": {**FIGHT, "round": rnd, "tour": tour}}, ensure_ascii=False)

# the journal's player messages, in order (Paris time), with the roll each carried
R = lambda who, jet, de, res, bonus: {"qui": who, "jet": jet, "de": de, "resultat": res, "bonus": bonus, "total": res + bonus}
SHOT = "Attaque, Mousquet contre Loup sanguinaire"
MESSAGES = [
    ("21:33:15", "numegonov", "Je pense que la douleur sera moins grave.", None),
    ("21:34:02", "numegonov", "nooon, je veux faire marque du chasseur", None),
    ("21:34:30", "numegonov", "je tire sur le loup sanguinaire", None),
    ("21:34:41", "numegonov", f"{SHOT} : le d20 fait 2, +5, total 7.", R("numegonov", SHOT, "d20", 2, 5)),
    ("21:34:47", "numegonov", f"{SHOT} : le d20 fait 9, +5, total 14.", R("numegonov", SHOT, "d20", 9, 5)),
    ("21:34:52", "numegonov", f"{SHOT} : le d20 fait 3, +5, total 8.", R("numegonov", SHOT, "d20", 3, 5)),
    ("21:35:05", "numegonov", "Dégâts de Mousquet contre Loup sanguinaire : les dés font 12 et 4 (Sauvagerie martiale : 12 ou 5, le premier est gardé), total 16 perforant.",
     R("numegonov", "Dégâts, Mousquet", "1d12+1d6", 16, 0)),
    ("21:35:09", "numegonov", "Dégâts de Mousquet contre Loup sanguinaire : les dés font 10 et 4, total 14 perforant.", R("numegonov", "Dégâts, Mousquet", "1d12+1d6", 14, 0)),
    ("21:35:47", "numegonov", "Je termine mon tour.", None),
    ("21:36:09", "Golgoth", "je me releve et hache a 2 mains", None),
    ("21:36:21", "Golgoth", "Attaque, Hache à deux mains contre Loup un : le d20 fait 18, +5, total 23.", R("Golgoth", "Attaque, Hache à deux mains contre Loup un", "d20", 18, 5)),
    ("21:36:32", "Golgoth", "Dégâts de Hache à deux mains contre Loup un : les dés font 5, +3, total 8 tranchant.", R("Golgoth", "Dégâts, Hache à deux mains", "1d12", 5, 3)),
    ("21:37:14", "Golgoth", "J'attaque Loup un avec Hache à deux mains avec désavantage (les deux d20 font 16 et 18) : le d20 fait 16, +5, total 21.",
     R("Golgoth", "J'attaque Loup un avec Hache à deux mains, désavantage", "d20", 16, 5)),
    ("21:37:21", "Golgoth", "Je termine mon tour.", None),
]
# what the GM answered tonight, one reply per message it hears (a refused roll never reaches it, so never uses a reply)
REPLIES = [
    "[MJ] Les loups sont sur la place.",          # the game's opening
    "[MJ] Ta phrase est floue, numegonov : je prends le loup sanguinaire pour cible de la marque.\n[MJ] Tu tires sur lui ?\n" + ASK("numegonov", "Attaque, Mousquet"),
    "[MJ] C'est déjà fait : la marque est posée sur le loup sanguinaire.\n[MJ] Tu veux tirer sur lui ?\n" + ASK("numegonov", "Attaque, Mousquet"),
    "[MJ] Tu épaules.\n" + ASK("numegonov", "Attaque, Mousquet"),
    "[MJ] La balle siffle trop haut et se perd dans le talus.\n" + HIT("numegonov", "Loup sanguinaire", False) + "\n[MJ] Raté.",
    # (tonight: « Le tonnerre du mousquet claque ! Le loup sanguinaire s'effondre. », for a damage roll after a miss: it no longer reaches the GM)
    "[MJ] Golgoth, à toi.\n[MJ] Tu es à terre, le loup gris est à côté de toi.\n" + NEXT("Golgoth"),
    "[MJ] Tu te relèves d'un bond, la hache levée.\n[MJ] Frappe le loup gris.\n" + ASK("Golgoth", "Attaque, Hache à deux mains"),
    HIT("Golgoth", "Loup un", True) + "\n[MJ] La hache touche en plein !\n[MJ] Lance les dégâts.",
    "[MJ] Le loup gris hurle et recule, la gueule en sang.\n[MJ] Tu fais autre chose, ou tu termines ton tour ?",
    "[MJ] Le loup gris détale dans la nuit.\n" + NEXT("Loup un", 2),
]


class Screen:
    def __init__(self, name):
        self.name, self.got = name, []

    async def send_json(self, m):
        self.got.append(m)


async def play(replies):
    """Tonight's messages through a fresh table with that scripted GM: (table, the GM's messages after the opening, the two screens)."""
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        (folder / "characters").mkdir()
        for s in (GOLGOTH, NUMEGONOV):
            (folder / "characters" / f"{s['id']}.json").write_text(json.dumps(s, ensure_ascii=False), encoding="utf-8")
        engines.Script.lines, engines.Script.heard = list(replies), []
        t = Table(folder=folder)
        g, n = Screen("Golgoth"), Screen("numegonov")
        t.clients = {g, n}
        t.devices = {g: {"seat": ["Golgoth"]}, n: {"seat": ["numegonov"]}}
        t.cast = {"Golgoth", "numegonov"}
        await t.start("essai-la-cave-du-fanal")
        t.state.update({"combat": json.loads(json.dumps(FIGHT)), "jets": [], "etats": {"Golgoth": ["À terre"], "numegonov": ["Concentration"]},
                        "pv": {"Golgoth": {"pv": 4, "max": 14}, "numegonov": {"pv": 21, "max": 21}}})
        for when, who, text, roll in MESSAGES:
            if who == "Golgoth":          # the ws handler's own word, before the table plays the message
                t.stand_heard(who, text)
            await t.play(text, who, roll)
        t.etats_seen = json.loads(json.dumps(t.state.get("etats") or {}))          # read by the checks after the reset
        await t.reset()
        return t, engines.Script.heard[1:], g, n


async def main():
    if True:
        t, heard, g, n = await play(REPLIES)
        rolls = [re.match(r"\[(\w+)\] (.*)", m.split("\n")[0]) for m in heard]
        shots = [m for m in rolls if m and m[1] == "numegonov" and m[2].startswith("Attaque, Mousquet")]
        dmg_n = [m for m in rolls if m and m[1] == "numegonov" and m[2].startswith("Dégâts")]
        att_g = [m for m in rolls if m and m[1] == "Golgoth" and re.match(r"Attaque|J'attaque", m[2])]
        dmg_g = [m for m in rolls if m and m[1] == "Golgoth" and m[2].startswith("Dégâts")]
        check("numegonov: one shot heard by the GM, the first one (7, a miss)", len(shots) == 1 and "total 7" in shots[0][2], str([m[2] for m in shots]))
        check("numegonov: no damage roll heard, the GM said the shot missed ([TOUCHE] false; tonight the GM heard 16 after « Raté »)", dmg_n == [], str([m[2] for m in dmg_n]))
        check("Golgoth: one attack heard (23), its second attack from the sheet is not", len(att_g) == 1 and "total 23" in att_g[0][2], str([m[2] for m in att_g]))
        check("Golgoth: its damage heard once, opened by the GM's [TOUCHE] alone", len(dmg_g) == 1, str([m[2] for m in dmg_g]))
        refused = lambda s: [m.get("key") for m in s.got if m.get("type") == "error" and m.get("refused")]
        check("numegonov's screen is told why for its two extra shots and both damage throws", refused(n) == ["server.dice_attacks_done", "server.dice_attacks_done", "server.dice_no_damage", "server.dice_no_damage"], str(refused(n)))
        check("Golgoth's screen is told why for its second attack", refused(g) == ["server.dice_attacks_done"], str(refused(g)))
        players = [(m["who"], m["text"][:30]) for m in n.got if m.get("type") == "player" and m.get("roll")]
        check("no screen sees a refused roll as said", len(players) == 3, str(players))
        check("the GM judged every attack: no reminder", not any("pas encore jugée" in m for m in heard), str([m for m in heard if "jugée" in m]))
        check("« je me relève »: Golgoth is no longer À terre", "numegonov" in t.etats_seen and "À terre" not in t.etats_seen.get("Golgoth", []), str(t.etats_seen))
        check("every GM reply was used, none left over", engines.Script.lines == [], str(engines.Script.lines))

        # the GM forgets [TOUCHE] after numegonov's shot: its damage waits for him, and the next message reminds him, once
        forgot = [r.replace(HIT("numegonov", "Loup sanguinaire", False) + "\n", "") for r in REPLIES]
        t, heard, g, n = await play(forgot)
        check("no verdict: numegonov's damage throws wait for the GM", refused(n) == ["server.dice_attacks_done", "server.dice_attacks_done", "server.dice_wait_gm", "server.dice_wait_gm"], str(refused(n)))
        told = [m for m in heard if "pas encore jugée" in m]
        check("the next table message reminds the GM once, with the shot's total", len(told) == 1 and "numegonov" in told[0] and "total 7" in told[0] and "[TOUCHE]" in told[0]
              and told[0].startswith("[numegonov] Je termine mon tour"), str([m[:60] for m in told]))

    bad = [k for k, v in results.items() if not v]
    print(f"RESULT {'PASS' if not bad else 'FAIL'} {len(results) - len(bad)}/{len(results)}")
    sys.exit(1 if bad else 0)


asyncio.run(main())
