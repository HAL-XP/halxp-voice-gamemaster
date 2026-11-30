"""Magic items. First without the GM: objects gained, used, renamed and lost are written into a character file. Then with the real GM
on the test server (8444): told that a character finds two healing potions, it writes them on the sheet; told that one is drunk, one is left;
asked to read an item it has to look up, it quotes the text it received.
Usage: python bench/items_test.py [unit]"""
import asyncio, json, os, re, ssl, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
checks = []


def check(name, ok, detail=""):
    checks.append(bool(ok))
    print(("ok   " if ok else "FAIL ") + name + (f"  [{detail}]" if detail else ""), flush=True)


def unit():
    with tempfile.TemporaryDirectory() as tmp:
        os.environ["DND_CHARS"] = tmp
        os.environ["DND_TTS"] = os.environ["DND_LIGHTS"] = "off"
        sys.path.insert(0, str(ROOT))
        import server.app as app
        sheet = Path(tmp) / "a.json"
        sheet.write_text(json.dumps({"id": "a", "nom": "Brannoc", "inventaire": [{"nom": "Épée longue", "qte": 1, "genre": "arme"}]}), encoding="utf-8")
        bag = lambda: json.loads(sheet.read_text(encoding="utf-8"))["inventaire"]
        t = app.table
        from server import content
        free = content.FREE          # the public copy: the SRD's items only (no Dungeon Master's Guide)
        check("the items of both books are loaded, found under usual spellings" if not free else "the SRD's items are loaded, found under usual spellings",
              len(t.items.all) > (250 if free else 330) and (free or t.items.find("Alchemy Jug")) and t.items.find("bag of holding")["texte"].startswith("This bag") and t.items.find("potion of healing") and t.items.find("+1 longsword")["nom"].startswith("Weapon")
              and t.items.find("Cloak of protection") and t.items.find("nothing at all") is None)
        check("the GM's rules list the items and the two keys", "Bag of Holding" in t.items.prompt_section() and '"butin"' in t.items.prompt_section() and '"fiches"' in t.items.prompt_section())
        t.keep_loot({"Brannoc": [{"nom": "Potion de soins", "fiche": "Potion of Healing", "qte": 2, "detail": "Rend 2d4 + 2 points de vie."},
                                 {"nom": "Clé rouillée", "qte": 1}, {"nom": "Anneau d'argent gravé", "fiche": "Ring of Protection", "qte": 1}]})
        b = {i["nom"]: i for i in bag()}
        check("a magic item lands on the sheet with its count, text and kind", b["Potion de soins"]["qte"] == 2 and b["Potion de soins"]["genre"] == "magique"
              and b["Potion de soins"]["fiche"] == "Potions of Healing" and "2d4" in b["Potion de soins"]["detail"], str(b.get("Potion de soins")))
        check("a plain object too, and what was there stays", b["Clé rouillée"]["genre"] == "objet" and b["Épée longue"]["genre"] == "arme")
        check("an item with no description says its rarity and attunement", b["Anneau d'argent gravé"]["detail"] == "Objet magique, rare, harmonisation requise" and b["Anneau d'argent gravé"]["harmonisation"] is True,
              b["Anneau d'argent gravé"].get("detail"))
        check("the GM receives the text of what it handed out", sum("Potions of Healing" in n or "Ring of Protection" in n for n in t.notes_due) == 2)
        t.keep_loot({"Brannoc": [{"nom": "potion de soins", "qte": -1}, {"nom": "Clé rouillée", "qte": -1}, {"nom": "Rien", "qte": -1},
                                 {"nom": "Anneau d'argent gravé", "qte": 0, "renomme": "Anneau de protection", "detail": "+1 à la classe d'armure et aux jets de sauvegarde."}]})
        b = {i["nom"]: i for i in bag()}
        check("one drunk: one left; the key is gone; nothing is taken from what was never there", b["Potion de soins"]["qte"] == 1 and "Clé rouillée" not in b and "Rien" not in b)
        check("an identified item takes its real name and text", "Anneau de protection" in b and "Anneau d'argent gravé" not in b and b["Anneau de protection"]["detail"].startswith("+1"))
        t.notes_due.clear(); t.sheets_due.clear()
        t.look_up(["Bag of Holding", "Ogre" if free else "Mind Flayer", "Machin"])
        check("a look-up queues an item, a creature, and says when nothing is found",
              len(t.sheets_due) == 1 and any(n.startswith("Bag of Holding") for n in t.notes_due) and any("aucune fiche" in n for n in t.notes_due))


