"""The lamps' relay at home, for a table that runs away from the house (docs/plan_cloud.html).

It connects to the server (an outgoing connection: nothing to open on the box), waits for the lamps' calls and sends them to
the WiZ bulbs on the house's network. It obeys for the bulbs of its own list only, with the two calls a bulb knows
(getPilot, setPilot): the server cannot make it send anything else, anywhere else. It reconnects by itself.

Rooms (DND-ds4): the relay tells the server its rooms and their bulbs when it connects; each call names its room, and the relay
obeys only for that room's bulbs. Each table picks its room in its Settings. The file's shape: server/lights.py.

Usage: python tools/lights_relay.py wss://table.example/lights-relay [--config data/lights.json] [--insecure]
       python tools/lights_relay.py --discover                      the WiZ bulbs answering on the house's network, and their room
       python tools/lights_relay.py --add-bulb 10.0.0.30 --room Bureau [--name Plafonnier]      a bulb into a room of the file
(after a change of the file, restart the relay: the server learns the rooms when the relay connects)
Run it as a supervised background service started at boot, with no window (a console child of a windowless process would open one).
The token is DND_LIGHTS_RELAY_TOKEN, from the environment or the repo's .credentials (the same on the server)."""
import argparse
import asyncio
import json
import ssl
import sys
from pathlib import Path

import websockets

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from server.accounts import secret  # noqa: E402
from server.lights import _send, discover, room_id, rooms_of  # noqa: E402

METHODS = ("getPilot", "setPilot")


def load(config: Path) -> dict:
    try:
        return json.loads(config.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def rooms(config: Path) -> dict[str, dict]:
    """{room id: {"name", "bulbs": [ip, ...]}} of the relay's own file (old shape: every bulb in the salon)."""
    return rooms_of(load(config))


def bulbs(config: Path, room: str | None = None) -> set[str]:
    """The bulbs the relay obeys for: one room's, or all of its list when the server names no room (an older server)."""
    got = rooms(config)
    if room:
        return set(got.get(room, {}).get("bulbs", []))
    return {ip for r in got.values() for ip in r["bulbs"]}


def hello(config: Path) -> dict:
    return {"type": "rooms", "rooms": [{"id": k, "name": v["name"], "bulbs": v["bulbs"]} for k, v in rooms(config).items()]}


def add_bulb(config: Path, ip: str, room: str, name: str = "", mac: str = "") -> dict:
    """Put a bulb in a room of the file (moved if it was in another), the room's name kept for the screens."""
    cfg = load(config) or {"engine": "wiz", "enabled": True, "bulbs": [], "presets": {}}
    rid = room_id(room)
    if not rid:
        raise SystemExit("nom de pièce vide")
    cfg.setdefault("rooms", {}).setdefault(rid, {"name": room.strip()})
    old = next((b for b in cfg.setdefault("bulbs", []) if b.get("ip") == ip), None)
    if old is None:
        cfg["bulbs"].append({"name": name or f"Lampe {ip}", "room": rid, "ip": ip, "mac": mac})
    else:
        old.update(room=rid, **({"name": name} if name else {}), **({"mac": mac} if mac else {}))
    config.write_text(json.dumps(cfg, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return cfg


def answer(msg: dict, allowed: set[str] | Path) -> dict:
    """One request of the server -> the bulbs' answers, in order; a call outside the list (or outside the room the request names)
    gets {} and is never sent. allowed: a set of addresses, or the relay's file (then the request's room counts)."""
    if isinstance(allowed, Path):
        allowed = bulbs(allowed, str(msg.get("room") or "") or None)
    out = []
    for call in msg.get("calls") or []:
        try:
            ip, method, params = call
        except (TypeError, ValueError):
            out.append({})
            continue
        ok = ip in allowed and method in METHODS and isinstance(params, dict)
        out.append(_send(ip, method, params) if ok else {})
    return {"id": msg.get("id"), "results": out}


async def run(url: str, config: Path, insecure: bool) -> None:
    token = secret("DND_LIGHTS_RELAY_TOKEN")
    if not token:
        sys.exit("DND_LIGHTS_RELAY_TOKEN absent (environnement ou .credentials)")
    ctx = None
    if url.startswith("wss://"):
        ctx = ssl.create_default_context()
        if insecure:          # the house's own table, with its own certificate (tests)
            ctx.check_hostname, ctx.verify_mode = False, ssl.CERT_NONE
    wait = 1
    while True:
        try:
            async with websockets.connect(url, additional_headers={"x-relay-token": token}, ssl=ctx, ping_interval=20) as ws:
                print("relais connecté", flush=True)
                wait = 1
                await ws.send(json.dumps(hello(config)))
                async for raw in ws:
                    msg = json.loads(raw)
                    await ws.send(json.dumps(await asyncio.to_thread(answer, msg, config)))
        except websockets.exceptions.InvalidStatus as e:
            print(f"refusé par le serveur ({e.response.status_code})", flush=True)
        except (OSError, websockets.exceptions.WebSocketException, ValueError) as e:
            print(f"connexion perdue : {type(e).__name__}", flush=True)
        await asyncio.sleep(wait)
        wait = min(wait * 2, 30)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("url", nargs="?")
    ap.add_argument("--config", default=str(ROOT / "data" / "lights.json"))
    ap.add_argument("--insecure", action="store_true")
    ap.add_argument("--discover", action="store_true", help="list the WiZ bulbs answering on the network")
    ap.add_argument("--target", default="255.255.255.255", help="where --discover asks (the broadcast address by default)")
    ap.add_argument("--add-bulb", metavar="IP")
    ap.add_argument("--room", default="Salon")
    ap.add_argument("--name", default="")
    a = ap.parse_args()
    if a.discover:
        where = {ip: (k, v["name"]) for k, v in rooms(Path(a.config)).items() for ip in v["bulbs"]}
        found = discover(a.target)
        for b in found:
            print(f"{b['ip']:<16} {b['mac']:<14} {where.get(b['ip'], ('', 'pas encore dans une pièce'))[1]}")
        print(f"{len(found)} ampoule(s)." + ("" if found else " (même réseau que les ampoules ? pare-feu sur l'UDP 38899 ?)"))
        sys.exit(0)
    if a.add_bulb:
        mac = next((b["mac"] for b in discover(a.add_bulb, 1.0)), "")
        add_bulb(Path(a.config), a.add_bulb, a.room, a.name, mac)
        heard = "elle a répondu" if mac else "pas de réponse pour l'instant"
        print(f"{a.add_bulb} ajoutée à « {a.room} » ({heard}). Redémarrer le relais pour que le serveur la voie.")
        sys.exit(0)
    if not a.url:
        ap.error("l'adresse du serveur (wss://.../lights-relay) manque")
    try:
        asyncio.run(run(a.url, Path(a.config), a.insecure))
    except KeyboardInterrupt:
        pass
