"""Every adventure of data/adventures holds together, without a server and without a model: its places have a map and a picture, its creatures a
sheet, its token types exist, the maps it names are in its world, its sounds exist, its card for the players is there, and what it follows exists.
Usage: python bench/chapters_test.py
"""
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ["DND_TTS"] = "off"
os.environ["DND_LIGHTS"] = "off"
from server.app import Table  # noqa: E402

results = []


def check(name, ok, detail=""):
    results.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""), flush=True)


cues = json.loads((ROOT / "data" / "audio_cues.json").read_text(encoding="utf-8"))
ids = sorted(p.stem for p in (ROOT / "data" / "adventures").glob("*.md"))
for adv in ids:
    text = (ROOT / "data" / "adventures" / f"{adv}.md").read_text(encoding="utf-8")
    title = text.splitlines()[0].lstrip("# ")
    t = Table()
    prompt = t.system_prompt(adv)
    check(f"[{adv}] the GM is given the adventure", title in prompt)
    places = re.findall(r"`([a-z_]+)`", next((l for l in text.split("## Lieux")[1].splitlines()[1:] if "`" in l), "")) if "## Lieux" in text else []
    t.board.pcs = [{"id": "a", "nom": "Roland", "niveau": 3}]
    bad = []
    for place in places:
        t.board._enter(place)
        tok = t.board.tokens.get("roland")
        m = t.board.map
        if not (m and tok and m["grille"][tok["y"]][tok["x"]] == "." and (ROOT / "web" / "art" / m["image"]).exists()):
            bad.append(place)
        elif any(not (0 <= c[0] <= c[2] < m["cols"] and 0 <= c[1] <= c[3] < m["rows"]) for d in m.get("decor", []) for c in d["cases"]):
            bad.append(place + " (scenery off the map)")
    check(f"[{adv}] its {len(places)} places have a map, a picture, and an arrival on free ground", places and not bad, str(bad))
    used = set(re.findall(r"Lieu `([a-z_]+)`", text))
    check(f"[{adv}] every scene is played in one of its places", used and used <= set(places), str(sorted(used - set(places))))
    sheets = sorted(set(re.findall(r"fiche « ([^»]+) »", text)))
    missing = [s for s in sheets if not (t.bestiary.find(s) or t.items.find(s))]
    check(f"[{adv}] its {len(sheets)} creature and item sheets exist", not missing, str(missing))
    kinds = sorted(set(re.findall(r"[Tt]ype de pion « ([^»]+) »", text)))
    cat = t.board.catalog()
    check(f"[{adv}] its {len(kinds)} token types exist", all(k in cat["types"] for k in kinds), str([k for k in kinds if k not in cat["types"]]))
    sounds = [("ambience", s) for s in re.findall(r"ambiance `([a-z_]+)`", text)] + [("music", s) for line in re.findall(r"[Mm]usique (`[^\n.]+)", text) for s in re.findall(r"`([a-z_]+)`", line)]
    lost = sorted({f"{k}:{s}" for k, s in sounds if s not in cues[k]})
    check(f"[{adv}] its ambiences and musics exist", not lost, str(lost))
    if t.world.open(adv):
        named = sorted(set(re.findall(r'\[MONDE\] \{"carte": "([^"]+)"\}', text)))
        check(f"[{adv}] the {len(named)} maps it hands out are maps of its world « {t.world.data['nom']} »", named and all(t.world._card(n) for n in named), str([n for n in named if not t.world._card(n)]))
        goes = sorted(set(re.findall(r'"voyage": \{"vers": "([^"]+)"\}', text)))
        t.world.known["lieux"] = list(t.world.data["lieux"]); t.world.known["routes"] = [r["id"] for r in t.world.data["routes"]]
        put = re.search(r'\[MONDE\] \{"lieu": "([^"]+)"\}', text)        # a chapter of a campaign world says where it starts
        if put:
            t.world.apply({"lieu": put.group(1)})
        start = dict(t.world.party)
        froms = [start] + [{"lieu": t.world.place(g)} for g in goes]    # and its journeys may go on from one another
        moved = []
        for g in goes:
            ok = False
            for here in froms:
                if here.get("lieu") == t.world.place(g):
                    continue
                t.world.party = dict(here)
                t.world.apply({"voyage": {"vers": g}})
                ok = ok or t.world.party.get("a") == t.world.place(g)
            moved.append(ok)
        check(f"[{adv}] its journeys ({', '.join(goes) or 'none'}) leave from where the party starts", all(moved), str(moved))
        check(f"[{adv}] the picture of its world is there", (ROOT / "web" / t.world.data["image"].replace("/static/", "")).exists())
    follows = re.search(r"^Suite de : (.+)$", text, re.M)
    if follows:
        back = re.findall(r"[a-z0-9][a-z0-9-]+", follows.group(1))
        check(f"[{adv}] the adventures it follows exist", back and all(b in ids for b in back), str(back))
    card_path = ROOT / "data" / "adventures" / f"{adv}.fiche.json"
    card = json.loads(card_path.read_text(encoding="utf-8")) if card_path.exists() else {}
    check(f"[{adv}] its card for the players: hook, summary, length, players, levels, picture", all(card.get(k) for k in ("accroche", "resume", "duree", "joueurs", "niveaux"))
          and (ROOT / "web" / "art" / card.get("image", "-")).exists())
    if "Échelle" in text:
        scale = text.split("## Échelle")[1]
        lo, hi = card.get("niveaux", [0, 0])
        check(f"[{adv}] the levels on its card ({lo} to {hi}) are levels its scale speaks of", all(re.search(rf"[Nn]iveau {n}\b|[Nn]iveau \d ou {n}\b|[Nn]iveau {n} ou", scale + text[:900]) for n in (lo, hi)))
print(f"RESULT {'PASS' if all(results) else 'FAIL'} {sum(results)}/{len(results)}")
