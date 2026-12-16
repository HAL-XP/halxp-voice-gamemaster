"""Lights by room (DND-ds4, Alex 16 Dec 2026: "quand je joue dans le bureau, je voudrais les lampes du bureau. Quand je joue dans la
cuisine, les lampes de la cuisine"). No server, no real bulb: the lamps' calls are caught in this process, a fake bulb answers on a
port of its own. Checks: the old file (a flat list of bulbs) reads as the salon, the new one by rooms; each table drives only its
room's bulbs; two tables on one room: the game going on keeps it, the other takes it when that game ends; a change of room mid-game
gives the old room back its light; the relay obeys only for the room a request names, says its rooms when it connects, and a bulb is
added to a room without editing the file by hand. Usage: python bench/light_rooms_test.py"""
import asyncio
import json
import os
import shutil
import socket
import sys
import tempfile
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.pop("DND_LIGHTS", None)
os.environ.pop("DND_LIGHTS_FILE", None)
from server import lights as L  # noqa: E402
from tools import lights_relay  # noqa: E402

results = {}


def check(name, ok, detail=""):
    results[name] = bool(ok)
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""), flush=True)


tmp = Path(tempfile.mkdtemp())
presets = json.loads((ROOT / "data" / "lights.json").read_text(encoding="utf-8"))["presets"]
try:
    # ---- the file's shapes ----
    old = {"enabled": True, "bulbs": [{"name": "A", "ip": "10.0.0.1"}, {"name": "B", "room": "salon", "ip": "10.0.0.2"}], "presets": presets}
    r = L.rooms_of(old)
    check("the old file (bulbs without room) reads as one room, the salon", list(r) == ["salon"] and r["salon"]["bulbs"] == ["10.0.0.1", "10.0.0.2"], str(r))
    new = {"enabled": True, "presets": presets,
           "rooms": {"salon": {"name": "Salon"}, "bureau": {"name": "Bureau"}, "cuisine": {"name": "Cuisine", "bulbs": [{"ip": "10.0.0.5"}]}, "grenier": {"name": "Grenier"}},
           "bulbs": [{"name": "Pied", "room": "salon", "ip": "10.0.0.1"}, {"name": "Plafond", "room": "bureau", "ip": "10.0.0.3"},
                     {"name": "Bureau 2", "room": "Bureau", "ip": "10.0.0.4"}]}
    r = L.rooms_of(new)
    check("the new file: rooms with their names and bulbs (listed by the bulb or by the room); a room with no bulb is not offered",
          r == {"salon": {"name": "Salon", "bulbs": ["10.0.0.1"]}, "bureau": {"name": "Bureau", "bulbs": ["10.0.0.3", "10.0.0.4"]},
                "cuisine": {"name": "Cuisine", "bulbs": ["10.0.0.5"]}}, str(r))
    house = L.rooms_of(json.loads((ROOT / "data" / "lights.json").read_text(encoding="utf-8")))
    if house:          # the public copy's file has no bulb
        check("the house's file: the floor lamp in the salon", list(house) == ["salon"] and len(house["salon"]["bulbs"]) == 1, str(list(house)))
    check("a room's id from its name", L.room_id("Salle à manger") == "salle-a-manger" and L.room_id("  ") == "")
    public = dict(new, bulbs=[{"name": "Lampe", "room": "salon", "ip": "", "mac": ""}], rooms={"salon": {"name": "Salon"}})
    check("the public copy (no address): no room offered", L.rooms_of(public) == {})

    cfg = tmp / "lights.json"
    cfg.write_text(json.dumps(new), encoding="utf-8")
    sent = []

    def fake_calls(calls):
        sent.extend(calls)
        return [{"state": True, "dimming": 40, "temp": 3000} if m == "getPilot" else {"success": True} for _, m, _ in calls]

    L.calls_local = fake_calls
    playing = {"a": False, "b": False}

    def table(key, family=False):
        return L.Lights(cfg, tmp / key / "lumieres.json", family=family, playing=lambda: playing[key], name=lambda: f"Table {key.upper()}")

    async def scenario():
        a, b = table("a", family=True), table("b")
        check("nothing chosen: the family table takes the salon, another table none", a.room == "salon" and b.room == "" and a.enabled and not b.enabled)
        await b.set_room("bureau")
        check("a table picks the bureau in its Settings, kept with the table", b.room == "bureau" and json.loads((tmp / "b" / "lumieres.json").read_text()) == {"room": "bureau"})
        sent.clear(); playing["b"] = True
        await b.snapshot(); await b.apply("nuit")
        check("its lights reach the bureau's bulbs only", sent and {ip for ip, _, _ in sent} == {"10.0.0.3", "10.0.0.4"}, str(sorted({c[0] for c in sent})))
        await a.set_room("bureau"); playing["a"] = True
        sent.clear()
        await a.snapshot(); n = await a.apply("combat")
        check("two tables on one room: the game going on keeps it, the other's lights reach no bulb", n == 0 and not sent and a.current == "combat", str(sent))
        check("the waiting table is told who has the lamps", a.status()["held_by"] == "Table B", str(a.status()))
        sent.clear()
        playing["b"] = False
        await b.restore()
        await asyncio.sleep(0.2)
        sets = [p for ip, m, p in sent if m == "setPilot"]
        check("that game ends: its room's light of before comes back, then the waiting table takes the lamps with its scene's light",
              sets and sets[0].get("temp") == 3000 and sets[-1] == presets["combat"]["pilot"] and L.HELD.get("bureau") is a, str(sets))
        sent.clear()
        await a.set_room("cuisine")
        sets = [(ip, p) for ip, m, p in sent if m == "setPilot"]
        check("a change of room mid-game: the bureau gets its light of before back, the cuisine takes the scene's light",
              any(ip == "10.0.0.3" and p.get("temp") == 3000 for ip, p in sets) and ("10.0.0.5", presets["combat"]["pilot"]) in sets
              and L.HELD.get("cuisine") is a and "bureau" not in L.HELD, str(sets))
        await a.set_room("")
        check("« aucune »: no lamp at all", not a.enabled and a.room == "" and a.chosen() == "")
        playing["a"] = False
        await a.restore()

    asyncio.run(scenario())

    # ---- the relay: rooms in the protocol ----
    rcfg = tmp / "relay.json"
    rcfg.write_text(json.dumps(new), encoding="utf-8")
    msg = {"id": 3, "room": "salon", "calls": [["10.0.0.3", "setPilot", {"state": False}]]}
    check("the relay refuses a bulb of another room than the request's", lights_relay.answer(msg, rcfg) == {"id": 3, "results": [{}]})
    check("an older server (no room): the relay's whole list, as before", lights_relay.bulbs(rcfg) == {"10.0.0.1", "10.0.0.3", "10.0.0.4", "10.0.0.5"})
    h = lights_relay.hello(rcfg)
    check("the relay says its rooms when it connects", h["type"] == "rooms" and [x["id"] for x in h["rooms"]] == ["salon", "bureau", "cuisine"], str(h))

    async def relay_side():
        got = []

        class FakeWs:
            async def send_json(self, m):
                got.append(m)
                asyncio.get_running_loop().call_soon(L.RELAY.answer, {"id": m["id"], "results": [{"success": True} for _ in m["calls"]]})

        os.environ["DND_LIGHTS"] = "relay"
        try:
            lamp = L.Lights(cfg, tmp / "c" / "lumieres.json", family=False, playing=lambda: True)
            await L.RELAY.attach(FakeWs())
            L.RELAY.answer({"type": "rooms", "rooms": [{"id": "cuisine", "name": "Cuisine", "bulbs": ["10.0.9.9"]}]})
            check("online, the rooms offered are the relay's own", list(lamp.rooms()) == ["cuisine"], str(lamp.rooms()))
            await lamp.set_room("cuisine")
            await lamp.apply("nuit")
            check("each request to the relay names its room, with that room's bulbs", got and all(m.get("room") == "cuisine" and {c[0] for c in m["calls"]} == {"10.0.9.9"} for m in got), str(got[:1]))
            L.RELAY.detach(L.RELAY.ws)
            check("the relay gone, the server's own file gives the rooms again (an older relay says none)", "salon" in lamp.rooms() and L.RELAY.rooms is None)
        finally:
            os.environ.pop("DND_LIGHTS", None)

    asyncio.run(relay_side())

    # ---- adding a bulb without editing the file; discovering bulbs ----
    oldf = tmp / "old.json"
    oldf.write_text(json.dumps(old), encoding="utf-8")
    lights_relay.add_bulb(oldf, "10.0.0.9", "Bureau", "Plafonnier")
    lights_relay.add_bulb(oldf, "10.0.0.2", "Cuisine")
    d = json.loads(oldf.read_text(encoding="utf-8"))
    r = L.rooms_of(d)
    check("--add-bulb: a new room with its bulb, a bulb moved to another room, the others still in the salon",
          r["bureau"] == {"name": "Bureau", "bulbs": ["10.0.0.9"]} and r["cuisine"]["bulbs"] == ["10.0.0.2"] and r["salon"]["bulbs"] == ["10.0.0.1"], str(r))
    check("the file keeps its flat list of bulbs (an older relay or server still reads it)", len(d["bulbs"]) == 3 and all("ip" in b for b in d["bulbs"]))

    bulb = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    bulb.bind(("127.0.0.1", 0)); bulb.settimeout(3)
    port = bulb.getsockname()[1]

    def answer_once():
        try:
            data, addr = bulb.recvfrom(2048)
            bulb.sendto(json.dumps({"method": "getPilot", "result": {"mac": "a8bb50fake01", "state": True}}).encode(), addr)
        except OSError:
            pass

    th = threading.Thread(target=answer_once, daemon=True); th.start()
    found = L.discover("127.0.0.1", 1.0, port)
    th.join(3); bulb.close()
    check("--discover finds a bulb that answers, with its mac", found == [{"ip": "127.0.0.1", "mac": "a8bb50fake01"}], str(found))
finally:
    shutil.rmtree(tmp, ignore_errors=True)
print("RESULT", "PASS" if all(results.values()) else "FAIL")
sys.exit(0 if all(results.values()) else 1)
