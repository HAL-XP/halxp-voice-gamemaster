"""No server, no real lamp: the table can take the room's lamp back from the game and give it again. While it is taken back nothing is
sent to it, the scene's light is remembered, and it comes back when the lamp is handed to the game again."""
import asyncio, json, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from server import lights

results, sent = {}, []


def check(name, ok, detail=""):
    results[name] = bool(ok)
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""), flush=True)


def fake(ip, method, params=None, timeout=1.0):
    sent.append((method, params))
    return {"state": True, "dimming": 80, "temp": 2700} if method == "getPilot" else {"success": True}


async def main():
    lights._send = fake
    with tempfile.TemporaryDirectory() as tmp:
        cfg = Path(tmp) / "lights.json"
        cfg.write_text(json.dumps({"enabled": True, "bulbs": [{"ip": "10.0.0.1"}], "presets": {"nuit": {"pilot": {"r": 1, "g": 2, "b": 3, "dimming": 20}},
                                   "feu": {"pilot": {"r": 250, "g": 90, "b": 10, "dimming": 70}}}}), encoding="utf-8")
        lamp = lights.Lights(cfg)
        await lamp.snapshot()
        check("the lamp is the game's by default", lamp.enabled and not lamp.paused)
        await lamp.apply("nuit")
        check("a scene sets its light", sent[-1] == ("setPilot", {"r": 1, "g": 2, "b": 3, "dimming": 20}), str(sent[-1]))
        await lamp.pause(True)
        check("taken back, the lamp returns to what it was before the game", lamp.paused and sent[-1][0] == "setPilot" and sent[-1][1].get("temp") == 2700 and sent[-1][1].get("dimming") == 80, str(sent[-1]))
        n = len(sent)
        await lamp.apply("feu")
        check("while taken back, nothing is sent to it, and the scene's light is remembered", len(sent) == n and lamp.current == "feu")
        await lamp.pause(False)
        check("given again, it takes the light of the scene being played", not lamp.paused and sent[-1] == ("setPilot", {"r": 250, "g": 90, "b": 10, "dimming": 70}), str(sent[-1]))


asyncio.run(main())
bad = [k for k, v in results.items() if not v]
print(f"RESULT {'PASS' if not bad else 'FAIL'} {len(results) - len(bad)}/{len(results)}")
sys.exit(1 if bad else 0)
