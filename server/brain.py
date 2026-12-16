"""GM brain: the model's reply, streamed line by line. The model itself sits behind an engine (server/engines.py).

The model answers in tagged lines (see prompts/gm_system.md):
  [MJ] narration            [PNJ:Nom] spoken line of an NPC
  [AMBIANCE:id] [MUSIQUE:id] [SFX:id]   audio cues
  [LUMIERE:id]              room lights preset
  [DE] {json}               one GM dice roll, shown to the table
  [CARTE] {json}            tokens placed or moved on the tactical map
  [TOUCHE] {json}           the GM's verdict on a player's attack: hit or miss, critical or not (opens or closes its damage roll)
  [ETAT] {json}             state patch (scene, hp, initiative...)
Each complete line is yielded as soon as it is closed, so speech can start before the reply ends.
"""
import asyncio
import json
import os
import re
import time
from pathlib import Path
from typing import AsyncIterator

from . import engines
from .engines import BRAIN_CWD, ROOT  # noqa: F401  (kept for the scripts that read them here)

LINE_RE = re.compile(r"^\[(MJ|PNJ|AMBIANCE|MUSIQUE|SFX|LUMIERE|ETAT|DE|JET|TOUCHE|ATTAQUE|CONFIRME|CARTE|MONDE|BASTION|EVEIL)(?::([^\]]+))?\]\s*(.*)$", re.S)
SPOKEN_RE = re.compile(r"^\[(?:MJ|PNJ:[^\]]+)\]")
SENTENCE_END = re.compile(r"[.!?…][»\"]?\s+(?=\S)")


def parse_line(line: str) -> dict | None:
    """Turn one tagged line into an event. Untagged text is narration."""
    line = line.strip()
    if not line or re.fullmatch(r"`{3,}[A-Za-z]*|~{3,}", line):          # a code fence the model wrote around its lines: never spoken (« ``` » was, 14 Dec 2026)
        return None
    m = LINE_RE.match(line)
    if not m:
        return {"kind": "say", "speaker": "MJ", "text": line}
    tag, arg, rest = m.group(1), (m.group(2) or "").strip(), m.group(3).strip()
    if tag == "MJ":
        return {"kind": "say", "speaker": "MJ", "text": rest} if rest else None
    if tag == "PNJ":
        return {"kind": "say", "speaker": arg or "PNJ", "text": rest} if rest else None
    if tag == "DE":
        try:
            roll = json.loads(rest)
            return {"kind": "dice", "roll": roll} if isinstance(roll, dict) else None
        except ValueError:
            return None
    if tag == "JET":                                # the GM asks a player for a roll: their screen offers the right die
        try:
            ask = json.loads(rest)
            return {"kind": "ask", "ask": ask} if isinstance(ask, dict) and ask.get("qui") else None
        except ValueError:
            return None
    if tag == "TOUCHE":                             # the GM judged a player's attack (DND-pbq): its damage roll opens only on a hit
        try:
            hit = json.loads(rest)
            return {"kind": "hit", "hit": hit} if isinstance(hit, dict) and hit.get("qui") else None
        except ValueError:
            return None
    if tag in ("ATTAQUE", "CONFIRME"):              # a monster's attack the table rolls; two readings of an unclear sentence (DND-8dp)
        try:
            got = json.loads(rest)
        except ValueError:
            return None
        if not isinstance(got, dict) or not got.get("qui"):
            return None
        return {"kind": "strike", "strike": got} if tag == "ATTAQUE" else {"kind": "confirm", "confirm": got}
    if tag in ("CARTE", "MONDE", "BASTION", "EVEIL"):
        try:
            patch = json.loads(rest)
            return {"kind": {"CARTE": "map", "MONDE": "world", "BASTION": "bastion", "EVEIL": "eveil"}[tag], "patch": patch} if isinstance(patch, dict) else None
        except ValueError:
            return None
    if tag == "ETAT":
        try:
            return {"kind": "state", "patch": json.loads(rest)}
        except ValueError:
            return None
    return {"kind": {"AMBIANCE": "ambience", "MUSIQUE": "music", "SFX": "sfx", "LUMIERE": "light"}[tag], "id": arg or rest}