async def turn(ws):
    says, sheets = [], False
    while True:
        m = json.loads(await asyncio.wait_for(ws.recv(), 240))
        if m["type"] == "say":
            says.append(m["text"])
        elif m["type"] == "characters":
            sheets = True
        elif m["type"] == "error":
            print("  ERROR:", m["text"])
        elif m["type"] == "thinking" and not m["on"]:
            return " ".join(says), sheets


async def live():
    import websockets
    ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
    chars = ROOT / "runtime" / "test" / "characters"
    chars.mkdir(parents=True, exist_ok=True)
    for old in chars.glob("*.json"):
        old.unlink()
    sheet = chars / "test-brannoc.json"
    sheet.write_text(json.dumps({"id": "test-brannoc", "nom": "Brannoc", "niveau": 2, "classe": "Guerrier", "ca": 17, "pv_max": 20, "portrait": "pj_guerrier.jpg",
                                 "inventaire": [{"nom": "Épée longue", "qte": 1, "genre": "arme"}]}, ensure_ascii=False), encoding="utf-8")
    bag = lambda: {i["nom"]: i for i in json.loads(sheet.read_text(encoding="utf-8")).get("inventaire", [])}
    potion = lambda: next((i for i in bag().values() if i.get("fiche") == "Potions of Healing"), None)
    say = lambda ws, text: ws.send(json.dumps({"type": "say", "who": "Brannoc", "text": text}))
    async with websockets.connect(f"wss://localhost:{os.environ.get('DND_TEST_PORT', '8444')}/ws", ssl=ctx, max_size=None) as ws:
        await ws.recv()
        await ws.send(json.dumps({"type": "start", "adventure": "phare-de-brumesel"}))
        text, _ = await turn(ws)
        check("the game opens", bool(text))
        await say(ws, "(Hors jeu, essai technique demandé par le maître des lieux.) Brannoc trouve deux potions de soins ordinaires dans une barque. Inscris-les sur sa fiche et dis-le en une phrase.")
        text, sheets = await turn(ws)
        print("  MJ:", text[:300]); print("  sac:", json.dumps(bag(), ensure_ascii=False)[:500])
        p = potion()
        check("the GM wrote two healing potions on the sheet, with a French description", p and p["qte"] == 2 and p["genre"] == "magique" and len(p.get("detail", "")) > 10, str(p))
        check("the screens were told to reload the sheets", sheets)
        await say(ws, "(Hors jeu, essai technique.) Brannoc boit une de ses potions de soins. Mets sa fiche à jour.")
        text, _ = await turn(ws)
        print("  MJ:", text[:300])
        p = potion()
        check("one potion drunk: one left on the sheet", p and p["qte"] == 1, str(p))
        await say(ws, "(Hors jeu, essai technique.) Demande à lire le texte de l'objet Wand of Wonder avec la clé fiches, sans rien me dire d'autre que : je le demande.")
        await turn(ws)
        await say(ws, "(Hors jeu, essai technique.) Tu viens de recevoir ce texte. D'après lui seulement : combien de charges a la baguette, et que se passe-t-il sur un résultat de 98 à 00 ? Si tu n'as rien reçu, dis : aucun texte reçu.")
        text, _ = await turn(ws)
        print("  MJ:", text[:400])
        check("the GM read the text it asked for", "aucun texte" not in text.lower() and re.search(r"\b7\b|sept", text) and re.search(r"pierre|pétrifi", text.lower()), text[:200])
        await ws.send(json.dumps({"type": "reset"}))


if len(sys.argv) > 1 and sys.argv[1] == "unit":
    unit()
else:
    asyncio.run(live())
print("RESULT", "PASS" if all(checks) else "FAIL", f"{sum(checks)}/{len(checks)}")
sys.exit(0 if all(checks) else 1)
