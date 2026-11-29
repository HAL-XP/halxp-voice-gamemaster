"""Room lights driven by the GM: WiZ bulbs on the local network (UDP 38899).

data/lights.json lists the bulbs and the presets the GM may call with [LUMIERE:id]. The state of every bulb is saved
when a game starts and put back when it ends.
"""
import asyncio
import json
import os
import socket
from pathlib import Path

PORT = 38899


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


class Lights:
    def __init__(self, config: Path):
        self.config = config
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

    def _bulbs(self) -> list[str]:
        return [b["ip"] for b in self.load().get("bulbs", []) if b.get("ip")]

    def _apply_sync(self, params: dict) -> int:
        return sum(1 for ip in self._bulbs() if _send(ip, "setPilot", params).get("success"))

    async def snapshot(self) -> None:
        """Remember how each lamp was before the game."""
        if not self.enabled:
            return
        def read():
            return {ip: _send(ip, "getPilot") for ip in self._bulbs()}
        self.saved = {ip: st for ip, st in (await asyncio.to_thread(read)).items() if st}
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
        n = await asyncio.to_thread(self._apply_sync, preset["pilot"])
        if preset.get("flash_ms"):                      # a brief effect, then back to the scene's light
            await asyncio.sleep(preset["flash_ms"] / 1000)
            back = self.load()["presets"].get(self.current or "")
            if back:
                await asyncio.to_thread(self._apply_sync, back["pilot"])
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
                await asyncio.to_thread(self._apply_sync, back["pilot"])

    async def restore(self, forget: bool = True) -> None:
        """Put every lamp back as it was before the game."""
        def write():
            for ip, st in self.saved.items():
                params = {"state": True, "dimming": st.get("dimming") or 100}
                if st.get("sceneId"):
                    params["sceneId"] = st["sceneId"]
                elif st.get("temp"):
                    params["temp"] = st["temp"]
                elif st.get("r") is not None:
                    params.update(r=st.get("r", 0), g=st.get("g", 0), b=st.get("b", 0))
                _send(ip, "setPilot", params)
                if not st.get("state"):
                    _send(ip, "setPilot", {"state": False})
        if self.saved:
            await asyncio.to_thread(write)
        if forget:
            self.saved, self.current = {}, None
