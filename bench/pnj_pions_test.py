"""No server: the people of a scene stand on the map (DND-czob; Alex, 17 Dec 2026, Golgoth at the Horn Inn: « la voyageuse est apparue
seulement quand elle a interagi, il aurait fallu que les personnages mentionnés par le MJ apparaissent déjà sur la carte, l'auberge était
vide »). Played through Table.play with a scripted GM that replays that evening's replies word for word:
- a place's own people (data/gens_des_lieux.json) are placed when the party comes in, and named in the place sheet;
- whoever speaks ([PNJ:Nom]) with no token on the map gets one next to the player who acted, with a type guessed from the name;
- the GM's own [CARTE] of the same reply counts first; a type he gives later replaces the guessed picture;
- never a voice off stage, a crowd, a player's character, nor a speaker of the map the party just left.
Usage: python bench/pnj_pions_test.py"""
import asyncio, json, os, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ["DND_TTS"] = "off"
os.environ["DND_LIGHTS"] = "off"
os.environ["DND_ENGINE"] = "script"
from server import engines
from server.app import Table
from server.tactical import _key

results = {}


def check(name, ok, detail=""):
    results[name] = bool(ok)
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""), flush=True)


GOLGOTH = {"id": "golgoth", "nom": "Golgoth", "niveau": 2, "classe": "Barbare", "pv_max": 24, "ca": 14, "modificateurs": {"FOR": 3, "DEX": 1, "CON": 2}}
LYSA = {"id": "lysa", "nom": "Lysa", "niveau": 2, "classe": "Roublard", "pv_max": 16, "ca": 14, "modificateurs": {"DEX": 3}}


class Screen:
    async def send_json(self, m):
        pass


async def table(folder, sheets):
    (folder / "characters").mkdir(exist_ok=True)
    for s in sheets:
        (folder / "characters" / f"{s['id']}.json").write_text(json.dumps(s, ensure_ascii=False), encoding="utf-8")
    t = Table(folder=folder)
    screens = {s["nom"]: Screen() for s in sheets}
    t.clients = set(screens.values())
    t.devices = {sc: {"seat": [n]} for n, sc in screens.items()}
    t.cast = set(screens)
    engines.Script.lines, engines.Script.heard = ['[CARTE] {"lieu": "haut_corn"}\n[MJ] Haut-Corn, au crépuscule.'], []
    await t.start("essai-la-cave-du-fanal")
    return t


async def say(t, who, text, reply):
    engines.Script.lines = [reply]
    await t.play(text, who)
    return engines.Script.heard[-1]


def names(t):
    return {k: tok for k, tok in t.board.tokens.items() if not tok["pj"]}


