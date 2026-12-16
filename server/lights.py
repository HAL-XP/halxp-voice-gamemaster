"""Room lights driven by the GM: WiZ bulbs on the local network (UDP 38899).

data/lights.json lists the bulbs and the presets the GM may call with [LUMIERE:id]. The state of every bulb is saved
when a game starts and put back when it ends.

On a server away from the house (DND_LIGHTS=relay, docs/plan_cloud.md) the bulbs cannot be reached: a relay at home
(tools/lights_relay.py) connects to the server, and the two calls the lamps know (getPilot, setPilot) go through it.
Everything else (presets, flashes, the state saved before the game) stays here. No relay connected: no lamp, the game goes on.

Rooms (DND-ds4, Alex 16 Dec 2026: "quand je joue dans le bureau, je voudrais les lampes du bureau"). Each bulb names its room;
"rooms" gives the rooms' names on screen. Each table picks one room in its Settings (aucune / Salon / Bureau...), kept in its
lumieres.json; nothing chosen: the family table (DND_LIGHTS_TABLE, the server's own by default) takes the "salon", any other none.
data/lights.json (and the relay's own copy, which is the one that counts online):

    {"engine": "wiz", "enabled": true,
     "rooms": {"salon": {"name": "Salon"}, "bureau": {"name": "Bureau"}},
     "bulbs": [{"name": "Lampe sur pied", "room": "salon", "ip": "10.0.0.21", "mac": "a8bb500517b1"},
               {"name": "Plafonnier", "room": "bureau", "ip": "10.0.0.30"}],
     "presets": {...}}

A bulb without "room" is in the salon (the file before rooms); a room may also list its bulbs itself ("bureau": {"name": "Bureau",
"bulbs": [{"ip": ...}]}). A room with no bulb is not offered. To find the bulbs and add one without editing by hand:
python tools/lights_relay.py --discover, then --add-bulb <ip> --room Bureau.

Two tables on the same room: the game already going on keeps the lamps until it ends; the other plays without them meanwhile,
and takes them at its next light (or at once) when the first game ends.
"""
import asyncio
import itertools
import json
import os
import socket
import time
import unicodedata
import weakref
from pathlib import Path

PORT = 38899
DEFAULT_ROOM = "salon"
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


def room_id(name) -> str:
    """A room's id from its name: « Salle à manger » -> salle-a-manger."""
    s = unicodedata.normalize("NFKD", str(name or "")).encode("ascii", "ignore").decode().lower()
    return "-".join("".join(c if c.isalnum() else " " for c in s).split())[:40]


def rooms_of(cfg: dict) -> dict[str, dict]:
    """The rooms of a lights file, old shape (a flat list of bulbs) or new: {id: {"name": ..., "bulbs": [ip, ...]}}, rooms with a bulb only."""
    out: dict[str, dict] = {}
    for rid, r in (cfg.get("rooms") or {}).items() if isinstance(cfg.get("rooms"), dict) else []:
        r = r if isinstance(r, dict) else {"name": str(r)}
        key = room_id(rid) or DEFAULT_ROOM
        room = out.setdefault(key, {"name": str(r.get("name") or rid), "bulbs": []})
        room["bulbs"] += [b["ip"] for b in r.get("bulbs") or [] if isinstance(b, dict) and b.get("ip")]
    for b in cfg.get("bulbs") or []:
        if isinstance(b, dict) and b.get("ip"):
            key = room_id(b.get("room")) or DEFAULT_ROOM
            out.setdefault(key, {"name": str(b.get("room") or DEFAULT_ROOM).capitalize(), "bulbs": []})["bulbs"].append(b["ip"])
    return {k: {**v, "bulbs": list(dict.fromkeys(v["bulbs"]))} for k, v in out.items() if v["bulbs"]}


