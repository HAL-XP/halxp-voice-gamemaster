"""On the road, the board shows the road (Alex, 16 Dec 2026, Mathis travelling online from Haut-Corn to the Pas des Bornes: « il est
arrêté après un jour de voyage, mais il n'y a pas de map générique de route. Ça montre toujours la carte de jeu de Haut-Corn »).
No server: played through Table.play with a scripted GM. Every road of Les Terres names its road map ("carte"), except the flying
ship; while the party is on a road the board shows that map, the bivouac by night and the road again at dawn; a road map the GM
chose is kept; arriving, the GM's place comes back. Usage: python bench/road_board_test.py"""
import asyncio, json, os, sys, tempfile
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


NUME = {"id": "numegonov", "nom": "numegonov", "niveau": 2, "classe": "Rôdeur", "pv_max": 21, "ca": 15}
MONDE = lambda d: "[MONDE] " + json.dumps(d, ensure_ascii=False)
ST = lambda d: "[ETAT] " + json.dumps(d, ensure_ascii=False)
CARTE = lambda d: "[CARTE] " + json.dumps(d, ensure_ascii=False)


class Screen:
    def __init__(self):
        self.got = []

    async def send_json(self, m):
        self.got.append(m)


async def say(t, text, replies, who="numegonov"):
    engines.Script.lines = list(replies) if isinstance(replies, list) else [replies]
    await t.play(text, who)
    return engines.Script.heard[-1] if engines.Script.heard else ""


async def main():
    terres = json.loads((ROOT / "data" / "monde" / "terres.json").read_text(encoding="utf-8"))
    missing = [r["id"] for r in terres["routes"] if not r.get("carte") and r["id"] != "claviere-aubehaute"]
    bad = [r["id"] for r in terres["routes"] if r.get("carte") and not (ROOT / "data" / "maps" / f"{r['carte']}.json").exists()]
    check("every road of Les Terres names a road map that exists (the flying ship apart)", not missing and not bad, f"{missing} {bad}")
    check("Haut-Corn to the Pas des Bornes goes over the snowy pass", next(r for r in terres["routes"] if r["id"] == "hautcorn-pas-des-bornes")["carte"] == "route_col")

    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        (folder / "characters").mkdir()
        (folder / "characters" / "numegonov.json").write_text(json.dumps(NUME, ensure_ascii=False), encoding="utf-8")
        t = Table(folder=folder)
        sc = Screen()
        t.clients, t.devices, t.cast = {sc}, {sc: {"seat": ["numegonov"]}}, {"numegonov"}
        engines.Script.lines, engines.Script.heard = ["[MJ] Haut-Corn, au petit matin.\n" + CARTE({"lieu": "haut_corn"}) + "\n" + ST({"moment": "aube"})], []
        await t.start("monde-ouvert")
        if not t.world.data:
            check("the open world has its world map", False)
            return
        t.world.party = {"lieu": "hautcorn"}
        t.world.known.setdefault("lieux", []).extend(["hautcorn", "pas-des-bornes"])
        check("the game starts on Haut-Corn's square", t.board.place == "haut_corn", str(t.board.place))

        await say(t, "On part vers Le Pas des Bornes.", "[MJ] Tu quittes Haut-Corn par le sentier des bergers.\n" + MONDE({"voyage": {"vers": "pas-des-bornes"}}) + "\n" + MONDE({"jour": 1}) + "\n" + ST({"moment": "crepuscule", "lieu": "haut_corn"}))
        check("on the road, the board shows the road's own map, not the town left behind", t.world.party.get("route") == "hautcorn-pas-des-bornes" and t.board.place == "route_col", f"{t.world.party} {t.board.place}")
        music = lambda: (t.state.get("sons") or {}).get("music")
        check("on the road, the road's music plays (Bruno:AudioTracks, 16 Dec 2026)", music() == "route" and any(m.get("type") == "cue" and m.get("id") == "route" for m in sc.got), str(t.state.get("sons")))
        check("the party's token stands on the road map", any(p.get("pj") for p in (t.board.public() or {}).get("pions", [])), str((t.board.public() or {}).get("pions")))
        heard = await say(t, "Je campe.", "[MJ] La nuit tombe sur le replat.\n" + ST({"moment": "nuit"}))
        check("the GM is told the board shows the road, and not to put the town back", "le plateau montre « route_col »" in heard, heard[-400:])
        check("by night, the bivouac", t.board.place == "bivouac", str(t.board.place))
        check("…and the night road music", music() == "route_nuit", str(t.state.get("sons")))
        await say(t, "Je repars à l'aube.", "[MJ] Le jour revient.\n" + ST({"moment": "aube"}))
        check("at dawn, the road again", t.board.place == "route_col" and music() == "route", f"{t.board.place} {t.state.get('sons')}")
        await say(t, "Des loups !", "[MJ] Des loups surgissent.\n[MUSIQUE:tension]")
        await say(t, "Je recule.", "[MJ] Ils grondent.")
        check("a music the GM chose on the road is kept", music() == "tension", str(t.state.get("sons")))
        t.state["sons"] = {**t.state["sons"], "music": "route"}
        await say(t, "J'avance.", "[MJ] Un chevalier garde un pont.\n" + CARTE({"lieu": "route_campagne"}))
        check("a road map the GM chose for an encounter is kept", t.board.place == "route_campagne", str(t.board.place))
        await say(t, "J'arrive.", "[MJ] Le Pas des Bornes.\n" + MONDE({"lieu": "pas-des-bornes"}) + "\n" + CARTE({"lieu": "peage_des_bornes"}) + "\n" + ST({"moment": "jour"}))
        check("arrived, the place the GM names is shown again", not t.world.party.get("route") and t.board.place == "peage_des_bornes", f"{t.world.party} {t.board.place}")
        t.state["combat"] = {"round": 1, "tour": "numegonov", "initiative": []}
        t.world.party = {"route": "hautcorn-pas-des-bornes", "jour": 1, "jours": 2, "de": "hautcorn", "a": "pas-des-bornes"}
        check("never during a fight", t.road_board() is False and t.board.place == "peage_des_bornes")

    ok = all(results.values())
    print("RESULT", "PASS" if ok else "FAIL", f"{sum(results.values())}/{len(results)}")
    sys.exit(0 if ok else 1)


asyncio.run(main())
