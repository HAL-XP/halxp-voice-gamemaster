"""Room lights driven by the GM: WiZ bulbs on the local network (UDP 38899).

data/lights.json lists the bulbs and the presets the GM may call with [LUMIERE:id]. The state of every bulb is saved
when a game starts and put back when it ends.

On a server away from the house (DND_LIGHTS=relay, docs/plan_cloud.md) the bulbs cannot be reached: a relay at home
(tools/lights_relay.py) connects to the server, and the two calls the lamps know (getPilot, setPilot) go through it.
Everything else (presets, flashes, the state saved before the game) stays here. No relay connected: no lamp, the game goes on.
"""
import asyncio
import itertools
import json
import os
import socket
from pathlib import Path

PORT = 38899
CONFIG = Path(os.environ["DND_LIGHTS_FILE"]) if os.environ.get("DND_LIGHTS_FILE") else None          # a test's own bulbs, never the room's


def _send(ip: str, method: str, params: dict | None = None, timeout: float = 1.0) -> dict:
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.settimeout(timeout)
    try:
        s.sendto(json.dumps({"method": method, "params": params or {}}).encode(), (ip, PORT))
        return json.loads(s.recvfrom(2048)[0]).get("result", {})
    except (OSError, ValueError):
        return {}
    finally:
        s.close()


def calls_local(calls: list) -> list:
    """The lamps' calls sent from this machine, on the house's network: [[ip, method, params], ...] -> their answers."""
    return [_send(ip, method, params) for ip, method, params in calls]


class Relay:
    """The relay at home, while it is connected (one per server: the house has one set of lamps)."""

    def __init__(self):
        self.ws = None
        self.waiting: dict[int, asyncio.Future] = {}
        self.ids = itertools.count(1)
        self.joined = []          # what to do when it connects (the family table puts its scene's light back)

    @property
    def connected(self) -> bool:
        return self.ws is not None

    async def call(self, calls: list, timeout: float = 4.0) -> list:
        if not self.ws or not calls:
            return [{} for _ in calls]
        n = next(self.ids)
        fut = asyncio.get_running_loop().create_future()
        self.waiting[n] = fut
        try:
            await self.ws.send_json({"id": n, "calls": calls})
            got = await asyncio.wait_for(fut, timeout)
            return got if len(got) == len(calls) else [{} for _ in calls]
        except Exception:
            return [{} for _ in calls]
        finally:
            self.waiting.pop(n, None)

    def answer(self, msg: dict) -> None:
        fut = self.waiting.get(msg.get("id"))
        if fut and not fut.done():
            res = msg.get("results")
            fut.set_result(res if isinstance(res, list) else [])

    async def attach(self, ws) -> None:
        self.ws = ws
        for f in list(self.joined):
            asyncio.create_task(f())

    def detach(self, ws) -> None:
        if self.ws is ws:
            self.ws = None
            for fut in self.waiting.values():
                if not fut.done():
                    fut.set_result([])


RELAY = Relay()


class Lights:
    def __init__(self, config: Path):
        self.config = CONFIG if CONFIG and config.name == "lights.json" else config
        self.saved: dict[str, dict] = {}
        self.current: str | None = None
        self.paused = False                   # the table has asked the game to leave the lamp alone (Réglages); on again at each start of the server

    def load(self) -> dict:
        if not self.config.exists():
            return {"bulbs": [], "presets": {}}
        return json.loads(self.config.read_text(encoding="utf-8"))

    @property
    def enabled(self) -> bool:
        if os.environ.get("DND_LIGHTS") == "off":
            return False
        if self.relayed and not RELAY.connected:
            return False
        cfg = self.load()
        return bool(cfg.get("enabled", True) and cfg.get("bulbs") and cfg.get("presets"))

    def prompt_section(self) -> str:
        if not self.enabled:
            return ""
        presets = self.load()["presets"]
        return ("# LUMIÈRES DE LA PIÈCE\n\nTu pilotes les vraies lampes de la pièce où jouent les joueurs avec `[LUMIERE:id]`, placé comme un bruitage, "
                "juste avant la phrase concernée. Change la lumière à chaque changement de lieu ou d'ambiance, et au début et à la fin d'un combat. "
                "Un effet bref (éclair) revient tout seul à la lumière précédente. Identifiants : "
                + "; ".join(f"{k} = {v.get('desc', '')}" for k, v in presets.items()) + ".")

    @property
    def relayed(self) -> bool:
        return os.environ.get("DND_LIGHTS") == "relay"

    def _bulbs(self) -> list[str]:
        return [b["ip"] for b in self.load().get("bulbs", []) if b.get("ip")]

    async def _rpc(self, calls: list) -> list:
        if self.relayed:
            return await RELAY.call(calls)
        return await asyncio.to_thread(calls_local, calls)

    async def _set(self, params: dict) -> int:
        return sum(1 for r in await self._rpc([[ip, "setPilot", params] for ip in self._bulbs()]) if isinstance(r, dict) and r.get("success"))

    async def relay_joined(self, playing: bool) -> None:
        """The relay has just connected: during a game, the lamps' state is saved if it was not, and the scene's light comes back."""
        if not playing or not self.enabled:
            return
        if not self.saved:
            await self.snapshot(keep_scene=True)
        back = self.load()["presets"].get(self.current or "")
        if back and not self.paused:
            await self._set(back["pilot"])

    async def snapshot(self, keep_scene: bool = False) -> None:
        """Remember how each lamp was before the game."""
        if not self.enabled:
            return
        ips = self._bulbs()
        got = await self._rpc([[ip, "getPilot", {}] for ip in ips])
        self.saved = {ip: st for ip, st in zip(ips, got) if isinstance(st, dict) and st}
        if not keep_scene:
            self.current = None

    async def apply(self, preset_id: str) -> int:
        """Set a preset on every bulb. Returns how many bulbs accepted it."""
        if not self.enabled:
            return 0
        preset = self.load()["presets"].get(preset_id)
        if not preset:
            return 0
        if self.paused:                                 # the scene's light is remembered, for when the lamp is given back to the game
            if not preset.get("flash_ms"):
                self.current = preset_id
            return 0
        n = await self._set(preset["pilot"])
        if preset.get("flash_ms"):                      # a brief effect, then back to the scene's light
            await asyncio.sleep(preset["flash_ms"] / 1000)
            back = self.load()["presets"].get(self.current or "")
            if back:
                await self._set(back["pilot"])
            else:
                await self.restore(forget=False)
        else:
            self.current = preset_id
        return n

    async def pause(self, paused: bool) -> None:
        """The table takes the lamp back (it returns to what it was before the game), or gives it to the game again (the scene's light comes back)."""
        if paused == self.paused or not self.enabled:
            self.paused = paused
            return
        self.paused = paused
        if paused:
            await self.restore(forget=False)
        else:
            back = self.load()["presets"].get(self.current or "")
            if back:
                await self._set(back["pilot"])

    async def restore(self, forget: bool = True) -> None:
        """Put every lamp back as it was before the game."""
        calls = []
        for ip, st in self.saved.items():
            params = {"state": True, "dimming": st.get("dimming") or 100}
            if st.get("sceneId"):
                params["sceneId"] = st["sceneId"]
            elif st.get("temp"):
                params["temp"] = st["temp"]
            elif st.get("r") is not None:
                params.update(r=st.get("r", 0), g=st.get("g", 0), b=st.get("b", 0))
            calls.append([ip, "setPilot", params])
            if not st.get("state"):
                calls.append([ip, "setPilot", {"state": False}])
        if calls:
            await self._rpc(calls)
        if forget:
            self.saved, self.current = {}, None