class Brain:
    def __init__(self, system_prompt: str, model: str = "sonnet", engine: str | None = None):
        self.system_prompt = system_prompt
        self.model = model
        self.engine = engine                 # a name of engines.ENGINES; None: the table's default
        self.extra: list[str] = []           # options of the engine, set before the first turn
        self.env: dict[str, str] = {}
        self.exact = False                   # the engine was chosen for the model (server/models.py): DND_ENGINE does not replace it
        self.backend = None
        self.lock = asyncio.Lock()
        self.session = 0                     # one more each time the conversation starts again from nothing (a new engine session)
        self.told: set[str] = set()          # the places whose whole sheet this conversation already holds (Table.map_sheets, DND-d3p)
        self.on_call = None                  # called after each turn with what was sent and what came back: the GM journal (Table.journal_call)
        self.calls = 0                       # turns of this conversation so far

    async def start(self) -> None:
        self.backend = engines.named(self.engine, self.exact)(self.model, self.extra, self.env)
        self.session += 1
        self.told, self.calls = set(), 0
        if hasattr(self.backend, "on_event"):          # a compaction of the conversation (anthropic-api) goes to the GM journal too
            self.backend.on_event = lambda e, s=self.session: self.on_call and self.on_call({**e, "session": s, "model": self.model})
        await self.backend.start(self.system_prompt)

    @property
    def alive(self) -> bool:
        return self.backend is not None and self.backend.alive

    async def stop(self) -> None:
        if self.backend is not None:
            await self.backend.stop()
        self.backend = None

    async def turn(self, message: str, state: str = "") -> AsyncIterator[dict]:
        """Send one table message; yield parsed events, then {"kind": "end"}.
        state: what is true for this turn only (positions, ledger, dice): the engine never keeps it in the cached conversation (server/engines.py)."""
        async with self.lock:
            if not self.alive:
                await self.start()
            buf = ""
            self.calls += 1
            call = {"session": self.session, "n": self.calls, "engine": getattr(self.backend, "name", ""), "model": self.model,
                    "message": message, "state": state, "raw": [], "t0": time.monotonic(), "ttft_ms": None, "end": None}
            try:
                async for ev in self._turn(message, state, call):
                    yield ev
            finally:
                self._record(call)

    def _record(self, call: dict) -> None:
        """Hand the turn to the journal: never lets a journal problem stop the game."""
        if not self.on_call:
            return
        end = call.get("end") or {}
        entry = {k: call[k] for k in ("session", "n", "engine", "model", "message", "state", "ttft_ms")}
        entry.update(raw="".join(call["raw"]), ms=int((time.monotonic() - call["t0"]) * 1000), usage=end.get("usage"),
                     cost_total_usd=end.get("cost_usd"), error=end.get("error") or (None if call.get("end") else "pas de fin de réponse"),
                     system=self.system_prompt)
        try:
            self.on_call(entry)
        except Exception:
            pass

    async def _turn(self, message: str, state: str, call: dict) -> AsyncIterator[dict]:
        buf = ""
        async for what, data in (self.backend.reply(message, state) if state else self.backend.reply(message)):
            if what == "text":
                if call["ttft_ms"] is None:
                    call["ttft_ms"] = int((time.monotonic() - call["t0"]) * 1000)
                call["raw"].append(data)
                buf += data
                while True:
                    if "\n" in buf:
                        line, buf = buf.split("\n", 1)
                        parsed = parse_line(line)
                        if parsed:
                            yield parsed
                        continue
                    # Speak sentence by sentence: do not wait for the end of a long spoken line.
                    m = SPOKEN_RE.match(buf)
                    cut = SENTENCE_END.search(buf, m.end()) if m else None
                    if not cut:
                        break
                    sentence, buf = buf[:cut.end()].strip(), m.group(0) + " " + buf[cut.end():]
                    parsed = parse_line(sentence)
                    if parsed:
                        yield parsed
            elif what == "end":
                call["end"] = data
                parsed = parse_line(buf)
                if parsed:
                    yield parsed
                if data.get("error"):
                    yield {"kind": "error", "text": data["error"]}
                yield {"kind": "end", "cost_usd": data.get("cost_usd"), "usage": data.get("usage")}
                return
            else:
                yield {"kind": "error", "key": "server.gm_stopped", "text": "La session du MJ s'est arrêtée."}
                return


async def ask(system_prompt: str, message: str, model: str = "sonnet", timeout: float = 240, engine: str | None = None) -> str:
    """One question, one answer, outside the game session (same engine as the table): used by the campaign archivist."""
    return await engines.named(engine).ask(system_prompt, message, model, timeout)
