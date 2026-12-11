"""The two Dormants under the Terres (DND-y6m): Ardéon's fire and the Sleeper's sea stir with what the party does, from one game to the
next of the same table. No server, no model. Usage: python bench/meta_test.py"""
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from server.brain import parse_line  # noqa: E402
from server.meta import Meta  # noqa: E402

results = {}


def check(name, ok, detail=""):
    results[name] = bool(ok)
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""), flush=True)


DATA = ROOT / "data" / "meta_terres.json"
content = json.loads(DATA.read_text(encoding="utf-8"))
places = set(json.loads((ROOT / "data" / "monde" / "terres.json").read_text(encoding="utf-8"))["lieux"])
for power, info in content["puissances"].items():
    seuils = [p["seuil"] for p in info["paliers"]]
    check(f"{info['nom']}: four stages from asleep to waking, each above the last", seuils == sorted(seuils) and seuils[0] == 0 and len(seuils) == 4, str(seuils))
    check(f"{info['nom']}: every stage but sleep has rumours, roads, contracts and changed places to weave in",
          all(p["rumeurs"] and p["routes"] and p["contrats"] and p["lieux"] for p in info["paliers"][1:]))
    check(f"{info['nom']}: its places are places of Les Terres", set(info["lieux"]) <= places, str(set(info["lieux"]) - places))

with tempfile.TemporaryDirectory() as tmp:
    m = Meta(DATA, Path(tmp) / "monde_meta.json")
    check("it runs under the games of the Terres, not elsewhere",
          all(m.applies(a) for a in ("monde-ouvert", "braise-3-sous-les-cheminees", "trois-vagues-2-le-silence-de-l-abbaye", "unique-songe-d-orogrand", "phare-de-brumesel"))
          and not any(m.applies(a) for a in ("phare-de-brumesel-pf2", "essai-la-cave-du-fanal", None, "")))
    s = m.load()
    check("a new table starts with both powers stirring a little and no omen", s["feu"] == 2 and s["mer"] == 2 and s["presages"] == [] and m.stage("feu")["nom"] == "endormi")
    ev = parse_line('[EVEIL] {"mer": 1, "raison": "le phare éteint"}')
    check("the GM's [EVEIL] line is read", ev == {"kind": "eveil", "patch": {"mer": 1, "raison": "le phare éteint"}}, str(ev))
    notes = m.apply(ev["patch"], day=12)
    check("crossing a stage tells the GM what changes", m.s["mer"] == 3 and len(notes) == 1 and "frémissements" in notes[0], str(notes))
    check("a step within a stage says nothing", m.apply({"feu": -1, "raison": "ils ont rendu la clé"}) == [] and m.s["feu"] == 1)
    m.apply({"feu": 9})
    check("one deed moves a power by three at most, and never past the top or below zero", m.s["feu"] == 4 and (m.apply({"feu": -3}), m.apply({"feu": -3}), m.s["feu"])[2] == 0)
    check("a wrong power or a word for a number is pointed out", any("inconnu" in n for n in m.apply({"terre": 1})) and any("nombre" in n for n in m.apply({"mer": "beaucoup"})))
    m.apply({"presage": "La mer a rendu une cloche qui sonne seule.", "puissance": "mer"}, day=13)
    pub = m.public()
    check("an omen goes in the party's list, words only, never the numbers", pub == [{"texte": "La mer a rendu une cloche qui sonne seule.", "jour": 13}], str(pub))
    again = Meta(DATA, Path(tmp) / "monde_meta.json")
    again.load()
    check("the table keeps it from one game to the next", again.s["mer"] == 3 and again.s["feu"] == 0 and len(again.s["presages"]) == 1 and len(again.s["journal"]) >= 4)
    text = again.prompt_section()
    check("the GM reads where each power stands, what feeds and calms it, and the signs of its stage",
          "Ardéon" in text and "Dormeuse" in text and "éveil 3 sur 10" in text and "frémissements" in text and "La nourrit" in text and "[EVEIL]" in text
          and content["puissances"]["mer"]["paliers"][1]["rumeurs"][0] in text, text[:300])
    again.s.update(feu=7, mer=7)
    check("both awake: the GM is told they feel each other", content["ensemble"][0]["mj"] in again.prompt_section())
    again.s.update(feu=9, mer=2)
    check("far apart: the most awake seeks the other", content["ensemble"][1]["mj"] in again.prompt_section() and "réveil" in again.prompt_section())
    none = Meta(Path(tmp) / "absent.json", Path(tmp) / "x.json")
    check("a copy without the content (the public one) has no Dormants and does not break", not none.applies("monde-ouvert") and none.prompt_section() == "")

print("RESULT", "PASS" if all(results.values()) else "FAIL", f"{sum(results.values())}/{len(results)}")
sys.exit(0 if all(results.values()) else 1)
