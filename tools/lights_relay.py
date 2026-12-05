"""The lamps' relay at home, for a table that runs away from the house (docs/plan_cloud.html).

It connects to the server (an outgoing connection: nothing to open on the box), waits for the lamps' calls and sends them to
the WiZ bulbs on the house's network. It obeys for the bulbs of its own list only, with the two calls a bulb knows
(getPilot, setPilot): the server cannot make it send anything else, anywhere else. It reconnects by itself.

Usage: python tools/lights_relay.py wss://table.example/lights-relay [--config data/lights.json] [--insecure]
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
from server.lights import _send  # noqa: E402

METHODS = ("getPilot", "setPilot")


def bulbs(config: Path) -> set[str]:
    try:
        return {b["ip"] for b in json.loads(config.read_text(encoding="utf-8")).get("bulbs", []) if b.get("ip")}
    except (OSError, ValueError):
        return set()


def answer(msg: dict, allowed: set[str]) -> dict:
    """One request of the server -> the bulbs' answers, in order; a call outside the list gets {} and is never sent."""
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
                async for raw in ws:
                    msg = json.loads(raw)
                    await ws.send(json.dumps(await asyncio.to_thread(answer, msg, bulbs(config))))
        except websockets.exceptions.InvalidStatus as e:
            print(f"refusé par le serveur ({e.response.status_code})", flush=True)
        except (OSError, websockets.exceptions.WebSocketException, ValueError) as e:
            print(f"connexion perdue : {type(e).__name__}", flush=True)
        await asyncio.sleep(wait)
        wait = min(wait * 2, 30)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("--config", default=str(ROOT / "data" / "lights.json"))
    ap.add_argument("--insecure", action="store_true")
    a = ap.parse_args()
    try:
        asyncio.run(run(a.url, Path(a.config), a.insecure))
    except KeyboardInterrupt:
        pass
