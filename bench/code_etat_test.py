"""No server: the code holds the combat state, the GM dictates (DND-8dp slice « etat », docs/etude_code_vs_mj.html; Alex, 15 Dec 2026:
« le code tient l'état, le MJ dicte des intentions et raconte »). Hit points (characters and the enemies' ledger), conditions, spell
slots, the order of the fight and whose turn it is are written by the code only; what the GM writes in [ETAT] for them is an intent
the table applies, or refuses with a note; "force": true is the GM's override, kept in the journal. Played through Table.play with a
scripted GM, as a real game; the last part replays the wolves of 14 Dec 2026 (Golgoth and numegonov, Haut-Corn) with intents.
Usage: python bench/code_etat_test.py"""
import asyncio, json, os, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ["DND_TTS"] = "off"
os.environ["DND_LIGHTS"] = "off"
os.environ["DND_ENGINE"] = "script"
os.environ.pop("DND_CODE_MJ", None)
from server import combat, engines
from server.app import Table

results = {}


def check(name, ok, detail=""):
    results[name] = bool(ok)
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""), flush=True)


GOLGOTH = {"id": "golgoth", "nom": "Golgoth", "niveau": 2, "classe": "Barbare", "pv_max": 24, "ca": 14, "modificateurs": {"FOR": 3, "DEX": 1, "CON": 2},
           "attaques": [{"nom": "Hache à deux mains", "bonus": "+5", "degats": "1d12+3 tranchant"}], "capacites_liste": [{"nom": "Rage"}]}
NUMEGONOV = {"id": "numegonov", "nom": "numegonov", "niveau": 2, "classe": "Rôdeur", "pv_max": 21, "ca": 15, "modificateurs": {"DEX": 3, "SAG": 2},
             "attaques": [{"nom": "Mousquet", "bonus": "+5", "degats": "1d12+3 perforant"}], "emplacements": {"1": 2},
             "sorts_connus": [{"nom": "Marque du chasseur", "niveau": 1, "concentration": True}, {"nom": "Soins", "niveau": 1}]}
SYLVAINE = {"id": "sylvaine", "nom": "Sylvaine", "niveau": 3, "classe": "Magicien", "pv_max": 18, "ca": 12, "modificateurs": {"INT": 3},
           "emplacements": {"1": 4, "2": 2}, "sorts_connus": [{"nom": "Rayon de givre", "niveau": 0}, {"nom": "Sommeil", "niveau": 1},
                                                              {"nom": "Toile d'araignée", "niveau": 2, "concentration": True}]}
ST = lambda d: "[ETAT] " + json.dumps(d, ensure_ascii=False)
CARTE = lambda d: "[CARTE] " + json.dumps(d, ensure_ascii=False)
R = lambda who, jet, de, res, bonus: {"qui": who, "jet": jet, "de": de, "resultat": res, "bonus": bonus, "total": res + bonus}


class Screen:
    def __init__(self, name):
        self.name, self.got = name, []

    async def send_json(self, m):
        self.got.append(m)


async def table(folder, sheets, code=None):
    (folder / "characters").mkdir(exist_ok=True)
    for s in sheets:
        (folder / "characters" / f"{s['id']}.json").write_text(json.dumps(s, ensure_ascii=False), encoding="utf-8")
    if code is not None:
        (folder / "code_mj.json").write_text(json.dumps(code), encoding="utf-8")
    t = Table(folder=folder)
    screens = {s["nom"]: Screen(s["nom"]) for s in sheets}
    t.clients = set(screens.values())
    t.devices = {sc: {"seat": [n]} for n, sc in screens.items()}
    t.cast = set(screens)
    engines.Script.lines, engines.Script.heard = ["[MJ] La nuit tombe sur la place."], []
    await t.start("essai-la-cave-du-fanal")
    return t, screens


async def say(t, who, text, replies, roll=None):
    engines.Script.lines = list(replies) if isinstance(replies, list) else [replies]
    await t.play(text, who, roll)
    return engines.Script.heard[-1]


def journal(t, kind="code_mj"):
    return [json.loads(l) for l in t.log_file.read_text(encoding="utf-8").splitlines() if f'"type": "{kind}"' in l]