def discover(target: str = "255.255.255.255", timeout: float = 2.0, port: int = PORT) -> list[dict]:
    """The WiZ bulbs answering on the network (a broadcast getPilot): [{"ip", "mac"}, ...]."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    s.settimeout(0.3)
    found: dict[str, dict] = {}
    try:
        s.sendto(json.dumps({"method": "getPilot", "params": {}}).encode(), (target, port))
        end = time.time() + timeout
        while time.time() < end:
            try:
                data, addr = s.recvfrom(2048)
            except socket.timeout:
                continue
            except OSError:
                break
            try:
                res = json.loads(data).get("result") or {}
            except ValueError:
                continue
            found[addr[0]] = {"ip": addr[0], "mac": res.get("mac", "")}
    finally:
        s.close()
    return list(found.values())


def calls_local(calls: list) -> list:
    """The lamps' calls sent from this machine, on the house's network: [[ip, method, params], ...] -> their answers."""
    return [_send(ip, method, params) for ip, method, params in calls]


class Relay:
    """The relay at home, while it is connected (one per server: the house has one set of lamps)."""

    def __init__(self):
        self.ws = None
        self.waiting: dict[int, asyncio.Future] = {}
        self.ids = itertools.count(1)
        self.rooms: dict | None = None          # the rooms and bulbs the relay says it has (its own list), None until it says so (or an older relay)

    @property
    def connected(self) -> bool:
        return self.ws is not None

    async def call(self, calls: list, timeout: float = 4.0, room: str = "") -> list:
        if not self.ws or not calls:
            return [{} for _ in calls]
        n = next(self.ids)
        fut = asyncio.get_running_loop().create_future()
        self.waiting[n] = fut
        try:
            await self.ws.send_json({"id": n, "calls": calls, **({"room": room} if room else {})})
            got = await asyncio.wait_for(fut, timeout)
            return got if len(got) == len(calls) else [{} for _ in calls]
        except Exception:
            return [{} for _ in calls]
        finally:
            self.waiting.pop(n, None)

    def answer(self, msg: dict) -> None:
        if isinstance(msg, dict) and msg.get("type") == "rooms" and isinstance(msg.get("rooms"), list):
            self.rooms = {room_id(r.get("id")): {"name": str(r.get("name") or r.get("id")), "bulbs": [str(ip) for ip in r.get("bulbs") or []]}
                          for r in msg["rooms"] if isinstance(r, dict) and room_id(r.get("id")) and r.get("bulbs")}
            return
        fut = self.waiting.get(msg.get("id"))
        if fut and not fut.done():
            res = msg.get("results")
            fut.set_result(res if isinstance(res, list) else [])

    async def attach(self, ws) -> None:
        self.ws = ws
        self.rooms = None

    def detach(self, ws) -> None:
        if self.ws is ws:
            self.ws = None
            self.rooms = None
            for fut in self.waiting.values():
                if not fut.done():
                    fut.set_result([])


RELAY = Relay()
HELD: dict[str, "Lights"] = {}          # room -> the table's lamps whose game drives it
ALL: "weakref.WeakSet[Lights]" = weakref.WeakSet()


class Lights:
    def __init__(self, config: Path, choice: Path | None = None, family: bool = True, playing=lambda: False, name=lambda: ""):
        """config: the lights file; choice: the table's lumieres.json (its room); family: nothing chosen, it takes the salon (a bare Lights(config) is the house's lamps, as before rooms);
        playing(): whether the table's game is going on; name(): the table's name, said to the table that has to wait."""
        self.config = CONFIG if CONFIG and config.name == "lights.json" else config
        self.choice, self.family, self.playing, self.name = choice, family, playing, name
        self.saved: dict[str, dict] = {}
        self.current: str | None = None
        self.paused = False                   # the table has asked the game to leave the lamp alone (Réglages); on again at each start of the server
        ALL.add(self)

    # ---- rooms ----
    def rooms(self) -> dict[str, dict]:
        """The rooms one may pick: the relay's own list online (an older relay: the server's file), the file on a PC."""
        if self.relayed and RELAY.rooms is not None:
            return RELAY.rooms
        return rooms_of(self.load())

    def chosen(self) -> str | None:
        """The room picked in Settings ("" = none), None if never picked."""
        try:
            got = json.loads(self.choice.read_text(encoding="utf-8")) if self.choice else {}
        except (OSError, ValueError):
            return None
        return str(got["room"]) if isinstance(got, dict) and "room" in got else None

    @property
    def room(self) -> str:
        got = self.chosen()
        if got is not None:
            return got
        if not self.family:
            return ""
        rooms = self.rooms()
        return DEFAULT_ROOM if DEFAULT_ROOM in rooms or not rooms else next(iter(rooms))

    def holder(self) -> "Lights | None":
        """Another table whose game is driving this room's lamps (it keeps them until its game ends)."""
        h = HELD.get(self.room)
        return h if h is not None and h is not self and h.room == self.room and h.playing() else None

    def _claim(self) -> bool:
        if not self.room or self.holder():
            return False
        HELD[self.room] = self
        return True

    def _release(self) -> None:
        for k, v in list(HELD.items()):
            if v is self:
                del HELD[k]
                for other in list(ALL):          # a table that waited for this room takes it, with its scene's light
                    if other is not self and other.room == k and other.playing() and other.enabled:
                        asyncio.get_running_loop().create_task(other.take_over())

    async def take_over(self) -> None:
        if self.holder() or HELD.get(self.room) is self:
            return
        self._claim()
        await self.snapshot(keep_scene=True)
        back = self.load()["presets"].get(self.current or "")
        if back and not self.paused:
            await self._set(back["pilot"])

    async def set_room(self, room: str) -> None:
        """Settings: this table's lamps are now this room's ("" = none). The room left gets back its light of before."""
        if HELD.get(self.room) is self:
            await self.restore(forget=False)
            self._release()
        self.saved = {}
        if self.choice:
            self.choice.parent.mkdir(parents=True, exist_ok=True)
            self.choice.write_text(json.dumps({"room": room}) + "\n", encoding="utf-8")
        if self.playing() and self.enabled:
            await self.take_over()

    def status(self) -> dict:
        rooms = self.rooms()
        h = self.holder()
        return {"room": self.room, "chosen": self.chosen() is not None, "rooms": [{"id": k, "name": v["name"], "bulbs": len(v["bulbs"])} for k, v in rooms.items()],
                "relay": RELAY.connected if self.relayed else None, "held_by": (h.name() or "?") if h else None,
                "available": self.enabled, "active": not self.paused}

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
        return bool(cfg.get("enabled", True) and self._bulbs() and cfg.get("presets"))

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
        return list(self.rooms().get(self.room, {}).get("bulbs", [])) if self.room else []

    async def _rpc(self, calls: list) -> list:
        if self.relayed:
            return await RELAY.call(calls, room=self.room)
        return await asyncio.to_thread(calls_local, calls)

    async def _set(self, params: dict) -> int:
        return sum(1 for r in await self._rpc([[ip, "setPilot", params] for ip in self._bulbs()]) if isinstance(r, dict) and r.get("success"))

    async def relay_joined(self, playing: bool) -> None:
        """The relay has just connected: during a game, the lamps' state is saved if it was not, and the scene's light comes back."""
        if not playing or not self.enabled or not self._claim():
            return
        if not self.saved:
            await self.snapshot(keep_scene=True)
        back = self.load()["presets"].get(self.current or "")
        if back and not self.paused:
            await self._set(back["pilot"])

    async def snapshot(self, keep_scene: bool = False) -> None:
        """Remember how each lamp was before the game."""
        if not self.enabled or not self._claim():          # another game drives this room: this one waits for it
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
        if self.paused or self.holder():                # the scene's light is remembered, for when the lamp is given back to the game (or the room is free)
            if not preset.get("flash_ms"):
                self.current = preset_id
            return 0
        if HELD.get(self.room) is not self:             # the room is free and this game had not got it yet: its state of before, first
            self._claim()
            await self.snapshot(keep_scene=True)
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
        if paused == self.paused or not self.enabled or self.holder():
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
            self._release()