async def main():
    with tempfile.TemporaryDirectory() as tmp:
        t = await table(Path(tmp), [GOLGOTH])
        check("the game opens on the square of Haut-Corn", t.board.place == "haut_corn", str(t.board.place))
        # 17 Dec, turn 1: the muleteer speaks on the square, the GM places nobody
        await say(t, "Golgoth", "Je demande aux gens autour s'ils connaissent un endroit pour des contrats.",
                  "[MJ] Un vieux muletier éclate de rire et fait signe à Golgoth de s'asseoir.\n"
                  "[PNJ:Muletier] Un type seul, qui cherche du travail ? Va voir l'auberge ce soir.\n[MJ] Tu comptes y aller ?")
        mule = t.board.tokens.get("muletier")
        gol = t.board.tokens["golgoth"]
        check("turn 1: the muleteer who spoke has a token, next to Golgoth", mule and max(abs(mule["x"] - gol["x"]), abs(mule["y"] - gol["y"])) == 1, str(mule))
        check("turn 1: neutral, a villager's picture (no muleteer in the list)", mule and mule.get("neutre") and mule["img"] == t.board.catalog()["types"]["villageois"], str(mule))
        check("turn 1: the public map carries it", any(p["nom"] == "Muletier" for p in t.state["carte"]["pions"]))
        check("turn 1: kept in the journal", any('"pion_parle"' in l and "Muletier" in l for l in t.log_file.read_text(encoding="utf-8").splitlines()))

        # 17 Dec, turn 2: into the inn; the GM describes muleteers and a woman, writes no token
        await say(t, "Golgoth", "J'y vais.",
                  '[CARTE] {"lieu": "auberge_du_corn"}\n[MJ] La porte s\'ouvre sur la chaleur, la fumée et le bruit.\n'
                  "[MJ] Au bout de la longue table, une femme en manteau de voyage étale des papiers devant elle.\n[MJ] Que fais-tu ?")
        you = t.board.tokens.get("youenn")
        check("turn 2: the inn is not empty: Youenn the innkeeper stands behind his counter", you and abs(you["x"] - 8) <= 2 and abs(you["y"] - 3) <= 2, str(you))
        check("turn 2: Youenn has the innkeeper's picture and is neutral", you and you["img"] == t.board.catalog()["types"]["aubergiste"] and you.get("neutre"), str(you))
        check("turn 2: the muleteer of the square stayed on the square", "muletier" not in t.board.tokens)
        heard = await say(t, None, "(Hors jeu, déplacement : Golgoth vient de se déplacer sur la carte.)",
                          "[PNJ:Voyageuse] [whispers] Tu cherches quelqu'un, ou tu cherches une table ?\n"
                          "[MJ] Youenn l'aubergiste lève un sourcil depuis le comptoir.\n"
                          '[ETAT] {"voix": {"Voyageuse": "Christine"}}\n[CARTE] {"pions": [{"nom": "Voyageuse", "type": "mercenaire femme", "pres_de": "Golgoth"}]}')
        check("the place sheet names Youenn as already on the map", "Youenn (l'aubergiste, derrière le comptoir)" in heard and "posées sur la carte" in heard, heard[heard.find("Personnes"):][:200])
        voy = t.board.tokens.get("voyageuse")
        check("turn 3: the GM's own [CARTE] of the same reply counts first (his type, no second token)",
              voy and voy["img"] == t.board.catalog()["types"]["mercenaire femme"] and not voy.get("auto")
              and sum(1 for tok in names(t).values() if "voyageuse" in _key(tok["nom"])) == 1, str(voy))

        # a speaker named longer than the token (« Youenn l'aubergiste ») is the same person
        before = set(t.board.tokens)
        await say(t, "Golgoth", "Je commande une bière.", "[PNJ:Youenn l'aubergiste] Deux sous.")
        check("« Youenn l'aubergiste » speaking is Youenn: no second token", set(t.board.tokens) == before, str(set(t.board.tokens) - before))

        # off stage, crowds, the players' own characters: nobody placed
        await say(t, "Golgoth", "J'écoute.", "[PNJ:Voix derrière la porte] Ouvrez !\n[PNJ:Foule] Hourra !\n[PNJ:Golgoth] Hm.\n[PNJ] Psst.")
        check("a voice behind the door, a crowd, a player's character, a nameless line: no token", set(t.board.tokens) == before, str(set(t.board.tokens) - before))

        # a guessed woman, then the GM gives the type: his picture replaces the guess
        await say(t, "Golgoth", "Je regarde la cuisine.", "[PNJ:Cuisinière] Pas touche à ma soupe !")
        cook = t.board.tokens.get("cuisiniere")
        check("a speaker whose name sounds feminine gets a village woman's picture", cook and cook["img"] == t.board.catalog()["types"]["villageoise"] and cook.get("auto"), str(cook))
        await say(t, "Golgoth", "Je lui souris.", '[CARTE] {"pions": [{"nom": "Cuisinière", "type": "vieille femme", "zone": "cuisine"}]}\n[MJ] Elle grogne.')
        cook = t.board.tokens.get("cuisiniere")
        check("the GM's later type replaces the guessed picture", cook and cook["img"] == t.board.catalog()["types"]["vieille femme"] and not cook.get("auto"), str(cook))

        # a monster that speaks before being placed: its own picture when the list knows its name
        kind = t.board.kind_for("Gobelin")
        check("a speaker named after a known creature takes that type", kind == "gobelin" or kind in t.board.catalog()["types"] and kind not in ("villageois", "villageoise"), kind)

        # a speaker on the map left during the reply is not carried to the new one
        await say(t, "Golgoth", "Je sors.", '[PNJ:Palefrenier] Bonne route !\n[CARTE] {"lieu": "haut_corn"}\n[MJ] Le vent du col te saisit.')
        check("a speaker of the inn, left in the same reply, is not placed on the square", t.board.place == "haut_corn" and "palefrenier" not in t.board.tokens, str(list(t.board.tokens)))
        check("leaving the inn takes Youenn off the board", "youenn" not in t.board.tokens)
        await say(t, "Golgoth", "J'y retourne.", '[CARTE] {"lieu": "auberge_du_corn"}\n[MJ] La chaleur, encore.')
        check("coming back: Youenn behind his counter again", "youenn" in t.board.tokens)
        await t.reset()

    with tempfile.TemporaryDirectory() as tmp:          # two players: the speaker goes next to the one who acted
        t = await table(Path(tmp), [GOLGOTH, LYSA])
        g = t.board.tokens["golgoth"]
        t.board.tokens["lysa"]["x"], t.board.tokens["lysa"]["y"] = t.board._free_near(g["x"] - 6, g["y"] - 6, ignore="lysa")          # far from Golgoth
        await say(t, "Lysa", "Je frappe à la porte de la maison.", "[PNJ:Vieil homme] Qui va là ?")
        old, lysa = t.board.tokens.get("vieil homme"), t.board.tokens["lysa"]
        check("the speaker stands next to the player who acted, not the first one", old and max(abs(old["x"] - lysa["x"]), abs(old["y"] - lysa["y"])) <= 1
              and max(abs(old["x"] - g["x"]), abs(old["y"] - g["y"])) > 1, str((old, lysa, g)))
        check("its name is in the token list: its own picture", old and old["img"] == t.board.catalog()["types"]["vieil homme"], str(old))
        await t.reset()

    bad = [k for k, v in results.items() if not v]
    print(f"RESULT {'PASS' if not bad else 'FAIL'} {len(results) - len(bad)}/{len(results)}")
    sys.exit(1 if bad else 0)


asyncio.run(main())