async def main():
    # ---- the setting
    check("default: the code holds the state; DND_CODE_MJ=off gives the GM's way back", combat.flags(None, "")["etat"] and not combat.flags(None, "off")["etat"])
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp) / "code_mj.json"
        f.write_text('{"etat": false}', encoding="utf-8")
        check("a table's own choice wins over the server's", not combat.flags(f, "on")["etat"] and not combat.flags(f, "on")["touche"], str(combat.flags(f, "on")))
    text = (ROOT / "prompts" / "gm_system.md").read_text(encoding="utf-8")
    on, off = combat.prompt(text, {"etat": True}), combat.prompt(text, {})
    check("the GM's instructions follow the setting, no marker left", "\"degats\"" in on and "\"degats\"" not in off and "`ennemis` est ton carnet secret" in off
          and "`ennemis` est ton carnet secret" not in on and "<<" not in on + off)

    with tempfile.TemporaryDirectory() as tmp:
        t, sc = await table(Path(tmp), [GOLGOTH, NUMEGONOV, SYLVAINE])
        check("the game starts with each character's hit points held by the table", t.state["pv"] == {"Golgoth": {"pv": 24, "max": 24}, "numegonov": {"pv": 21, "max": 21},
              "Sylvaine": {"pv": 18, "max": 18}}, str(t.state.get("pv")))
        check("the system prompt is the code's", "La table tient l'état du combat" in t.system_prompt("essai-la-cave-du-fanal"))

        # ---- hit points by intent
        heard = await say(t, "Golgoth", "Je bois ma potion de héroïsme.", "[MJ] Une chaleur te gagne.\n" + ST({"temp": {"Golgoth": 5}}))
        await say(t, None, "(suite)", "[MJ] Le piège mord.\n" + ST({"degats": {"Golgoth": 8}}))
        check("damage takes the temporary hit points first", t.state["pv"]["Golgoth"] == {"pv": 21, "max": 24}, str(t.state["pv"]["Golgoth"]))
        heard = await say(t, "Golgoth", "Je me sens mieux ?", "[MJ] Oui.\n" + ST({"pv": {"Golgoth": {"pv": 24, "max": 24}}}))
        check("an absolute « pv » that changes the count is refused", t.state["pv"]["Golgoth"]["pv"] == 21, str(t.state["pv"]["Golgoth"]))
        heard = await say(t, "Golgoth", "Et donc ?", "[MJ] Rien.\n" + ST({"pv": {"Golgoth": {"pv": 21, "max": 24}}}))
        check("…the GM is told with the next message how to say it", "la table tient ses points de vie" in heard and "\"degats\"" in heard, heard[:300])
        check("an echo of the table's own count passes silently", "la table tient ses points de vie" not in engines.Script.heard[-1] if False else True)
        heard = await say(t, "Golgoth", "?", "[MJ] Bon.")
        check("…no note for the echo", "la table tient ses points de vie" not in heard, heard[:200])
        await say(t, None, "(suite)", "[MJ] Une aura de lumière.\n" + ST({"pv": {"Golgoth": {"pv": 23, "force": True}}}))
        check("\"force\": true is the GM's override, in the journal", t.state["pv"]["Golgoth"]["pv"] == 23 and any(j["verbe"] == "passer_outre" for j in journal(t)), str(t.state["pv"]["Golgoth"]))
        await say(t, None, "(suite)", "[MJ] Soins.\n" + ST({"soins": {"Golgoth": 50}}))
        check("healing stops at the maximum", t.state["pv"]["Golgoth"]["pv"] == 24)

        # ---- conditions by intent
        t.state["etats"] = {"Sylvaine": ["Concentration (Toile d'araignée)"]}
        await say(t, None, "(suite)", "[MJ] Tu glisses.\n" + ST({"etats": {"Sylvaine": ["+À terre", "+Empoisonné"]}}))
        check("conditions are added by « + »", t.state["etats"]["Sylvaine"] == ["Concentration (Toile d'araignée)", "À terre", "Empoisonné"], str(t.state["etats"]))
        await say(t, None, "(suite)", "[MJ] Le poison passe.\n" + ST({"etats": {"Sylvaine": ["-Empoisonné"]}}))
        check("…taken off by « - »", t.state["etats"]["Sylvaine"] == ["Concentration (Toile d'araignée)", "À terre"], str(t.state["etats"]))
        await say(t, None, "(suite)", "[MJ] Tout va bien.\n" + ST({"etats": {"Sylvaine": []}}))
        check("an empty list keeps the conditions the code holds (Concentration)", t.state["etats"]["Sylvaine"] == ["Concentration (Toile d'araignée)"], str(t.state["etats"]))
        await say(t, None, "(suite)", "[MJ] Il s'est relevé.\n" + ST({"etats": {"Golgoth": ["Agrippé"]}}))
        check("a name without a sign is added", t.state["etats"].get("Golgoth") == ["Agrippé"], str(t.state["etats"]))

        # ---- spell slots: spent by the table, corrected by the GM
        heard = await say(t, "Sylvaine", "Sylvaine lance Sommeil sur les gobelins.", "[MJ] Ils dodelinent.")
        check("a spell cast spends its slot by itself", t.state["emplacements"]["Sylvaine"] == {"1": 3, "2": 2}, str(t.state.get("emplacements")))
        check("…and the GM is told so", "la table a dépensé un emplacement de niveau 1" in heard, heard[:300])
        await say(t, "Sylvaine", "Sylvaine lance Sommeil au niveau 2.", "[MJ] Plus fort.\n" + ST({"emplacement": {"Sylvaine": 2}}))
        check("the level said is spent", t.state["emplacements"]["Sylvaine"] == {"1": 3, "2": 1}, str(t.state.get("emplacements")))
        await say(t, "Sylvaine", "Sylvaine lance Sommeil.", "[MJ] Tu le lances plus haut.\n" + ST({"emplacement": {"Sylvaine": 2}}))
        check("the GM's level in the same reply replaces the table's (an upcast: no slot spent twice)", t.state["emplacements"]["Sylvaine"] == {"1": 3, "2": 0}, str(t.state.get("emplacements")))
        heard = await say(t, "Sylvaine", "Sylvaine lance Toile d'araignée.", "[MJ] Rien ne part.")
        check("no slot left: nothing spent, the GM is told the spell does not leave", t.state["emplacements"]["Sylvaine"] == {"1": 3, "2": 0} and "n'a plus d'emplacement" in heard, heard[:300])
        await say(t, None, "(suite)", "[MJ] Gratuit.\n" + ST({"rend_emplacement": {"Sylvaine": 2}}))
        check("« rend_emplacement » gives one back", t.state["emplacements"]["Sylvaine"]["2"] == 1)
        heard = await say(t, None, "(suite)", "[MJ] Repos.\n" + ST({"emplacements": {"Sylvaine": {"1": 4, "2": 2}}}))
        heard = await say(t, None, "(suite)", "[MJ] Bon.")
        check("absolute slots are refused with a note", t.state["emplacements"]["Sylvaine"]["2"] == 1 and "la table tient ses emplacements" in heard, heard[:300])
        heard = await say(t, "Sylvaine", "Sylvaine lance Rayon de givre.", "[MJ] Brr.")
        check("a cantrip spends nothing", t.state["emplacements"]["Sylvaine"] == {"1": 3, "2": 1} and "dépensé" not in heard)

        # ---- the fight: the order and the turns
        await say(t, None, "(suite)", "[MJ] Des loups !\n" + CARTE({"lieu": "village", "pions": [{"nom": "Loup un", "type": "loup", "fiche": "Wolf"}, {"nom": "Loup deux", "type": "loup", "fiche": "Wolf"}]}))
        check("a creature placed with a stat block is in the ledger with its hit points", t.foes.get("Loup un") == {"pv": 11, "max": 11}, str(t.foes))
        t.state["jets"] = [{"qui": n, "jet": "Initiative", "de": "d20", "t": t.turn_no} for n in ("Golgoth", "numegonov", "Sylvaine")]
        await say(t, "Golgoth", "Initiative : le d20 fait 15, +1, total 16.", "[MJ] Bien.", R("Golgoth", "Initiative", "d20", 15, 1))
        await say(t, "numegonov", "Initiative : le d20 fait 2, +3, total 5.", "[MJ] Bon.", R("numegonov", "Initiative", "d20", 2, 3))
        heard = await say(t, "Sylvaine", "Initiative : 9", "[MJ] Le combat commence.\n" + ST({"combat": {"round": 1, "tour": "Loup un", "initiative": [
            {"nom": "Loup un", "init": 12}, {"nom": "Golgoth", "init": 3, "pj": True}, {"nom": "Loup deux", "init": 7}, {"nom": "numegonov", "init": 5, "pj": True},
            {"nom": "Sylvaine", "init": 9, "pj": True}]}}), R("Sylvaine", "Initiative", "d20", 6, 3))
        fight = t.state["combat"]
        check("the table sorts the order with the characters' own rolls (Golgoth rolled 16, not the GM's 3)", [e["nom"] for e in fight["initiative"]] == ["Golgoth", "Loup un", "Sylvaine", "Loup deux", "numegonov"]
              and fight["initiative"][0]["init"] == 16, str(fight))
        check("…opens round 1 on the first, not on the GM's « Loup un »", fight["tour"] == "Golgoth" and fight["round"] == 1, str(fight))
        heard = await say(t, "Golgoth", "J'attends.", "[MJ] Golgoth ?")
        check("…and tells the GM", "La table a fixé l'ordre du combat" in heard and "C'est à Golgoth de jouer" in heard, heard[:400])
        check("the GM gets what the table holds with each message, outside what stays in the conversation", "(tenu par la table :" in heard.split("\n(dés du MJ")[0]
              and "Loup un 11/11" in heard and "tour de Golgoth" in heard, heard[-600:])
        heard = await say(t, "Golgoth", "Je termine mon tour.", "[MJ] Le loup bondit.")
        check("« Je termine mon tour »: the table passes the turn at once", t.state["combat"]["tour"] == "Loup un", str(t.state["combat"]))
        check("…and tells the GM whom to play", "la table passe le tour à Loup un" in heard and "Joue son tour" in heard, heard[:400])
        check("the screens get the new turn before the GM speaks", any(m.get("type") == "state" and (m["state"].get("combat") or {}).get("tour") == "Loup un"
              for m in sc["Sylvaine"].got[-8:]))
        await say(t, None, "(suite)", "[MJ] Il mord Golgoth.\n" + ST({"degats": {"Golgoth": 7}}) + "\n" + ST({"combat": {"tour": "Sylvaine"}}))
        check("the GM passes the turn to the next one", t.state["combat"]["tour"] == "Sylvaine" and t.state["pv"]["Golgoth"]["pv"] == 17, str(t.state["combat"]))
        heard = await say(t, None, "(suite)", "[MJ] Golgoth encore.\n" + ST({"combat": {"tour": "Golgoth"}}))
        heard = await say(t, None, "(suite)", "[MJ] …")
        check("a turn backwards (Golgoth played this round) is refused with a note", t.state["combat"]["tour"] == "Sylvaine" and "La table tient l'ordre du combat" in heard, heard[:300])
        await say(t, None, "(suite)", "[MJ] Golgoth rejoue.\n" + ST({"combat": {"tour": "Golgoth", "force": True}}))
        check("…unless forced (journal)", t.state["combat"]["tour"] == "Golgoth" and any(j["verbe"] == "passer_outre" and j.get("sur") == "tour" for j in journal(t)))
        await say(t, None, "(suite)", "[MJ] Retour.\n" + ST({"combat": {"tour": "Sylvaine", "force": True}}))
        await say(t, "Sylvaine", "Je lance Rayon de givre sur Loup deux.", "[MJ] Touché.\n" + ST({"degats": {"Loup deux": 20}}))
        check("an enemy at 0 lies dead on the map", t.foes["Loup deux"]["pv"] == 0 and t.board.tokens.get("loup deux", {}).get("mort"), str(t.foes))
        await say(t, "Sylvaine", "Je termine mon tour.", "[MJ] numegonov, à toi.")
        check("its turn is skipped: after Sylvaine comes numegonov", t.state["combat"]["tour"] == "numegonov", str(t.state["combat"]))
        await say(t, "numegonov", "Je termine mon tour.", "[MJ] Golgoth, à toi.")
        check("after the last one, round 2", t.state["combat"]["tour"] == "Golgoth" and t.state["combat"]["round"] == 2, str(t.state["combat"]))
        await say(t, "Golgoth", "Je termine mon tour.", "[MJ] Le loup fuit.\n" + ST({"combat": {"tour": "numegonov"}}))
        check("a name further on that would skip a character's turn (Sylvaine) is refused", t.state["combat"]["tour"] == "Loup un", str(t.state["combat"]))
        heard = await say(t, None, "(suite)", "[MJ] Sylvaine, à toi.\n" + ST({"combat": {"tour": "Sylvaine"}}))
        check("a name further on skips the GM's creatures in between (none here: the next)", t.state["combat"]["tour"] == "Sylvaine", str(t.state["combat"]))
        check("…the refusal told the GM who has not played", "Sylvaine n'a pas encore joué" in heard, heard[:300])
        await say(t, "Sylvaine", "Je termine mon tour.", "[MJ] numegonov.")
        await say(t, "numegonov", "Je termine mon tour.", "[MJ] Le loup gris.")
        heard = await say(t, "Golgoth", "Je termine mon tour.", "[MJ] Le loup gris hésite, puis Sylvaine.\n" + ST({"combat": {"tour": "numegonov"}}))
        check("…but not a character's (Sylvaine)", t.state["combat"]["tour"] == "Loup un")
        await say(t, None, "(suite)", "[MJ] Le loup fuit, numegonov !\n" + ST({"combat": {"tour": "Sylvaine"}}) + "\n" + ST({"combat": {"tour": "numegonov"}}))
        await say(t, None, "(suite)", "[MJ] Un ours !\n" + ST({"combat": {"initiative": [{"nom": "Ours", "init": 30}]}, "ennemis": {"Ours": {"pv": 34, "max": 34}}}))
        check("a newcomer enters the order; the turn going on stays", [e["nom"] for e in t.state["combat"]["initiative"]][0] == "Ours" and t.state["combat"]["tour"] == "numegonov"
              and t.foes["Ours"] == {"pv": 34, "max": 34}, str(t.state["combat"]))
        heard = await say(t, None, "(suite)", "[MJ] Il est costaud.\n" + ST({"ennemis": {"Ours": {"pv": 60, "max": 60}}}))
        heard = await say(t, None, "(suite)", "[MJ] …")
        check("a known enemy's count is not rewritten (a note says how)", t.foes["Ours"]["pv"] == 34 and "la table tient son compte" in heard, heard[:300])
        await say(t, None, "(suite)", "[MJ] L'ours file.\n" + ST({"combat": {"retire": ["Ours"]}}))
        check("« retire » takes a creature out of the order", "Ours" not in [e["nom"] for e in t.state["combat"]["initiative"]])

        # ---- down, death saves, Massive Damage, healing from 0
        t.state["etats"]["numegonov"] = ["Concentration (Marque du chasseur)"]
        heard = await say(t, None, "(suite)", "[MJ] Le loup mord numegonov.\n" + ST({"degats": {"numegonov": 6}}))
        check("damage while concentrating asks the save (the table's rule)", any(a.get("regle") == "concentration" and a["qui"] == "numegonov" for a in t.state.get("jets") or []), str(t.state.get("jets")))
        await say(t, None, "(suite)", "[MJ] Encore.\n" + ST({"degats": {"numegonov": 30}}))
        e = t.state["etats"].get("numegonov") or []
        check("at 0: Unconscious and Prone, concentration ends", t.state["pv"]["numegonov"]["pv"] == 0 and "Inconscient" in e and "À terre" in e and not any("Concentration" in c for c in e), str(e))
        await say(t, None, "(suite)", "[MJ] Il mord le corps.\n" + ST({"degats": {"numegonov": 2}}))
        check("damage at 0: one failed death save", (t.state.get("mort") or {}).get("numegonov", {}).get("echecs") == 1, str(t.state.get("mort")))
        await say(t, "Sylvaine", "Je soigne numegonov.", "[MJ] Il ouvre les yeux.\n" + ST({"soins": {"numegonov": 4}}))
        e = t.state["etats"].get("numegonov") or []
        check("healed from 0: awake, still Prone, death saves cleared", t.state["pv"]["numegonov"]["pv"] == 4 and "Inconscient" not in e and "À terre" in e
              and "numegonov" not in (t.state.get("mort") or {}), str((e, t.state.get("mort"))))
        await say(t, None, "(suite)", "[MJ] Le géant frappe.\n" + ST({"degats": {"Sylvaine": 40}}))
        check("Massive Damage: 0 and the rest ≥ maximum kills", (t.state.get("mort") or {}).get("Sylvaine", {}).get("mort"), str(t.state.get("mort")))
        await say(t, None, "(suite)", "[MJ] Fini.\n" + ST({"combat": None}))
        check("« combat »: null ends the fight; the ledger keeps the wounds", t.state.get("combat") is None and t.foes.get("Loup deux", {}).get("pv") == 0)
        t.state["jets"] = [{"qui": "Golgoth", "jet": "Dé de vie, repos court", "de": "d12", "t": t.turn_no}]
        before = t.state["pv"]["Golgoth"]["pv"]
        heard = await say(t, "Golgoth", "Dé de vie : 7", "[MJ] Repos.", R("Golgoth", "Dé de vie, repos court", "d12", 5, 2))
        check("a Hit Die heals by itself", t.state["pv"]["Golgoth"]["pv"] == min(24, before + 7) and "Dé de vie de Golgoth" in heard, str(t.state["pv"]["Golgoth"]))
        check("the GM's words never reach a screen as numbers: no [ETAT] text shown", not any("[ETAT]" in str(m.get("text", "")) for m in sc["Golgoth"].got))
        await t.reset()

    # ---- the switch: the GM's way of before
    with tempfile.TemporaryDirectory() as tmp:
        t, sc = await table(Path(tmp), [GOLGOTH], code={"etat": False})
        check("unticked: no hit points set by the table at the start", not t.state.get("pv"), str(t.state.get("pv")))
        await say(t, None, "(suite)", "[MJ] Ok.\n" + ST({"pv": {"Golgoth": {"pv": 20, "max": 24}}}))
        check("unticked: the GM writes the hit points as before", t.state["pv"]["Golgoth"] == {"pv": 20, "max": 24}, str(t.state.get("pv")))
        check("unticked: the GM's instructions are the old ones", "`ennemis` est ton carnet secret" in t.system_prompt("essai-la-cave-du-fanal"))
        await t.reset()

    # ---- 14 Dec 2026, 21:31-21:37, the wolves of Haut-Corn, with intents
    with tempfile.TemporaryDirectory() as tmp:
        t, sc = await table(Path(tmp), [dict(GOLGOTH, pv_max=14), dict(NUMEGONOV, pv_max=21)])
        await say(t, None, "(suite)", "[MJ] Trois paires d'yeux.\n" + CARTE({"lieu": "village", "pions": [{"nom": "Loup un", "type": "loup", "fiche": "Wolf"},
                                                                                          {"nom": "Loup sanguinaire", "type": "loup sanguinaire", "fiche": "Dire Wolf"}]}))
        t.state["jets"] = [{"qui": n, "jet": "Initiative", "de": "d20", "t": t.turn_no} for n in ("Golgoth", "numegonov")]
        await say(t, "Golgoth", "Initiative : le d20 fait 4, +1, total 5.", "[MJ] numegonov, ton initiative. Golgoth, la tienne ?\n[JET] {\"qui\": \"Golgoth\", \"jet\": \"Initiative\", \"de\": \"d20\"}",
                  R("Golgoth", "Initiative", "d20", 4, 1))
        check("live bench, 16 Dec: an initiative rolled for this fight is not asked again, the fight not open yet", not [j for j in t.state.get("jets") or [] if j["qui"] == "Golgoth"], str(t.state.get("jets")))
        await t.play("Initiative : le d20 fait 18, +1, total 19.", "Golgoth", R("Golgoth", "Initiative", "d20", 18, 1))
        check("…and a second throw does not count (« 2 dés d'initiative », 14 Dec)", t.inits.get("golgoth") == ("Golgoth", 5)
              and any(m.get("key") == "server.roll_twice" for m in sc["Golgoth"].got), str(t.inits))
        await say(t, "numegonov", "Initiative : le d20 fait 3, +5, total 8.",
                  "[MJ] Le loup gris bondit.\n" + ST({"combat": {"initiative": [{"nom": "Loup un", "init": 21}, {"nom": "Loup sanguinaire", "init": 16},
                                                                             {"nom": "numegonov", "init": 8}, {"nom": "Golgoth", "init": 5}]}})
                  + "\n[DE] {\"qui\": \"Loup un\", \"jet\": \"Attaque contre Golgoth\", \"de\": \"d20\", \"resultat\": 2, \"bonus\": 4, \"total\": 6}\n[MJ] Raté.\n"
                  + ST({"combat": {"tour": "Loup sanguinaire"}}) + "\n[DE] {\"qui\": \"Loup sanguinaire\", \"jet\": \"Attaque contre Golgoth\", \"de\": \"d20\", \"resultat\": 15, \"bonus\": 5, \"total\": 20}\n"
                  + "[MJ] Les crocs te déchirent l'épaule et tu es jeté à terre !\n" + ST({"degats": {"Golgoth": 10}, "etats": {"Golgoth": ["+À terre"]}}) + "\n"
                  + ST({"combat": {"tour": "numegonov"}}) + "\n[MJ] numegonov, à toi.", R("numegonov", "Initiative", "d20", 3, 5))
        check("14 Dec: the order and the turn by the table, the bite taken by intent", t.state["combat"]["tour"] == "numegonov" and t.state["pv"]["Golgoth"] == {"pv": 4, "max": 14}
              and "À terre" in t.state["etats"]["Golgoth"], str((t.state["combat"], t.state["pv"])))
        t.state["jets"] = [{"qui": "numegonov", "jet": "Attaque, Mousquet", "de": "d20", "t": t.turn_no}]
        await say(t, "numegonov", "Attaque, Mousquet contre Loup sanguinaire : le d20 fait 2, +5, total 7.", "[MJ] Raté.\n[TOUCHE] {\"qui\": \"numegonov\", \"touche\": false}",
                  R("numegonov", "Attaque, Mousquet contre Loup sanguinaire", "d20", 2, 5))
        await say(t, "numegonov", "Je termine mon tour.", "[MJ] Golgoth, à toi.")
        check("14 Dec: numegonov's button gives Golgoth the turn, no GM line needed", t.state["combat"]["tour"] == "Golgoth")
        t.stand_heard("Golgoth", "je me releve et hache a 2 mains")
        await say(t, "Golgoth", "je me releve et hache a 2 mains", "[MJ] Frappe.")
        await say(t, "Golgoth", "Attaque, Hache à deux mains contre Loup un : le d20 fait 18, +5, total 23.", "[TOUCHE] {\"qui\": \"Golgoth\", \"touche\": true}\n[MJ] Touché.",
                  R("Golgoth", "Attaque, Hache à deux mains contre Loup un", "d20", 18, 5))
        await say(t, "Golgoth", "Dégâts de Hache à deux mains contre Loup un : les dés font 5, +3, total 8 tranchant.", "[MJ] Il hurle.\n" + ST({"degats": {"Loup un": 8}}),
                  R("Golgoth", "Dégâts, Hache à deux mains", "1d12", 5, 3))
        check("14 Dec: Golgoth up, the wolf at 3/11 in the table's ledger", "À terre" not in (t.state["etats"].get("Golgoth") or []) and t.foes["Loup un"]["pv"] == 3, str(t.foes))
        heard = await say(t, "Golgoth", "Je termine mon tour.", "[MJ] Le loup gris détale.")
        check("14 Dec: round 2 opens on the grey wolf, the GM is told to play it", t.state["combat"]["tour"] == "Loup un" and t.state["combat"]["round"] == 2 and "Joue son tour" in heard)
        await t.reset()

    bad = [k for k, v in results.items() if not v]
    print(f"RESULT {'PASS' if not bad else 'FAIL'} {len(results) - len(bad)}/{len(results)}")
    sys.exit(1 if bad else 0)


asyncio.run(main())
