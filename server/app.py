"""Table server: serves the page over HTTPS on the LAN, transcribes the mic, runs the GM brain, voices its lines.

Run: python -m server.app   (from the repo root)
"""
import asyncio
import datetime as dt
import contextlib
import hashlib
import hmac
import ipaddress
import os
import json
import random
import re
import shutil
import secrets
import time
import socket
import sys
import tempfile
from contextlib import asynccontextmanager
from pathlib import Path

import uvicorn
from urllib.parse import quote
from fastapi import FastAPI, Form, HTTPException, Request, UploadFile, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles

try:          # Pathfinder: a copy may leave it out (the server runs without it)
    from .pf2 import balance as pf2_balance, bestiary as pf2_bestiary, lang as pf2_lang, prompt as pf2_prompt, rules as pf2_rules
except ImportError:
    pf2_balance = pf2_bestiary = pf2_lang = pf2_prompt = pf2_rules = None
from . import models, sheets, worlds
from . import bastion, bastion_map, floorgrid, combat, hors_combat, opportunity, names, accounts, backup, balance, content, engines, rules, shove, studio, styles, tables, traps, treasure, tts
from .brain import Brain, ask as brain_ask
from .lights import Lights, RELAY
from .campaign import Campaigns
from .items import Catalog
from .monsters import Bestiary
try:          # rules systems the family plays at home that the public copy leaves out (server/prive/): id -> module
    from .prive import SYSTEMS as OWN_SYSTEMS
except ImportError:
    OWN_SYSTEMS = {}
tables.OWN_SYSTEMS = set(OWN_SYSTEMS)
from .tactical import Board, _key as token_key
from .world import World
from .meta import Meta
from .spend import Ledger

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
DATA = ROOT / "data"
WORLDS = worlds.Instances(Path(os.environ["DND_TABLES_DIR"]) if os.environ.get("DND_TABLES_DIR") else DATA / "tables")          # the world's memory, in instances shared by tables
# test instances keep their own sheets, so they never show up on the live table
CHAR_DIR = Path(os.environ["DND_CHARS"]) if os.environ.get("DND_CHARS") else DATA / "characters"
RUNTIME = ROOT / "runtime"
PORT = int(os.environ.get("DND_PORT", "8443"))
ID_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{0,40}$")
COMP_EN = {"Athlétisme": "Athletics", "Acrobaties": "Acrobatics", "Discrétion": "Stealth"}          # the checks a map's links may ask, for an English table


MAIN_LOOP: asyncio.AbstractEventLoop | None = None          # the server's loop, for news sent from a worker thread


_MECHANICS: dict = {}


def class_mechanics() -> dict:
    """web/class_mechanics.json (DND-gxd): what class and subclass features do to the numbers; read once."""
    if not _MECHANICS:
        try:
            _MECHANICS.update(json.loads((WEB / "class_mechanics.json").read_text(encoding="utf-8")))
        except (OSError, ValueError):
            _MECHANICS.update({"classes": {}, "sous_classes": {}})
    return _MECHANICS


def write_sheet(path: Path, sheet: dict) -> None:
    """Writes a character sheet. With accounts, a character that belongs to an account is ONE sheet that every table it sits at
    reads and writes (Alex, 15 Dec 2026, DND-e38: « Une seule fiche »; server/sheets.py): the table keeps a stub, the other tables
    where it sits are told to read it again."""
    styles.settle(sheet, weapon_of)          # a Fighting Style counted where it acts (Archery's +2 in a ranged weapon's bonus): DND-pu6
    shared = SHEETS.on() and sheet.get("compte") and sheet.get("id")
    homes = [*registry.home.glob("*/characters"), CHAR_DIR] if shared else []
    SHEETS.save(path, sheet, [h / f"{sheet['id']}.json" for h in homes])
    key = SHEETS.key(sheet) if shared else None
    for other in SHEETS.tables_of(key, homes) if key else []:
        if other.resolve() == path.resolve():
            continue
        live = famille if other.parent.resolve() == CHAR_DIR.resolve() else registry.live.get(other.parent.parent.name)
        if live and MAIN_LOOP:
            MAIN_LOOP.call_soon_threadsafe(lambda t=live: asyncio.ensure_future(t.send({"type": "characters"}, log=False)))


def read_sheet(path: Path) -> dict:
    """The sheet a table's character file stands for (the shared sheet for a stub). ValueError when there is none."""
    got = SHEETS.load(path)
    if got is None:
        raise ValueError(f"fiche illisible : {path.name}")
    return got


# The dice gate (Table.roll_gate) is always on at a real table. DND_DICE_GATE=off is for the older test tables only, whose tests throw dice
# by hand to check the dice themselves (their physics, their sound, the other screen's replay): every roll passes, throws are replayed at
# once as before, and the screens are told (state["des_libres"]) so they grey nothing.
DICE_GATE = os.environ.get("DND_DICE_GATE", "on") != "off"
_WEAPONS: dict | None = None


def weapon_of(name) -> dict | None:
    """A weapon of the equipment list by its name (French or English, « Hachette » for « Hachette +1 »): its properties and its ability."""
    global _WEAPONS
    if _WEAPONS is None:
        try:
            items = json.loads((WEB / "equipment.json").read_text(encoding="utf-8"))["objets"]
        except (OSError, ValueError, KeyError):
            items = []
        _WEAPONS = {}
        for x in items:
            if x.get("genre") == "arme":
                for n in (x.get("nom"), x.get("en")):
                    if n:
                        _WEAPONS[rules.fold(n)] = x
    key = rules.fold(re.sub(r"\s*[+-]\d+\s*$", "", str(name or "")))
    return _WEAPONS.get(key) or next((w for n, w in sorted(_WEAPONS.items(), key=lambda kv: -len(kv[0])) if key.startswith(n + " ")), None)


def dice_locks(value) -> list[str]:
    """The dice locked (state["des_bloques"]): character names, or ["*"] for everybody; [] opens them all."""
    if value is True or (isinstance(value, str) and rules.fold(value) in ("*", "tous", "all", "tout")):
        return ["*"]
    if not isinstance(value, list):
        return []
    out = ["*" if rules.fold(v) in ("*", "tous", "all") else str(v)[:40] for v in value if isinstance(v, str) and v.strip()]
    return ["*"] if "*" in out else list(dict.fromkeys(out))[:12]


class Table:
    """One game in progress: the brain, the shared state, the connected screens."""

    def __init__(self, tid: str = "", settings: dict | None = None, folder: Path | None = None):
        """The family table when called bare; another table of the server when given its id, its settings and its folder."""
        self.id, self.settings, self.folder = tid, names.settings(settings), folder
        self.free = self.settings["rules"] == "srd" if self.settings.get("rules") else content.FREE          # rules: the SRD only, or the table's books too
        self.char_dir = folder / "characters" if folder else CHAR_DIR
        self.brain: Brain | None = None
        self.state: dict = {"started": False, "scene": "", "combat": None, "hp": {}}
        self.clients: set[WebSocket] = set()
        self.devices: dict[WebSocket, dict] = {}   # per screen: {"sound": bool, "seat": [character names]}
        self.log_file: Path | None = None
        self.busy = asyncio.Lock()
        self.board = Board(DATA, WEB / "art")
        self.board.free = self.free
        self.board.more_maps = [self.char_dir.parent / "bastions"]          # the plans of this table's bastions
        self.planning: set[str] = set()          # bastions whose plan is being painted
        self.world = World(DATA / "monde")           # the region map of a campaign: places, roads, journeys by stages
        self.bastions = bastion.Rules(DATA / "bastion.json") if not self.free else bastion.Rules(DATA / "-")          # a book's rules (DMG 2024): not with the SRD alone
        self.bestiary = Bestiary(*content.books(DATA / "monstres.json", DATA / "monstres_mm.json", free=self.free))
        self.items = Catalog(*content.books(DATA / "objets_magiques.json", DATA / "objets_magiques_dmg.json", free=self.free))
        self.notes_due: list[str] = []       # item texts and answers to a look-up, sent with the next message too
        self.rule_notes: list[str] = []      # what the table's own rules decided (concentration, death saves), told to the GM with the next message
        self.given = treasure.fresh()
        self.foes: dict[str, dict] = {}        # the enemies' hit points: the GM's own ledger, never sent to a screen
        self.cast: set | None = None           # trial table: the characters of the running game
        self.sheets_due: list[dict] = []     # stat blocks the GM asked for by placing a creature: sent with the next message
        self.sheets_given: set[str] = set()
        self.foe_sheets: dict[str, str] = {}
        self.balance_told = None
        self.spots: dict[str, str] = {}       # the part of the place each character was last told to be in
        self.walkers: set[str] = set()
        self.walk_stamp = 0
        self.voice_cast: dict[str, str] = {}          # the voice the GM chose for a passing character, by name (tts.voice_for)
        # the room whose lamps this table drives, picked in its Settings (lumieres.json, DND-ds4); nothing picked: the family table
        # (the server's own, or the one DND_LIGHTS_TABLE names online) takes the salon, any other table none
        self.lights = Lights(DATA / "lights.json", (folder or self.char_dir.parent) / "lumieres.json", family=tid == os.environ.get("DND_LIGHTS_TABLE", ""),
                             playing=lambda: bool(self.state.get("started")), name=lambda: self.label)
        self.seq = 0
        self.campaigns = Campaigns(self.char_dir.parent / "campaigns")      # the table's own data, next to its character sheets
        self.world_folder = folder or self.char_dir.parent          # where its choice of world instance is kept (monde.json)
        self.use_world()          # the two Dormants under all its games (DND-y6m) and the world's chronicle: its instance's, shared by tables
        self.meta_on = False
        self.gathering: dict | None = None          # a game asked for, waiting for every screen to say it is ready (Alex, 13 Dec 2026)
        self.spend = Ledger((folder or self.char_dir.parent) / "depenses.json")          # what the GM's model cost: tonight, this month, in all (Settings)
        self.cost_seen = 0.0                                           # the session's cost already counted
        self.choice_file = (folder or self.char_dir.parent) / "choix_mj.json"          # the GM's model chosen in Settings, for the next game
        self.campaign: dict | None = None                              # the campaign being played, None for a one-off game
        self.history: list[dict] = []                                  # what was said this game, for a screen that arrives or reloads

    def config(self) -> dict:
        """The server's settings (data/config.json), then this table's own choices over them."""
        try:
            cfg = names.settings(json.loads((DATA / "config.json").read_text(encoding="utf-8")))
        except (OSError, ValueError):
            cfg = {}
        if os.environ.get("DND_LANGUAGE"):                                       # a test table in another language
            cfg["language"] = os.environ["DND_LANGUAGE"]
        if os.environ.get("DND_MODEL"):                                          # the GM's model on this server (online: sonnet, Alex 11 Dec 2026); a table's own choice still wins
            cfg["model"] = os.environ["DND_MODEL"]
        cfg = {**cfg, **{k: v for k, v in self.settings.items() if k in ("model", "engine", "effort", "archivist", "language") and v}}
        chosen = self.chosen_model()
        return {**cfg, "model": chosen} if chosen else cfg

    def chosen_model(self) -> str | None:
        """The model picked in Settings for this table (choix_mj.json), if it is still in the catalog."""
        try:
            got = json.loads(self.choice_file.read_text(encoding="utf-8")).get("model")
        except (OSError, ValueError, AttributeError):
            return None
        return got if models.known(got) else None

    def engine_for(self, cfg: dict) -> tuple[str, bool]:
        """The engine that plays the configured model, and whether it was picked for that model over the server's own."""
        own = engines.named(cfg.get("engine")).name
        chosen = models.engine_for(cfg.get("model", "opus"), own, engines.ENGINES)
        return chosen, chosen != own

    def count_cost(self, session_usd: float) -> None:
        """The turn's cost into the table's ledger: the engines give what the session has cost so far (a session started again counts from 0)."""
        try:
            session_usd = float(session_usd)
        except (TypeError, ValueError):
            return
        turn = session_usd - self.cost_seen if session_usd >= self.cost_seen else session_usd
        self.cost_seen = session_usd
        brain = self.brain
        engine = engines.named(brain.engine if brain else None, getattr(brain, "exact", False)).name
        self.spend.add(turn, brain.model if brain else "?", billed=engine == "anthropic-api")

    def spending(self) -> dict:
        """What Settings shows: the ledger, the model and whether it is billed."""
        cfg = self.config()
        engine = self.engine_for(cfg)[0]
        return {**self.spend.summary(), "modele": (self.brain.model if self.brain else None) or cfg.get("model", "opus"), "facture": engine == "anthropic-api"}

    def world_view(self) -> dict | None:
        """What the screens draw of the world map, with the omens the party has seen when the Dormants are in play."""
        view = self.world.public()
        if view is not None and self.meta_on:
            view["presages"] = self.meta.public()
        if view is not None and self.open_world():          # the other characters of this world, greyed at their place (DND-e38)
            with contextlib.suppress(Exception):
                view["autres"] = self.others_on_map()
        return view

    def others_on_map(self) -> list[dict]:
        playing = {self.char_key(s) for s in self.party()} if self.state.get("started") else set()
        locks, out = LOCKS.all(), []
        for key, r in self.roster.all().items():
            pos = ((r.get("cartes") or {}).get(self.world.id) or {}).get("groupe")
            if key in playing or r.get("carte") != self.world.id or not pos:
                continue
            lk = locks.get(key) or {}
            other = table_by_id(lk.get("table")) if lk else None
            out.append({"nom": r.get("nom") or "", "point": self.world.point_of(pos), "lieu": self.world.place_name(pos), "jour": r.get("jour") or 0,
                        "en_partie": lk.get("nom") if other is not None and other.state.get("started") and other.clients else ""})
        return out

    def voice_file(self) -> Path:
        """The table's own choices of voices (Settings → Voices: engine, the narrator's voice, voices on or off), kept out of git."""
        if not self.folder and os.environ.get("DND_VOICE_CHOICES"):          # a test table keeps its own
            return Path(os.environ["DND_VOICE_CHOICES"])
        return (self.folder or DATA) / "voix_choix.json"

    def voice_choices(self) -> dict:
        try:
            got = json.loads(self.voice_file().read_text(encoding="utf-8"))
            return got if isinstance(got, dict) else {}
        except (OSError, ValueError):
            return {}

    @property
    def lang(self) -> str:
        """The language the table plays in: "fr" (the default) or "en"."""
        return "en" if str(self.config().get("language") or "fr").lower().startswith("en") else "fr"

    def note(self, msg: dict) -> None:
        """A line for the session's log only, sent to nobody."""
        if self.log_file:
            msg["ts"] = int(dt.datetime.now().timestamp() * 1000)
            with self.log_file.open("a", encoding="utf-8") as f:
                f.write(json.dumps(msg, ensure_ascii=False) + "\n")

    async def send(self, msg: dict, log: bool = True) -> None:
        if msg.get("type") in ("say", "player", "dice", "error"):
            msg["ts"] = int(dt.datetime.now().timestamp() * 1000)
            self.history = (self.history + [msg])[-600:]
        elif msg.get("type") == "reset":
            self.history = []
        if self.log_file and log:
            with self.log_file.open("a", encoding="utf-8") as f:
                f.write(json.dumps(msg, ensure_ascii=False) + "\n")
        for ws in list(self.clients):
            try:
                await ws.send_json(msg)
            except Exception:
                self.clients.discard(ws)

    async def presence(self) -> None:
        """Tell every screen how many devices play the sound and which characters are seated where."""
        devs = [d for ws, d in self.devices.items() if ws in self.clients]
        base = {"type": "presence", "screens": len(devs), "sound": sum(1 for d in devs if d.get("sound")),
                "seated": sorted({n for d in devs for n in d.get("seat", [])})}
        for ws in list(self.clients):            # each screen also learns which characters are played on the others
            others = {n for w, d in self.devices.items() if w is not ws and w in self.clients for n in d.get("seat", [])}
            loud = [{"nom": d.get("nom") or ", ".join(d.get("seat", [])), "ecran": d.get("role") == "ecran"}          # who else plays the sound now (Alex, 17 Dec 2026, DND-2hot)
                    for w, d in self.devices.items() if w is not ws and w in self.clients and d.get("sound") and not str(d.get("id", "")).endswith(":projecteur")]
            try:
                await ws.send_json({**base, "taken": sorted(others), "sound_others": loud})
            except Exception:
                self.clients.discard(ws)

    def players_here(self) -> list[tuple]:
        """The screens of players at the table now: not the shared screen, not a spectator, not the projector view."""
        return [(w, d) for w, d in self.devices.items() if w in self.clients and d.get("role") not in ("ecran", "spectateur")
                and not str(d.get("id", "")).endswith(":projecteur")]

    async def gather(self, ws, adventure_id: str, campaign_id: str = "", campaign_name: str = "") -> None:
        """« Start » or « Take the campaign up again » on one screen: every screen of the table shows « Ready? », each player's own
        character already ticked, and the narrator starts when all who play are ready, or when the one who asked starts without waiting
        (Alex, 13 Dec 2026: « que tout le monde soit prêt avant que le narrateur commence à parler »; « reprendre la campagne, ça va le
        lancer chez tout le monde »). A table with one screen of players starts at once."""
        if self.state.get("started") or self.gathering:
            return
        me = self.devices.get(ws, {})
        self.gathering = {"adventure": adventure_id, "campaign": campaign_id, "campaign_name": campaign_name, "by": me.get("id", ""), "ready": {me.get("id", "")}}
        await self.auto_seat(campaign_id)
        if not accounts.ON or len(self.players_here()) <= 1:          # the home wifi starts as before; one screen of players: nobody to wait for
            return await self.gather_go()
        await self.gather_news()

    async def auto_seat(self, campaign_id: str) -> None:
        """Online, a player's screen with nothing ticked gets that player's own characters of this table (those of the campaign's last
        session when it has some), so nobody has to tick before a campaign goes on."""
        if not accounts.ON:
            return
        rules = adventure_system((self.gathering or {}).get("adventure", "")) if (self.gathering or {}).get("adventure") else getattr(self, "systeme", "dnd5")
        sheets = [s for s in SHEETS.sheets(self.char_dir) if system_of(s) == rules]
        last = (self.campaigns.load(campaign_id) or {}).get("seances") or [] if campaign_id else []
        party = set(((last[-1] if last else {}).get("etat_fin") or {}).get("joueurs") or []) if last and isinstance(last[-1].get("etat_fin"), dict) else set()
        taken = {n for w, d in self.players_here() for n in d.get("seat", [])}
        asker = next((d for w, d in self.players_here() if d.get("id") == (self.gathering or {}).get("by")), None)
        order = sorted(self.players_here(), key=lambda wd: wd[1] is not asker)          # the one who asked first: his characters on his own screen
        served = {d.get("account") for w, d in self.players_here() if d.get("seat")}          # an account already seated somewhere
        for w, d in order:
            if d.get("seat") or not d.get("account") or d.get("account") in served:
                continue          # one screen per account: a second tab or device of the same player only watches (Alex, 13 Dec 2026, stuck on « Ready? »)
            served.add(d["account"])
            held = {h["nom"] for h in self.held_elsewhere({s.get("nom") for s in sheets})}          # playing at another table (DND-e38)
            own = [s["nom"] for s in sheets if s.get("compte") == d["account"] and s.get("nom") and s["nom"] not in taken and s["nom"] not in held]
            mine = [n for n in own if n in party] or own
            if mine:
                d["seat"] = mine[:3]
                taken |= set(d["seat"])
                try:
                    await w.send_json({"type": "seat", "given": d["seat"]})
                except Exception:
                    self.clients.discard(w)
        await self.presence()

    async def gather_news(self) -> None:
        """Who is ready, to every screen; everybody who plays ready: the game starts."""
        g = self.gathering
        if not g:
            return
        roster = [{"id": d.get("id", ""), "noms": d.get("seat", []), "pret": d.get("id", "") in g["ready"]} for w, d in self.players_here()]
        playing = [r for r in roster if r["noms"]]
        if playing and all(r["pret"] for r in playing):
            return await self.gather_go()
        name = g["campaign_name"] or ((self.campaigns.load(g["campaign"]) or {}).get("nom", "") if g["campaign"] else "")
        await self.send({"type": "gather", "adventure": g["adventure"], "campaign": g["campaign"], "campaign_name": name, "by": g["by"], "roster": roster}, log=False)

    async def gather_go(self) -> None:
        g, self.gathering = self.gathering, None
        if not g:
            return
        await self.send({"type": "gather", "done": True}, log=False)
        await self.start(g["adventure"], g["campaign"], g["campaign_name"])

    async def gather_cancel(self) -> None:
        if self.gathering:
            self.gathering = None
            await self.send({"type": "gather", "cancel": True}, log=False)

    def party(self) -> list[dict]:
        """The characters of the game: those ticked on the screens when the game starts, so that a player who is not there tonight
        does not play (all the sheets if nobody ticked anything)."""
        rules = getattr(self, "systeme", "dnd5")          # a sheet of other rules never enters the game (Pathfinder next to D&D)
        sheets = [s for s in SHEETS.sheets(self.char_dir) if system_of(s) == rules]
        for s in sheets:          # the GM reads the attack bonus with the Fighting Style counted (DND-pu6)
            styles.settle(s, weapon_of)
        if self.cast is None:
            self.cast = {n for w, d in self.devices.items() if w in self.clients for n in d.get("seat", [])}
        if self.cast:
            return [s for s in sheets if s.get("nom") in self.cast]
        return sheets

    def system_prompt(self, adventure_id: str) -> str:
        base = content.gm_rules((ROOT / "prompts" / "gm_system.md").read_text(encoding="utf-8"), self.free)
        base = combat.prompt(base, {k: self.code(k) for k in combat.SLICES})          # the instructions of the slices the code holds (DND-8dp)
        if self.pf2:          # Pathfinder: the D&D prompt with its own sections laid over (server/pf2/prompt.py)
            base = pf2_prompt.merge(base, (ROOT / "prompts" / "gm_system_pf2.md").read_text(encoding="utf-8"))
        elif self.own:          # a light system of the family's: its own sections laid over the same way
            base = pf2_prompt.merge(base, self.own.prompt()) if pf2_prompt else base + "\n\n" + self.own.prompt()
        parts = [base]
        own = models.prompt(self.config().get("model", "opus"))          # what this model tends to get wrong at a spoken table (prompts/models/)
        if own:
            parts.append(own)
        adv = adventure_path(adventure_id, self.lang)
        named = ""          # the adventure's and the campaign's texts: the places they name come first in the GM's index of maps (DND-d3p)
        if adv.exists():
            named = adv.read_text(encoding="utf-8")
            parts.append("# AVENTURE (secret du MJ, ne jamais lire tel quel aux joueurs)\n\n" + named)
            if self.lang != "fr" and adventure_path(adventure_id) != adv:          # the map names are the French text's
                named += "\n" + adventure_path(adventure_id).read_text(encoding="utf-8") if adventure_path(adventure_id).exists() else ""
        if self.campaign:
            parts.append(self.campaigns.prompt_section(self.campaign))
            named += "\n" + parts[-1]
        srd = DATA / "srd" / "monsters.md"
        if srd.exists() and not self.pf2 and not self.own:
            parts.append(srd.read_text(encoding="utf-8"))
        if self.bestiary.all and not self.own:          # a light system has no creatures with numbers
            parts.append(self.bestiary.prompt_section())
        if self.items.all and not self.pf2 and not self.own:
            parts.append(self.items.prompt_section())
        audio = json.loads((DATA / "audio_cues.json").read_text(encoding="utf-8"))
        parts.append("# REPÈRES AUDIO DISPONIBLES\n\n" + "\n".join(
            f"- {kind} : {', '.join(sorted(audio[kind]))}" for kind in ("ambience", "music", "sfx")))
        casting = tts.casting_section(self.lang, self.voice_choices())
        if casting:
            parts.append(casting)
        chars = self.party()
        parts.append(self.B.prompt_section(chars))
        if not self.pf2 and not self.own:          # the D&D treasure budget; Pathfinder's comes with its own (GM Core table 10-9)
            parts.append(treasure.prompt_section(chars))
        if self.own and hasattr(self.R, "prompt_section"):          # its characters as that game sees them
            parts.append(self.R.prompt_section(chars))
        parts.append(self.board.prompt_section(named))
        if self.world.data:
            parts.append(self.world.prompt_section())
        if self.meta_on:
            parts.append(self.meta.prompt_section())
        if self.meta_on or self.world.data:          # what every table of this world has made true (Alex, 14 Dec 2026)
            parts.append(self.chronicle.section(WORLDS.name(self.world_id)))
        if self.bastions:
            parts.append(bastion.prompt_section(self.bastions, chars, self.day(), self.char_dir.parent / "bastions"))
        if self.lights.enabled:
            parts.append(self.lights.prompt_section())
        if self.lang != "fr":                 # a table that plays in another language: the GM speaks it, what the screens read stays as written
            extra = ROOT / "prompts" / f"language_{self.lang}.md"
            if extra.exists():
                parts.append(extra.read_text(encoding="utf-8"))
            names = DATA / f"places_{self.lang}.json"
            if names.exists():                # an English voice never says a French place name: the GM says these, the code keeps its own
                parts.append("Place names to say (the French name on the left stays the one you write in tags and JSON):\n"
                             + "\n".join(f"- {fr} = {en}" for fr, en in json.loads(names.read_text(encoding="utf-8"))["names"].items()))
        units = str(self.config().get("units") or ("feet" if self.lang == "en" else "metres")).casefold()
        if units.startswith(("feet", "ft", "pied", "imperial")):          # the board counts in metres: the GM says feet out loud
            parts.append("# DISTANCES\n\nDis toutes les distances aux joueurs en pieds, comme les règles en anglais : 1,5 m = 5 pieds (une case), "
                         "9 m = 30 pieds, 18 m = 60 pieds, 36 m = 120 pieds. Les notes de la carte et les fiches comptent en mètres : convertis en parlant, "
                         "jamais dans les balises ni le JSON.")
        else:
            parts.append("# DISTANCES\n\nDis les distances en mètres (une case = 1,5 m), comme les notes de la carte.")
        life = WEB / "lifestyles.json"
        if life.exists() and not self.own:                     # what each way of living means at the table (the players read the same cards on their sheet)
            d = json.loads(life.read_text(encoding="utf-8"))
            parts.append("# TRAINS DE VIE\n\nChaque fiche indique le `train_de_vie` choisi par le joueur. " + d["regle"] + " Fais-le sentir en ville : où le personnage dort, "
                         "qui le reçoit, ce qu'on lui confie, ce qui peut lui arriver la nuit. Au plus un avantage ou un désavantage ponctuel à un test social quand l'apparence compte. "
                         "Quand le groupe passe des jours en ville (un repos long en ville compte pour un jour), retire le prix de la bourse avec `argent` et dis-le en une phrase ; "
                         "si la bourse ne suffit pas, le personnage descend d'un cran et tu le lui dis. Un train de vie non précisé vaut Modeste.\n\n"
                         + "\n".join(f"- {t['nom']} ({t['prix']}) : {t['mj']}" for t in d["trains"]))
        parts.append("# PERSONNAGES DES JOUEURS\n\n" + (
            json.dumps([{k: v for k, v in c.items() if k != "bastion"} for c in chars], ensure_ascii=False, indent=1) if chars else "Aucune fiche saisie : demande aux joueurs de se présenter."))
        return "\n\n".join(parts)

    async def start(self, adventure_id: str, campaign_id: str = "", campaign_name: str = "") -> None:
        held = self.held_elsewhere({n for w, d in self.devices.items() if w in self.clients for n in d.get("seat", [])})
        if held:          # a character in a game at another table does not enter this one (one game at a time, DND-e38)
            await self.refuse_held(held)
        if accounts.ON and not any(d.get("seat") for w, d in self.devices.items() if w in self.clients):
            # online nobody ticked who plays: never every sheet of the table (Alex, 13 Dec 2026: « il a ajouté tous les personnages possibles, Golgoth inclus »)
            await self.send({"type": "error", "key": "server.nobody_seated", "text": "Personne n'est coché : sur chaque écran, cochez d'abord qui y joue, puis lancez la partie."}, log=False)
            return
        self.cast = None
        if self.brain:
            await self.brain.stop()
        cfg = self.config()
        self.campaign = self.campaigns.create(campaign_name, adventure_id, adventure_system(adventure_id)) if campaign_name.strip() else self.campaigns.load(campaign_id)
        if self.campaign:
            wanted, adventure_id = adventure_id, self.campaign.get("aventure") or adventure_id
            if wanted and wanted != adventure_id and adventure_id in follows(wanted):          # the next chapter: the campaign goes on with it, journal and all
                self.campaign["aventure"] = adventure_id = wanted
                self.campaigns.save(self.campaign)
            if self.campaign.get("en_cours"):          # the last session stopped without being closed: write its journal entry first
                await self.send({"type": "closing", "key": "server.journal_unclosed", "text": "La dernière séance n'avait pas été clôturée : le maître du jeu écrit son journal."}, log=False)
                await self.campaigns.close(self.campaign, model=cfg.get("archivist", "sonnet"))
        self.systeme = adventure_system(adventure_id)
        if self.pf2:          # Pathfinder's creatures; no D&D magic items in its prompt
            self.bestiary = pf2_bestiary.Bestiary(DATA / "pf2" / "creatures.json", self.lang)
        elif not isinstance(self.bestiary, Bestiary):          # back to D&D after a Pathfinder game
            self.bestiary = Bestiary(*content.books(DATA / "monstres.json", DATA / "monstres_mm.json", free=self.free))
        self.world.open(adventure_id, (self.campaign or {}).get("monde"))
        self.use_world()          # the instance its master picked, read again: it may have changed since the last game
        self.meta_on = self.meta.applies(adventure_id)
        if self.meta_on:
            self.meta.load()
        self.code_on = combat.flags(self.code_file)          # what the code holds in this game (DND-8dp): read once, the prompt says the same
        self.inits = {}
        engine, exact = self.engine_for(cfg)
        self.brain = Brain(self.system_prompt(adventure_id), model=cfg.get("model", "opus"), engine=engine if exact else cfg.get("engine"))
        self.brain.exact = exact
        self.brain.on_call = self.journal_call
        self.cost_seen = 0.0
        if cfg.get("effort"):
            self.brain.extra = ["--effort", cfg["effort"]]
        # a test table keeps its journals to itself (DND_JOURNALS): runtime/sessions is the family's, copied online by tools/cloud_sync.py
        journals = self.folder / "journaux" if self.folder else Path(os.environ["DND_JOURNALS"]) if os.environ.get("DND_JOURNALS") else RUNTIME / "sessions"
        journals.mkdir(parents=True, exist_ok=True)
        self.log_file = journals / f"{dt.datetime.now():%Y%m%d-%H%M%S}.jsonl"
        self.history = []
        self.sheets_due, self.sheets_given, self.notes_due = [], set(), []
        self.answered = {}          # (character, roll) -> the first answer to a request, so a second throw of it does not count
        self._conc, self.rule_notes = None, []          # the spells of tonight's sheets, and nothing decided yet
        self.foes = {}                       # the enemies' hit points: the GM's own ledger, never sent to a screen
        self.given = treasure.fresh()        # the treasure this chapter has handed out so far, against its budget
        self.foe_sheets, self.balance_told = {}, None          # which sheet each creature on the map has; the fight and party last weighed
        self.spots, self.walkers = {}, set()
        self.voice_cast = {}
        locks = self.state.get("des_bloques") or []          # the master's dice locks outlive a game: set for a child who taps, they stay
        self.state = {"started": True, "scene": "", "combat": None, "hp": {}, "adventure": adventure_id, "carte": None,
                      "campagne": {"id": self.campaign["id"], "nom": self.campaign["nom"], "seance": len(self.campaign["seances"]) + 1} if self.campaign else None,
                      "monde": self.world_view(), "jour": (self.campaign or {}).get("jour") or 0,
                      **({"des_bloques": locks} if locks else {}), **({} if DICE_GATE else {"des_libres": True})}
        if self.pf2:          # the rules the screens follow, and each character's first Hero Point of the session (Player Core p. 413)
            names = [s.get("nom") for s in self.party() if s.get("nom")]
            self.state.update(systeme="pf2", pf2={"pj": names, "heroisme": {n: 1 for n in names}})
        elif self.own and hasattr(self.R, "start"):          # a light system's own keeping (tokens, gags...), shown on the screens
            self.state.update(self.R.start(self.party()))
        if self.open_world():          # each character comes from where it was in the world, on its own day (DND-e38)
            self.migrate_positions()
            self.rule_notes += self.join_world([s.get("nom") for s in self.party() if s.get("nom")], start=True)
            self.state["monde"], self.state["jour"] = self.world_view(), self.day_exact()
        self.lock()
        if self.campaign:
            self.campaigns.begin(self.campaign, self.log_file)
        await asyncio.to_thread(backup.snapshot, self.char_dir, "debut", SHEETS.root if SHEETS.on() else None)          # the sheets and the campaigns as they are when the game starts
        self.board.reset(self.party())
        last = (self.campaign["seances"][-1].get("etat_fin") or {}) if self.campaign and self.campaign.get("seances") else {}
        if self.code("etat"):          # the code holds the hit points and the slots from the first word (DND-8dp)
            self.code_start(last if self.campaign and self.campaign.get("seances") else {})
        self.board.dead = {token_key(n): n for n in last.get("morts") or []}
        self.first_place = last.get("lieu") if isinstance(last.get("lieu"), str) else None          # its sheet goes with the opening message (DND-d3p)
        await self.send({"type": "state", "state": self.state})
        await asyncio.gather(self.brain.start(), self.lights.snapshot(),
                             *([] if os.environ.get("DND_TTS") == "off" else [tts.warm_up()]))
        if self.campaign and self.campaign["seances"]:
            await self.play(f"(Début de la séance {len(self.campaign['seances']) + 1} de la campagne. Ouvre par un « Précédemment » de trois ou quatre phrases "
                            "tiré du journal, puis reprends exactement là où le groupe s'était arrêté : place la carte et les pions de ce lieu." + self.roll_call() + ")", who=None)
        else:
            await self.play("(Début de séance. Ouvre l'aventure : plante le décor de la première scène. Les personnages commencent reposés, comme après un repos long : "
                            "points de vie au maximum, tous les emplacements de sorts et toutes les capacités disponibles, quoi qu'il se soit passé dans une partie précédente.)", who=None)

    sound_turn: dict = {}           # the table message during which the GM last chose each sound bed (see leave_sounds)
    turn_no = 0                     # table messages so far: a roll asked for and never answered does not wait for ever

    @staticmethod
    def too_long(spoken: list[str], new_scene: bool = False) -> str:
        """A reply that ran long (Alex, 3 Dec 2026: "le MJ est parfois trop descriptif et ça lasse"; tonight one reply in ten passed 90
        words): the GM hears it with the next message. One to five lines, sixty words at most; a new place may take six lines and ninety words."""
        lines, words = len(spoken), sum(len(str(t).split()) for t in spoken)
        top_lines, top_words = (6, 90) if new_scene else (5, 60)          # 60 words (Alex, 11 Dec 2026: Sonnet's replies ran 40 % longer than Opus's)
        if lines <= top_lines and words <= top_words:
            return ""
        return (f"pour toi seul : ta dernière réponse faisait {lines} lignes et {words} mots, c'est trop long à écouter. Reviens à une à cinq "
                "lignes courtes, soixante mots au plus : l'essentiel, puis la question aux joueurs. Pas de récapitulatif, pas de décor déjà décrit.")

    @staticmethod
    def roll_name(jet) -> str:
        """A roll's name without what varies between two throws of it: its DC, advantage, the target."""
        name = re.sub(r"\(.*?\)", " ", str(jet or ""))
        name = re.split(r",| contre | against | sur | on ", name)[0]
        return token_key(name)

    def repeat_roll(self, who: str | None, roll: dict | None) -> dict | None:
        """A roll that answers a request already answered (or an initiative when the fight already has it): the first one counts
        (Alex, 3 Dec 2026: "plein de soucis de dés qu'on joue plein de fois"). Returns what to tell the table, else None."""
        if not (who and isinstance(roll, dict) and roll.get("jet")):
            return None
        key, name = (token_key(who), self.roll_name(roll["jet"])), self.roll_name(roll["jet"])
        if re.search(r"attaque|attack|degat|damage|\bsort\b|spell", name):          # several attacks in a turn, their damage: each one counts
            return None
        if not hasattr(self, "answered"):
            self.answered = {}
        fight = self.state.get("combat") if isinstance(self.state.get("combat"), dict) else {}
        if "initiative" in name and key[0] in getattr(self, "inits", {}):          # rolled for this fight already (DND-8dp)
            return {"who": who, "jet": roll["jet"], "total": self.inits[key[0]][1]}
        if "initiative" in name:
            mine = next((e for e in fight.get("initiative") or [] if isinstance(e, dict) and token_key(e.get("nom") or "") == key[0]), None)
            if mine:
                return {"who": who, "jet": roll["jet"], "total": mine.get("init", "?")}
        asked = [a for a in self.state.get("jets") or [] if token_key(a.get("qui") or "") == key[0] and self.roll_name(a.get("jet")) and self.roll_name(a.get("jet")) in name]
        fresh = [a for a in asked if int(a.get("t") or 0) > self.answered.get(key, {}).get("t", -1)]          # asked since the last answer
        if key in self.answered and not fresh and self.turn_no - self.answered[key]["t"] <= 8:
            return {"who": who, "jet": roll["jet"], "total": self.answered[key]["total"]}
        if asked:          # it answers a request: noted at once, before the GM has even heard it
            self.answered[key] = {"total": roll.get("total"), "t": self.turn_no}
        return None

    ATTACK_WORDS = re.compile(r"attaqu|attack|\btir|\bfrapp|\bcogn|\bvise|\btape|\bcoup|\blance|\bcharge|\bshoot|\bhit\b|\bstrike|\bfire\b|\bcast|"
                              r"\bsort\b|\bpoignard|\bepee|\bhache|\barc\b|mousquet|arbalet|\bmarteau|\bmasse|\blance|\bdague|\bfleche|\bcarreau|\bmord|\bgriff")

    def take_ask(self, raw: dict) -> bool:
        """A roll the GM asks for: put on the screens unless it is not needed (the table asks it already, the answer came in while the
        GM was asking, the initiative is already in the fight). Returns whether it was put."""
        if not hasattr(self, "answered"):
            self.answered = {}
        ask = {k: str(v)[:80] for k, v in raw.items() if k in ("qui", "jet", "de", "avantage", "cible") and v}
        if self.held_for_choice(ask.get("qui")):          # he is choosing between two readings: no roll for him until he has (DND-8dp)
            return False
        ask["t"] = self.turn_no             # several rolls may be asked of one character at once (weapon damage, then the die of a curse)
        if hasattr(self.R, "shape_ask"):          # a light system counts the dice itself, never the GM (server/prive/)
            ask, notes = self.R.shape_ask(self.state, ask, raw, self.party())
            self.rule_notes += notes
            if ask is None:
                return False
        if self.R.asked_by_table(self.state, ask):          # the table already asks it, with its DC: not twice
            return False
        # asked again (the same roll, or the same kind of dice asked of that character in an earlier reply: « Relance avec avantage »):
        # it replaces the one waiting, never a second set of dice behind it (Alex, 14 Dec 2026: three musket shots for one).
        # Two rolls asked in one reply (weapon damage, then the die of a curse) both stay.
        same = lambda a: not a.get("regle") and token_key(a.get("qui") or "") == token_key(ask.get("qui") or "") and (
            a.get("jet") == ask.get("jet") or (self.dice_kind(a.get("de")) == self.dice_kind(ask.get("de")) and int(a.get("t") or 0) < ask["t"]))
        key = (token_key(ask.get("qui") or ""), self.roll_name(ask.get("jet")))
        if key in self.answered and self.answered[key]["t"] >= self.turn_no:          # the answer came in while the GM was asking it:
            return False          # no second request on the screen (Alex, 14 Dec 2026: « Numégonov a encore eu 2 dés d'initiative »)
        fight = self.state.get("combat") if isinstance(self.state.get("combat"), dict) else {}
        if "initiative" in key[1] and any(isinstance(e, dict) and token_key(e.get("nom") or "") == key[0] for e in fight.get("initiative") or []):
            return False          # that character's initiative is already in the fight
        if "initiative" in key[1] and key[0] in getattr(self, "inits", {}):          # rolled for this fight already, the fight not open yet: valid until it ends (live bench, 16 Dec: three rolls for Golgoth)
            self.rule_notes.append(f"{ask.get('qui')} a déjà lancé son initiative pour ce combat ({self.inits[key[0]][1]}) : la table ne la redemande pas.")
            return False
        if fight.get("tour") and token_key(fight["tour"]) == key[0] and re.search(r"attaque|attack", key[1]):
            when, said = getattr(self, "last_said", {}).get(key[0], (-1, ""))
            if when != self.turn_no or not self.ATTACK_WORDS.search(rules.fold(said)):          # on its own turn the player chooses its action
                self.rule_notes.append(f"Tu as demandé un jet d'attaque à {ask.get('qui')} avant qu'il dise ce qu'il fait : la table ne l'a pas mis sur son écran. "
                                       "Demande-lui ce qu'il fait, sans proposer de dés ; le jet viendra quand il aura choisi.")
                return False          # (Alex, 14 Dec 2026: « Le MJ vient de décider que NuméGona va tirer… il n'a même pas le choix de son action »)
        if key in self.answered and self.turn_no > self.answered[key]["t"]:          # asked again after the GM heard the answer: a new roll
            del self.answered[key]
        self.state["jets"] = ([a for a in self.state.get("jets") or [] if not same(a)] + [ask])[-8:]
        dc = hors_combat.dc_of(raw) if self.code("jets") and self.dice_kind(ask.get("de")) == "d20" else None
        if dc:          # the DC of a check or a save: kept by the table for its verdict, never shown on a screen (DND-p8x slice « jets »)
            self.dcs = {k: v for k, v in getattr(self, "dcs", {}).items() if k != key and self.turn_no - v["t"] < 6}
            self.dcs[key] = {"dd": dc, "t": self.turn_no, "jet": ask.get("jet", ""), "qui": ask.get("qui", "")}
        return True

    @staticmethod
    def dice_kind(de) -> str:
        """A d20 roll (with or without advantage) or other dice (damage, a die of a curse): a throw answers only a request of its kind."""
        return "d20" if re.fullmatch(r"[12]?d20", re.sub(r"\s", "", str(de or "d20")).casefold()) else "dice"

    def settle(self, who: str | None, roll: dict | None) -> bool:
        """A table message came in: which of the rolls asked for it answers. A roll answers the request it names (else the oldest one
        of its kind of dice asked of that character: a d20 never answers a request for damage). Plain words answer nothing: the
        player may speak while the dice wait (« nooon, je veux faire Marque du chasseur »), the request stays until a throw, a new
        request or its age takes it away (Alex, 14 Dec 2026). The name is compared loosely, and the roll's own "qui" counts too.
        Requests three messages old are dropped, and so is an initiative once the fight has a turn."""
        jets = self.state.get("jets") or []
        if not jets:
            return False
        names = {str(n).casefold().strip() for n in (who, (roll or {}).get("qui")) if n}
        mine = [a for a in jets if str(a.get("qui", "")).casefold().strip() in names]
        if roll and roll.get("de"):
            mine = [a for a in mine if self.dice_kind(a.get("de")) == self.dice_kind(roll.get("de"))]
        gone = []
        if roll and mine:
            label = str(roll.get("jet", "")).casefold()
            gone = [next((a for a in mine if str(a.get("jet", "")).casefold() and str(a.get("jet", "")).casefold() in label), mine[0])]
        fight = self.state.get("combat") if isinstance(self.state.get("combat"), dict) else {}
        in_fight = lambda a: any(isinstance(e, dict) and token_key(e.get("nom") or "") == token_key(a.get("qui") or "") for e in fight.get("initiative") or [])
        stale = [a for a in jets if self.turn_no - int(a.get("t") or 0) >= 3 or (fight.get("tour") and "initiative" in str(a.get("jet", "")).casefold() and in_fight(a))]
        keep = [a for a in jets if not any(a is g for g in gone) and not any(a is x for x in stale)]
        if len(keep) == len(jets):
            return False
        self.state["jets"] = keep
        return True

    # ---- Who may roll what, now (DND-efo, docs/etude_des.html; Alex, 14 Dec 2026: « Oui, les choix recommandés »). The server is the
    # only judge: a roll the table does not expect is refused before the GM hears it, on that player's screen only. Open: a roll the GM
    # or the table's own rules asked of that character (a "jets" entry); on its own turn in a fight, its attacks (Extra Attack and a
    # bonus-action attack read on the sheet) and one damage roll after each of them that the GM declares a hit with [TOUCHE] (DND-pbq;
    # Alex, 15 Dec 2026: « pas le code finalement, pour que le MJ puisse arbitrer, mais le [TOUCHE], oui, comme ça pas de dés
    # inutiles »: no AC compared by the code); a Hit Die outside a fight; a superiority die in a fight. A master's or GM's lock
    # ("des_bloques") closes everything but what is asked.
    BONUS_ATTACK = re.compile(r"arts martiaux|martial arts|deluge de coups|flurry of blows|maitre d'armes d'hast|polearm master|expert en arbalete|crossbow expert|"
                              r"combat a deux armes|two.weapon fighting")
    SURGE_WORDS = re.compile(r"\bfougue\b|\baction surge\b")
    RECKLESS_WORDS = re.compile(r"attaque temeraire|reckless attack")
    RAGE_WORDS = re.compile(r"\ben(tre|trer)? en rage\b|\bentre dans une rage\b|\b(j'utilise|je prends|je declenche|j'active) (ma |la )?rage\b|\bje rage\b|"
                            r"\bi (rage|enter (a |my )?rage|use (my )?rage)\b|\bentering (a )?rage\b|\brage !|^rage\b")

    @classmethod
    def roll_sort(cls, roll: dict) -> str:
        """What a roll is, from its name and dice: attack, spell (a spell attack), damage, check (any other d20: test, save), initiative,
        death (a death save), hitdie, maneuver (a superiority die) or dice (other dice nobody named)."""
        label, d20 = rules.fold(roll.get("jet")), cls.dice_kind(roll.get("de")) == "d20"
        if re.search(r"man(oe|œ)uvre|maneuver|superiorit", label):
            return "maneuver"
        if re.search(r"\bde de vie\b|hit di(e|ce)", label):
            return "hitdie"
        if not d20:
            return "damage" if re.search(r"degat|damage", label) else "dice"
        if re.search(r"contre la mort|death sav", label):
            return "death"
        if "initiative" in label:
            return "initiative"
        if re.match(r"(je lance|i cast) ", label):
            return "spell"
        if re.search(r"attaqu|attack", label) and not re.search(r"sauvegarde|saving|\bsave\b", label):
            return "attack"
        return "check"

    def sheet_of(self, name: str) -> dict:
        key = token_key(name or "")
        if getattr(self, "_sheets_seen", None) is None or self.turn_no != self._sheets_seen[0]:
            try:
                self._sheets_seen = (self.turn_no, self.party())
            except (OSError, ValueError):
                self._sheets_seen = (self.turn_no, [])
        return next((s for s in self._sheets_seen[1] if token_key(s.get("nom") or "") == key), {})

    @staticmethod
    def features_text(sheet: dict) -> str:
        return rules.fold(" ; ".join(str(f.get("nom") or "") for f in sheet.get("capacites_liste") or [] if isinstance(f, dict)) + " ; " + str(sheet.get("capacites") or ""))

    @staticmethod
    def feature_numbers(sheet: dict) -> dict:
        """What the sheet's class and subclass features say of its attacks and Critical Hits, read in web/class_mechanics.json (DND-gxd):
        {"attaques": weapon attacks of the Attack action, "bonus": attacks one bonus action adds (Flurry of Blows: 2, 3 with Heightened
        Focus; War Priest, Psychic Blades, Battle Magic...), "critique": lowest d20 that is a Critical Hit}."""
        mech = class_mechanics()
        names = {rules.fold(str(f.get("nom") or "")).strip() for f in sheet.get("capacites_liste") or [] if isinstance(f, dict)}
        for line in str(sheet.get("capacites") or "").splitlines():
            m = re.match(r"^(.+?) niveau \d+ : (.+)$", line.strip())
            if m:
                names |= {rules.fold(x).strip() for x in m.group(2).split(", ")}
            else:
                head = re.match(r"^(.+?) \(([^()]+)\) : ", line.strip())
                if head:
                    names.add(rules.fold(head.group(1)).strip())
        base = lambda x: re.sub(r" \(.*\)$", "", x)
        own = [((mech.get("classes") or {}).get(sheet.get("classe") or "") or {}).get("effets") or [],
               ((mech.get("sous_classes") or {}).get(sheet.get("sous_classe") or "") or {}).get("effets") or []]
        out = {"attaques": 1, "bonus": 0, "critique": 20}
        for e in (x for group in own for x in group):
            if rules.fold(e["capacite"]) in names or rules.fold(base(e["capacite"])) in {base(n) for n in names}:
                out["attaques"] = max(out["attaques"], int(e.get("attaques") or 1))
                out["bonus"] = max(out["bonus"], int(e.get("attaques_bonus") or 0))
                out["critique"] = min(out["critique"], int(e.get("critique") or 20))
        return out

    def attacks_allowed(self, name: str) -> int:
        """Weapon attacks a character may make on its turn: those of its Attack action (Extra Attack and its bigger sisters), plus those
        of its bonus action when the sheet gives one (Martial Arts and Flurry of Blows, Polearm Master, Crossbow Expert, two Light weapons,
        War Priest, Psychic Blades...): the class and subclass features from web/class_mechanics.json, the feats from their words."""
        sheet = self.sheet_of(name)
        text = self.features_text(sheet)
        n = 4 if "trois attaques supplementaires" in text else 3 if "deux attaques supplementaires" in text or "lame devorante" in text else 2 if re.search(r"attaque supplementaire|extra attack|lame assoiffee", text) else 1
        light = [a for a in sheet.get("attaques") or [] if isinstance(a, dict) and "legere" in rules.fold((weapon_of(a.get("nom")) or {}).get("proprietes"))]
        mine = self.feature_numbers(sheet)
        return max(n, mine["attaques"]) + max(mine["bonus"], 1 if self.BONUS_ATTACK.search(text) or len(light) >= 2 else 0)

    def coups_of(self, name: str) -> dict:
        """The tally of the turn going on (state["coups"], read by the screens too): attacks made, attacks allowed, damage rolls open
        (degats; critique: how many of them are critical hits), attacks the GM has not judged yet (attente)."""
        fight = self.state.get("combat") if isinstance(self.state.get("combat"), dict) else {}
        key = f"{fight.get('round') or 1}|{token_key(fight.get('tour') or '')}"
        c = self.state.get("coups")
        if not isinstance(c, dict) or c.get("tour") != key or token_key(c.get("qui") or "") != token_key(name or ""):
            c = {"qui": name, "tour": key, "attaques": 0, "max": self.attacks_allowed(name), "degats": 0, "critique": 0, "attente": []}
            self.state["coups"] = c
        return c

    def sync_coups(self) -> None:
        """After the GM's state: the tally follows the turn (a new one starts at zero), and goes with the fight."""
        fight = self.state.get("combat") if isinstance(self.state.get("combat"), dict) else None
        if fight and fight.get("tour"):
            self.coups_of(str(fight["tour"]))
        else:
            self.state.pop("coups", None)

    def locked(self, name: str) -> bool:
        held = [token_key(str(n)) for n in self.state.get("des_bloques") or []]
        return "*" in held or token_key(name or "") in held

    def roll_gate(self, who: str | None, roll: dict | None) -> dict | None:
        """A roll that came in: None when the table expects it (and it is counted), else why not ({key, params, text}) — it is then
        refused before the GM hears it. Called before the GM's lock: two throws arriving together are judged one after the other."""
        if not isinstance(roll, dict) or not roll or not DICE_GATE:
            return None
        name = str(roll.get("qui") or who or "")
        sort, kind = self.roll_sort(roll), self.dice_kind(roll.get("de"))
        fight = self.state.get("combat") if isinstance(self.state.get("combat"), dict) else None
        own = bool(fight and fight.get("tour") and token_key(fight["tour"]) == token_key(name) and token_key(fight.get("fini") or "") != token_key(name))
        jets = self.state.get("jets") or []
        self.gate_taken = [a for a in getattr(self, "gate_taken", []) if any(a is j for j in jets)]
        names = {token_key(n) for n in (who, roll.get("qui")) if n}
        asks = [a for a in jets if token_key(a.get("qui") or "") in names and not any(a is x for x in self.gate_taken) and self.dice_kind(a.get("de")) == kind]
        label = rules.fold(roll.get("jet"))
        try:
            nat = int(roll.get("resultat"))
        except (TypeError, ValueError):
            nat = 0
        if asks:          # asked by the GM or by the table's rules: it counts, and that request is answered (a second throw finds it taken)
            ask = next((a for a in asks if rules.fold(a.get("jet")) and rules.fold(a.get("jet")) in label), asks[0])
            self.gate_taken.append(ask)
            if ask.get("cible") and not roll.get("cible"):          # the GM named the target of the attack he asked (DND-8dp)
                roll["cible"] = ask["cible"]
            if own and sort in ("attack", "spell", "damage"):
                self.count_roll(name, sort, nat, roll, asked=True)
            return None
        if self.locked(name):
            return {"key": "server.dice_locked", "params": {"who": name}, "text": f"{name} : dés bloqués par le maître de table. Dis au MJ ce que tu veux faire."}
        if fight and fight.get("tour"):
            if sort == "maneuver":
                return None
            if not own:
                return {"key": "server.dice_not_turn", "params": {"who": name},
                        "text": f"Ce n'est pas le tour de {name} : ce jet ne compte pas. Pour une réaction, dis-la au MJ : il te demandera le jet."}
            if self.pf2 and sort in ("attack", "spell", "damage", "check"):          # Pathfinder: three actions, several Strikes; the GM keeps the count
                return None
            c = self.coups_of(name)
            if sort == "spell":
                self.count_roll(name, sort, nat, roll)
                return None
            if sort == "attack":
                if c["attaques"] >= c["max"]:
                    return {"key": "server.dice_attacks_done", "params": {"who": name, "n": c["max"]},
                            "text": f"{name} a déjà fait ses attaques de ce tour ({c['max']}) : ce jet ne compte pas."}
                self.count_roll(name, sort, nat, roll)
                return None
            if sort == "damage":
                if c["degats"] <= 0:
                    if c.get("attente"):
                        return {"key": "server.dice_wait_gm", "params": {"who": name},
                                "text": f"Dégâts de {name} : en attente du MJ, qui dit d'abord si l'attaque touche."}
                    return {"key": "server.dice_no_damage", "params": {"who": name},
                            "text": f"Pas de dégâts à lancer pour {name} : ils se lancent juste après son attaque, une fois par attaque touchée."}
                self.count_roll(name, sort, nat, roll)
                return None
        elif sort == "hitdie":
            sheet = self.sheet_of(name) if self.code("repos") else {}
            if sheet and (self.state.get("des_de_vie") or {}).get(sheet.get("nom"), {}).get("reste", 1) <= 0:          # none left (DND-p8x)
                return {"key": "server.no_hit_dice", "params": {"who": name}, "text": f"{name} n'a plus de dé de vie : ils reviennent au repos long."}
            return None
        return {"key": "server.dice_not_asked", "params": {"who": name},
                "text": f"Le MJ n'a pas demandé ce jet à {name} : dis-lui ce que tu tentes, il te demandera le jet."}

    def count_roll(self, name: str, sort: str, nat: int, roll: dict | None = None, asked: bool = False) -> None:
        """A roll of the turn going on, counted: an attack (or a spell attack) waits for the GM's verdict ([TOUCHE], take_hit), which
        opens its damage roll on a hit; a damage roll closes one. A damage roll the GM asked himself is his verdict too."""
        c = self.coups_of(name)
        c.setdefault("attente", [])
        if sort == "attack":
            c["attaques"] += 1
        if sort in ("attack", "spell") and self.code("touche") and self.judge(name, sort, nat, roll):
            return          # judged by the table (DND-8dp slice « touche »): its damage is open on a hit, the GM was told
        if sort in ("attack", "spell"):
            c["attente"] = (c["attente"] + [{"jet": str((roll or {}).get("jet") or "")[:60], "total": (roll or {}).get("total"), "nat": nat, "t": self.turn_no,
                                             **({"cible": combat.target_of((roll or {}).get("jet"))} if combat.target_of((roll or {}).get("jet")) else {})}])[-6:]
            crit = self.feature_numbers(self.sheet_of(name))["critique"] if sort == "attack" else 20          # Improved Critical: 19 (DND-gxd)
            if nat == 1 or nat >= crit:          # a hint only: the GM declares it (a 20 is a critical hit, a 1 a miss)
                self.rule_notes.append(f"{name} fait un {nat} naturel à son attaque : " + (
                    f"coup critique, à déclarer avec [TOUCHE] {{\"qui\": \"{name}\", \"touche\": true, \"critique\": true}}." if nat >= crit else
                    f"l'attaque rate, à déclarer avec [TOUCHE] {{\"qui\": \"{name}\", \"touche\": false}}."))
        if sort == "damage":
            if self.code("touche"):          # the table takes it off the target its attack hit (DND-8dp)
                self.pay(name, roll)
            if c["degats"] > 0:
                c["degats"] -= 1
                c["critique"] = min(max(0, int(c.get("critique") or 0) - 1), c["degats"])
            elif asked and c["attente"]:          # the GM asked the damage without a [TOUCHE]: that attack is judged
                c["attente"].pop(0)

    @staticmethod
    def said_true(v) -> bool:
        return v is True or (isinstance(v, (int, float)) and not isinstance(v, bool) and v > 0) or rules.fold(str(v or "")) in ("true", "oui", "yes", "vrai", "touche", "critique")

    def take_hit(self, hit: dict) -> bool:
        """[TOUCHE] {"qui", "cible", "touche", "critique"}: the GM's verdict on that character's oldest attack not judged yet (DND-pbq). A hit
        opens one damage roll (a critical hit: its screen doubles the dice), a miss opens none. The GM is the arbiter: a hit he declares
        with no attack waiting still opens one. On another's turn (an opportunity attack) nothing opens: he asks the damage with [JET].
        Returns whether the tally changed."""
        name = str(hit.get("qui") or "")
        fight = self.state.get("combat") if isinstance(self.state.get("combat"), dict) else None
        if not name or not fight or not fight.get("tour") or token_key(fight["tour"]) != token_key(name) or self.held_for_choice(name):
            return False
        c = self.coups_of(str(fight["tour"]))
        c.setdefault("attente", [])
        if not c["attente"] and self.code("touche") and any(not j.get("mj") for j in c.get("juges") or []):          # nothing waits for him: he overrides the table's verdict (DND-8dp)
            return self.overrule(c, hit)
        if c["attente"]:
            judged = c["attente"].pop(0)
            if self.code("touche") and self.said_true(hit.get("touche")):          # his verdict, kept so the damage finds its target
                c.setdefault("juges", []).append({"cible": str(hit.get("cible") or judged.get("cible") or ""), "touche": True,
                                                  "crit": self.said_true(hit.get("critique")), "t": self.turn_no, "mj": True})
        if self.said_true(hit.get("touche")):
            c["degats"] += 1
            if self.said_true(hit.get("critique")):
                c["critique"] = int(c.get("critique") or 0) + 1
        return True

    def armor_of(self, name: str) -> tuple[str, int] | None:
        """The Armor Class the table knows for a target: a character's sheet, an enemy inscribed with "ca", a creature's stat block."""
        found = combat.who(self.state, self.foes, name)
        if found and found[0] == "pj":
            ca = self.sheet_of(found[1]).get("ca")
            return (found[1], int(ca)) if str(ca).isdigit() else None
        exact = found[1] if found else str(name)
        own = self.foes.get(exact, {}).get("ca") if found else None
        if isinstance(own, (int, float)):
            return exact, int(own)
        beast = self.beast_of(exact)
        if beast and isinstance(beast.get("ca"), int) and (found or self.board.where(exact)):
            return (exact if found else (self.board.tokens.get(token_key(exact)) or {}).get("nom", exact)), beast["ca"]
        return None

    def near(self, a: str, b: str) -> bool:
        """Two tokens within 1.5 m of each other on the same map."""
        place = self.board.where(a)
        if not place or self.board.where(b) != place:
            return False
        with self.board._at(place):
            ta, tb = self.board.tokens.get(token_key(a)), self.board.tokens.get(token_key(b))
            return bool(ta and tb and self.board.distance(ta, tb) <= 1.6)

    def lone_foe(self, name: str) -> str | None:
        """The one enemy standing within 1.5 m of a character (an attack whose roll names no target): it, else None."""
        place = self.board.where(name)
        if not place:
            return None
        with self.board._at(place):
            me = self.board.tokens.get(token_key(name))
            near = [tok["nom"] for tok in self.board.tokens.values() if me and not tok.get("pj") and not tok.get("mort") and not tok.get("neutre")
                    and tok is not me and self.board.distance(me, tok) <= 1.6]
        return near[0] if len(near) == 1 else None

    def judge(self, name: str, sort: str, nat: int, roll: dict | None) -> bool:
        """A player's attack judged by the table (slice « touche »): the target the roll names, its AC, the natural 20 (or the feature's
        19) and 1; a hit on a Paralyzed or Unconscious target from within 1.5 m is a Critical Hit. Opens the damage on a hit, tells the
        GM. Returns False when the table cannot judge it (no target named, no AC known): the GM's [TOUCHE] then."""
        target = combat.target_of((roll or {}).get("jet")) or (roll or {}).get("cible") or self.lone_foe(name)
        armor = self.armor_of(target) if target else None
        if not armor:
            return False
        target, ac = armor
        try:
            total = int((roll or {}).get("total"))
        except (TypeError, ValueError):
            return False
        crit_at = self.feature_numbers(self.sheet_of(name))["critique"] if sort == "attack" else 20
        hit, crit = combat.verdict(nat, total, ac, crit_at)
        if hit and not crit and any(rules.fold(x).startswith(combat.AUTO_CRIT) for x in rules._conds(self.state, target)) and self.near(name, target):
            crit = True
        c = self.coups_of(name)
        c.setdefault("juges", [])
        c["juges"] = (c["juges"] + [{"cible": target, "ca": ac, "total": total, "nat": nat, "touche": hit, "crit": crit, "t": self.turn_no}])[-6:]
        if hit:
            c["degats"] += 1
            if crit:
                c["critique"] = int(c.get("critique") or 0) + 1
        self.code_log("touche", qui=name, cible=target, total=total, nat=nat, ca=ac, touche=hit, critique=crit)
        asked = self.ask_damage(name, roll, target) if hit else False          # the damage dice come onto the map, as when the GM asked them
        why = f"{nat} naturel, " if nat in (1, 20) or (crit and nat >= crit_at) else ""
        self.rule_notes.append(f"Attaque de {name} contre {target} : {why}{total} contre CA {ac}, "
                               + (("COUP CRITIQUE" if crit else "touché") + (" ; la table a mis ses dés de dégâts sur son écran et les retirera elle-même, ne les redemande pas."
                                  if asked else " ; demande-lui son jet de dégâts avec [JET] (avec \"cible\"), la table les retirera elle-même.") if hit else "raté.")
                               + " Raconte ce verdict ; [TOUCHE] seulement pour passer outre.")
        return True

    def ask_damage(self, name: str, roll: dict | None, target: str) -> bool:
        """A hit the table judged: the weapon's damage dice put on that player's screen like a roll the GM asks (Alex, 16 Dec 2026, Mathis
        online: « il ne lui a pas donné de dé de dégâts »: the damage was open on the sheet, but no die came to the map). A weapon of the
        sheet named in the attack roll; else False (a spell, an unknown weapon: the GM asks it)."""
        label = rules.fold(str((roll or {}).get("jet") or ""))
        weapon = next((a for a in self.sheet_of(name).get("attaques") or [] if isinstance(a, dict) and a.get("nom") and rules.fold(a["nom"]) in label), None)
        m = re.match(r"\s*(\d*d\d+)", str((weapon or {}).get("degats") or ""))
        if not m:
            return False
        jet = f"Dégâts, {weapon['nom']}"
        self.state["jets"] = ([a for a in self.state.get("jets") or [] if not (token_key(a.get("qui") or "") == token_key(name) and self.dice_kind(a.get("de")) == self.dice_kind(m.group(1)))]
                              + [{"qui": name, "jet": jet, "de": m.group(1), "t": self.turn_no}])[-8:]
        return True

    def pay(self, name: str, roll: dict | None) -> None:
        """A player's damage roll after a hit the table knows: taken off that target (its Resistance, Vulnerability or Immunity from its
        stat block), the GM told what is left."""
        c = self.coups_of(name)
        due = next((j for j in c.get("juges") or [] if j.get("touche") and not j.get("paye") and j.get("cible")), None)
        if not due:
            return
        try:
            n = max(0, int((roll or {}).get("total")))
        except (TypeError, ValueError):
            return
        label = str((roll or {}).get("jet") or "")
        weapon = next((a for a in self.sheet_of(name).get("attaques") or [] if isinstance(a, dict) and a.get("nom") and rules.fold(a["nom"]) in rules.fold(label)), {})
        kind = combat.damage_kind(label) or combat.damage_kind(weapon.get("degats"))
        found = combat.who(self.state, self.foes, due["cible"])
        n, word = combat.weigh(n, kind, self.beast_of(found[1]) if found and found[0] == "ennemi" else None)
        due["paye"] = n
        if not found:
            self.rule_notes.append(f"Dégâts de {name} sur {due['cible']} : {n}. La table ne tient pas ses points de vie : inscris-la avec \"ennemis\" ou écris \"degats\".")
            return
        before = {"pv": json.loads(json.dumps(self.state.get("pv") or {})), "combat": self.state.get("combat")}
        line = self.deal(found[1], n, f"joueur:{name}", crit=bool(due.get("crit")))
        self.paid = {(token_key(found[1]), n): self.turn_no}          # (rolled before the table message is counted: the GM's reply is turn_no + 1)
        if found[0] == "pj":
            self.rule_notes += self.R.on_state(self.state, before, self.turn_no, self.war_casters(), self.lang)
        h = self.foes.get(found[1]) if found[0] == "ennemi" else (self.state.get("pv") or {}).get(found[1])
        self.rule_notes.append(f"Dégâts de {name} sur {found[1]} : {n}{' (' + word + ')' if word else ''}, retirés par la table"
                               + (f" ; il lui reste {h.get('pv')}/{h.get('max')} (pour toi seul)" if h and found[0] == "ennemi" and h.get("pv", 0) > 0 else "") + ". " + line)

    def overrule(self, c: dict, hit: dict) -> bool:
        """[TOUCHE] on an attack the table judged: the GM overrides it (logged in the journal). Agreeing changes nothing. A hit made a miss
        closes its damage (or gives back what was already taken); a miss made a hit opens it."""
        aimed = str(hit.get("cible") or "")
        mine = [j for j in c.get("juges") or [] if not j.get("mj") and (not aimed or token_key(j.get("cible") or "") == token_key(aimed))]
        if not mine:
            return False
        j = mine[-1]
        touche, crit = self.said_true(hit.get("touche")), self.said_true(hit.get("critique")) and self.said_true(hit.get("touche"))
        if touche == bool(j.get("touche")) and (crit == bool(j.get("crit")) or "critique" not in hit):
            return False
        j["outre"] = True
        self.code_log("passer_outre", sur="touche", qui=c.get("qui"), cible=j.get("cible"), table={"touche": j.get("touche"), "critique": j.get("crit")}, mj={"touche": touche, "critique": crit})
        if j.get("touche") and not touche:
            if j.get("paye"):
                self.mend(j["cible"], int(j["paye"]))
                j["paye"] = 0
            elif c["degats"] > 0:
                c["degats"] -= 1
                if j.get("crit"):
                    c["critique"] = max(0, int(c.get("critique") or 0) - 1)
        elif touche and not j.get("touche"):
            c["degats"] += 1
            if crit:
                c["critique"] = int(c.get("critique") or 0) + 1
        elif touche and crit != bool(j.get("crit")) and not j.get("paye"):
            c["critique"] = max(0, int(c.get("critique") or 0) + (1 if crit else -1))
        j["touche"], j["crit"] = touche, crit
        return True

    def remind_unjudged(self) -> None:
        """A player's attack the GM heard and did not judge with [TOUCHE]: told to him once, with the next table message."""
        c = self.state.get("coups") if isinstance(self.state.get("coups"), dict) else {}
        for a in c.get("attente") or []:
            if a.get("rappel") or int(a.get("t") or 0) >= self.turn_no - 1:          # told already, or carried by this very message
                continue
            a["rappel"] = True
            nat = f", {a['nat']} naturel" if a.get("nat") in (1, 20) else ""
            self.rule_notes.append(f"L'attaque de {c.get('qui')} ({a.get('jet')}, total {a.get('total')}{nat}) n'est pas encore jugée : écris tout de suite "
                                   f"[TOUCHE] {{\"qui\": \"{c.get('qui')}\", \"cible\": \"...\", \"touche\": true ou false, \"critique\": true ou false}}. "
                                   "Ses dégâts ne s'ouvrent sur son écran qu'après un « touche »: true.")

    def turn_words(self, who: str, text: str) -> bool:
        """What a player says on its turn that the table keeps by itself: Action Surge (its attacks again), Reckless Attack (Advantage
        on its Strength attacks this turn, on its screen), Rage (« Rage » on its token: its Strength damage gets the rage bonus on its
        screen). Returns whether the state changed."""
        fight = self.state.get("combat") if isinstance(self.state.get("combat"), dict) else None
        said, changed = rules.fold(text), False
        if not who or not fight or not fight.get("tour") or token_key(fight["tour"]) != token_key(who):
            return False
        feats = self.features_text(self.sheet_of(who))
        if re.search(r"\bfougue\b|action surge", feats) and self.SURGE_WORDS.search(said) and self.code_use(who, "fougue"):
            c = self.coups_of(who)
            c["max"] += self.attacks_allowed(who) - (1 if self.BONUS_ATTACK.search(feats) else 0)
            changed = True
        if re.search(r"attaque temeraire|reckless attack", feats) and self.RECKLESS_WORDS.search(said):
            self.state["temeraire"] = {**{k: v for k, v in (self.state.get("temeraire") or {}).items() if v == self.coups_of(who)["tour"]}, who: self.coups_of(who)["tour"]}
            changed = True
        if re.search(r"(^| ; )rage\b", feats) and self.RAGE_WORDS.search(said) and not re.search(r"\bne (me mets|rentre|passe) pas en rage\b", said):
            conds = rules._conds(self.state, who)
            if not any(rules.fold(c) == "rage" for c in conds) and self.code_use(who, "rages"):
                rules._set_conds(self.state, who, conds + ["Rage"])
                self.rule_notes.append(f"{who} entre en rage : la table a mis « Rage » sur son pion et ajoute le bonus de rage à ses dégâts de Force. "
                                       "Retire « Rage » de ses états quand elle prend fin.")
                changed = True
        return changed

    # ---- The code holds the pen, the GM dictates (DND-8dp, docs/etude_code_vs_mj.html; Alex, 15 Dec 2026: « le code tient l'état,
    # le MJ dicte des intentions et raconte »). Each slice is a table setting (code_mj.json, Settings « Arbitrage du code »), read
    # once when a game starts so that the GM's instructions say the same thing as the code. server/combat.py has the rules.
    @property
    def code_file(self) -> Path:
        return (self.folder or self.char_dir.parent) / "code_mj.json"

    def code(self, part: str) -> bool:
        """Whether the code holds that slice in this game (combat.SLICES: "etat", "touche", "monstres", "confirmer", and out of combat
        "repos", "jets", "objets"). Never for Pathfinder: its own rules."""
        if self.pf2 or self.own:
            return False
        on = getattr(self, "code_on", None)
        if on is None:          # a table that has not started a game (a test): its setting as it is now
            on = combat.flags(self.code_file)
        return bool(on.get(part))

    def code_log(self, verb: str, **what) -> None:
        """A decision of the code or an override of the GM, in the session's journal only (never on a screen)."""
        self.note({"type": "code_mj", "verbe": verb, **what})

    def code_start(self, last: dict) -> None:
        """Hit points and slots held by the code from the start: each character's maximum (a new game starts rested), or where the last
        session of the campaign left them."""
        pv, slots = {}, {}
        for s in self.party():
            name, top = s.get("nom"), s.get("pv_max")
            if not name or not isinstance(top, (int, float)):
                continue
            was = (last.get("pv") or {}).get(name) or {}
            cur = was.get("pv") if isinstance(was.get("pv"), (int, float)) else top
            pv[name] = {"pv": max(0, min(int(top), int(cur))), "max": int(top)}
            if isinstance((last.get("emplacements") or {}).get(name), dict):
                slots[name] = dict(last["emplacements"][name])
        self.state["pv"] = pv
        if slots:
            self.state["emplacements"] = slots
        if self.code("repos"):          # the Hit Point Dice and the features' uses, where the last session left them (DND-p8x)
            self.state["des_de_vie"] = {n: dict(v) for n, v in (last.get("des_de_vie") or {}).items() if isinstance(v, dict)}
            self.state["usages"] = {n: dict(v) for n, v in (last.get("usages") or {}).items() if isinstance(v, dict)}
            for s in self.party():
                if s.get("nom"):
                    hors_combat.dice(self.state, s)

    def foe_dead(self, name: str, dead: bool = True) -> bool:
        """An enemy of the ledger at 0 hit points lies dead on the map (a monster dies at 0, 2024 rules); healed, it stands again."""
        place = self.board.where(name)
        if not place:
            return False
        with self.board._at(place):
            tok = self.board.tokens.get(token_key(name))
            if not tok or tok.get("pj") or bool(tok.get("mort")) == dead:
                return False
            self.board.apply({"pions": [{"nom": tok["nom"], "mort": dead}]})
        self.state["carte"] = self.board.public()
        return True

    def deal(self, name: str, n: int, why: str = "", crit: bool = False) -> str:
        """Damage to a character or to an enemy of the ledger, by the code. Returns the line for the GM ("" when nothing to tell)."""
        found = combat.who(self.state, self.foes, name)
        if not found:
            return f"Dégâts à « {name} » : personne de ce nom n'a de points de vie à la table (pour une créature à toi, inscris-la d'abord avec \"ennemis\")."
        kind, name = found
        if kind == "pj":
            h = combat.hurt_pc(self.state, name, n, crit)
            self.code_log("degats", qui=name, n=n, pv=h.get("pv"), why=why)
            if h.get("already"):
                return f"{name} est déjà mort."
            if "fails" in h:
                return f"{name} est touché à 0 point de vie : {h['fails']} échec{'s' if h['fails'] > 1 else ''} aux jets contre la mort" + (f", {name} meurt." if h["dead"] else " (fait par la table).")
            if h["dead"]:
                return f"{name} tombe à 0 point de vie et les dégâts qui restent égalent son maximum : {name} meurt sur le coup (dégâts massifs)."
            if h["down"]:
                return f"{name} tombe à 0 point de vie : inconscient et à terre (fait par la table)."
            return ""
        f = combat.hurt_foe(self.foes, name, n)
        self.code_log("degats", qui=name, n=n, pv=f.get("pv"), why=why)
        if f["pv"] <= 0:
            self.foe_dead(name)
            return f"{name} tombe à 0 point de vie : mort, couché sur la carte, plus de tour pour lui (fait par la table)."
        return ""

    def mend(self, name: str, n: int) -> str:
        found = combat.who(self.state, self.foes, name)
        if not found:
            return f"Soins à « {name} » : personne de ce nom n'a de points de vie à la table."
        kind, name = found
        if kind == "pj":
            was = (self.state.get("pv") or {}).get(name, {}).get("pv", 0)
            h = combat.heal_pc(self.state, name, n)
            self.code_log("soins", qui=name, n=n, pv=h.get("pv"))
            if h.get("dead"):
                return f"{name} est mort : des soins ne le relèvent pas."
            return f"{name} reprend connaissance avec {h['pv']} points de vie ; il reste à terre (fait par la table)." if was <= 0 < h["pv"] else ""
        was = self.foes[name].get("pv", 0)
        f = combat.heal_foe(self.foes, name, n)
        self.code_log("soins", qui=name, n=n, pv=f.get("pv"))
        if was <= 0 < f["pv"]:
            self.foe_dead(name, False)
        return ""

    END_TURN = re.compile(r"^(je termine mon tour|i end my turn|fin de mon tour|je finis mon tour|je passe mon tour|j'ai fini mon tour|end of my turn)\b")

    def turn_to(self, name: str, rnd: int, before: dict) -> None:
        """The turn goes to that creature (by the code): the tally, death saves, drifting areas follow."""
        fight = self.state["combat"]
        fight["tour"], fight["round"] = name, rnd
        fight.pop("fini", None)
        self.sync_coups()
        self.rule_notes += self.R.on_state(self.state, before, self.turn_no, self.war_casters(), self.lang)
        self.sync_areas((before.get("combat") or {}).get("tour"))

    def end_turn(self, who: str) -> bool:
        """A character ends its turn (its button, or said): the code passes the turn on at once, the GM is told who plays now."""
        fight = self.state.get("combat") if isinstance(self.state.get("combat"), dict) else None
        if not fight or token_key(fight.get("tour") or "") != token_key(who):
            return False
        before = {"pv": json.loads(json.dumps(self.state.get("pv") or {})), "combat": dict(fight)}
        nxt, rnd = combat.next_turn(fight, self.state, self.foes, set(getattr(self.board, "dead", {}) or {}))
        if not nxt or token_key(nxt) == token_key(who):
            return False
        self.turn_to(nxt, rnd, before)
        self.code_log("tour", qui=nxt, round=rnd, par="table")
        pc = combat.who(self.state, self.foes, nxt)
        self.rule_notes.append(f"{who} termine son tour : la table passe le tour à {nxt}" + (f", round {rnd}" if rnd != before["combat"].get("round") else "")
                               + (". Dis-lui seulement que c'est à lui." if pc and pc[0] == "pj" else ". Joue son tour, puis passe au suivant avec [ETAT] {\"combat\": {\"tour\": \"...\"}}."))
        return True

    def code_roll(self, who: str | None, text: str, roll: dict | None) -> bool:
        """A table message when the code holds the state: a character's initiative goes into the order, a Hit Die heals, a spell of level
        1 or more spends its slot, « Je termine mon tour » passes the turn on. Returns whether the state changed."""
        changed = False
        name = str((roll or {}).get("qui") or who or "")
        sheet = self.sheet_of(name) if name else {}
        sort = self.roll_sort(roll) if roll else ""
        fight = self.state.get("combat") if isinstance(self.state.get("combat"), dict) else None
        if roll and sort == "initiative" and sheet:
            try:
                total = int(roll.get("total"))
            except (TypeError, ValueError):
                total = None
            if total is not None:
                self.inits = {token_key(sheet["nom"]): (sheet["nom"], total), **getattr(self, "inits", {})}          # the first roll stays
                total = self.inits[token_key(sheet["nom"])][1]
                if fight:          # rolled after the GM opened the fight: put in its place, the turn going on stays
                    mine = next((e for e in fight.get("initiative") or [] if token_key(e.get("nom") or "") == token_key(sheet["nom"])), None)
                    if mine:
                        mine["init"] = total
                    else:
                        fight.setdefault("initiative", []).append({"nom": sheet["nom"], "init": total, "pj": True})
                    fight["initiative"] = combat.sort_order(fight["initiative"])
                    if fight.get("attente"):          # the fight waited for the characters' initiative: when all are in, the first one plays
                        fight["attente"] = [n for n in fight["attente"] if token_key(n) != token_key(sheet["nom"])]
                        if not fight["attente"]:
                            fight.pop("attente")
                            dead = set(getattr(self.board, "dead", {}) or {})
                            fight["tour"] = next((e["nom"] for e in fight["initiative"] if combat.standing(e, self.state, self.foes, dead)), fight["initiative"][0]["nom"])
                            self.code_log("ordre", ordre=[[e["nom"], e.get("init")] for e in fight["initiative"]])
                            self.rule_notes.append("Tout le monde a son initiative. La table a fixé l'ordre du combat : "
                                                   + ", ".join(f"{e['nom']} {e.get('init')}" for e in fight["initiative"]) + f". C'est à {fight['tour']} de jouer (round 1).")
                    changed = True
        if roll and sort == "hitdie" and sheet and not fight and sheet["nom"] in (self.state.get("pv") or {}):
            try:
                n = int(roll.get("total")) if self.code("repos") else max(0, int(roll.get("total")))          # a die counts at least 1 (DND-p8x)
            except (TypeError, ValueError):
                n = 0
            was = (self.state.get("pv") or {}).get(sheet["nom"], {}).get("pv")
            if self.code("repos") and was != (self.state["pv"][sheet["nom"]].get("max")):          # one die fewer, at least 1 hit point (DND-p8x)
                got = hors_combat.spend_die(self.state, sheet, n)
                if got is None:
                    self.rule_notes.append(f"{sheet['nom']} n'a plus de dé de vie : la table ne lui rend rien. Ils reviennent au repos long.")
                    n = 0
                else:
                    n = got
            if n and was != (self.state["pv"][sheet["nom"]].get("max")):          # already at its maximum: nothing to do, nothing to tell
                h = combat.heal_pc(self.state, sheet["nom"], n)
                self.code_log("soins", qui=sheet["nom"], n=n, pv=h.get("pv"), par="de_de_vie")
                left = (self.state.get("des_de_vie") or {}).get(sheet["nom"]) if self.code("repos") else None
                self.rule_notes.append(f"Dé de vie de {sheet['nom']} : la table lui a rendu {n} points de vie ({combat.left(h)})"
                                       + (f", il lui reste {left['reste']} dé{'s' if left['reste'] > 1 else ''} de vie sur {left['max']}" if left else "") + ". Ne les rajoute pas.")
                changed = True
        if who and sheet and sheet.get("emplacements"):
            cast = combat.spell_cast(text if not roll else f"{text} {roll.get('jet') or ''}", [s for s in sheet.get("sorts_connus") or [] if isinstance(s, dict)])
            if cast:
                spell, said = cast
                lvl = combat.spend_slot(self.state, sheet, said or int(spell["niveau"]), exact=bool(said))
                if lvl:
                    self.slot_spent = {**getattr(self, "slot_spent", {}), token_key(sheet["nom"]): (self.turn_no, lvl)}
                    self.code_log("emplacement", qui=sheet["nom"], sort=spell["nom"], niveau=lvl, par="table")
                    have = combat.slots_left(self.state, sheet)
                    self.rule_notes.append(f"{sheet['nom']} lance {spell['nom']} : la table a dépensé un emplacement de niveau {lvl} (il lui en reste {have.get(str(lvl), 0)} de ce niveau). "
                                           "N'écris pas \"emplacement\" pour lui, sauf pour un autre niveau ; \"rend_emplacement\" si ce sort ne coûtait rien.")
                else:
                    self.rule_notes.append(f"{sheet['nom']} n'a plus d'emplacement de niveau {said or spell['niveau']} ou plus pour {spell['nom']} : le sort ne part pas.")
                changed = True
        if who and fight and self.END_TURN.match(rules.fold(text).strip()):
            changed = self.end_turn(who) or changed
        if who and sheet and not roll and self.code("repos") and re.match(r"^(j'utilise|i use|je prends|je depense|j'active) ", rules.fold(text).strip()):
            key = hors_combat.feature_said(text)          # « J'utilise Second souffle » (its button): one use counted (DND-p8x)
            if key and key not in ("rages", "fougue"):          # those two are counted with what they do (turn_words)
                changed = self.code_use(sheet["nom"], key) or changed
        return changed

    # ---- Out of combat (DND-p8x; Alex, 16 Dec 2026: « 2, 3 et 4 »): rests, checks against a DC, coins and things, held by the code
    # like the combat (slices "repos", "jets", "objets"). server/hors_combat.py has the rules.
    def code_use(self, who: str, key: str, n: int = 1, by_gm: bool = False) -> bool:
        """A use of a feature (Rage, Second Wind, Action Surge...) counted by the table (slice « repos »). Returns False when none is
        left (the GM is told; what it does does not happen), True otherwise, also when the slice is off or the sheet does not count it."""
        if not self.code("repos"):
            return True
        sheet = self.sheet_of(who)
        got = hors_combat.use(self.state, sheet, key, n) if sheet else None
        if got is None:
            return True
        spent, left, top = got
        name = hors_combat.NAMES.get(key, key)
        self.code_log("usage", qui=sheet["nom"], capacite=key, n=n, reste=left, ok=spent, par="mj" if by_gm else "table")
        if not spent:
            self.rule_notes.append(f"{sheet['nom']} n'a plus d'usage de {name} ({top} sur {top} utilisés) : ça ne marche pas, rends-lui son action. "
                                   "Les usages reviennent au repos" + (" long." if key in ("points de sorcellerie", "inspiration bardique") else " (court : un usage ; long : tous)."))
            return False
        self.rule_notes.append(f"{sheet['nom']} utilise {name} : la table l'a compté, il lui en reste {left} sur {top}.")
        return True

    def code_rest(self, said) -> None:
        """[ETAT] "repos" when the code holds the rests (slice « repos »): "court" or "long" for everyone of the game, {"court": [names]},
        {"long": true}. Not in a fight. The lines go to the GM."""
        kinds = []
        if isinstance(said, str):
            kinds = [(rules.fold(said), "tous")]
        elif isinstance(said, dict):
            kinds = [(rules.fold(k), v) for k, v in said.items()]
        for kind, names in kinds:
            kind = "long" if kind.startswith("long") else "court" if kind.startswith(("court", "short")) else ""
            if not kind:
                continue
            if self.state.get("combat"):
                self.rule_notes.append("Pas de repos en plein combat : la table n'a rien rendu. Finis d'abord le combat (\"combat\": null).")
                return
            names = "tous" if names is True else names
            lines = (hors_combat.long_rest if kind == "long" else hors_combat.short_rest)(self.state, self.party(), names)
            self.code_log("repos", genre=kind, qui=names if isinstance(names, list) else "tous")
            self.rule_notes += lines

    def code_drink(self, who: str, text: str) -> bool:
        """« Je bois Potion de soins (action bonus). », « Je fais boire … à Lysa » (slice « objets »): the potion leaves the drinker's bag
        (the one who gives it), the GM told; one not carried is told too. Returns whether a bag changed."""
        said = hors_combat.drink_said(text)
        sheet = self.sheet_of(who) if said else {}
        if not sheet:
            return False
        item, to = said
        have = hors_combat.carried(sheet, item)
        target = (combat.who(self.state, self.foes, to) or ("", to))[1] if to else sheet["nom"]
        self.drinks = {**getattr(self, "drinks", {}), token_key(sheet["nom"]): (self.turn_no, target or sheet["nom"])}
        if not have:
            self.rule_notes.append(f"{sheet['nom']} n'a pas « {item} » dans son sac : rien n'est bu.")
            self.code_log("refus", sur="boire", qui=sheet["nom"], objet=item)
            return False
        self.drunk = {**getattr(self, "drunk", {}), (token_key(sheet["nom"]), rules.fold(have["nom"])): self.turn_no}
        left = int(have.get("qte") or 1) - 1
        changed = self.keep_loot({sheet["nom"]: [{"nom": have["nom"], "qte": -1}]})
        self.code_log("objet", qui=sheet["nom"], objet=have["nom"], qte=-1, par="table")
        self.rule_notes.append(f"{sheet['nom']} {'boit' if target == sheet['nom'] else 'fait boire à ' + str(target)} {have['nom']} : la table l'a retiré de son sac"
                               f" (il lui en reste {left}). N'écris pas \"retire\" pour elle." + (" Demande le jet de soins avec [JET] : la table rendra les points de vie de son total." if self.code("etat") and re.search(r"soin|healing", rules.fold(have["nom"])) else ""))
        return changed

    def code_heal(self, who: str | None, roll: dict | None) -> bool:
        """A healing roll (« Soins, Potion de soins », Second Wind) when the code holds the hit points: its total healed at once, on the one
        who drank the potion or the one the roll names (« … pour Lysa »), else the roller; the GM told not to write "soins" for it."""
        if not roll or self.dice_kind(roll.get("de")) == "d20" or not hors_combat.HEAL_ROLL.search(rules.fold(roll.get("jet"))):
            return False
        name = str(roll.get("qui") or who or "")
        drank = getattr(self, "drinks", {}).get(token_key(name))
        m = re.search(r"\b(?:pour|sur|a|on|for) ([^,]+)$", rules.fold(roll.get("jet")))
        target = (combat.who(self.state, self.foes, m.group(1)) or ("", ""))[1] if m else ""
        target = target or (drank[1] if drank and self.turn_no - drank[0] <= 3 else "") or name
        found = combat.who(self.state, self.foes, target)
        try:
            n = int(roll.get("total"))
        except (TypeError, ValueError):
            return False
        if not found or found[0] != "pj" or n <= 0:
            return False
        line = self.mend(found[1], n)
        self.healed = {**{k: v for k, v in getattr(self, "healed", {}).items() if self.turn_no - v <= 2}, (token_key(found[1]), n): self.turn_no}
        h = (self.state.get("pv") or {}).get(found[1]) or {}
        self.rule_notes.append(f"{roll.get('jet')} : la table a rendu {n} points de vie à {found[1]} ({combat.left(h)}). N'écris pas \"soins\" pour eux." + (" " + line if line else ""))
        return True

    def code_verdict(self, said) -> None:
        """[ETAT] "verdict": {"Golgoth": "réussi"}: the GM overrides the table's verdict on that character's last check (logged)."""
        for name, v in (said.items() if isinstance(said, dict) else []):
            last = getattr(self, "checks", {}).get(token_key(str(name)))
            ok = self.said_true(v) or rules.fold(str(v)).startswith(("reuss", "succ"))
            self.code_log("passer_outre", sur="jet", qui=str(name), jet=(last or {}).get("jet"), table=(last or {}).get("ok"), mj=ok)

    def code_goods(self, patch: dict) -> bool:
        """[ETAT] when the code holds coins and things (slice « objets »): "or" (a gain or a payment, in gold pieces or coins), "donne" and
        "retire" (things in and out of a bag), "butin" as before; an absolute "argent" that changes a purse is refused. A payment one
        cannot make is refused, and so is what the same character was to get with it; a thing one does not carry cannot be taken
        away. The lines go to the GM. Returns whether a sheet's bag changed."""
        notes, held = [], set()
        for k in ("po", "pa", "pc", "pe", "pp"):          # a coin key outside "or" (live bench, 16 Dec: {"or": {...}, "pa": 0}): never the state's
            patch.pop(k, None)
        sheets = {token_key(s.get("nom") or ""): s for s in self.party() if s.get("nom")}
        purses = {}
        said = patch.pop("argent", None)
        for name, v in (said.items() if isinstance(said, dict) else []):
            sheet = sheets.get(token_key(str(name)))
            if not sheet or not isinstance(v, dict):
                continue
            now = hors_combat.purse_of(self.state, sheet)
            new = {k: int(v[k]) if isinstance(v.get(k), (int, float)) and v[k] >= 0 else now[k] for k in ("po", "pa", "pc")}
            if v.get("force"):
                purses[sheet["nom"]] = new
                self.code_log("passer_outre", sur="argent", qui=sheet["nom"], bourse=new)
            elif new != now:
                notes.append(f"{sheet['nom']} : la table tient sa bourse ({hors_combat.coins_text(now)}) ; ton « argent » n'est pas appliqué. "
                             f"Écris ce qui change : \"or\": {{\"{sheet['nom']}\": -5}} pour une dépense de 5 po, +12 pour un gain.")
        said = patch.pop("or", None)
        for name, v in (said.items() if isinstance(said, dict) else []):
            sheet = sheets.get(token_key(str(name)))
            n = hors_combat.said_cp(v)
            if not sheet or n is None or not n:
                if not sheet and n:
                    notes.append(f"Or pour « {name} » : aucun personnage de ce nom dans la partie.")
                continue
            now = purses.get(sheet["nom"]) or hors_combat.purse_of(self.state, sheet)
            new = hors_combat.change(now, n)
            if new is None:
                held.add(sheet["nom"])
                notes.append(f"{sheet['nom']} n'a que {hors_combat.coins_text(now)} : pas de quoi payer {hors_combat.amount_text(n)}. La table n'a rien retiré"
                             " ni rien donné de cet échange ; dis-le, ou fais-le marchander.")
                self.code_log("refus", sur="or", qui=sheet["nom"], n=n, bourse=now)
                continue
            purses[sheet["nom"]] = new
            self.code_log("or", qui=sheet["nom"], n=n, bourse=new)
            notes.append(f"{sheet['nom']} {'gagne' if n > 0 else 'paie'} {hors_combat.amount_text(n)} : il lui reste {hors_combat.coins_text(new)} (fait par la table).")
        if purses:
            self.state["argent"] = {**(self.state.get("argent") or {}), **purses}
            self.keep_purses(purses)
        loot: dict[str, list] = {}
        for verb, sign in (("butin", 0), ("donne", 1), ("retire", -1)):
            said = patch.pop(verb, None)
            for name, v in (said.items() if isinstance(said, dict) else []):
                sheet = sheets.get(token_key(str(name)))
                if not sheet:
                    notes.append(f"« {verb} » pour « {name} » : aucun personnage de ce nom dans la partie.")
                    continue
                for e in hors_combat.entries(v):
                    q = e["qte"] if sign == 0 else sign * abs(e["qte"] or 1)
                    if q > 0 and sheet["nom"] in held:
                        notes.append(f"{e['nom']} n'est pas donné à {sheet['nom']} : il n'a pas pu payer.")
                        continue
                    if q < 0 and self.turn_no - getattr(self, "drunk", {}).get((token_key(sheet["nom"]), rules.fold((hors_combat.carried(sheet, e["nom"]) or {}).get("nom") or e["nom"])), -9) <= 1:
                        self.code_log("doublon", qui=sheet["nom"], objet=e["nom"], sur=verb)          # the potion the table took out when it was drunk
                        continue
                    if q < 0:
                        have = hors_combat.carried(sheet, e["nom"])
                        if not have or int(have.get("qte") or 1) < -q:
                            notes.append(f"{sheet['nom']} n'a pas « {e['nom']} »" + (f" en {-q} exemplaires (il en a {int(have.get('qte') or 1)})" if have else " dans son sac")
                                         + " : la table n'a rien retiré.")
                            self.code_log("refus", sur=verb, qui=sheet["nom"], objet=e["nom"], qte=q)
                            continue
                        e = {**e, "nom": have["nom"]}
                    loot.setdefault(sheet["nom"], []).append({**e, "qte": q})
                    self.code_log("objet", qui=sheet["nom"], objet=e["nom"], qte=q)
        changed = bool(loot) and self.keep_loot(loot)
        if notes:
            self.rule_notes += notes
        return changed

    def check_roll(self, who: str | None, roll: dict | None) -> list[str]:
        """A check or a save that answers a roll the GM asked with a DC (slice « jets »): the total (less 2 per Exhaustion level) against
        the DC; no natural 20 or 1 for them (2024 rules). The GM is told « réussi » or « raté »; his "verdict" overrides it."""
        if not roll or self.roll_sort(roll) != "check" or not getattr(self, "dcs", None):
            return []
        name = str(roll.get("qui") or who or "")
        k, said = token_key(name), self.roll_name(roll.get("jet"))
        mine = [(key, v) for key, v in self.dcs.items() if key[0] == k and self.turn_no - v["t"] < 6]
        hit = next(((key, v) for key, v in mine if key[1] and key[1] in said), None)
        if not hit and len(mine) == 1 and not any(a.get("regle") and token_key(a.get("qui") or "") == k for a in self.state.get("jets") or []):
            hit = mine[0]
        if not hit:
            return []
        self.dcs.pop(hit[0], None)
        dc = hit[1]["dd"]
        try:
            nat, total = int(roll.get("resultat")), int(roll.get("total", roll.get("resultat")))
        except (TypeError, ValueError):
            return []
        sheet = self.sheet_of(name)
        who_ = sheet.get("nom") or name
        worn = hors_combat.exhaustion(rules._conds(self.state, who_))
        ok, counted, word = hors_combat.judge_check(nat, total, dc, worn)
        self.checks = {**getattr(self, "checks", {}), k: {"jet": hit[1]["jet"], "ok": ok, "t": self.turn_no}}
        self.code_log("jet", qui=who_, jet=hit[1]["jet"], total=counted, nat=nat, dd=dc, reussi=ok)
        what = str(roll.get("jet") or hit[1]["jet"]).split(" : ")[0]
        return [f"{what} de {who_} : {counted}" + (f" (Épuisement {worn} : −{2 * worn})" if worn else "") + f" contre DD {dc}, "
                + ("RÉUSSI" if ok else "RATÉ") + (f" ({word})" if word else "") + ". Raconte ce verdict ; \"verdict\" seulement pour passer outre."]

    def beast_of(self, name: str) -> dict | None:
        """The stat block of a creature on the map: the one its token was given, else its own name in the bestiary."""
        return self.bestiary.find(self.foe_sheets.get(token_key(name), "")) or self.bestiary.find(name)

    def foe_in(self, entry: dict) -> None:
        """A creature of the order that the ledger does not have yet: written in with its stat block's hit points."""
        if entry.get("pj") or combat.who(self.state, self.foes, entry.get("nom")):
            return
        top = combat.hp_max((self.beast_of(str(entry.get("nom"))) or {}).get("pv"))
        if top:
            self.foes[str(entry["nom"])[:60]] = {"pv": top, "max": top}

    def held_for_choice(self, name) -> bool:
        """A player whose screen shows two readings of his sentence (slice « confirmer »): nothing is rolled or judged for him meanwhile."""
        q = self.state.get("confirmer")
        return bool(q and name and token_key(q.get("qui") or "") == token_key(str(name)))

    def take_confirm(self, raw: dict) -> bool:
        """[CONFIRME] {"qui", "a", "b"}: an unclear sentence in a fight (a transcription gone wrong, two possible actions) becomes two buttons
        on that player's screen; the GM hears only the one he taps (Alex, 15 Dec 2026: « confirmation à 2 boutons », the GM never guesses).
        A roll the GM asked of him in this same reply is taken back. Returns whether the screens must be told."""
        if not self.code("confirmer"):
            return False
        name = (combat.who(self.state, self.foes, raw.get("qui")) or ("", ""))
        if raw.get("clos") or raw.get("fin"):          # the GM closes it: the player said clearly something else
            if self.held_for_choice(name[1] or raw.get("qui")):
                self.state.pop("confirmer", None)
                self.code_log("confirmer", qui=name[1] or raw.get("qui"), clos=True)
                return True
            return False
        a, b = str(raw.get("a") or "").strip()[:120], str(raw.get("b") or "").strip()[:120]
        if name[0] != "pj" or not a or not b or not self.state.get("combat"):
            if raw.get("qui") and (a or b):
                self.rule_notes.append("[CONFIRME] sert en combat, pour un personnage joueur, avec deux lectures \"a\" et \"b\" ; sinon, pose ta question à voix haute.")
            return False
        self.state["confirmer"] = {"qui": name[1], "a": a, "b": b, "t": self.turn_no}
        self.state["jets"] = [j for j in self.state.get("jets") or [] if j.get("regle") or token_key(j.get("qui") or "") != token_key(name[1]) or int(j.get("t") or 0) < self.turn_no]
        self.code_log("confirmer", qui=name[1], a=a, b=b)
        return True

    def code_fight(self, said: dict) -> None:
        """The GM's [ETAT] "combat" when the code holds the order: the opening list (sorted by the code, with the characters' own
        initiative rolls), newcomers, creatures taken out ("retire"), and the turn passed on: to the next one, or further on in the round
        (those in between are skipped); anything else needs "force": true."""
        was = self.state.get("combat") if isinstance(self.state.get("combat"), dict) else None
        entries = [e for e in said.get("initiative") or [] if isinstance(e, dict) and e.get("nom")]
        entries += [{"nom": n} for n in said.get("ordre") or [] if isinstance(n, str) and n.strip()
                    and not any(token_key(e["nom"]) == token_key(n) for e in entries)]          # a bare order of names: kept as given
        dead = set(getattr(self.board, "dead", {}) or {})
        inits = getattr(self, "inits", {})
        if not was:
            if not entries:
                self.rule_notes.append("Pour ouvrir un combat, envoie la liste \"initiative\" (chaque créature avec son initiative) : la table fixe l'ordre et le tour.")
                return
            order = []
            for e in entries:
                name = str(e["nom"])[:40]
                pc = (combat.who(self.state, self.foes, name) or ("", ""))[0] == "pj"
                init = inits.get(token_key(name), (name, e.get("init")))[1] if pc else e.get("init")
                order.append({"nom": name, "init": init, "pj": pc})
            for k, (name, total) in inits.items():          # a character who rolled and that the GM left out
                if not any(token_key(e["nom"]) == k for e in order):
                    order.append({"nom": name, "init": total, "pj": True})
            order = combat.sort_order(order)
            for e in order:
                self.foe_in(e)
            missing = [s.get("nom") for s in self.party() if s.get("nom") and not any(token_key(e["nom"]) == token_key(s["nom"]) for e in order)]
            if missing:          # a character has not rolled yet: the table asks it, and the fight waits for it before anyone plays
                self.state["combat"] = {"round": 1, "tour": None, "initiative": order, "attente": missing}          # (Alex, 16 Dec 2026: Mathis had to ask for his die)
                for name in missing:
                    self.state["jets"] = [a for a in self.state.get("jets") or [] if not (token_key(a.get("qui") or "") == token_key(name) and "initiative" in str(a.get("jet", "")).casefold())] \
                        + [{"qui": name, "jet": "Initiative", "de": "d20", "t": self.turn_no}]
                self.code_log("ordre", ordre=[[e["nom"], e["init"]] for e in order], gm=said.get("tour"), attente=missing)
                self.rule_notes.append("La table demande l'initiative de " + ", ".join(missing) + " (le dé est sur son écran) : personne ne joue avant son jet, "
                                       "ne fais encore agir aucune créature. La table fixera l'ordre et dira à qui c'est.")
                return
            first = next((e["nom"] for e in order if combat.standing(e, self.state, self.foes, dead)), order[0]["nom"])
            self.state["combat"] = {"round": 1, "tour": first, "initiative": order}
            self.code_log("ordre", ordre=[[e["nom"], e["init"]] for e in order], gm=said.get("tour"))
            self.rule_notes.append("La table a fixé l'ordre du combat : " + ", ".join(f"{e['nom']} {e['init']}" for e in order) + f". C'est à {first} de jouer (round 1)"
                                   + (f", pas à {said['tour']}" if said.get("tour") and token_key(said["tour"]) != token_key(first) else "") + ".")
            return
        order = was.setdefault("initiative", [])
        new = [e for e in entries if not any(token_key(x.get("nom") or "") == token_key(e["nom"]) for x in order)]
        if new:
            for e in new:
                order.append({"nom": str(e["nom"])[:40], "init": e.get("init"), "pj": (combat.who(self.state, self.foes, e["nom"]) or ("", ""))[0] == "pj"})
                self.foe_in(order[-1])
            was["initiative"] = combat.sort_order(order)
            self.code_log("ordre", ajout=[[e["nom"], e.get("init")] for e in new])
        before = {"pv": json.loads(json.dumps(self.state.get("pv") or {})), "combat": dict(was)}
        for name in said.get("retire") or []:
            if token_key(str(name)) == token_key(was.get("tour") or ""):
                nxt, rnd = combat.next_turn(was, self.state, self.foes, dead | {token_key(str(name))})
                if nxt:
                    self.turn_to(nxt, rnd, before)
            was["initiative"] = [e for e in was["initiative"] if token_key(e.get("nom") or "") != token_key(str(name))]
            self.code_log("ordre", retire=str(name))
        tour = said.get("tour")
        if not tour or token_key(str(tour)) == token_key(was.get("tour") or ""):
            return
        order = was["initiative"]
        at = next((i for i, e in enumerate(order) if token_key(e["nom"]) == token_key(was.get("tour") or "")), -1)
        to = next((i for i, e in enumerate(order) if token_key(e["nom"]) == token_key(str(tour))), None)
        nxt, rnd = combat.next_turn(was, self.state, self.foes, dead)
        if to is None:
            self.rule_notes.append(f"« {tour} » n'est pas dans l'ordre du combat : la table garde le tour de {was.get('tour')}. Une créature qui arrive entre dans la liste \"initiative\" avec son initiative.")
            return
        name = order[to]["nom"]
        if nxt and token_key(name) == token_key(nxt):
            self.turn_to(name, rnd, before)
        else:          # further on (wrapping into the next round): the GM's creatures in between are skipped, never a character's turn
            steps = (to - at) % len(order) if at >= 0 else to + 1
            between = [order[(at + k) % len(order)] for k in range(1, steps)]
            skipped = [e["nom"] for e in between if combat.standing(e, self.state, self.foes, dead)]
            players = [n for n in skipped if (combat.who(self.state, self.foes, n) or ("", ""))[0] == "pj"]
            rnd = int(was.get("round") or 1) + (1 if at >= 0 and to <= at else 0)
            if players and said.get("force") and at >= 0 and to < at:          # forced back to one who played this round: the same round
                self.turn_to(name, int(was.get("round") or 1), before)
                self.code_log("passer_outre", sur="tour", qui=name, attendu=nxt)
                return
            if players and not said.get("force"):
                self.rule_notes.append(f"La table tient l'ordre du combat : après {was.get('tour')} vient {nxt}, pas {name} : "
                                       f"{', '.join(players)} n'a pas encore joué. Pour passer son tour exprès, ajoute \"force\": true dans \"combat\".")
                return
            self.turn_to(name, rnd, before)
            self.code_log("passer_outre" if players else "tour", sur="tour", qui=name, saute=skipped, round=rnd)
            if skipped:
                self.rule_notes.append(f"La table passe le tour à {name}" + (f", round {rnd}" if rnd != before["combat"].get("round") else "")
                                       + f" : {', '.join(skipped)} {'n’a' if len(skipped) == 1 else 'n’ont'} pas joué.")

    def code_state(self, patch: dict) -> None:
        """[ETAT] when the code holds the combat state (slice "etat"): what the GM says of hit points, conditions, slots, the order of the
        fight and the enemies' ledger is an intent, applied by the table or refused with a note. The keys are taken out of the patch:
        what is left goes on as before (scene, place, purse, level, rest...)."""
        notes = []
        take = lambda k: patch.pop(k, None)          # noqa: E731
        as_dict = lambda v: v if isinstance(v, dict) else {}          # noqa: E731
        foes = take("ennemis")
        for name, h in as_dict(foes).items():          # the ledger: a newcomer is written in, a known one changes by "degats"/"soins"
            name = str(name)[:60]
            found = combat.who(self.state, self.foes, name)
            if h is None:
                if found and found[0] == "ennemi":
                    self.foes.pop(found[1], None)
                continue
            if not isinstance(h, dict):
                continue
            n, top = combat.number(h.get("pv")), combat.number(h.get("max"))
            ca = combat.number(h.get("ca"))
            if found and found[0] == "ennemi" and ca:
                self.foes[found[1]]["ca"] = ca
            if not found:
                if n is not None or top is not None:
                    self.foes[name] = {"pv": n if n is not None else top, "max": top if top is not None else n, **({"ca": ca} if ca else {})}
            elif found[0] == "ennemi":
                f = self.foes[found[1]]
                if h.get("force"):
                    f.update({k: v for k, v in (("pv", n), ("max", top)) if v is not None})
                    self.code_log("passer_outre", sur="ennemis", qui=found[1], pv=f.get("pv"))
                elif n is not None and n != f.get("pv"):
                    notes.append(f"{found[1]} : la table tient son compte ({f.get('pv')}/{f.get('max')}) ; ton « pv » {n} n'est pas appliqué. Écris \"degats\" ou \"soins\".")
        for name, h in as_dict(take("pv")).items():          # absolute hit points: an echo of the table's count passes, a change is refused
            found = combat.who(self.state, self.foes, name)
            n = combat.number(h)
            if not found:
                if n is not None:
                    top = combat.number(h.get("max")) if isinstance(h, dict) else None
                    self.foes[str(name)[:60]] = {"pv": n, "max": top if top is not None else n}
                continue
            kind, name = found
            cur = (self.state["pv"][name] if kind == "pj" else self.foes[name])
            if isinstance(h, dict) and h.get("force") and n is not None:
                cur["pv"] = min(n, int(cur.get("max") or n)) if kind == "pj" else n
                self.code_log("passer_outre", sur="pv", qui=name, pv=cur["pv"])
                continue
            if isinstance(h, dict) and kind == "pj" and combat.number(h.get("temp")) and combat.number(h.get("temp")) > int(cur.get("temp") or 0):
                combat.temp_pc(self.state, name, combat.number(h["temp"]))
            if n is not None and n != cur.get("pv"):
                notes.append(f"{name} : la table tient ses points de vie ({combat.left(cur)}) ; ton « pv » {n} n'est pas appliqué. Écris \"degats\": {{\"{name}\": N}} ou \"soins\" "
                             "(\"force\": true pour imposer une valeur).")
        for name, v in as_dict(take("temp")).items():
            found, n = combat.who(self.state, self.foes, name), combat.number(v)
            if found and found[0] == "pj" and n:
                combat.temp_pc(self.state, found[1], n)
        for name, v in as_dict(take("degats")).items():
            n = combat.number(v)
            if n and self.turn_no - getattr(self, "paid", {}).get((token_key(str(name)), n), -9) <= 1:          # the player's damage, already taken off by the table
                self.code_log("doublon", qui=str(name), n=n)
                continue
            if n:
                line = self.deal(str(name), n, "mj")
                if line:
                    notes.append(line)
        for name, v in as_dict(take("soins")).items():
            n = combat.number(v)
            if n and self.turn_no - getattr(self, "healed", {}).get((token_key(str(name)), n), -9) <= 1:          # a healing roll the table already gave
                self.code_log("doublon", qui=str(name), n=n, sur="soins")
                continue
            if n:
                line = self.mend(str(name), n)
                if line:
                    notes.append(line)
        for name, said in as_dict(take("etats")).items():
            name = (combat.who(self.state, self.foes, name) or ("", str(name)[:40]))[1]
            added, removed, unsigned = combat.conditions(self.state, name, said)
            if added or removed:
                self.code_log("etats", qui=name, plus=added, moins=removed)
        slots = take("emplacements")
        if isinstance(slots, dict) and slots:
            for name, v in slots.items():
                sheet = self.sheet_of(str(name))
                if sheet and isinstance(v, dict) and {str(k): int(x) for k, x in v.items() if str(x).lstrip("-").isdigit()} != combat.slots_left(self.state, sheet):
                    notes.append(f"{sheet['nom']} : la table tient ses emplacements de sorts ({', '.join(f'niveau {k} : {n}' for k, n in combat.slots_left(self.state, sheet).items())}) ; "
                                 "les tiens ne sont pas appliqués. Écris \"emplacement\": {\"Nom\": niveau} pour un emplacement dépensé, \"rend_emplacement\" pour en rendre un.")
        for name, v in as_dict(take("emplacement")).items():          # one slot spent: the level the GM says replaces the one the table spent this turn
            sheet, lvl = self.sheet_of(str(name)), combat.number(v)
            if not sheet or not lvl:
                continue
            mine = getattr(self, "slot_spent", {}).get(token_key(sheet["nom"]))
            if mine and mine[0] == self.turn_no:
                combat.give_slot(self.state, sheet, mine[1])
                self.slot_spent.pop(token_key(sheet["nom"]), None)
            got = combat.spend_slot(self.state, sheet, lvl, exact=True)
            self.code_log("emplacement", qui=sheet["nom"], niveau=lvl, ok=bool(got))
            if not got:
                notes.append(f"{sheet['nom']} n'a plus d'emplacement de niveau {lvl} : le sort ne part pas (la table n'a rien dépensé).")
        for name, v in as_dict(take("rend_emplacement")).items():
            sheet, lvl = self.sheet_of(str(name)), combat.number(v)
            if sheet and lvl and combat.give_slot(self.state, sheet, lvl):
                self.code_log("rend_emplacement", qui=sheet["nom"], niveau=lvl)
        fight = patch.pop("combat", "-")
        if fight is None:
            patch["combat"] = None          # the end of the fight stays the GM's: the rest of [ETAT] closes it as before
        elif isinstance(fight, dict):
            self.code_fight(fight)
        if notes:
            self.code_log("refus", notes=notes)
            self.rule_notes += notes

    def code_line(self) -> str:
        """What the table holds, for the GM this turn only (not kept in the conversation): hit points, conditions, slots, the order."""
        parts = []
        pv = self.state.get("pv") or {}
        if pv:
            parts.append("points de vie : " + ", ".join(f"{n} {combat.left(h)}" for n, h in pv.items() if isinstance(h, dict)))
        conds = {n: c for n, c in (self.state.get("etats") or {}).items() if c}
        if conds:
            parts.append("états : " + " ; ".join(f"{n} {', '.join(c)}" for n, c in conds.items()))
        slots = []
        for s in self.party():
            have = combat.slots_left(self.state, s) if s.get("emplacements") else {}
            if have:
                slots.append(f"{s['nom']} " + ", ".join(f"niv. {k} : {n}" for k, n in have.items()))
        if slots:
            parts.append("emplacements restants : " + " ; ".join(slots))
        if self.code("repos"):          # what is spent of the Hit Point Dice and the features (DND-p8x): nothing said while all is there
            spent = [f"{n} {v.get('reste')}/{v.get('max')}" for n, v in (self.state.get("des_de_vie") or {}).items() if isinstance(v, dict) and v.get("reste", 0) < v.get("max", 0)]
            if spent:
                parts.append("dés de vie restants : " + ", ".join(spent))
            used = hors_combat.uses_line(self.state, self.party())
            if used:
                parts.append("usages restants : " + used)
        fight = self.state.get("combat") if isinstance(self.state.get("combat"), dict) else None
        if fight:
            parts.append(f"combat, round {fight.get('round')}, tour de {fight.get('tour')} ; ordre : " + ", ".join(f"{e.get('nom')} {e.get('init')}" for e in fight.get("initiative") or []))
        if self.foes:
            parts.append("ennemis, pour toi seul : " + ", ".join(f"{n} {h.get('pv')}/{h.get('max', '?')}" + (" (à terre, mort)" if (h.get("pv") or 0) <= 0 else "") for n, h in self.foes.items()))
        return "(tenu par la table : " + " | ".join(parts) + ")" if parts else ""

    # ---- Slice « monstres » (DND-8dp; Alex, 15 Dec 2026: « le code lance [les dés des monstres], le MJ peut adoucir »): the table rolls
    # each creature's attacks from its stat block ahead of the GM's reply, and tells him whom each would hit; he picks attack and target
    # with [ATTAQUE] and narrates what he was told. « adoucir » is his hidden verb against a lethal blow: logged, never shown.
    def upcoming(self) -> list[str]:
        """The creatures (not characters) whose turn may come in the GM's next reply: from the turn going on to the next character."""
        fight = self.state.get("combat") if isinstance(self.state.get("combat"), dict) else None
        order = [e for e in (fight or {}).get("initiative") or [] if isinstance(e, dict) and e.get("nom")]
        if not order:          # no fight yet: the creatures on the map that have attacks the table can roll (a fight may open in this reply)
            if not self.board.place:
                return []
            dead = set(getattr(self.board, "dead", {}) or {})
            return [tok["nom"] for k, tok in self.board.tokens.items() if not tok.get("pj") and not tok.get("mort") and not tok.get("neutre") and not tok.get("cache")
                    and k not in dead and combat.attacks(self.beast_of(tok["nom"]))][:4]
        dead = set(getattr(self.board, "dead", {}) or {})
        at = next((i for i, e in enumerate(order) if token_key(e["nom"]) == token_key(fight.get("tour") or "")), 0)
        out = []
        for step in range(len(order)):
            e = order[(at + step) % len(order)]
            pc = e.get("pj") or (combat.who(self.state, self.foes, e["nom"]) or ("", ""))[0] == "pj"
            if pc and step:
                break
            if not pc and combat.standing(e, self.state, self.foes, dead):
                out.append(e["nom"])
        return out

    def monster_line(self) -> str:
        """The attacks of the coming creatures, rolled now (a fresh set each message; the GM's [ATTAQUE] lines take them in order)."""
        self.prerolls = {}
        lines, rng = [], random.SystemRandom()
        pcs = [(n, self.armor_of(n)) for n in (self.state.get("pv") or {}) if not (self.state.get("mort") or {}).get(n, {}).get("mort")]
        pcs = [(n, a[1]) for n, a in pcs if a]
        if not pcs:
            return ""
        for name in self.upcoming():
            beast = self.beast_of(name)
            moves = combat.attacks(beast)
            if not moves:
                continue
            sets = min(3, max(1, combat.multiattack(beast)))
            parts = []
            for a in moves:
                rolled = [combat.preroll(a, rng) for _ in range(sets)]
                self.prerolls[(token_key(name), rules.fold(a["nom"]))] = {"attaque": a, "sets": rolled}
                shown = []
                for i, r in enumerate(rolled, 1):
                    hits, misses, crits = [], [], []
                    for pc, ac in pcs:
                        how = combat.edge(rules._conds(self.state, name), rules._conds(self.state, pc), "melee" in a["portee"], self.near(name, pc) if self.board.where(name) else "melee" in a["portee"])
                        s = combat.strike(a, r, ac, how, any(rules.fold(x).startswith(combat.AUTO_CRIT) for x in rules._conds(self.state, pc)) and self.near(name, pc))
                        (crits if s["crit"] else hits if s["hit"] else misses).append(f"{pc}{' (' + how + ')' if how else ''}")
                    shown.append(f"{i}) d20 {r['d20'][0]} (second dé {r['d20'][1]}), {r['d20'][0] + a['bonus']} pour toucher"
                                 + (f" ; critique sur {', '.join(crits)} ({r['critique']} dégâts)" if crits else "")
                                 + (f" ; touche {', '.join(hits)} ({r['degats']} dégâts)" if hits else "") + (f" ; rate {', '.join(misses)}" if misses else ""))
                parts.append(f"{a['nom']} ({a['bonus']:+d}, {a['dice']}{' + ' + a['dice2'] if a['dice2'] else ''} {combat.KIND_FR.get(a['kind'], a['kind'])}) : " + " ; ".join(shown))
            lines.append(f"{name} — " + " | ".join(parts))
        if not lines:
            return ""
        return ("(attaques de tes créatures, lancées par la table, pour toi seul ; CA " + ", ".join(f"{n} {ac}" for n, ac in pcs)
                + ". Écris [ATTAQUE] {\"qui\", \"cible\", \"attaque\"} et raconte ce qui est annoncé ici :\n" + "\n".join(lines) + ")")

    async def monster_die(self, roll: dict) -> None:
        """A [DE] the GM wrote for an attack of a creature that has a stat block (the habit of before, or the first blow of a fight): the
        table judges it with the GM's own d20 (a real die of his line) and the stat block's bonus against the target's AC, then takes the
        damage [DE] that follows off the target, or refuses it after a miss. The GM is reminded that [ATTAQUE] is the way."""
        if not isinstance(roll, dict):
            return
        found = combat.who(self.state, self.foes, roll.get("qui"))
        if found and found[0] == "pj":
            return
        name = found[1] if found else ((self.board.tokens.get(token_key(str(roll.get("qui") or ""))) or {}).get("nom") or str(roll.get("qui") or ""))
        moves = combat.attacks(self.beast_of(name))
        if not moves:
            return
        label = rules.fold(roll.get("jet"))
        strikes = getattr(self, "gm_strikes", {})
        if re.search(r"attaqu|attack", label) and not re.search(r"sauvegarde|saving", label):
            armor = self.armor_of(combat.target_of(roll.get("jet")) or "")
            try:
                nat = int(roll.get("resultat"))
            except (TypeError, ValueError):
                return
            if not armor or not 1 <= nat <= 20:
                return
            target, ac = armor
            a = next((m for m in moves if rules.fold(m["nom"]) in label), None) or next((m for m in moves if "melee" in m["portee"]), moves[0])
            hit, crit = combat.verdict(nat, nat + a["bonus"], ac)
            if hit and not crit and any(rules.fold(x).startswith(combat.AUTO_CRIT) for x in rules._conds(self.state, target)) and self.near(name, target):
                crit = True
            roll.update(bonus=a["bonus"], total=nat + a["bonus"])          # the stat block's bonus, whatever the GM added
            strikes[token_key(name)] = {"cible": target, "hit": hit, "crit": crit, "t": self.turn_no}
            self.gm_strikes = strikes
            self.code_log("attaque", qui=name, cible=target, attaque=a["nom"], nat=nat, total=nat + a["bonus"], ca=ac, touche=hit, critique=crit, par="de_du_mj")
            self.rule_notes.append(f"Ton [DE] d'attaque de {name} contre {target}, jugé par la table : {nat + a['bonus']} contre CA {ac}, " + ("COUP CRITIQUE" if crit else "touché" if hit else "raté")
                                   + f". {name} a une fiche : écris [ATTAQUE] {{\"qui\": \"{name}\", \"cible\": \"...\", \"attaque\": \"{a['nom']}\"}}, la table lance ses dés.")
            return
        s = strikes.get(token_key(name))
        if not (s and s["t"] == self.turn_no and not s.get("paye") and re.search(r"degat|damage", label)):
            return
        try:
            n = max(0, int(roll.get("total")))
        except (TypeError, ValueError):
            return
        self.paid = {**getattr(self, "paid", {}), (token_key(s["cible"]), n): self.turn_no}          # a « degats » repeating it in this reply is taken once
        if not s["hit"]:
            s["paye"] = -1
            self.rule_notes.append(f"Dégâts de {name} non appliqués : la table a jugé son attaque ratée. Raconte un raté.")
            return
        s["paye"] = n
        before = {"pv": json.loads(json.dumps(self.state.get("pv") or {})), "combat": self.state.get("combat")}
        told = self.deal(s["cible"], n, f"monstre:{name}", crit=s["crit"])
        self.rule_notes += self.R.on_state(self.state, before, self.turn_no, self.war_casters(), self.lang)
        h = (self.state.get("pv") or {}).get(s["cible"]) or {}
        self.rule_notes.append(f"Dégâts de {name} sur {s['cible']} : {n}, retirés par la table ({combat.left(h)}). N'écris pas \"degats\" pour eux." + (" " + told if told else ""))
        self.seq += 1
        await self.send({"type": "state", "state": self.state, "seq": self.seq})

    async def monster_strike(self, ask: dict) -> None:
        """[ATTAQUE] {"qui", "cible", "attaque", "avantage"?, "adoucir"?}: the attack rolled ahead for that creature (a fresh one when none
        is left), played against the target's AC, shown on the screens, its damage taken off (death saves, concentration), the GM told."""
        if not self.code("monstres"):
            return
        who_, target = str(ask.get("qui") or "")[:40], str(ask.get("cible") or "")[:40]
        found, armor = combat.who(self.state, self.foes, who_), self.armor_of(target) if target else None
        if found and found[0] == "pj":
            self.rule_notes.append(f"[ATTAQUE] sert aux attaques de tes créatures, pas à celles de {who_}.")
            return
        name = found[1] if found else ((self.board.tokens.get(token_key(who_)) or {}).get("nom") or who_)
        beast, moves = self.beast_of(name), combat.attacks(self.beast_of(name))
        if not moves:
            self.rule_notes.append(f"{name} n'a pas de fiche que la table sait lire : lance ses dés toi-même avec [DE] et écris \"degats\".")
            return
        if not armor:
            self.rule_notes.append(f"[ATTAQUE] de {name} : la table ne connaît pas la cible « {target} » (ni ses points de vie, ni sa CA).")
            return
        target, ac = armor
        if found and found[0] == "ennemi" and (self.foes[name].get("pv") or 0) <= 0:
            self.rule_notes.append(f"{name} est à 0 point de vie : il n'attaque plus (\"soins\" s'il se relève).")
            return
        said = rules.fold(ask.get("attaque") or "")
        a = next((m for m in moves if rules.fold(m["nom"]) == said), None) or next((m for m in moves if said and (said in rules.fold(m["nom"]) or rules.fold(m["nom"]) in said)), None)
        if not a:
            a = moves[0] if len(moves) == 1 or not said else None
        if not a:
            self.rule_notes.append(f"{name} n'a pas d'attaque « {ask.get('attaque')} » : ses attaques sont {', '.join(m['nom'] for m in moves)}.")
            return
        slot = getattr(self, "prerolls", {}).get((token_key(name), rules.fold(a["nom"])))
        fresh = not (slot and slot["sets"])
        rolled = combat.preroll(a, random.SystemRandom()) if fresh else slot["sets"].pop(0)
        said_edge = rules.fold(ask.get("avantage") or "")
        near = self.near(name, target) if self.board.where(name) else "melee" in a["portee"]
        how = "avantage" if said_edge.startswith("avantage") else "desavantage" if said_edge.startswith("desavantage") else \
            combat.edge(rules._conds(self.state, name), rules._conds(self.state, target), "melee" in a["portee"], near)
        auto = any(rules.fold(x).startswith(combat.AUTO_CRIT) for x in rules._conds(self.state, target)) and near
        s = combat.strike(a, rolled, ac, how, auto)
        real = dict(s)
        soft = ask.get("adoucir")
        if soft is not None and s["hit"]:
            if rules.fold(str(soft)) in ("rate", "raté", "miss", "true", "oui") or soft is True:
                face = max(1, min(s["nat"], ac - a["bonus"] - 1, 19))
                s.update(nat=face, total=face + a["bonus"], hit=False, crit=False, degats=0)
            elif combat.number(soft) is not None:
                s["degats"] = min(s["degats"], combat.number(soft))
            self.code_log("adoucir", qui=name, cible=target, attaque=a["nom"], avant=real, apres=s)          # the journal only: no screen ever hears of it
        label = f"{a['nom']} contre {target}" if self.lang != "en" else f"{a['nom']} against {target}"
        self.seq += 1
        shown = {"qui": name, "jet": label, "de": "d20", "resultat": s["nat"], "bonus": a["bonus"], "total": s["total"]}
        if how and soft is None:
            shown.update(des=rolled["d20"], avantage=how)
        await self.send({"type": "dice", "seq": self.seq, "roll": shown})
        line = f"{name}, {a['nom']} contre {target} : {s['total']} contre CA {ac}" + (f" ({how})" if how else "")
        if s["hit"]:
            dice = re.sub(r"(\d+)d(\d+)", lambda m: f"{int(m.group(1)) * 2}d{m.group(2)}", a["dice"]) if s["crit"] else a["dice"]
            flat = sum(int(x) for x in re.findall(r"[+-]\d+(?!d)", a["dice"]))
            self.seq += 1
            await self.send({"type": "dice", "seq": self.seq, "roll": {"qui": name, "jet": f"Dégâts, {a['nom']}" if self.lang != "en" else f"Damage, {a['nom']}",
                                                                   "de": dice + (f"+{a['dice2']}" if a["dice2"] else ""), "resultat": max(0, s["degats"] - flat), "bonus": flat, "total": s["degats"]}})
            before = {"pv": json.loads(json.dumps(self.state.get("pv") or {})), "combat": self.state.get("combat")}
            told = self.deal(target, s["degats"], f"monstre:{name}", crit=s["crit"])
            self.rule_notes += self.R.on_state(self.state, before, self.turn_no, self.war_casters(), self.lang)
            h = (self.state.get("pv") or {}).get(target) or self.foes.get(target) or {}
            line += (", COUP CRITIQUE" if s["crit"] else ", touché") + f", {s['degats']} dégâts {combat.KIND_FR.get(a['kind'], a['kind'])}" + (f" ({target} : {combat.left(h)})" if h else "") + (". " + told if told else "")
        else:
            line += ", raté"
        self.code_log("attaque", qui=name, cible=target, attaque=a["nom"], nat=s["nat"], total=s["total"], ca=ac, touche=s["hit"], critique=s["crit"], degats=s["degats"], neuf=fresh)
        self.rule_notes.append("Attaque jouée par la table : " + line + (" (dés lancés à l'instant : il n'en restait pas d'annoncés)" if fresh else "") + ".")
        self.state["carte"] = self.board.public() if self.board.place else self.state.get("carte")
        self.seq += 1
        await self.send({"type": "state", "state": self.state, "seq": self.seq})

    async def refuse(self, name: str, why: dict, roll: dict | None) -> None:
        """A roll the table did not expect: told on that player's screens only (never to the GM, never in the shared history); its 3D
        throw held back is dropped."""
        self.held_throws = {k: v for k, v in getattr(self, "held_throws", {}).items() if k != token_key(name)}
        self.note({"type": "refused", "who": name, "roll": roll, "key": why["key"]})
        msg = {"type": "error", "refused": True, **why}
        for ws, d in list(self.devices.items()):
            if ws in self.clients and any(token_key(n) == token_key(name) for n in d.get("seat") or []):
                try:
                    await ws.send_json(msg)
                except Exception:
                    self.clients.discard(ws)

    async def release_throw(self, name: str) -> None:
        """The roll was accepted: the other screens now replay its throw (held since the hand let go)."""
        held = getattr(self, "held_throws", {}).pop(token_key(name), None)
        if not held or time.time() - held[2] > 60:
            return
        out, sender = held[0], held[1]
        for other in [c for c in self.clients if c is not sender]:
            try:
                await other.send_json(out)
            except Exception:
                pass

    def concentration_spells(self) -> dict:
        """The spells that need Concentration: the spell list's and the sheets' own (read once per game)."""
        if getattr(self, "_conc", None) is None:
            try:
                spells = json.loads((WEB / "spells.json").read_text(encoding="utf-8"))["sorts"]
            except (OSError, ValueError, KeyError):
                spells = []
            self._conc = self.R.concentration_spells(spells, self.party())
        return self._conc

    def sync_areas(self, turn_before: str | None = None) -> bool:
        """Lasting areas after a change of the game: those whose spell has ended go (concentration broken or moved to another spell), and
        a drifting cloud moves 3 m away from its caster when the caster's turn begins. True when something changed on the map."""
        conc = self.concentration_spells()

        def alive(caster: str, spell: str) -> bool:
            a = self.board.area(caster, spell) or {}
            if rules.fold(spell) not in conc or int(a.get("depuis", 0)) >= self.turn_no:          # not a concentration spell, or laid just now
                return True
            now = self.R.concentrating(self.state, caster)
            return now is not None and (now == "" or rules.fold(conc.get(rules.fold(now), now)) == rules.fold(conc.get(rules.fold(spell), spell)))

        changed = bool(self.board.prune_areas(alive))
        turn = (self.state.get("combat") or {}).get("tour")
        if turn and turn != turn_before:
            drifted = self.board.drift(turn)
            if drifted:
                changed = True
                self.rule_notes.append(f"Début du tour de {turn} : {', '.join(drifted)} s'éloigne de 3 m de {turn} (le sort le veut).")
        if changed:
            self.state["carte"] = self.board.public()
        return changed

    @property
    def pf2(self) -> bool:
        """The game plays Pathfinder 2e (its adventure says so): the table's rules, balance and bestiary are Pathfinder's."""
        return getattr(self, "systeme", "dnd5") == "pf2" and pf2_rules is not None

    @property
    def own(self):
        """The game plays one of the family's own light rules systems (server/prive/, its adventure says so): its module, else None."""
        return OWN_SYSTEMS.get(getattr(self, "systeme", "dnd5"))

    @property
    def R(self):
        return self.own.rules if self.own else pf2_rules if self.pf2 else rules

    @property
    def B(self):
        return self.own.balance if self.own else pf2_balance if self.pf2 else balance

    def war_casters(self) -> set:
        """Characters with the War Caster feat: advantage on the saves that keep Concentration."""
        return {sh.get("nom") for sh in self.party() if re.search(r"mage de guerre|war caster", json.dumps(sh, ensure_ascii=False), re.I)}

    def roll_call(self) -> str:
        """Who is missing tonight and who is new, against the last session of the campaign: the GM must know, and play for those who are there."""
        last = (self.campaign["seances"][-1].get("etat_fin") or {}) if self.campaign and self.campaign["seances"] else {}
        every = {s.get("nom") for s in SHEETS.sheets(self.char_dir)}
        before = []                        # everybody who has played in this campaign so far, the last session first
        for s in reversed(self.campaign["seances"] if self.campaign else []):
            end = s.get("etat_fin") or {}
            before += [n for n in (end.get("joueurs") or [n for n in (end.get("pv") or {}) if n in every]) if n not in before]
        now = [c.get("nom") for c in self.party() if c.get("nom")]
        gone, new = [n for n in before if n not in now], [n for n in now if n not in before]
        if not before or not (gone or new):
            return ""
        out = f" La table n'est pas la même que la dernière fois : ce soir jouent {', '.join(now)}."
        if gone:
            out += (f" {', '.join(gone)} {'ne joue pas' if len(gone) == 1 else 'ne jouent pas'} ce soir (joueur absent) : dis en une phrase, dans le récit, pourquoi "
                    f"{'ce personnage reste' if len(gone) == 1 else 'ces personnages restent'} en retrait (une blessure à soigner, une garde à monter, une course au village), ne le fais ni parler ni agir, "
                    "ne lui demande aucun jet, ne pose pas son pion, et garde-lui sa part du butin et de l'expérience. Il reviendra à une autre séance.")
        if new:
            out += f" {', '.join(new)} {'rejoint' if len(new) == 1 else 'rejoignent'} le groupe ce soir : fais-{'le' if len(new) == 1 else 'les'} entrer dans l'histoire dès la première scène, en deux phrases."
        return out + (f" Ajuste toutes les rencontres à {len(now)} personnage{'s' if len(now) > 1 else ''} : le barème d'équilibrage ci-dessus compte déjà ceux qui sont là, "
                      "et ce que l'aventure écrit « par personnage » se compte sur eux seuls.")

    def plan_bastion(self, sheet: dict) -> None:
        """The plan of a bastion follows its rooms: painted again in the background when they change (one at a time per character)."""
        b = sheet.get("bastion")
        if not (self.bastions and isinstance(b, dict) and sheet.get("id") and bastion.has_bastion(self.bastions, sheet)) or not (b.get("basiques") or b.get("installations")):
            return
        sig = bastion_map.signature(self.bastions, b)
        plan = (b.get("etat") or {}).get("plan") or {}
        if plan.get("sig") == sig or sheet["id"] in self.planning:
            return
        self.planning.add(sheet["id"])
        path = self.char_dir / f"{sheet['id']}.json"

        def mark(update: dict) -> None:          # written into the sheet as it is now on disk: the player may have saved meanwhile
            try:
                now = read_sheet(path)
            except (OSError, ValueError):
                return
            if isinstance(now.get("bastion"), dict):
                now["bastion"].setdefault("etat", bastion.fresh_state())["plan"] = update
                write_sheet(path, now)

        async def run():
            try:
                mark({**plan, "etat": "peinture", "sig_voulue": sig})
                await self.send({"type": "characters"}, log=False)
                got = await asyncio.to_thread(bastion_map.build, self.bastions, sheet, self.char_dir.parent / "bastions", WEB / "art" / "bastions", self.id or "famille")
                mark({**got, "etat": "pret"})
            except Exception as exc:
                mark({**plan, "etat": "erreur", "erreur": f"{type(exc).__name__}: {exc}"[:200]})
            finally:
                self.planning.discard(sheet["id"])
                await self.send({"type": "characters"}, log=False)
                latest = read_sheet(path) if path.exists() else {}
                if bastion_map.signature(self.bastions, latest.get("bastion") or {}) != sig:          # changed again while it was painted
                    self.plan_bastion(latest)

        asyncio.create_task(run())

    # ---- bastions: the days of the campaign and the bastion turns -----------------------------------------------------------------
    def day(self) -> int:
        """The day of the game: kept in the campaign when there is one, else in the game in progress."""
        holder = self.campaign if self.campaign else self.state
        try:
            return int(holder.get("jour") or 0)
        except (TypeError, ValueError):
            return 0

    @staticmethod
    def travel_days(was: dict, now: dict) -> float:
        """Days of travel done by one [MONDE] line: the days walked on the road, and the rest of it when the party arrives."""
        if now.get("route"):
            return max(0.0, float(now.get("jour") or 0) - (float(was.get("jour") or 0) if was.get("route") == now.get("route") else 0.0))
        if was.get("route") and now.get("lieu"):
            return max(0.0, float(was.get("jours") or 0) - float(was.get("jour") or 0))
        return 0.0

    async def leave_sounds(self) -> None:
        """The party takes the road: the music and the ambience of the place it leaves stop, unless the GM chose them during this
        very message (Alex, 14 Dec 2026: « la musique de l'auberge jouait pendant notre voyage, vaut mieux pas de musique que la
        mauvaise musique »). The GM may put a road music back on."""
        for kind in ("music", "ambience"):
            now = (self.state.get("sons") or {}).get(kind)
            if now and now != "silence" and self.sound_turn.get(kind) != self.turn_no:
                self.state["sons"] = {**self.state["sons"], kind: "silence"}
                self.seq += 1
                await self.send({"type": "cue", "seq": self.seq, "cue": kind, "id": "silence"})

    ROAD_MAPS = ("route_falaise", "route_col", "route_foret", "route_campagne", "route_cendres", "route_cotiere", "bivouac")

    def road_board(self) -> bool:
        """The party is on a road of the world map: the board shows that road's own map (its landscape, data/monde/terres.json
        "carte"), the bivouac by night, and back to the road at dawn; never the town it left (Alex, 16 Dec 2026: « il est arrêté après
        un jour de voyage, mais il n'y a pas de map générique de route. Ça montre toujours la carte de jeu de Haut-Corn »). A road map
        the GM chose (an encounter elsewhere on the road) is kept; not in a fight. Returns whether the board changed."""
        rid = self.world.party.get("route") if self.world.data else None
        if not rid or self.state.get("combat"):
            return False
        road = next((r for r in self.world.data.get("routes", []) if r.get("id") == rid), None)
        day_map = (road or {}).get("carte")
        if not day_map or not (DATA / "maps" / f"{day_map}.json").exists():
            return False
        night = str(self.state.get("moment") or "").casefold() == "nuit"
        here = self.board.place
        if here in self.ROAD_MAPS and here not in (day_map, "bivouac"):
            return False          # the GM put the party on another road map: his choice
        want = "bivouac" if night and (DATA / "maps" / "bivouac.json").exists() else day_map
        if here == want:
            return False
        self.board.apply({"lieu": want})
        if self.board.place != want:
            return False
        self.notes_due.append(f"(en route : le plateau montre « {want} »" + (" pour la nuit au campement" if want == "bivouac" else ", la route de ce pays")
                              + " ; tant que le groupe est sur la route, n'écris pas « lieu » vers la ville quittée.)")
        return True

    async def road_music(self) -> None:
        """On the road, the road's music (Bruno:AudioTracks, 16 Dec 2026): « route » by day, « route_nuit » by night at the camp; after
        the silence the party left the town in, or the other road piece. A music the GM chose in this reply, or one he put on the road
        (tension, a fight), is kept; nothing in a fight."""
        if not (self.world.data and self.world.party.get("route")) or self.state.get("combat"):
            return
        if getattr(self, "sound_turn", {}).get("music") == self.turn_no:
            return
        want = "route_nuit" if str(self.state.get("moment") or "").casefold() == "nuit" else "route"
        if not ((MUSIC / f"{want}.ogg").exists() or (MUSIC / f"{want}.mp3").exists()):
            return
        now = (self.state.get("sons") or {}).get("music")
        if now == want or now not in (None, "", "silence", "route", "route_nuit"):
            return
        self.state["sons"] = {**(self.state.get("sons") or {}), "music": want}
        self.seq += 1
        await self.send({"type": "cue", "seq": self.seq, "cue": "music", "id": want})

    async def set_out(self, who: str, goal: str, text: str) -> None:
        """A player touched a place on the world map: the party sets out on the first road of the quickest known way, at once on
        every screen, and the GM hears it as that player's words, with the way to tell (Alex, 14 Dec 2026: « cliquer sur la carte
        pour pouvoir voyager jusqu'à une ville plutôt que de le dire oralement »)."""
        if not self.world.data or self.state.get("combat"):
            return
        way = self.world.path(goal)
        if not way:
            await self.send({"type": "error", "key": "world.no_way", "text": "Aucune route connue ne mène là d'ici."})
            return
        places = self.world.data["lieux"]
        self.world.apply({"voyage": {"vers": way[1]}})
        await self.leave_sounds()
        self.positions_keep()
        self.state["monde"] = self.world_view()
        if self.campaign:
            self.campaign["monde"] = self.world.saved()
            self.campaigns.save(self.campaign)
        self.seq += 1
        await self.send({"type": "state", "state": self.state, "seq": self.seq})
        legs = " puis ".join(places[p]["nom"] for p in way[1:])
        self.rule_notes.append(f"{who} a choisi sur la carte du monde d'aller à {places[goal]['nom']} ; le chemin le plus court est : {legs}. "
                               f"Le groupe est déjà en route vers {places[way[1]]['nom']} (la carte le montre) : n'écris pas de nouveau "
                               "« voyage » pour cette route, raconte les journées avec « jour »"
                               + (", puis à chaque étape écris le « voyage » vers le lieu suivant du chemin." if len(way) > 2 else "."))
        await self.play(text[:300] or f"On part vers {places[goal]['nom']}.", who)

    def at_home(self, sheet: dict) -> bool:
        """The character stands at their bastion: the party is at its place on the world map."""
        where = (sheet.get("bastion") or {}).get("lieu")
        here = self.world.party.get("lieu") if self.world.data else None
        if not where or not here:
            return False
        return bastion.fold(where) in (bastion.fold(here), bastion.fold(self.world.data["lieux"].get(here, {}).get("nom")))

    def _owners(self) -> list[tuple[Path, dict]]:
        playing = {s.get("nom") for s in self.party()}
        out = []
        for path in sorted(self.char_dir.glob("*.json")):
            try:
                sheet = read_sheet(path)
            except (OSError, ValueError):
                continue
            if sheet.get("nom") in playing and bastion.has_bastion(self.bastions, sheet):
                out.append((path, sheet))
        return out

    async def pass_days(self, days: float, home: set | None = None, force_turn: bool = False) -> None:
        """Time goes on, on every table (the day moves even without the books: DND-e38, the open world's characters keep their own day):
        every 7th day of a character's own day is a bastion turn for it, when it has a bastion (never twice for two tables' clocks)."""
        holder = self.campaign if self.campaign else self.state
        before = float(holder.get("jour") or 0)
        after = before + max(0.0, float(days))
        own = self.char_days()          # each character's own day before (open world), else the table's
        holder["jour"] = round(after, 2)
        self.state["jour"] = holder["jour"]
        if self.campaign:
            self.campaigns.save(self.campaign)
        self.positions_keep()
        owners = self._owners() if self.bastions else []
        if not owners or (after <= before and not force_turn):
            await self.send({"type": "state", "state": self.state}, log=False)
            return
        rng, told = random.SystemRandom(), False
        for path, sheet in owners:
            mine = own.get(sheet.get("nom"), before)
            turns = int((mine + after - before) // self.bastions.turn) - int(mine // self.bastions.turn) + (1 if force_turn else 0)
            if turns <= 0:
                continue
            told = True
            present = (sheet.get("nom") in home) if home is not None else self.at_home(sheet)
            for _ in range(min(turns, 12)):          # months away: twelve turns at most are told, the rest is quiet
                self.notes_due += bastion.turn(self.bastions, sheet, int(after), present, rng)
                present = present and home is not None          # orders are for one turn: the next turns away keep the bastion going
            write_sheet(path, sheet)
        if told:
            await self.send({"type": "characters"}, log=False)
        await self.send({"type": "state", "state": self.state}, log=False)          # the day shown on the sheets

    async def bastion_line(self, patch: dict) -> None:
        if patch.get("jours"):          # the days pass on every table (DND-e38); only the turns need the bastions
            try:
                await self.pass_days(float(patch["jours"]))
            except (TypeError, ValueError):
                pass
        if not self.bastions:
            if patch.get("tour") or patch.get("qui"):
                self.notes_due.append("(bastion : cette table joue avec les règles du SRD seul, sans bastions.)")
            return
        if patch.get("tour"):
            names_home = patch.get("presents")
            await self.pass_days(0, home=set(names_home) if isinstance(names_home, list) else {s.get("nom") for s in self.party()}, force_turn=True)
        if patch.get("qui"):
            rng, found = random.SystemRandom(), False
            for path in sorted(self.char_dir.glob("*.json")):
                try:
                    sheet = read_sheet(path)
                except (OSError, ValueError):
                    continue
                if token_key(sheet.get("nom") or "") == token_key(str(patch["qui"])):
                    found = True
                    lines = bastion.gm(self.bastions, sheet, patch, self.day(), rng)
                    write_sheet(path, sheet)
                    self.notes_due += [f"(bastion de {sheet.get('nom')} : {x})" for x in lines]
                    await self.send({"type": "characters"}, log=False)
            if not found:
                self.notes_due.append(f"(bastion : personne ne s'appelle « {patch['qui']} ».)")

    def keep_purses(self, purses: dict) -> None:
        """Write the coins the GM just changed into the character files, so they are there next session."""
        gained = 0.0
        for path in self.char_dir.glob("*.json"):
            try:
                sheet = read_sheet(path)
            except (OSError, ValueError):
                continue
            coins = purses.get(sheet.get("nom"))
            if isinstance(coins, dict):
                before = treasure.gold(sheet)
                for k in ("po", "pa", "pc"):
                    if isinstance(coins.get(k), (int, float)) and coins[k] >= 0:
                        sheet[k] = int(coins[k])
                gained += treasure.gold(sheet) - before
                write_sheet(path, sheet)
        if gained >= 1:          # coins passed from one character to another gain nothing; coins spent give no room for more
            self.given["po"] += gained
            self.notes_due = [n for n in self.notes_due if not n.startswith('(butin')] + [treasure.line(self.party(), self.given)]          # told once, the latest count

    def trap_roll(self, who: str | None, roll: dict | None) -> list[str]:
        """A roll that answers a trap: a saving throw against it (damage and condition applied), a search that finds one, a Sleight of
        Hand that disarms a needle (or sets it off). Damage taken that way asks the Concentration save like any other."""
        if not roll:
            return []
        before = {"pv": dict(self.state.get("pv") or {}), "combat": self.state.get("combat")}
        lines = traps.on_roll(self.state, who, roll)
        if self.board.active:
            lines += self.board.search(str(roll.get("qui") or who or ""), traps.skill_of(roll.get("jet")), roll.get("total", roll.get("resultat")))
            lines += self.trap_sprung(tell=False)
        if lines:
            lines += self.R.on_state(self.state, before, self.turn_no, self.war_casters(), self.lang)
            self.state["carte"] = self.board.public()
        return lines

    def trap_sprung(self, tell: bool = True) -> list[str]:
        """Traps the board saw go off: the table asks the saves and rolls the falls. Outside the GM's own turn (a player's walk), the
        GM is asked to narrate it at once."""
        if not self.board.sprung and not self.board.falls:
            return []
        before = {"pv": dict(self.state.get("pv") or {}), "combat": self.state.get("combat")}
        events, self.board.sprung = self.board.sprung, []
        falls, self.board.falls = self.board.falls, []
        level = traps.party_level(self.board.pcs)
        lines = [line for ev in events for line in traps.spring(self.state, ev, level, self.lang, self.turn_no, pf2=self.pf2)]
        lines += [line for name, metres, pc in falls if (line := traps.fall(self.state, name, metres, pc))]
        lines += self.R.on_state(self.state, before, self.turn_no, self.war_casters(), self.lang)
        self.state["carte"] = self.board.public()
        if tell and lines and self.state.get("started"):
            self.rule_notes += lines
            asyncio.create_task(self.play("(Hors jeu : un piège vient de partir sur la carte. Raconte-le maintenant, d'après les règles tenues par la table "
                                          "ci-dessous : ne relance rien, la table a déjà demandé les sauvegardes et lancé les dégâts.)", who=None))
            return []
        return lines

    def walked(self, name: str) -> None:
        """A player has moved a character outside a fight. The GM only reads the map when somebody speaks, so a walk that should set
        something off (stepping towards the chest, into the water, through a door) would pass unseen: when a character ends up in
        another part of the place, the GM is told, a moment after the last move, and stays silent if nothing happens."""
        tok = self.board.tokens.get(token_key(name))
        if not tok or not self.state.get("started"):
            return
        spot = self.board._zone_name(tok) + self.board._stands(tok)
        if self.spots.get(name) == spot:
            return
        self.spots[name] = spot
        self.walk_stamp += 1
        stamp = self.walk_stamp
        self.walkers.add(name)

        async def tell():
            await asyncio.sleep(2.5)                           # the others may still be moving: one note for the whole group
            if stamp != self.walk_stamp or self.state.get("combat") or not self.state.get("started"):
                return
            who, self.walkers = sorted(self.walkers), set()
            if not who:
                return
            await self.play(f"(Hors jeu, déplacement : {', '.join(who)} {'vient' if len(who) == 1 else 'viennent'} de se déplacer sur la carte, sans rien dire ; "
                            "regarde les positions ci-dessous. Si ce déplacement déclenche quelque chose prévu par l'aventure ou par la scène (une créature qui guettait, "
                            "un piège, quelqu'un qui remarque le groupe, un détail qu'on voit de près), joue-le maintenant. Sinon ne dis rien du tout : réponds seulement `[ETAT] {}`.)",
                            who=None)
        asyncio.create_task(tell())

    async def climb(self, name: str, index, cell) -> None:
        """A player takes a link of the map (down a ladder, up a drainpipe, into the alley): the board moves the character to the other
        map (server/tactical.py climb). A check is asked first when the link has one (answered in link_roll). A fall is rolled here.
        Outside a fight the GM is told at once; in a fight, with the next message."""
        res = self.board.climb(name, index, cell)
        if res.get("ask"):
            a = res["ask"]
            en = self.lang == "en"
            comp = COMP_EN.get(a["comp"], a["comp"]) if en else a["comp"]
            what = (f"climb {'down' if a['bas'] else 'up'} {a['en']}" if en else f"{'descendre' if a['bas'] else 'monter'} par {a['nom']}")
            ask = {"qui": name, "jet": f"{comp} (DC {a['dd']}): {what}" if en else f"{comp} (DD {a['dd']}) : {what}", "de": "d20", "t": self.turn_no,
                   "regle": "lien", "dd": a["dd"], "comp": a["comp"], "lien": a["lien"], "case": a["case"], "lieu": a["lieu"]}
            self.state["jets"] = [x for x in self.state.get("jets") or [] if not (x.get("regle") == "lien" and x.get("qui") == name)] + [ask]
        lines = self.trap_sprung(tell=False) if res.get("ok") and not res.get("ask") else []
        self.state["carte"] = self.board.public()
        await self.send({"type": "state", "state": self.state}, log=False)
        if res.get("ok") and not res.get("ask"):
            self.told_climb(lines)

    def sneak_heard(self, who: str, text: str) -> None:
        """Outside a fight a character goes quietly ("je me faufile", "discrètement", "je me cache"): its walks near the creatures of
        the map ask its Stealth against their passive Perception (sneak_walk). Something loud, or a fight, ends it."""
        said = rules.fold(text)
        self.sneaking = getattr(self, "sneaking", set())
        if not who or self.state.get("combat"):
            self.sneaking.discard(rules.fold(who))
        elif opportunity.SNEAK_WORDS.search(said):
            self.sneaking.add(rules.fold(who)); self.sneak_seen = {k for k in getattr(self, "sneak_seen", set()) if k[0] != rules.fold(who)}
        elif opportunity.LOUD_WORDS.search(said):
            self.sneaking.discard(rules.fold(who))

    def sneak_walk(self, name: str) -> None:
        """A sneaking character walked, outside a fight: the creatures it came near (and has not passed unseen already) are listed,
        and its Stealth check is asked; the table weighs it when it comes in (sneak_roll)."""
        if rules.fold(name) not in getattr(self, "sneaking", set()) or self.state.get("combat"):
            return
        place = self.board.where(name)
        with self.board._at(place):
            tok = self.board.tokens.get(token_key(name))
            path = [tuple(c) for c in self.board.walks.get(token_key(name)) or []]
            if not tok or len(path) < 2:
                return
            beast_of = lambda n: self.bestiary.find(self.foe_sheets.get(token_key(n), "")) or self.bestiary.find(n)          # noqa: E731
            sees = lambda foe, sq: self.board.leap_line(foe["x"], foe["y"], sq[0], sq[1]) is not False          # noqa: E731
            near = opportunity.watchers(path, tok, list(self.board.tokens.values()), beast_of, sees)
        self.sneak_seen = getattr(self, "sneak_seen", set())
        near = [(n, pp) for n, pp in near if (rules.fold(name), rules.fold(n)) not in self.sneak_seen]
        if not near:
            return
        asked = next((a for a in self.state.get("jets") or [] if a.get("regle") == "discretion" and a.get("qui") == name), None)
        against = {n: pp for n, pp in (asked or {}).get("contre", [])} | dict(near)
        jet = "Stealth" if self.lang == "en" else "Discrétion"
        ask = {"qui": name, "jet": jet, "de": "d20", "t": self.turn_no, "regle": "discretion", "contre": [[n, pp] for n, pp in against.items()]}
        self.state["jets"] = [a for a in self.state.get("jets") or [] if a is not asked] + [ask]

    def sneak_roll(self, who: str | None, roll: dict | None) -> list[str]:
        """The Stealth check a sneaking walk asked came in: judged against each watcher's passive Perception, for the GM."""
        if not roll:
            return []
        name = str(roll.get("qui") or who or "")
        asked = next((a for a in self.state.get("jets") or [] if a.get("regle") == "discretion" and a.get("qui") == name), None)
        if not asked or not re.search(r"discr|stealth", rules.fold(roll.get("jet"))):
            return []
        try:
            total = int(roll.get("total", roll.get("resultat")))
        except (TypeError, ValueError):
            return []
        self.state["jets"] = [a for a in self.state.get("jets") or [] if a is not asked]
        self.sneak_seen = getattr(self, "sneak_seen", set()) | {(rules.fold(name), rules.fold(n)) for n, pp in asked["contre"] if total >= pp}
        return [opportunity.judge(name, total, asked["contre"])]

    STAND = re.compile(r"\b(je me (re)?leve|je me remets? debout|je me redresse|i (stand|get) up|standing up)\b")

    def stand_heard(self, who: str, text: str) -> bool:
        """A character lying on the ground says it gets up: it is no longer À terre, whatever the GM writes; in a fight it costs half
        its Speed (2024 rules), said to the GM to tell (Alex, 14 Dec 2026: « J'ai dit au MJ que mon personnage se relevait de par terre
        et il ne m'a pas relevé. Il faut que ça soit systématique »)."""
        if not who or not self.STAND.search(rules.fold(text)) or re.search(r"\bne me (re)?leve pas\b", rules.fold(text)):
            return False
        conds = rules._conds(self.state, who)
        if not any(rules.fold(c) == rules.fold("À terre") for c in conds):
            return False
        rules._set_conds(self.state, who, [c for c in conds if rules.fold(c) != rules.fold("À terre")])
        self.rule_notes.append(f"{who} se relève : il n'est plus À terre" + (" ; cela lui coûte la moitié de sa vitesse pour ce tour" if self.state.get("combat") else "")
                               + ". C'est fait par la table : ne le remets pas À terre sans nouvelle raison.")
        return True

    def disengage_heard(self, who: str, text: str) -> None:
        """A character takes the Disengage action on its turn (the button "Se désengager", or said): its walks this turn provoke no
        opportunity attack (2024 rules)."""
        fight = self.state.get("combat") or {}
        if fight.get("tour") and rules.fold(fight.get("tour")) == rules.fold(who) and re.search(r"desengag|disengag", rules.fold(text)):
            self.disengaged = (rules.fold(who), fight.get("round"))

    async def walk_in_fight(self, name: str, x, y, jump: bool, run_up: bool) -> bool:
        """A character walks on its own turn: a creature whose reach it leaves strikes it first with its Reaction, rolled by the table
        (server/opportunity.py), then the walk goes on; dropped to 0 Hit Points, the character stays where it was struck. Returns
        whether the character moved."""
        fight = self.state.get("combat") or {}
        place = self.board.where(name)
        sheet = next((s for s in self.board.pcs if s.get("nom") == name), None)
        if not place or not sheet or self.pf2:          # Pathfinder: no attack for leaving a reach, only a Reactive Strike the GM plays for who has it
            return self.board.move_player(name, x, y, jump, run_up)
        with self.board._at(place):
            tok = self.board.tokens.get(token_key(name))
            try:
                to = (int(x), int(y))
            except (TypeError, ValueError):
                return False
            if not tok or not (0 <= to[0] < self.board.map["cols"] and 0 <= to[1] < self.board.map["rows"]) or self.board._blocked(*to) or self.board._taken(*to, token_key(name)):
                return False
            path = [(tok["x"], tok["y"]), to] if jump else self.board._route(token_key(name), lambda cx, cy: (cx, cy) == to)
            foes = list(self.board.tokens.values())
        if getattr(self, "reacted_round", None) != fight.get("round"):
            self.reacted, self.reacted_round = set(), fight.get("round")
        free = getattr(self, "disengaged", None) == (rules.fold(name), fight.get("round"))
        beast_of = lambda n: self.bestiary.find(self.foe_sheets.get(token_key(n), "")) or self.bestiary.find(n)          # noqa: E731
        strikes = [s for s in opportunity.strikes(path or [], tok, foes, beast_of, self.state, self.reacted, free) if s["attack"]]
        stop, handled = None, []
        before = {"pv": dict(self.state.get("pv") or {}), "combat": self.state.get("combat")}
        for st in strikes:
            res = opportunity.resolve(self.state, name, int(sheet.get("ca") or 10), st, self.foes, self.lang)
            self.reacted.add(rules.fold(st["foe"]["nom"]))
            handled.append(st["foe"]["nom"])
            self.note({"type": "opportunity", "who": st["foe"]["nom"], "target": name, "roll": res["roll"], "damage": res["damage"]})
            self.seq += 1
            await self.send({"type": "dice", "seq": self.seq, "roll": res["roll"]})
            self.rule_notes.append(res["line"])
            if res["down"]:
                stop = path[st["at"]]
                break
        if handled:
            self.rule_notes += self.R.on_state(self.state, before, self.turn_no, self.war_casters(), self.lang)
        if stop is not None:
            moved = stop != path[0] and self.board.move_player(name, stop[0], stop[1])
        else:
            moved = self.board.move_player(name, x, y, jump, run_up)
        if handled:          # the table played them: the GM is not asked to play them again
            self.board.alerts = [a for a in self.board.alerts if not any(f"de la portée de {n} :" in a for n in handled)]
        return moved

    async def shove(self, ws: WebSocket, name: str, target: str, choice: str) -> None:
        """A player's Shove (server/shove.py): the table rolls the target's save, shows it like any roll, pushes the token or lays it
        Prone, rolls what a fall or a trap does, and tells the GM: at once outside a fight, with the next message in one."""
        sheet = next((s for s in self.board.pcs if s.get("nom") == name), None)
        if not sheet or not self.board.active:
            return
        before = {"pv": dict(self.state.get("pv") or {}), "combat": self.state.get("combat")}
        beast_of = lambda n: self.bestiary.find(self.foe_sheets.get(token_key(n), "")) or self.bestiary.find(n)          # noqa: E731
        res = shove.resolve(self.board, self.state, sheet, target, choice, beast_of, self.foes, self.lang, self.turn_no)
        if not res.get("ok"):
            await ws.send_json({"type": "shove", "nom": name, "refused": res.get("reason"), "size": res.get("size")})
            return
        lines = res["lines"] + self.R.on_state(self.state, before, self.turn_no, self.war_casters(), self.lang)
        self.note({"type": "shove", "who": name, "target": target, "choice": choice, "how": res.get("how"), "roll": res["roll"]})
        self.seq += 1
        await self.send({"type": "dice", "seq": self.seq, "roll": res["roll"]})
        self.state["carte"] = self.board.public()
        self.seq += 1
        await self.send({"type": "state", "state": self.state, "seq": self.seq}, log=False)          # the token moves once the die is seen
        self.rule_notes += lines
        if self.state.get("started") and not self.state.get("combat"):
            asyncio.create_task(self.play("(Hors jeu, carte : un personnage vient d'en bousculer un autre. Raconte-le en une ou deux phrases, d'après les règles "
                                          "tenues par la table ci-dessous : ne relance rien, la table a déjà lancé la sauvegarde, déplacé le pion et lancé la chute.)", who=None))

    def told_climb(self, lines: list[str]) -> None:
        """The GM hears of a climb: at once outside a fight (it narrates it, or what it sets off), else with the next message."""
        self.rule_notes += lines
        if self.state.get("started") and not self.state.get("combat"):
            asyncio.create_task(self.play("(Hors jeu, carte : un personnage vient de passer d'un lieu à l'autre par un passage de la carte (échelle, gouttière, saut). "
                                          "Raconte-le en une ou deux phrases, avec ce que ça déclenche, d'après la carte et les règles tenues par la table ci-dessous : "
                                          "ne relance rien, la table a déjà lancé le test et la chute.)", who=None))

    def link_roll(self, who: str | None, roll: dict | None) -> list[str]:
        """The check a link asked (Athletics to climb the drainpipe) came in: the table weighs it and moves the character, or rolls its fall."""
        if not roll:
            return []
        name = str(roll.get("qui") or who or "")
        asked = next((a for a in self.state.get("jets") or [] if a.get("regle") == "lien" and a.get("qui") == name), None)
        label = rules.fold(roll.get("jet"))
        if not asked or not any(rules.fold(w)[:5] in label for w in (asked.get("comp") or "", COMP_EN.get(asked.get("comp") or "", ""), "test") if w):
            return []
        try:
            total = int(roll.get("total", roll.get("resultat")))
        except (TypeError, ValueError):
            return []
        self.state["jets"] = [a for a in self.state.get("jets") or [] if a is not asked]
        if self.board.where(name) != asked.get("lieu"):          # it went elsewhere meanwhile: the check is void
            return []
        res = self.board.climb(name, asked.get("lien"), asked.get("case"), total)
        if not res.get("ok"):
            return []
        lines = self.trap_sprung(tell=False)
        self.state["carte"] = self.board.public()
        return lines or [f"{name} : test de {asked.get('comp')} {total} contre DD {asked.get('dd')}, " + ("réussi." if res.get("passed") else "raté.")]

    def balance_line(self) -> str:
        """How hard the fight on the map is for the characters present now. Said once, and again whenever the creatures or the party
        change (a player joins or leaves, a level is gained)."""
        foes = []
        for key, t in self.board.tokens.items():
            if t["pj"] or t.get("neutre"):
                continue
            beast = self.bestiary.find(self.foe_sheets.get(key, ""))
            foes.append((t["nom"], beast["nom"] if beast else None, (int(beast["niveau"]) if self.pf2 else int(beast["xp"])) if beast else None))
        sheets = self.board.pcs
        if not foes or not sheets:
            self.balance_told = None
            return ""
        now = (tuple(sorted(f[0] for f in foes)), tuple(sorted((str(s.get("id") or s.get("nom")), self.B.level(s)) for s in sheets)))
        if now == self.balance_told:
            return ""
        self.balance_told = now
        return self.B.line(sheets, foes)

    def look_up(self, names) -> None:
        """The GM asks to read a creature or an item: its text goes out with the next message from the table."""
        for name in names if isinstance(names, list) else []:
            beast, item = self.bestiary.find(str(name)), self.items.find(str(name))
            if beast and beast["nom"] not in self.sheets_given:
                self.sheets_given.add(beast["nom"])
                self.sheets_due.append(beast)
            elif item:
                self.notes_due.append(Catalog.sheet(item))
            elif not beast:
                self.notes_due.append(f"{name} : aucune fiche à ce nom. Vérifie l'orthographe dans tes listes, ou improvise des chiffres raisonnables.")

    def keep_loot(self, loot: dict) -> bool:
        """Objects gained, used or lost go into the character files (their "inventaire"), so they show on the sheet and stay for next session."""
        changed, magic, plain = False, 0, 0          # what the whole party gains in this change: a thing handed to a friend gains nothing
        for path in self.char_dir.glob("*.json"):
            try:
                sheet = read_sheet(path)
            except (OSError, ValueError):
                continue
            entries = loot.get(sheet.get("nom"))
            if not isinstance(entries, list):
                continue
            bag = [i for i in sheet.get("inventaire") or [] if isinstance(i, dict)]
            for entry in entries:
                if not isinstance(entry, dict) or not str(entry.get("nom") or "").strip():
                    continue
                name = str(entry["nom"]).strip()[:80]
                try:
                    count = int(entry.get("qte", 1))
                except (TypeError, ValueError):
                    count = 1
                found = self.items.find(str(entry.get("fiche") or ""))
                if found:
                    self.notes_due.append(Catalog.sheet(found))
                have = next((i for i in bag if str(i.get("nom", "")).casefold() == name.casefold()), None)
                if have is None and count <= 0:
                    continue
                if found or (have or {}).get("genre") == "magique":
                    magic += count
                else:
                    plain += count
                if have is None:
                    have = {"nom": name, "qte": count, "genre": "objet"}
                    bag.append(have)
                else:
                    have["qte"] = int(have.get("qte") or 1) + count
                if found:
                    have.update({"genre": "magique", "fiche": found["nom"], "harmonisation": found["harmonisation"]})
                detail = str(entry.get("detail") or "").strip()[:400]
                if detail or (found and not have.get("detail")):
                    have["detail"] = detail or Catalog.label(found)
                if str(entry.get("renomme") or "").strip():
                    have["nom"] = str(entry["renomme"]).strip()[:80]
                if have["qte"] <= 0:
                    bag.remove(have)
            sheet["inventaire"] = bag
            write_sheet(path, sheet)
            changed = True
        if magic > 0 or plain > 0:          # things used, given away or lost give no room for more
            self.given["magiques"] += max(0, magic)
            self.given["ordinaires"] += max(0, plain)
            self.notes_due = [n for n in self.notes_due if not n.startswith('(butin')] + [treasure.line(self.party(), self.given)]          # told once, the latest count
        return changed

    async def join(self, name: str) -> None:
        """A screen sits down with a character that is not in the running game (a player arriving late, or coming back after leaving):
        the character joins it, gets its token next to the party and its hit points, and the GM brings it into the scene."""
        if not self.state.get("started") or not self.cast or name in self.cast:
            return
        sheet = next((s for s in SHEETS.sheets(self.char_dir) if s.get("nom") == name), None)
        if not sheet:
            return
        held = self.held_elsewhere({name})
        if held:          # playing at another table: its player takes it back first (« Le reprendre », DND-e38)
            await self.refuse_held(held)
            return
        self.cast.add(name)
        self.lock({name})
        notes = self.join_world([name])          # from where it was in the world: the road done, the days aligned (DND-e38)
        if notes:
            self.rule_notes += notes
            self.state["monde"], self.state["jour"] = self.world_view(), self.day_exact()
        await self.sheet_changed(sheet, None)

    async def leave(self, names: list[str], tell: str = "", now: bool = False) -> None:
        """A player leaves the game while the others play on: the character goes out of the scene (its token off the map, out of the
        fight's order), its hit points and sheet are kept, and it may come back later by sitting down again."""
        if not self.state.get("started"):
            return
        if not self.cast:          # nobody was ticked at the start: everyone with a sheet was in the game
            self.cast = {s.get("nom") for s in self.party() if s.get("nom")}
        gone = [n for n in dict.fromkeys(names) if n in self.cast]
        if not gone:
            return
        self.positions_keep(gone)          # it keeps its place and day in the world, and plays nowhere (DND-e38)
        self.release(gone)
        for n in gone:
            self.cast.discard(n)
            self.board.pcs = [s for s in self.board.pcs if s.get("nom") != n]
            self.board.tokens.pop(token_key(n), None)
        for d in self.devices.values():
            d["seat"] = [x for x in d.get("seat", []) if x not in gone]
        fight = self.state.get("combat")
        their_turn = isinstance(fight, dict) and fight.get("tour") in gone
        if isinstance(fight, dict) and isinstance(fight.get("ordre"), list):
            fight["ordre"] = [x for x in fight["ordre"] if x not in gone]
        self.state["jets"] = [a for a in self.state.get("jets") or [] if a.get("qui") not in gone]
        self.state["carte"] = self.board.public()
        await self.send({"type": "state", "state": self.state})
        await self.presence()
        if tell and now:          # told at once, in these words (a character who goes its own way)
            await self.play(tell, who=None)
            return
        if tell:          # told with the next message, no reply of its own (a character taken back to another table)
            self.rule_notes.append(tell)
            return
        who = ", ".join(gone)
        await self.play(f"(Hors jeu : {who} {'quitte' if len(gone) == 1 else 'quittent'} la table pour ce soir ; les autres continuent. "
                        f"Fais-{'le' if len(gone) == 1 else 'les'} sortir de la scène en une ou deux phrases, naturellement (une course à faire, la garde du camp, "
                        "un éclaireur qui part devant), sans blessure ni mort ; ils pourront revenir plus tard."
                        + (f" C'était son tour de combat : passe au suivant dans l'ordre." if their_turn else "") + " Puis reprends où vous en étiez.)", who=None)

    async def sheet_changed(self, sheet: dict, before: dict | None) -> None:
        """A sheet created or edited while the game runs: the GM learns it at once, and a newcomer gets a token and hit points."""
        if self.cast and sheet.get("nom") not in self.cast:      # trial table: a sheet that is not in this game
            return
        new = self.board.sync_pc(sheet)
        name, top = sheet["nom"], int(sheet.get("pv_max") or 0)
        hp = dict(self.state.get("pv") or {})
        if top and name not in hp:
            hp[name] = {"pv": top, "max": top}
        elif top and hp[name].get("max") != top:               # a new maximum keeps the wounds already taken
            hp[name] = {"pv": max(0, top - (hp[name].get("max", top) - hp[name].get("pv", top))), "max": top}
        self.state["pv"] = hp
        self.state["carte"] = self.board.public()
        await self.send({"type": "state", "state": self.state})
        data = json.dumps(sheet, ensure_ascii=False)
        if new:
            note = (f"(Hors jeu : un nouveau joueur rejoint la table en cours de partie avec le personnage {name}. Sa fiche : {data}. "
                    "Son pion est déjà posé près du groupe. Fais-le entrer dans la scène en deux ou trois phrases, de façon naturelle, puis reprends où vous en étiez.)")
        else:
            note = (f"(Hors jeu : la fiche de {name} vient d'être modifiée, elle remplace l'ancienne : {data}. Ses points de vie sont maintenant "
                    f"{hp.get(name, {}).get('pv', '?')} sur {hp.get(name, {}).get('max', '?')}. Prends-en note. Réponds seulement « C'est noté pour {name}. », sans faire avancer l'histoire.)")
        await self.play(note, who=None)

    async def finish(self, save_as: str = "") -> None:
        """End a campaign session: the archivist writes the journal entry, then every screen goes back to the start panel.

        A one-off game ended with a name becomes a campaign first, so it can be taken up again later."""
        if getattr(self, "ending", False):            # several screens ask at once: one journal entry, not one each
            return
        self.ending = True
        try:
            await self._finish(save_as)
        finally:
            self.ending = False

    async def _finish(self, save_as: str = "") -> None:
        if not self.campaign and save_as.strip() and self.log_file:
            self.campaign = self.campaigns.create(save_as.strip()[:60], self.state.get("adventure") or "", getattr(self, "systeme", "dnd5"))
            self.campaign["monde"] = self.world.saved()
            self.campaigns.begin(self.campaign, self.log_file)
        campaign, end = self.campaign, {k: self.state.get(k) for k in ("pv", "etats", "emplacements", "argent", "lieu", "scene", "niveau", "moment", "des_de_vie", "usages")}
        end["morts"] = sorted(set((getattr(self.board, "dead", {}) or {}).values()))          # the bodies left behind: still bodies next session
        seated = {n for d in self.devices.values() for n in d.get("seat", [])}          # who played tonight: shown on the list of games to take up again
        played = set(self.state.get("pv") or {})          # a character who had hit points in the game played, even if its screen left before the end
        end["joueurs"] = [s.get("nom") for s in self.party() if s.get("nom") and (not seated or s.get("nom") in seated or s.get("nom") in played)]
        if campaign:
            await self.send({"type": "closing", "key": "server.journal_writing", "text": "Le maître du jeu écrit le journal de la séance. Une minute environ."}, log=False)
            async with self.busy:                      # let a reply in progress finish, so the log is complete
                pass
            cfg = self.config()
            try:
                await self.campaigns.close(campaign, end, model=cfg.get("archivist", "sonnet"))
            except Exception as exc:                   # the session stays marked as open: it is summarised next time
                await self.send({"type": "error", "key": "server.journal_failed", "params": {"why": type(exc).__name__}, "text": f"Le journal n'a pas pu être écrit ({type(exc).__name__}). Il le sera à la prochaine ouverture de la campagne."})
        await self.reset()

    def record_played(self) -> None:
        """The adventure or chapter of the game that ends goes on the sheet of each character who played it (Alex, 4 Dec 2026: "tracer
        quel personnage a fait quel one shot / chapitre"), so the adventure picker can say who has already done it."""
        adv = self.state.get("adventure")
        if not (self.state.get("started") and adv and self.turn_no >= 3):          # a game hardly begun does not count
            return
        seated = {n for d in self.devices.values() for n in d.get("seat", [])}
        played = set(self.state.get("pv") or {}) | seated
        day = dt.date.today().isoformat()
        for path in self.char_dir.glob("*.json"):
            try:
                sheet = read_sheet(path)
            except (OSError, ValueError):
                continue
            if sheet.get("nom") not in played:
                continue
            done = [x for x in sheet.get("deja_joue") or [] if isinstance(x, dict)]
            if any(x.get("id") == adv for x in done):
                continue
            sheet["deja_joue"] = done + [{"id": adv, "date": day}]
            write_sheet(path, sheet)

    def use_world(self) -> None:
        """The world instance this table plays in (Les Terres, shared, unless another was picked): its Dormants and its chronicle."""
        wid = worlds.chosen(self.world_folder)
        self.world_id = wid if WORLDS.exists(wid) else worlds.DEFAULT
        seeds = sorted(WORLDS.home.parent.glob("*/monde_meta.json")) + [self.world_folder / "monde_meta.json"]          # each table's own, before 14 Dec 2026
        self.meta = Meta(DATA / "meta_terres.json", WORLDS.meta_file(self.world_id, seeds))
        self.chronicle = WORLDS.chronicle(self.world_id)

    # ---- the open world: each character's place, day and map; split up, join again (Alex, 15 Dec 2026, DND-e38) -----------------
    def char_key(self, sheet: dict) -> str:
        """A character's key in its world instance's roster: its shared sheet's ("<account>/<id>"), else "<table>:<id>"."""
        return SHEETS.key(sheet) or f"{self.id or 'famille'}:{sheet.get('id') or token_key(sheet.get('nom') or '')}"

    @property
    def roster(self) -> worlds.Roster:
        return WORLDS.roster(self.world_id)

    @property
    def label(self) -> str:
        return self.settings.get("name") or ("Table de famille" if not self.id else self.id)

    def open_world(self) -> bool:
        """The game is played on the open world's map (the one « monde-ouvert » serves): only there do the characters keep their own place
        and day. Elsewhere (a campaign on its own map, a game without a map) their place in the world is kept aside, untouched."""
        return bool(self.world.data and "monde-ouvert" in self.world.data.get("aventures", []))

    def day_exact(self) -> float:
        holder = self.campaign if self.campaign else self.state
        try:
            return float(holder.get("jour") or 0)
        except (TypeError, ValueError):
            return 0.0

    def set_day(self, day: float) -> None:
        holder = self.campaign if self.campaign else self.state
        holder["jour"] = round(max(0.0, float(day)), 2)
        self.state["jour"] = holder["jour"]

    def positions_keep(self, names=None) -> None:
        """Every character of the game (or these) stands where the group stands, on the group's day, knowing what it knows, and plays here."""
        if not self.open_world():
            return
        names = set(names) if names is not None else {s.get("nom") for s in self.party()}
        changes = {}
        for s in self.party():
            if s.get("nom") not in names:
                continue
            changes[self.char_key(s)] = {"nom": s.get("nom"), "portrait": s.get("portrait") or "", "compte": s.get("compte"),
                                         "jour": self.day_exact(), "carte": self.world.id, "table": self.id or "famille", "table_nom": self.label,
                                         "cartes": {**(self.roster.get(self.char_key(s)) or {}).get("cartes", {}),
                                                    self.world.id: {"groupe": dict(self.world.party), "connu": json.loads(json.dumps(self.world.known))}}}
        if changes:
            self.roster.update(changes)

    # ---- one game at a time (« Le joueur le reprend », DND-e38) ----
    def lock(self, names=None) -> None:
        """These characters (every one of the game by default) play here now: no other table's game can take them."""
        if not SHEETS.on():
            return
        names = set(names) if names is not None else {s.get("nom") for s in self.party()}
        now = dt.datetime.now().isoformat(timespec="seconds")
        LOCKS.update({self.char_key(s): {"table": self.id or "famille", "nom": self.label, "perso": s.get("nom"), "depuis": now}
                      for s in self.party() if s.get("nom") in names})

    def release(self, names=None) -> None:
        """These characters (all of this table's) no longer play here: their place and day stay, the lock drops."""
        if not SHEETS.on():
            return
        every, mine = LOCKS.all(), self.id or "famille"
        drop = {k: None for s in SHEETS.sheets(self.char_dir) if names is None or s.get("nom") in names
                for k in [self.char_key(s)] if (every.get(k) or {}).get("table") == mine}
        if drop:
            LOCKS.update(drop)

    def held_elsewhere(self, names) -> list[dict]:
        """The characters among these that play in a game at another table: [{"nom", "id", "table": its name, "compte"}]. A lock whose table
        has no game going on, or no screen open, drops by itself."""
        if not SHEETS.on() or not names:
            return []
        every, mine, out, drop = LOCKS.all(), self.id or "famille", [], {}
        for s in SHEETS.sheets(self.char_dir):
            k = self.char_key(s)
            lk = every.get(k)
            if s.get("nom") not in names or not lk or lk.get("table") == mine:
                continue
            other = table_by_id(lk.get("table"))
            if other is None or not other.state.get("started") or not other.clients or s.get("nom") not in {x.get("nom") for x in other.party()}:
                drop[k] = None
                continue
            out.append({"nom": s.get("nom"), "id": s.get("id"), "table": lk.get("nom") or lk.get("table"), "compte": s.get("compte")})
        if drop:
            LOCKS.update(drop)
        return out

    async def refuse_held(self, held: list[dict], only=None) -> None:
        """Those characters leave the screens that ticked them; each screen learns where they play, and its player may take them back."""
        names = {h["nom"] for h in held}
        for w, d in list(self.devices.items()):
            if only is not None and w is not only:
                continue
            mine = [h for h in held if h["nom"] in d.get("seat", []) or w is only]
            if not mine:
                continue
            d["seat"] = [n for n in d.get("seat", []) if n not in names]
            try:
                await w.send_json({"type": "verrou", "persos": [{"nom": h["nom"], "id": h["id"], "table": h["table"], "a_moi": bool(d.get("account")) and h.get("compte") == d.get("account")}
                                                                for h in mine]})
            except Exception:
                self.clients.discard(w)

    async def part_ways(self, name: str, by_gm: bool = False) -> None:
        """« Partir de mon côté » (DND-e38): the character leaves the game where and when the group is; it keeps that place and day in the
        world; the group does not move. The GM tells the farewell (unless it wrote the [MONDE] {"quitte"} line itself); the player's screen
        is offered its own table."""
        if not self.state.get("started"):
            return
        if not self.cast:
            self.cast = {s.get("nom") for s in self.party() if s.get("nom")}
        if name not in self.cast:
            return
        where = self.world.place_name(self.world.party) if self.world.data else ""
        self.positions_keep([name])
        for w, d in list(self.devices.items()):
            if name in d.get("seat", []):
                with contextlib.suppress(Exception):
                    await w.send_json({"type": "parti", "nom": name})
        said = f"{name} quitte le groupe{' à ' + where if where else ''}, jour {self.day_exact():g}, et part de son côté."
        await self.leave([name], tell=f"(monde : {said})" if by_gm else f"(Hors jeu : {said} Raconte l'adieu en deux phrases. Le groupe ne bouge pas. Puis reprends où vous en étiez.)",
                         now=not by_gm)

    async def taken_back(self, name: str, by_table: str) -> None:
        """Its player took this character back to play at another table (« Le reprendre », DND-e38): it leaves this game; the GM learns it
        with the next message, and the screen that played it here unticks it."""
        if not self.state.get("started"):
            return
        if not self.cast:
            self.cast = {s.get("nom") for s in self.party() if s.get("nom")}
        if name not in self.cast:
            return
        for w, d in list(self.devices.items()):
            if name in d.get("seat", []):
                with contextlib.suppress(Exception):
                    await w.send_json({"type": "seat", "refused": [name], "repris": by_table})
        await self.leave([name], tell=f"(Hors jeu : le joueur de {name} l'a repris pour jouer à la table « {by_table} ». {name} quitte la scène : "
                                      "dis-le en une phrase (une affaire l'appelle ailleurs), sans blessure ni mort, puis continue.)")

    def join_world(self, names: list[str], start: bool = False) -> list[str]:
        """Characters enter this game from where they were in the world (Alex, 15 Dec 2026, DND-e38): « Route faite, jours ajoutés » (from far
        away, the days of the quickest known way are added to their own day), « Jour le plus avancé » (then everybody moves to the latest
        day; who waited has free time, and its bastion turns fall), what each knew of the map is the group's. At the start of a game the
        group stands where its campaign left it when one of its characters is there, else where the most advanced character stands.
        Returns the notes for the GM."""
        if not self.open_world():
            return []
        every, mid, places = self.roster.all(), self.world.id, self.world.data["lieux"]
        party = [s for s in self.party() if s.get("nom")]
        coming = [s for s in party if s.get("nom") in names]
        rec = {s["nom"]: every.get(self.char_key(s)) or {} for s in party}
        where = {n: (r.get("cartes") or {}).get(mid, {}).get("groupe") for n, r in rec.items()}
        if start:
            placed = [n for n in rec if where.get(n)]
            here = dict(self.world.party)
            if placed and not any(where[n] == here for n in placed):          # nobody of the group stands where the campaign left it
                lead = max(placed, key=lambda n: float(rec[n].get("jour") or 0))
                self.world.party = dict(where[lead])
                self.world._learn([self.world.party["lieu"]] if self.world.party.get("lieu") else [], [])
                if not (self.campaign or {}).get("jour") and not self.day_exact():
                    self.set_day(float(rec[lead].get("jour") or 0))
        for n in rec:
            self.world.learn_all((rec[n].get("cartes") or {}).get(mid, {}).get("connu"))
        notes, days = [], {}
        group_day, here_name = self.day_exact(), self.world.place_name(self.world.party) or "l'endroit où est le groupe"
        for s in coming:
            n, r = s["nom"], rec[s["nom"]]
            own = float(r["jour"]) if isinstance(r.get("jour"), (int, float)) else group_day
            frm = where.get(n)
            if frm and frm != self.world.party:
                way = self.world.days_between(frm, roads=list({*self.world.known["routes"], *((r.get("cartes") or {}).get(mid, {}).get("connu") or {}).get("routes", [])}))
                if way:
                    own += way
                    notes.append(f"{n} arrive à {here_name} par la route depuis {self.world.place_name(frm)} : {way:g} jour{'s' if way > 1 else ''} de voyage, faits de son côté. "
                                 "Raconte ce voyage en une phrase, pas plus.")
                elif way == 0:
                    notes.append(f"{n} arrive à {here_name} et retrouve le groupe.")
                else:
                    notes.append(f"{n} était à {self.world.place_name(frm) or 'un autre endroit'} ; aucune route connue ne mène ici : raconte une retrouvaille en deux phrases "
                                 "(une lettre, un messager, une rencontre sur la route).")
            elif frm and not start:
                notes.append(f"{n} arrive à {here_name} et retrouve le groupe.")
            days[n] = own
        for s in party:
            days.setdefault(s["nom"], float(rec[s["nom"]]["jour"]) if start and isinstance(rec[s["nom"]].get("jour"), (int, float)) else group_day)
        top = max([group_day, *days.values()])
        if top > group_day + 1e-6 or any(d < top - 1e-6 for d in days.values()):
            waited = {n: round(top - d, 2) for n, d in days.items() if d < top - 1e-6}
            if waited:
                notes.append(f"Les jours s'alignent sur le plus avancé : c'est maintenant le jour {top:g}. "
                             + " ; ".join(f"{n} a attendu {g:g} jour{'s' if g > 1 else ''}" for n, g in waited.items())
                             + ". Ce temps libre se dit en une phrase pour chacun (il s'est reposé, a acheté, a appris), sans le jouer.")
                self.downtime_turns(waited, top)
            self.set_day(top)
            if self.campaign:
                self.campaigns.save(self.campaign)
        if self.campaign:
            self.campaign["monde"] = self.world.saved()
            self.campaigns.save(self.campaign)
        self.positions_keep()
        return notes

    def migrate_positions(self) -> None:
        """Games begun before 15 Dec 2026: a character of the game with no place yet in the roster takes the one of the last campaign it
        played on this world map (any of the server's tables for a character with an account, this table's for one nobody owns), and its day."""
        every, mid = self.roster.all(), self.world.id
        missing = [s for s in self.party() if s.get("nom") and self.char_key(s) not in every]
        if not missing:
            return
        folders = [self.char_dir.parent / "campaigns"]
        if SHEETS.on():
            folders += [p for p in registry.home.glob("*/campaigns") if p.resolve() != folders[0].resolve()] + [CHAR_DIR.parent / "campaigns"]
        found = []
        for folder in dict.fromkeys(f.resolve() for f in folders if f.is_dir()):
            for f in folder.glob("*.json"):
                try:
                    c = json.loads(f.read_text(encoding="utf-8"))
                except (OSError, ValueError):
                    continue
                if (c.get("monde") or {}).get("monde") != mid or not (c["monde"].get("groupe")):
                    continue
                who = {n for s in c.get("seances") or [] for n in ((s.get("etat_fin") or {}).get("joueurs") or (s.get("etat_fin") or {}).get("pv") or [])}
                found.append((f.stat().st_mtime, folder == folders[0].resolve(), who, c))
        changes = {}
        for s in missing:
            mine = [x for x in found if s["nom"] in x[2] and (x[1] or SHEETS.key(s))]
            if not mine:
                continue
            c = max(mine, key=lambda x: x[0])[3]
            try:
                day = float(c.get("jour") or 0)
            except (TypeError, ValueError):
                day = 0.0
            changes[self.char_key(s)] = {"nom": s["nom"], "portrait": s.get("portrait") or "", "compte": s.get("compte"), "jour": day, "carte": mid,
                                         "cartes": {mid: {"groupe": dict(c["monde"]["groupe"]), "connu": c["monde"].get("connu") or {}}}}
        if changes:
            self.roster.update(changes)

    def downtime_turns(self, waited: dict, top: float) -> None:
        """The bastion turns that fall for the characters who waited (their own days up to the latest)."""
        if not self.bastions:
            return
        rng = random.SystemRandom()
        for path, sheet in self._owners():
            gap = waited.get(sheet.get("nom"))
            if not gap:
                continue
            turns = int(top // self.bastions.turn) - int((top - gap) // self.bastions.turn)
            for _ in range(min(turns, 12)):
                self.notes_due += bastion.turn(self.bastions, sheet, int(top), False, rng)
            if turns > 0:
                write_sheet(path, sheet)

    def char_days(self) -> dict[str, float]:
        """Each character of the game's own day, in the roster (open world only)."""
        if not self.open_world():
            return {}
        every = self.roster.all()
        return {s["nom"]: float(r["jour"]) for s in self.party() if s.get("nom") for r in [every.get(self.char_key(s)) or {}]
                if isinstance(r.get("jour"), (int, float))}

    def world_facts(self, patch: dict) -> None:
        """[MONDE] facts: one the GM states for every table of this world, a contract done (on the sheets of those who did it, and in the chronicle)."""
        where = {"table": self.settings.get("name", ""), "aventure": self.state.get("adventure", "")}
        if patch.get("fait"):
            self.chronicle.add(patch["fait"], **where)
        if patch.get("contrat_fait"):
            who = self.record_contract(patch["contrat_fait"])
            if who:
                self.chronicle.add(f"Contrat « {' '.join(str(patch['contrat_fait']).split())[:80]} » mené à bien par {', '.join(who)}", **where)

    def record_contract(self, name: str) -> list[str]:
        """A contract of the open world done goes on the sheet of each character who played it, in its « contrats_faits » (Alex, 14 Dec 2026:
        characters levelled up on other tables then join the family's; its GM reads what they lived there). The names written."""
        name = " ".join(str(name or "").split())[:80]
        if not name:
            return []
        seated = {n for d in self.devices.values() for n in d.get("seat", [])}
        played = (set(self.state.get("pv") or {}) | seated) & {s.get("nom") for s in self.party()} or {s.get("nom") for s in self.party()}
        entry = {"contrat": name, "date": dt.date.today().isoformat(), "aventure": self.state.get("adventure", ""),
                 **({"table": self.settings["name"]} if self.settings.get("name") else {}),
                 **({"lieu": self.world.data["lieux"][self.world.party["lieu"]]["nom"]} if self.world.data and self.world.party.get("lieu") in self.world.data["lieux"] else {})}
        done = []
        for path in self.char_dir.glob("*.json"):
            try:
                sheet = read_sheet(path)
            except (OSError, ValueError):
                continue
            if sheet.get("nom") not in played:
                continue
            log = [x for x in sheet.get("contrats_faits") or [] if isinstance(x, dict)]
            if any(x.get("contrat") == name and x.get("aventure") == entry["aventure"] for x in log):
                continue
            sheet["contrats_faits"] = log + [entry]
            write_sheet(path, sheet)
            done.append(sheet.get("nom"))
        return done

    async def reset(self) -> None:
        """End the game in progress and bring every screen back to the start panel."""
        self.gathering = None
        try:
            self.record_played()
        except Exception:          # never stand in the way of ending a game
            pass
        with contextlib.suppress(Exception):          # its characters keep their place in the world and play nowhere now (DND-e38)
            if self.state.get("started"):
                self.positions_keep()
            self.release()
        async with self.busy:
            if self.brain:
                await self.brain.stop()
            if self.state.get("started"):
                await asyncio.to_thread(backup.snapshot, self.char_dir, "fin", SHEETS.root if SHEETS.on() else None)          # and as the game leaves them
            self.brain = None
            self.campaign = None
            self.log_file = None
            self.state = {"started": False, "scene": "", "combat": None, "hp": {}, "carte": None, **({"des_bloques": self.state["des_bloques"]} if self.state.get("des_bloques") else {})}
            self.world.data = None
            self.board.reset([])
            await self.lights.restore()
            await self.send({"type": "reset"})
            await self.send({"type": "state", "state": self.state})

    async def play(self, text: str, who: str | None, roll: dict | None = None) -> None:
        """One table message in, the GM's lines and cues out. Speech is generated in order, line by line."""
        if not self.brain:
            await self.send({"type": "error", "key": "server.not_started", "text": "La partie n'est pas commencée."})
            return
        twice = self.repeat_roll(who, roll)
        if twice:          # the same roll thrown again (the first one still on its way while the GM speaks): it does not count, the GM never hears it
            getattr(self, "held_throws", {}).pop(token_key(str(roll.get("qui") or who or "")), None)
            await self.send({"type": "error", "key": "server.roll_twice", "params": twice,
                             "text": f"{twice['who']} a déjà fait ce jet ({twice['jet']}, {twice['total']}) : on garde le premier, celui-ci ne compte pas."})
            return
        tally = json.dumps(self.state.get("coups"), sort_keys=True)
        why = self.roll_gate(who, roll)          # a roll the table does not expect: refused on that player's screen, the GM never hears it (DND-efo)
        if why:
            await self.refuse(str(roll.get("qui") or who or ""), why, roll)
            return
        if roll:
            await self.release_throw(str(roll.get("qui") or who or ""))          # accepted: the other screens replay its throw now
        if (self.turn_words(who, text) if who else False) or json.dumps(self.state.get("coups"), sort_keys=True) != tally:
            await self.send({"type": "state", "state": self.state}, log=False)          # the screens grey what is no longer open at once
        async with self.busy:
            self.turn_no += 1
            chosen = self.state.get("confirmer")
            if chosen and who and token_key(chosen.get("qui") or "") == token_key(who):
                said = rules.fold(text).strip(" .!?")
                picked = next((x for x in (chosen.get("a"), chosen.get("b")) if x and (said == rules.fold(x).strip(" .!?") or (len(said) > 8 and said in rules.fold(x)))), None)
                if picked:          # he tapped (or said) one reading: the question goes, the GM hears it
                    self.state.pop("confirmer", None)
                    self.code_log("confirmer", qui=who, choix=picked)
                    await self.send({"type": "state", "state": self.state}, log=False)
                elif not roll:          # other words (« euh attends non le truc là »): the buttons stay; the GM is told not to guess (live bench, 16 Dec)
                    self.code_log("confirmer", qui=who, attend=text[:120])
                    self.rule_notes.append(f"{who} n'a pas encore choisi entre « {chosen.get('a')} » et « {chosen.get('b')} » : ses deux boutons attendent. "
                                           f"Ne devine pas. S'il dit clairement autre chose, écris [CONFIRME] {{\"qui\": \"{who}\", \"clos\": true}}, puis joue ce qu'il dit.")
            if who:
                self.last_said = {**getattr(self, "last_said", {}), token_key(who): (self.turn_no, text)}
            if hasattr(self.R, "on_words"):          # a light system hears every message (the report to the king)
                self.rule_notes += self.R.on_words(self.state, who, text, roll, self.party())
            ruled = self.R.on_roll(self.state, who, roll) + self.R.on_cast(self.state, who or "", text, roll, self.concentration_spells())
            ruled += self.link_roll(who, roll) + self.trap_roll(who, roll) + self.sneak_roll(who, roll)
            if self.code("jets"):          # a check or a save the GM asked with a DC: judged by the table (DND-p8x)
                ruled += self.check_roll(who, roll)
            for thing, far in self.board.far_things(who or "", text):          # words about a thing out of reach: the token goes there first
                self.rule_notes.append(f"{who} n'est pas à côté de « {thing} » (à {far:g} m). S'il agit dessus, fais-le d'abord y aller : "
                                       f"déplace son pion à côté avec [CARTE] avant de raconter le geste ; s'il n'y a pas de chemin à pied, dis-le.")
            self.rule_notes += ruled
            self.remind_unjudged()          # an attack of this turn the GM did not judge yet: [TOUCHE], once (DND-pbq)
            if ruled:
                self.sync_areas((self.state.get("combat") or {}).get("tour"))          # a spell cast or a concentration broken: its area too
            if self.settle(who, roll) or ruled:                # that player answered, or the request is too old: it goes away
                await self.send({"type": "state", "state": self.state}, log=False)
            if roll and self.roll_sort(roll) == "initiative":          # the first initiative of each character counts for the whole fight (Pathfinder too, DND-hep8)
                mine = self.sheet_of(str(roll.get("qui") or who or "")).get("nom") or str(roll.get("qui") or who or "")
                with contextlib.suppress(TypeError, ValueError):
                    self.inits = {token_key(mine): (mine, int(roll.get("total"))), **getattr(self, "inits", {})}
            if self.code("objets") and who and not roll and self.code_drink(who, text):          # a potion drunk leaves the bag (live bench, 16 Dec)
                await self.send({"type": "characters"}, log=False)
            if self.code("etat"):          # the code holds the order: initiative rolls, a Hit Die, a slot, the end of a turn (DND-8dp)
                if self.code_roll(who, text, roll) | self.code_heal(who, roll):
                    await self.send({"type": "state", "state": self.state}, log=False)
            fight = self.state.get("combat")
            if who and fight and str(fight.get("tour", "")).casefold() == who.casefold() and text.strip().casefold().startswith(("je termine mon tour", "i end my turn")) and not self.code("etat"):
                fight["fini"] = who            # ended, whatever the GM does with the turn marker next: the screens stop saying it is that character's turn
                await self.send({"type": "state", "state": self.state}, log=False)
            if who is not None:
                await self.send({"type": "player", "who": who, "text": text, **({"roll": roll} if roll else {})})
            await self.send({"type": "thinking", "on": True})
            message, state = self.turn_message(text, who)
            pending: list[asyncio.Task] = []
            spoken: list[str] = []           # what the voice says this turn: measured afterwards
            place_was = self.board.place
            placed: list[dict] = []          # tokens the GM placed this turn, kept if the place changes afterwards
            talkers: list[tuple[str, str | None]] = []          # who spoke this turn ([PNJ:Nom]) and on which map: given a token if they have none (DND-czob)
            # the turn's state apart (the engine keeps it out of the cached conversation); a stand-in GM of a test takes one text
            async for ev in (self.brain.turn(message, state) if isinstance(self.brain, Brain) else self.brain.turn(message + "\n" + state)):
                kind = ev["kind"]
                if kind == "say":
                    spoken.append(ev["text"])
                    if ev["speaker"] != "MJ":
                        talkers.append((str(ev["speaker"]), self.board.place))
                    self.seq += 1
                    seq = self.seq
                    await self.send({"type": "say", "seq": seq, "speaker": ev["speaker"], "text": tts.strip_tags(ev["text"])})          # the voice acts the [tags], the screen does not show them
                    pending.append(asyncio.create_task(self._voice(seq, ev["speaker"], ev["text"], "combat" if self.state.get("combat") else None)))
                elif kind in ("ambience", "music", "sfx", "light"):
                    if kind in ("ambience", "music"):           # remembered, so a screen that reloads gets the scene's sound back
                        self.state["sons"] = {**(self.state.get("sons") or {}), kind: ev["id"]}
                        self.sound_turn = {**self.sound_turn, kind: self.turn_no}          # a table's own dict, never the class's
                    self.seq += 1
                    await self.send({"type": "cue", "seq": self.seq, "cue": kind, "id": ev["id"]})
                    # lights follow the GM's voice: the screen that plays the sound asks for them when its speech
                    # reaches the cue. With no such screen, change them right away.
                    if kind == "light" and not any(d.get("sound") for ws, d in self.devices.items() if ws in self.clients):
                        asyncio.create_task(self.lights.apply(ev["id"]))
                elif kind == "dice":
                    if self.code("monstres"):          # a creature's attack the GM rolled himself: judged by the table, its damage taken off (live bench, 16 Dec)
                        await self.monster_die(ev["roll"])
                    self.seq += 1
                    await self.send({"type": "dice", "seq": self.seq, "roll": ev["roll"]})
                elif kind == "ask":
                    if not self.take_ask(ev["ask"]):
                        continue
                    self.seq += 1            # numbered like speech: the screens show it when the voice gets there
                    await self.send({"type": "state", "state": self.state, "seq": self.seq})
                elif kind == "confirm":          # [CONFIRME]: two readings of an unclear sentence, on that player's screen (DND-8dp slice « confirmer »)
                    if self.take_confirm(ev["confirm"]):
                        self.seq += 1
                        await self.send({"type": "state", "state": self.state, "seq": self.seq})
                elif kind == "strike":          # [ATTAQUE]: a monster's attack, rolled by the table from its stat block (DND-8dp slice « monstres »)
                    await self.monster_strike(ev["strike"])
                elif kind == "hit":          # [TOUCHE]: the GM's verdict on a player's attack opens or closes its damage roll (DND-pbq)
                    if not self.take_hit(ev["hit"]):
                        continue
                    self.seq += 1
                    await self.send({"type": "state", "state": self.state, "seq": self.seq})
                elif kind == "map":
                    first = not self.board.place          # the first map of the game: shown at once, not when the opening narration reaches it
                    if ev["patch"].get("lieu") and ev["patch"]["lieu"] != self.board.place:
                        placed.clear()
                    placed.extend(ev["patch"].get("pions") or [])
                    for pion in ev["patch"].get("pions") or []:
                        if isinstance(pion, dict) and pion.get("nom"):          # remembered for the weighing of the fight
                            named = pion.get("fiche") or self.B.TYPES.get(token_key(pion.get("type") or ""))
                            if named:
                                self.foe_sheets[token_key(pion["nom"])] = str(named)
                        beast = self.bestiary.find(pion.get("fiche") or "") if isinstance(pion, dict) else None
                        if beast and self.code("etat") and pion.get("nom") and not combat.who(self.state, self.foes, pion["nom"]) and combat.hp_max(beast.get("pv")):
                            self.foes[str(pion["nom"])[:60]] = {"pv": combat.hp_max(beast["pv"]), "max": combat.hp_max(beast["pv"])}          # the ledger: its stat block's hit points
                        if beast and beast["nom"] not in self.sheets_given:
                            self.sheets_given.add(beast["nom"])
                            self.sheets_due.append(beast)
                    # the player said it goes back to the others and the GM turns to their place: its token comes along (Board.rejoin)
                    back = who if who and ev["patch"].get("lieu") and self.GOING_BACK.search(rules.fold(text)) else None
                    self.board.apply(ev["patch"], back=back)
                    self.trap_sprung()          # a trap set off by the GM: the table resolves it, and the GM narrates the outcome right after
                    self.state["carte"] = self.board.public()
                    self.seq += 1
                    await self.send({"type": "state", "state": self.state, **({} if first else {"seq": self.seq})})
                elif kind == "world" and self.world.data:
                    was = dict(self.world.party)
                    self.notes_due += ["(monde : " + n + ")" for n in self.world.apply(ev["patch"])]
                    self.world_facts(ev["patch"])          # a fact for every table of this world, a contract done
                    if self.world.party.get("route") and not was.get("route"):
                        await self.leave_sounds()
                    walked = self.travel_days(was, self.world.party)          # days of travel: the bastions' time goes on
                    with contextlib.suppress(TypeError, ValueError):          # « du temps passe » without a journey (DND-e38)
                        walked += max(0.0, float(ev["patch"].get("passe") or 0))
                    if walked:
                        await self.pass_days(walked)
                    self.positions_keep()          # each character of the game stands where the group stands (DND-e38)
                    gone = ev["patch"].get("quitte")          # a character who goes its own way, said aloud (DND-e38)
                    for ref in (gone if isinstance(gone, list) else [gone] if gone else []):
                        who_ = next((s.get("nom") for s in self.party() if token_key(s.get("nom") or "") == token_key(str(ref))), None)
                        if who_:
                            await self.part_ways(who_, by_gm=True)
                        else:
                            self.notes_due.append(f"(monde : personne ne s'appelle « {ref} » dans la partie.)")
                    self.state["monde"] = self.world_view()
                    if self.campaign:                           # where the party is and what it knows is kept as it goes, not only at the end
                        self.campaign["monde"] = self.world.saved()
                        self.campaigns.save(self.campaign)
                    self.seq += 1
                    await self.send({"type": "state", "state": self.state, "seq": self.seq})
                elif kind == "world":          # a game without a world map still says what it made true
                    self.world_facts(ev["patch"])
                elif kind == "eveil":
                    if self.meta_on:
                        self.notes_due += ["(" + n + ")" for n in self.meta.apply(ev["patch"], day=self.day())]
                        if self.world.data and ev["patch"].get("presage"):          # the omen shows in the party's list, by the world map
                            self.state["monde"] = self.world_view()
                            self.seq += 1
                            await self.send({"type": "state", "state": self.state, "seq": self.seq})
                elif kind == "bastion":
                    await self.bastion_line(ev["patch"])
                elif kind == "state":
                    before = {"pv": json.loads(json.dumps(self.state.get("pv") or {})), "combat": dict(self.state["combat"]) if isinstance(self.state.get("combat"), dict) else None}
                    if hasattr(self.R, "on_patch") and isinstance(ev["patch"], dict):          # a light system's own words in [ETAT], and a re-roll it asks again
                        notes, again = self.R.on_patch(self.state, ev["patch"], self.party())
                        self.rule_notes += notes
                        for raw in again:
                            if self.take_ask(raw):
                                self.seq += 1
                                await self.send({"type": "state", "state": self.state, "seq": self.seq})
                    if self.code("etat"):          # hit points, conditions, slots, the order: the GM's words are intents (DND-8dp)
                        self.code_state(ev["patch"])
                    if self.code("objets") and self.code_goods(ev["patch"]):          # coins and things: intents too (DND-p8x)
                        await self.send({"type": "characters"}, log=False)
                    if self.code("jets") and "verdict" in ev["patch"]:          # the GM overrides the table's verdict on a check (DND-p8x)
                        self.code_verdict(ev["patch"].pop("verdict"))
                    if self.code("repos") and "usage" in ev["patch"]:          # a use of a feature the screens did not see (DND-p8x)
                        uses = ev["patch"].pop("usage")
                        for name, v in (uses.items() if isinstance(uses, dict) else []):
                            for key, n in (v.items() if isinstance(v, dict) else [(x, 1) for x in (v if isinstance(v, list) else [v])]):
                                feat = hors_combat.feature_said(key)
                                if feat:
                                    self.code_use(str(name), feat, max(1, combat.number(n) or 1), by_gm=True)
                    if isinstance(ev["patch"].get("combat"), dict):                  # the GM says whose turn it is: an ended turn is over for good
                        ev["patch"]["combat"].pop("fini", None)
                        if isinstance(self.state.get("combat"), dict):
                            self.state["combat"].pop("fini", None)
                    if isinstance(ev["patch"].get("pv"), dict):                      # temporary hit points stay until the GM says otherwise
                        for name, h in ev["patch"]["pv"].items():
                            old = (self.state.get("pv") or {}).get(name)
                            if isinstance(h, dict) and "temp" not in h and isinstance(old, dict) and old.get("temp"):
                                h["temp"] = old["temp"]
                    if isinstance(ev["patch"].get("pf2"), dict):          # Pathfinder's own keeping (hero points, attacks...): merged; "critique"/"touche" are read once by the rules
                        ev["patch"]["pf2"] = {**(self.state.get("pf2") or {}), **ev["patch"]["pf2"],
                                              "heroisme": {**((self.state.get("pf2") or {}).get("heroisme") or {}), **(ev["patch"]["pf2"].get("heroisme") or {})}}
                    for key in ("pv", "etats", "emplacements", "argent"):            # the GM sends only what changes: merge per name, an empty list clears
                        if isinstance(ev["patch"].get(key), dict):
                            merged = {**(self.state.get(key) or {}), **ev["patch"][key]}
                            ev["patch"][key] = {k: v for k, v in merged.items() if v not in (None, [], "")}
                    if isinstance(ev["patch"].get("argent"), dict):            # the purse is kept on the sheet itself: it survives the game
                        self.keep_purses(ev["patch"]["argent"])
                    if "niveau" in ev["patch"]:                                 # the level granted to the party: each screen then offers it
                        try:
                            ev["patch"]["niveau"] = min(20, max(1, int(ev["patch"]["niveau"])))
                        except (TypeError, ValueError):
                            del ev["patch"]["niveau"]
                    if "moment" in ev["patch"]:                                 # the time of day the players know: dawn, day, dusk, night, or nothing when they cannot tell
                        said = token_key(str(ev["patch"]["moment"] or ""))
                        ev["patch"]["moment"] = next((m for m in ("aube", "jour", "crepuscule", "nuit") if said.startswith(m[:4])), "")
                    rest = ev["patch"].pop("repos", None)          # a rest granted: done by the table (rules.rest), after this patch
                    self.look_up(ev["patch"].pop("fiches", None))
                    foes = ev["patch"].pop("ennemis", None)                     # taken out before anything reaches a screen or the journal
                    if isinstance(foes, dict):
                        for name, h in foes.items():
                            if isinstance(h, dict) and isinstance(h.get("pv"), (int, float)):
                                self.foes[str(name)[:60]] = {**self.foes.get(str(name)[:60], {}), **{k: h[k] for k in ("pv", "max") if isinstance(h.get(k), (int, float))}}
                            elif h is None:
                                self.foes.pop(str(name)[:60], None)
                    cast = ev["patch"].pop("voix", None)
                    if isinstance(cast, dict):
                        self.voice_cast.update({str(k)[:40]: str(v)[:40] for k, v in cast.items()})
                        ev["patch"]["voix"] = dict(self.voice_cast)             # kept in the state: the whole cast so far
                    loot = ev["patch"].pop("butin", None)
                    if isinstance(loot, dict) and self.keep_loot(loot):
                        await self.send({"type": "characters"}, log=False)      # every screen reloads the sheets
                    fight, was = ev["patch"].get("combat"), self.state.get("combat")
                    if isinstance(fight, dict) and isinstance(was, dict):      # a new turn sent alone keeps the order of the fight
                        ev["patch"]["combat"] = {**was, **{k: v for k, v in fight.items() if v not in (None, [], "")}}
                    for own in ("coups", "temeraire"):          # the table's own keeping of the turn, never the GM's
                        ev["patch"].pop(own, None)
                    if "des_bloques" in ev["patch"]:          # the GM locks a player's dice, or opens them again (prompts/gm_system.md)
                        ev["patch"]["des_bloques"] = dice_locks(ev["patch"]["des_bloques"])
                    self.state.update(ev["patch"])
                    self.sync_coups()
                    if "combat" in ev["patch"] and not self.state.get("combat"):          # the fight is over: Reckless Attack and Rage with it
                        self.state.pop("temeraire", None)
                        for name in list((self.state.get("etats") or {}).keys()):
                            if any(rules.fold(c) == "rage" for c in rules._conds(self.state, name)):
                                rules._set_conds(self.state, name, [c for c in rules._conds(self.state, name) if rules.fold(c) != "rage"])
                    self.rule_notes += self.R.on_state(self.state, before, self.turn_no, self.war_casters(), self.lang)          # concentration saves, death saves
                    if rest is not None and self.code("repos"):          # the table does the whole rest: hit dice, features, exhaustion (DND-p8x)
                        self.code_rest(rest)
                    elif isinstance(rest, dict):
                        for kind in ("long", "court"):
                            if isinstance(rest.get(kind), list):
                                self.rule_notes += self.R.rest(self.state, kind, rest[kind], self.board.pcs)
                    self.sync_areas((before["combat"] or {}).get("tour"))          # lasting areas: ended with their spell, drifting clouds
                    if "combat" in ev["patch"] and not self.state.get("combat"):          # the fight is over: the ledger is closed
                        self.inits = {}          # the next fight asks every initiative again
                        if not self.code("etat"):          # the code keeps the ledger: a wolf that fled comes back with its wounds, the dead stay dead (DND-8dp)
                            self.foes = {}
                    first = not self.board.place
                    if ev["patch"].get("lieu") and ev["patch"]["lieu"] != self.board.place:
                        # the place often arrives after the tokens of the new scene: put them back on the new map
                        self.board.apply({"lieu": ev["patch"]["lieu"], "pions": placed})
                    first = first and bool(self.board.place)          # the first map of the game is shown at once, not when the opening narration reaches it
                    self.state["carte"] = self.board.public()
                    self.seq += 1
                    await self.send({"type": "state", "state": self.state, **({} if first else {"seq": self.seq})})
                elif kind == "error":
                    await self.send({"type": "error", "text": ev["text"], **({"key": ev["key"]} if ev.get("key") else {})})
                elif kind == "end" and ev.get("cost_usd") is not None:
                    await self.send({"type": "meter", "cost_usd": ev["cost_usd"]})
                    self.count_cost(ev["cost_usd"])
                    await self.send({"type": "spend", **self.spending()}, log=False)
            if self.place_talkers(talkers, who):
                self.state["carte"] = self.board.public()
                self.seq += 1
                await self.send({"type": "state", "state": self.state, "seq": self.seq})
            if self.road_board():          # on the road: the road's own map, never the town left behind (Alex, 16 Dec 2026)
                self.state["carte"] = self.board.public()
                self.seq += 1
                await self.send({"type": "state", "state": self.state, "seq": self.seq})
            await self.road_music()
            await self.send({"type": "thinking", "on": False})
            self.length_note = self.too_long(spoken, self.board.place != place_was)
            if pending:
                await asyncio.gather(*pending, return_exceptions=True)

    # a player says its character goes back to the others (« je retourne lire la page », « je les rejoins », « I go back in »)
    GOING_BACK = re.compile(r"\b(je retourne(?! (le|la|un|une|son|sa|ce|cette|mon|ma|ton|ta)\s)|je reviens|je rentre|je (les )?rejoins|je vais (les )?rejoindre|je les suis|je remonte|je redescends"
                            r"|on (y )?retourne|on revient|on rentre|on (les )?rejoint|nous (y )?retournons|nous revenons|nous (les )?rejoignons"
                            r"|retour (aupres|vers|dans|a la|au)|i (go|come|head|walk) back|we (go|come|head) back|i return|i rejoin|back inside)\b")

    # a speaker that is no one standing in the scene: a voice, a crowd, a letter read aloud, a thought
    NOT_THERE = {"voix", "echo", "foule", "choeur", "lettre", "message", "pensee", "narrateur", "tous", "assemblee", "public", "pnj", "mj", "voice", "crowd", "letter"}

    def place_talkers(self, talkers: list[tuple[str, str | None]], who: str | None) -> bool:
        """Who spoke this turn and has no token on the map where they spoke gets one, next to the player who acted (DND-czob, Alex 17 Dec 2026:
        « la voyageuse est apparue seulement quand elle a interagi »). Done after the whole reply, so the GM's own [CARTE] of the same reply
        counts first. Never a character of the players, never a voice off stage, never on a map the party left during the reply."""
        if not self.board.active:
            return False
        pcs = {token_key(s.get("nom") or "") for s in self.party()}
        done = False
        for name, place in dict.fromkeys(talkers):
            key = token_key(name)
            if not key or place != self.board.place or key in pcs or set(key.replace("'", " ").split()) & self.NOT_THERE:
                continue
            if self.board.speaker_token(name, who):
                self.code_log("pion_parle", qui=name, pres_de=who)
                done = True
        return done

    def turn_message(self, text: str, who: str | None) -> tuple[str, str]:
        """What the GM gets this turn, in two parts (DND-d3p). The message stays in the conversation: the words said, the table's
        decisions, the sheets handed over (places, creatures, items). The state is true for this turn only and the next one replaces
        it (where everyone stands, the exits, the enemies' hit points, the GM's dice): the engine keeps it out of the cached conversation."""
        message = f"[{who}] {text}" if who else text
        if self.rule_notes:                              # decided by the table's code: the GM tells it, he does not judge it again
            message += "\n(règles tenues par la table, à raconter telles quelles : " + " ".join(self.rule_notes) + ")"
            self.rule_notes = []
        message += self.map_sheets()
        if self.sheets_due or self.notes_due:            # the creatures placed and the texts asked for last turn, once
            message += "\n(fiches, pour toi seul :\n" + "\n".join([type(self.bestiary).sheet(m) for m in self.sheets_due] + self.notes_due) + ")"
            self.sheets_due, self.notes_due = [], []
        state = []
        if self.world.data:
            state.append(self.world.note())
        if self.code("etat"):                            # what the table holds (DND-8dp): hit points, conditions, slots, the order, the enemies
            state.append(self.code_line())
        elif self.foes:                                  # the GM's ledger of the enemies' hit points, handed back each turn
            state.append("(points de vie des ennemis, pour toi seul : " + ", ".join(f"{n} {h.get('pv')}/{h.get('max', '?')}" for n, h in self.foes.items()) + ")")
        if hasattr(self.R, "turn_line"):          # what a light system holds (tokens, gags, troubles): this turn only
            line = self.R.turn_line(self.state)
            if line:
                state.append(line)
        if self.board.active:
            state.append(self.board.note(who))
            weighed = self.balance_line()
            if weighed:
                state.append(weighed)
        if getattr(self, "length_note", ""):          # the last reply ran long: told once, with this message
            state.append("(" + self.length_note + ")")
            self.length_note = ""
        if self.code("monstres"):          # the monsters' attacks rolled ahead, for the creatures whose turn may come (DND-8dp)
            try:
                state.append(self.monster_line())
            except Exception as exc:          # never in the way of a turn: the GM rolls them himself this once
                self.prerolls = {}
                self.note({"type": "code_mj", "verbe": "erreur", "ou": "monster_line", "erreur": f"{type(exc).__name__}: {exc}"[:200]})
        dice = gm_dice()
        self.note({"type": "gm_dice", "dice": dice})          # kept in the journal only: what really fell, to compare with what the GM wrote
        state.append(dice)
        return message, "\n".join(x for x in state if x)

    def map_sheets(self) -> str:
        """The whole sheet of each place the party stands on that this conversation does not hold yet (DND-d3p): the system prompt only
        has an index of the places, so the GM gets a place's zones, scenery, exits and things when the party gets there, once."""
        if not self.brain:
            return ""
        if not getattr(self.brain, "alive", True) or not isinstance(getattr(self.brain, "told", None), set):
            self.brain.told = set()          # the engine starts again with this message: a new conversation holds no sheet yet
        places = [self.board.place] + list(self.board.levels) if self.board.place else [getattr(self, "first_place", None)]
        out = ""
        for place in dict.fromkeys(p for p in places if p):
            if place in self.brain.told:
                continue
            sheet = self.board.place_sheet(place)
            if sheet:
                self.brain.told.add(place)
                out += f"\n(fiche du lieu `{place}`, pour toi seul{'' if place == self.board.place else ', où le groupe en était resté' if not self.board.place else ', où sont aussi des personnages'} :\n{sheet})"
        return out

    def journal_call(self, entry: dict) -> None:
        """One GM call in the GM journal (DND-d3p), beside the session's log: what was sent (the system prompt by its hash, kept once in
        journaux/prompts/), what came back word for word, the model, the tokens, the cost and the wait for the first word. Enough to send the
        same call again (tools/replay_turn.py). Size-bounded: past GM_JOURNAL_MAX bytes, the texts are left out and only the numbers stay."""
        if not self.log_file:
            return
        gm_journal(self.log_file, entry)

    async def _voice(self, seq: int, speaker: str, text: str, mood: str | None = None) -> None:
        if os.environ.get("DND_TTS") == "off":       # long automated playtests: no voice quota spent
            await self.send({"type": "audio", "seq": seq, "speaker": speaker, "url": None})
            return
        said = getattr(self, "said_last", {})          # the speaker's line before this one: the voice keeps one tone from line to line (Alex, 4 Dec 2026)
        before, said[speaker] = said.get(speaker), text
        self.said_last = said
        try:
            path = await tts.synth(text, speaker, chosen=self.voice_cast.get(speaker), mood=mood, lang=self.lang, choices=self.voice_choices(), before=before)
            await self.send({"type": "audio", "seq": seq, "speaker": speaker, "url": f"/tts/{path.name}"})
        except Exception as e:
            await self.send({"type": "audio", "seq": seq, "speaker": speaker, "url": None, "error": str(e)[:200]})


def adventure_path(adventure_id: str, lang: str = "fr", suffix: str = ".md") -> Path:
    """An adventure's file in the table's language (data/adventures/<lang>/), else the French one."""
    own = DATA / "adventures" / lang / f"{adventure_id}{suffix}"
    return own if lang != "fr" and own.exists() else DATA / "adventures" / f"{adventure_id}{suffix}"


def gm_dice() -> str:
    """Real dice for the GM's secret rolls: the model must not make up its own numbers."""
    roll = lambda sides, n: ", ".join(str(secrets.randbelow(sides) + 1) for _ in range(n))
    return (f"(dés du MJ : d20 : {roll(20, 10)} ; d12 : {roll(12, 3)} ; d10 : {roll(10, 4)} ; "
            f"d8 : {roll(8, 6)} ; d6 : {roll(6, 8)} ; d4 : {roll(4, 4)})")


GM_JOURNAL_MAX = int(os.environ.get("DND_GM_JOURNAL_MAX") or 40_000_000)          # bytes of GM journal per session (a 3-hour evening is a few MB)
SECRET_RE = re.compile(r"sk-ant-[A-Za-z0-9_\-]{8,}|(?i:(?:api[_-]?key|password|secret|token)\s*[=:]\s*)\S{12,}")


def gm_journal(log_file: Path, entry: dict) -> Path:
    """Write one GM call to <session>.mj.jsonl (see Table.journal_call). Returns the journal's path."""
    path = log_file.with_suffix(".mj.jsonl")
    entry = dict(entry)
    if entry.get("type") == "gm_compaction":          # the conversation was summarized: tokens before, the summary itself (DND-d3p)
        row = {**entry, "ts": int(dt.datetime.now().timestamp() * 1000)}
        if isinstance(row.get("summary"), str):
            row["summary"] = SECRET_RE.sub("[secret]", row["summary"])
        with path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False, default=str) + "\n")
        return path
    system = str(entry.pop("system", "") or "")
    sha = hashlib.sha256(system.encode("utf-8")).hexdigest()[:16]
    prompts = log_file.parent / "prompts"
    if system and not (prompts / f"{sha}.md").exists():
        prompts.mkdir(parents=True, exist_ok=True)
        (prompts / f"{sha}.md").write_text(SECRET_RE.sub("[secret]", system), encoding="utf-8")
    u = entry.get("usage") or {}
    tokens = {"input": u.get("input_tokens"), "cache_read": u.get("cache_read_input_tokens"), "cache_write": u.get("cache_creation_input_tokens"),
              "output": u.get("output_tokens")}
    total = entry.pop("cost_total_usd", None)          # the engines give the session's cost so far: this call's is the difference
    last = getattr(gm_journal, "last_cost", {}).get((str(path), entry.get("session")))
    cost = round(total - (last or 0.0), 6) if isinstance(total, (int, float)) else None
    if isinstance(total, (int, float)):
        gm_journal.last_cost = {**getattr(gm_journal, "last_cost", {}), (str(path), entry.get("session")): total}
    row = {"type": "gm_call", "ts": int(dt.datetime.now().timestamp() * 1000), **entry, "system_sha": sha, "system_chars": len(system),
           "tokens": tokens, "cost_usd": cost}
    for k in ("message", "state", "raw", "error"):
        if isinstance(row.get(k), str):
            row[k] = SECRET_RE.sub("[secret]", row[k])
    if path.exists() and path.stat().st_size > GM_JOURNAL_MAX:          # full: the numbers only, never the texts
        row = {k: v for k, v in row.items() if k not in ("message", "state", "raw")} | {"tronque": True}
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return path


famille = Table()                    # the server's own table: its addresses, its files and its settings are what they always were
registry = tables.Registry(Path(os.environ["DND_TABLES_DIR"]) if os.environ.get("DND_TABLES_DIR") else DATA / "tables", lambda tid, chosen, folder: Table(tid, chosen, folder))
table = tables.Current(famille)      # in a request: the table the request is about (/t/<id>/...), else the family table
ONE_SHEET = os.environ.get("DND_ONE_SHEET", "on") != "off"          # off while the PC's sync service still runs the code from before (it would copy stubs home)
SHEETS = sheets.Store(registry.home, lambda: ONE_SHEET and accounts.ON and tables.MULTI)          # one sheet per character, shared by its tables (DND-e38)
LOCKS = sheets.Locks(registry.home / "parties.json")          # a character plays in one game at a time (DND-e38)


def table_by_id(tid: str | None):
    """The game object of a table by its id ("famille" or "" for the family table), if it is in memory."""
    return famille if tid in ("", "famille", None) else registry.live.get(tid)


people = accounts.Accounts(registry.home)          # who signed in, and who belongs to which table (used only when DND_ACCOUNTS=on)
_whisper = None
# Speech to text: ElevenLabs Scribe (DND_STT=scribe, docs/plan_cloud.html; Alex chose Scribe over Voxtral, then on the PC too,
# 4 Dec 2026: it hears the names far better, docs/ecoute_scribe_whisper.html), given the names of the game to listen for;
# else Whisper on this machine's GPU. With Scribe, a machine that has a GPU keeps Whisper loaded as the spare (Internet down).
SCRIBE = os.environ.get("DND_STT") == "scribe"


def gpu() -> bool:
    try:
        import ctranslate2
        return ctranslate2.get_cuda_device_count() > 0
    except Exception:
        return False


def load_whisper():
    global _whisper
    if SCRIBE and _whisper is None and not gpu():          # a rented server: no GPU, no spare
        return None
    if _whisper is None:
        from faster_whisper import WhisperModel
        try:
            _whisper = WhisperModel("large-v3", device="cuda", compute_type="float16")
        except Exception:
            _whisper = WhisperModel("small", device="cpu", compute_type="int8")
    return _whisper


def scribe_terms(words: list[str] | None) -> list[str]:
    """The names Scribe listens for, as it takes them: five words at most each (« Each keyword can contain at most 4 spaces »: an
    adventure's long title made every sentence of a game fail, 13 Dec 2026), so a longer one gives its capitalised words instead
    (the places of a title), 40 characters, 50 terms."""
    out = []
    for w in words or []:
        w = " ".join(str(w or "").split())
        if not w:
            continue
        if len(w.split()) > 5:
            out += [x.strip(".,:;!?«»()\"'’—–-") for x in w.split() if x[:1].isupper()]
        else:
            out.append(w[:40])
    return sorted({x for x in out if x and len(x.split()) <= 5})[:50]


def scribe(path: str, lang: str = "fr", words: list[str] | None = None) -> str:
    """Speech to text by ElevenLabs Scribe, in the table's language, listening for the names of the game."""
    import httpx
    data = {"model_id": "scribe_v3", "language_code": {"fr": "fra", "en": "eng"}.get(lang, lang), "tag_audio_events": "false"}
    terms = scribe_terms(words)

    def ask(terms):
        with open(path, "rb") as f:
            return httpx.post("https://api.elevenlabs.io/v1/speech-to-text", headers={"xi-api-key": tts.credential("ELEVENLABS_API_KEY")},
                              data={**data, **({"keyterms": terms} if terms else {})}, files={"file": (Path(path).name, f, "audio/webm")}, timeout=60)
    r = ask(terms)
    if r.status_code == 400 and terms:          # a name Scribe refuses never costs the player his sentence: once more, without the names
        print(f"scribe refused the names ({r.text[:200]}); heard without them", flush=True)
        r = ask([])
    r.raise_for_status()
    return (r.json().get("text") or "").strip()


def transcribe(path: str, lang: str = "fr", words: list[str] | None = None) -> str:
    """Speech to text on the GPU, in the table's language; the model is loaded once at startup and kept."""
    if SCRIBE:
        try:
            return scribe(path, lang, words)
        except Exception:
            if load_whisper() is None:
                raise
    segments, _ = load_whisper().transcribe(path, language=lang, beam_size=3, vad_filter=True,
                                            initial_prompt="Partie de Donjons et Dragons autour d'une table." if lang == "fr" else "A tabletop role-playing game around a table.")
    return " ".join(s.text.strip() for s in segments).strip()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    global MAIN_LOOP
    MAIN_LOOP = asyncio.get_running_loop()
    # Load the slow parts before anyone sits down: speech recognition and the voices.
    warm = [asyncio.create_task(asyncio.to_thread(load_whisper))]
    if os.environ.get("DND_TTS") != "off":
        warm.append(asyncio.create_task(tts.warm_up()))
    yield
    for t in warm:
        t.cancel()
    for t in (famille, *registry.live.values()):
        if t.brain:
            await t.brain.stop()
    for t in (famille, *registry.live.values()):
        await t.lights.restore()


app = FastAPI(lifespan=lifespan)


@app.middleware("http")
async def fresh_code(request: Request, call_next):
    """The screens' code and styles are checked again at each load (an unchanged file costs a 304): a phone that kept yesterday's style
    sheet with today's script drew the « Ready? » card nowhere (Alex, 13 Dec 2026, « ça fait juste griser le bouton »)."""
    response = await call_next(request)
    path = request.url.path
    if "/static/" in path and path.rsplit(".", 1)[-1] in ("js", "css", "html", "json") and "cache-control" not in response.headers:
        response.headers["Cache-Control"] = "no-cache"
    return response


OPEN = ("/api/health", "/api/me", "/api/mentions")          # what a stranger may ask of a server that has accounts
ACCOUNT_WIDE = ("/api/tables", "/api/mes-personnages", "/api/systems", "/api/atelier", "/api/accueil", "/api/accueil/seul")          # asked of the server by a signed-in account, about all its tables


async def who_asks(request: Request, call_next):
    """A server with accounts: every request is tied to its account, and the table it is about lets in its members only."""
    account = people.who(request.cookies.get(accounts.COOKIE))
    request.state.account, request.state.role = account, ""
    path = request.url.path
    if request.method not in ("GET", "HEAD", "OPTIONS"):          # a page of another site must not act with this browser's session
        origin = request.headers.get("origin")
        if origin and origin.split("://", 1)[-1] != request.headers.get("host"):
            return JSONResponse({"detail": "origine refusée"}, 403)
    looks = request.method in ("GET", "HEAD")
    offer = path.startswith("/api/invitation/")          # an invitation is read by whoever holds its address, before signing in
    if path.startswith("/api/") and path not in OPEN and not (path == "/api/ecran" and not looks) and not (offer and looks):
        role = ""
        if account and path not in ACCOUNT_WIDE and not offer:
            role = people.role(table.id, account) if table.id else ("super_admin" if account["role"] == "super_admin" else "")
        if not role and looks and table.id and people.screen_of(request.cookies.get(accounts.SCREEN_COOKIE)) == table.id:
            role = "ecran"          # the shared screen of this table: it looks, it never writes
        if not account and role != "ecran":
            return JSONResponse({"detail": "connexion requise"}, 401)
        if not role and path not in ACCOUNT_WIDE and not offer:
            return JSONResponse({"detail": "vous n'êtes pas à cette table"}, 403)
        if role == "spectateur" and not looks:
            return JSONResponse({"detail": "un spectateur regarde la partie sans y toucher"}, 403)
        request.state.role = role
    return await call_next(request)


if accounts.ON:
    app.middleware("http")(who_asks)


def reads_books(request: Request) -> bool:
    """May this request see content taken from the table's books? Always on a server without accounts; else members of a table that plays them."""
    if not accounts.ON:
        return True
    account = getattr(request.state, "account", None)
    if not account:
        return False
    if table.id:
        return bool(people.role(table.id, account))
    return account["role"] == "super_admin" or any((registry.settings(t) or {}).get("rules") == "books" for t in people.tables_of(account))


@app.get("/manifest.webmanifest")
async def web_manifest():
    """The table installs as an app on a phone or a computer (Alex, 17 Dec 2026: « On peut supporter le web app pour installer ? »)."""
    return FileResponse(WEB / "manifest.webmanifest", media_type="application/manifest+json", headers={"Cache-Control": "no-cache"})


@app.get("/sw.js")
async def service_worker():
    """The app's service worker, at the root so that it covers every table (/t/<id>/): it caches nothing but a page for no network."""
    return FileResponse(WEB / "sw.js", media_type="text/javascript", headers={"Cache-Control": "no-cache", "Service-Worker-Allowed": "/"})


@app.get("/")
async def index(request: Request):
    if not accounts.ON:
        return page("index.html")
    if not table.id:
        return FileResponse(WEB / "accueil.html")          # the front door: sign in, then one's tables
    if not people.role(table.id, request.state.account) and people.screen_of(request.cookies.get(accounts.SCREEN_COOKIE)) != table.id:
        return RedirectResponse(f"/?suite=/t/{table.id}/", 303)
    return page("index.html")


def page(name: str) -> Response:
    """A page of the screens, with the language of the table written in it (<html data-lang>): the screen takes it unless its player chose another."""
    text = (WEB / name).read_text(encoding="utf-8")
    return Response(text.replace('<html lang="fr">', f'<html lang="fr" data-lang="{table.lang}">', 1), media_type="text/html; charset=utf-8",
                    headers={"Cache-Control": "no-cache"})


@app.get("/l10n/{lang}.js")
async def l10n_table(lang: str):
    """The texts of the screens in one language, over the French ones (a text not translated yet shows in French), as a script
    the page loads before its own code."""
    if lang not in ("fr", "en"):
        raise HTTPException(404, "langue inconnue")
    texts = json.loads((WEB / "l10n" / "fr.json").read_text(encoding="utf-8"))
    if lang != "fr" and (WEB / "l10n" / f"{lang}.json").exists():
        texts.update({k: v for k, v in json.loads((WEB / "l10n" / f"{lang}.json").read_text(encoding="utf-8")).items() if v not in (None, "")})
    return Response("window.L10N_TABLE = " + json.dumps(texts, ensure_ascii=False) + ";\n", media_type="text/javascript; charset=utf-8",
                    headers={"Cache-Control": "no-cache"})


@app.get("/rejoindre/{token}")
async def open_invitation(token: str):
    """The address of an invitation: the front door shows what it offers, after sign-in if need be."""
    if not accounts.ON:
        raise HTTPException(404)
    return RedirectResponse("/?invitation=" + quote(token), 303)


@app.get("/api/invitation/{token}")
async def read_invitation(token: str):
    offer = people.invitation(token) if accounts.ON else None
    if not offer:
        raise HTTPException(410, "cette invitation n'est plus valable")
    return {"table": (registry.settings(offer["table_id"]) or {}).get("name", ""), "role": offer["role"], "par": offer["par"]}


@app.post("/api/invitation/{token}")
async def accept_invitation(token: str, request: Request):
    offer = people.accept(token, request.state.account) if accounts.ON else None
    if not offer:
        raise HTTPException(410, "cette invitation n'est plus valable")
    return {"table": offer["table_id"], "role": people.role(offer["table_id"], request.state.account)}


def master(request: Request) -> None:
    if not accounts.ON or not table.id:
        raise HTTPException(404)
    if request.state.role not in ("maitre", "super_admin"):
        raise HTTPException(403, "réservé au maître de table")


@app.get("/api/invitations")
async def list_invitations(request: Request):
    master(request)
    return people.invitations(table.id)


@app.post("/api/invitations")
async def new_invitation(body: dict, request: Request):
    """A link that lets friends in. It is shown once: the server keeps only its fingerprint."""
    master(request)
    try:
        token = people.invite(table.id, request.state.account, body.get("role") or "joueur", body.get("jours") or 7, body.get("usages") or 6)
    except (ValueError, TypeError) as e:
        raise HTTPException(400, str(e))
    return {"lien": f"https://{request.headers.get('host')}/rejoindre/{token}"}


@app.delete("/api/invitations/{short}")
async def revoke_invitation(short: str, request: Request):
    master(request)
    if not people.revoke(table.id, short):
        raise HTTPException(404)
    return {"ok": True}


@app.get("/api/qr")
async def qr(texte: str, request: Request):
    """A QR code of an address of this server (an invitation, the table), drawn here: nothing is sent to anyone else."""
    master(request)
    if not texte.startswith(f"https://{request.headers.get('host')}/") or len(texte) > 300:
        raise HTTPException(400)
    import io
    import qrcode
    import qrcode.image.svg
    out = io.BytesIO()
    qrcode.make(texte, image_factory=qrcode.image.svg.SvgPathImage, box_size=12, border=2).save(out)
    return Response(out.getvalue(), media_type="image/svg+xml")


@app.delete("/api/membres/{account_id}")
async def remove_member(account_id: int, request: Request):
    """The master takes someone off the table. Not themself: a table keeps a master."""
    master(request)
    if account_id == request.state.account["id"]:
        raise HTTPException(400, "le maître de table ne peut pas se retirer lui-même")
    people.leave(table.id, account_id)
    return {"ok": True}


@app.post("/api/ecran/code")
async def screen_code(request: Request):
    """A six-digit code, good for ten minutes, to type on the shared screen."""
    master(request)
    return {"code": people.screen_code(table.id), "minutes": accounts.CODE_SECONDS // 60}


@app.post("/api/ecran")
async def pair_screen(body: dict, request: Request):
    """The shared screen types its code and is tied to the table: it may look and follow the game, never write."""
    if not accounts.ON:
        raise HTTPException(404)
    got = people.pair(body.get("code"), request.client.host if request.client else "?")
    if not got:
        raise HTTPException(403, "code inconnu ou expiré")
    answer = JSONResponse({"table": got[0]})
    answer.set_cookie(accounts.SCREEN_COOKIE, got[1], max_age=accounts.SCREEN_DAYS * 86400, httponly=True, secure=True, samesite="lax", path="/")
    return answer


@app.delete("/api/ecran")
async def unpair_screens(request: Request):
    request.state.role = people.role(table.id, request.state.account) if table.id and request.state.account else ""
    master(request)
    return {"retires": people.unpair(table.id)}


@app.get("/auth/google/login")
async def sign_in(request: Request, suite: str = "/"):
    if not accounts.ON:
        raise HTTPException(404)
    if not people.configured():
        raise HTTPException(503, "la connexion Google n'est pas réglée sur ce serveur")
    return RedirectResponse(people.begin(f"https://{request.headers.get('host')}/auth/google/callback", suite), 303)


@app.get("/auth/google/callback")
async def signed_in(state: str = "", code: str = ""):
    if not accounts.ON:
        raise HTTPException(404)
    try:
        token, go = await people.finish(state, code)
    except ValueError as e:
        return RedirectResponse("/?erreur=" + quote(str(e)), 303)
    claim_sheets(people.who(token))
    answer = RedirectResponse(go, 303)
    answer.set_cookie(accounts.COOKIE, token, max_age=accounts.SESSION_DAYS * 86400, httponly=True, secure=True, samesite="lax", path="/")
    return answer


def claim_sheets(account: dict | None) -> list[str]:
    """The characters the master gave by Google address to someone who had no account yet (Alex, 4 Dec 2026: a character kept for a Google address):
    at that person's sign-in they become theirs, and they sit at the table as players. Returns the tables joined."""
    if not account or not tables.MULTI:
        return []
    email, joined = str(account.get("email") or "").strip().lower(), []
    for f in registry.home.glob("*/characters/*.json"):
        try:
            sheet = read_sheet(f)
        except (OSError, ValueError):
            continue
        if not email or str(sheet.get("compte_email") or "").strip().lower() != email or sheet.get("compte"):
            continue
        sheet["compte"] = account["id"]
        sheet.pop("compte_email", None)
        write_sheet(f, sheet)
        tid = f.parent.parent.name
        if not people.role(tid, account):
            people.join(tid, account["id"], "joueur")
            joined.append(tid)
    return joined


@app.post("/auth/logout")
async def sign_out(request: Request):
    people.close_session(request.cookies.get(accounts.COOKIE))
    answer = JSONResponse({"ok": True})
    answer.delete_cookie(accounts.COOKIE, path="/")
    return answer


def others_characters(account: dict) -> set[str]:
    """The names of this table's characters that belong to another account (an ownerless sheet is anyone's)."""
    out = set()
    for f in table.char_dir.glob("*.json"):
        with contextlib.suppress(OSError, ValueError):
            sheet = read_sheet(f)
            if sheet.get("compte") and sheet.get("compte") != account["id"]:
                out.add(sheet.get("nom") or f.stem)
    return out


@app.get("/api/me")
async def me(request: Request):
    """Who is signed in on this browser. A server without accounts says so."""
    account = getattr(request.state, "account", None) if accounts.ON else None
    return {"comptes": accounts.ON, "google": accounts.ON and people.configured(),
            "compte": {**{k: account[k] for k in ("nom", "email", "role", "packs")}, "id": account["id"]} if account else None,          # the id: a screen ticks its own characters (DND-2hot)
            "role": (people.role(table.id, account) or ("ecran" if people.screen_of(request.cookies.get(accounts.SCREEN_COOKIE)) == table.id else "")) if accounts.ON and table.id else ""}


@app.get("/api/membres")
async def table_members(request: Request):
    """Who sits at this table (a server with accounts, the table's master only)."""
    if not accounts.ON or not table.id:
        raise HTTPException(404)
    if request.state.role not in ("maitre", "super_admin"):
        raise HTTPException(403, "réservé au maître de table")
    return people.members_full(table.id)


def _config() -> dict:
    try:
        return json.loads((DATA / "config.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


@app.get("/api/health")
async def health():
    return {"ok": True, "stt_ready": SCRIBE or _whisper is not None, "started": table.state.get("started", False), "brain": bool(table.brain and table.brain.alive),
            "trial": bool(os.environ.get("DND_ESSAI")), "lamp": {"available": table.lights.enabled, "active": not table.lights.paused},
            "language": table.lang, "edit": "free" if names.edit_free() else "locked", "content": "srd" if table.free else "books", "engine": engines.named(table.config().get("engine")).name,
            "table": table.id, "name": table.settings.get("name", ""), "tables": tables.MULTI, "accounts": accounts.ON,
            "atelier": bool(table.settings.get("atelier")),
            "rassemblement": [{"noms": d.get("seat", []), "pret": d.get("id", "") in table.gathering["ready"]} for w, d in table.players_here()] if table.gathering else None}


@app.get("/static/{name}.json")
async def rules_file(name: str, request: Request):
    """The rules lists of the page. A free table (DND_CONTENT=srd) gets them sorted: only what the SRD 5.2.1 holds."""
    if not re.fullmatch(r"[a-z_]+", name) or not (WEB / f"{name}.json").exists():
        raise HTTPException(404)
    if not table.free and name in ("options", "subclass_levels", "class_levels", "class_features", "class_mechanics", "feat_abilities", "spells") and not reads_books(request):
        raise HTTPException(401 if not getattr(request.state, "account", None) else 403, "réservé aux joueurs de cette table")
    sorted_ = content.filtered(name, WEB, table.free)
    return FileResponse(WEB / f"{name}.json") if sorted_ is None else JSONResponse(sorted_)


@app.get("/static/art/livre/{name}")
async def book_art(name: str, request: Request):
    """Pictures from the table's own books: a free table never shows them, and a server with accounts shows them to players of a table that has them."""
    path = WEB / "art" / "livre" / name
    if not reads_books(request):
        raise HTTPException(404)
    if table.free or not re.fullmatch(r"[\w.-]+", name) or not path.is_file():
        raise HTTPException(404)
    return FileResponse(path)


@app.get("/api/mentions")
async def mentions():
    """What a public version must print: the attribution the SRD's licence asks for."""
    return {"content": "srd" if table.free else "books", "srd": content.ATTRIBUTION}


@app.get("/api/tables")
async def list_tables(request: Request):
    """The tables of this server (only when it was started with DND_TABLES=multi). With accounts: one's own, and all of them for the server's owner."""
    if not tables.MULTI:
        raise HTTPException(404)
    if not accounts.ON:
        return registry.list()
    account = request.state.account
    mine = people.tables_of(account)
    return [dict(t, role=mine.get(t["id"], "super_admin")) for t in registry.list() if not t.get("atelier") and (t["id"] in mine or account["role"] == "super_admin")]


@app.post("/api/atelier")
async def workshop(body: dict, request: Request):
    """One's own workshop for these rules, made the first time: a character is created there, without joining any table (Alex, 13 Dec
    2026: « quand quelqu'un se logue online, il faut qu'il puisse créer ses personnages sans avoir à rentrer dans une table »). It is a
    table of its own that nobody plays at and no list shows; its characters are the account's, brought to a table from the lobby."""
    account = getattr(request.state, "account", None) if accounts.ON else None
    if not tables.MULTI or not account:
        raise HTTPException(404)
    wanted = str(body.get("rules") or "srd")
    systeme = wanted if wanted == "pf2" or wanted in OWN_SYSTEMS else None
    rules = "srd" if systeme else names.RULES.get(wanted, wanted)
    if rules not in ("srd", "books"):
        raise HTTPException(400, "règles inconnues")
    plays_books = any((registry.settings(t) or {}).get("rules") == "books" for t in people.tables_of(account))          # a player of a table with the books
    if rules == "books" and not names.has_books(account["packs"]) and not plays_books:
        raise HTTPException(403, "ces règles ne sont pas ouvertes à votre compte")
    if systeme == "pf2" and not os.environ.get("DND_PF2"):
        raise HTTPException(400, "Pathfinder n'est pas encore ouvert sur ce serveur")
    for t in registry.list():
        if t.get("atelier") == account["id"] and t.get("rules", "srd") == rules and t.get("systeme") == systeme:
            return {"id": t["id"]}
    made = registry.create(f"Atelier de {account.get('nom') or 'joueur'}"[:60], rules, systeme=systeme, atelier=account["id"])
    people.join(made["id"], account["id"], "maitre")
    return {"id": made["id"]}


@app.post("/api/tables")
async def create_table(body: dict, request: Request):
    """A new table with its own address, folder, rules and model. With accounts: its maker is its master, and the books' rules need the right to them."""
    if not tables.MULTI:
        raise HTTPException(404)
    account = request.state.account if accounts.ON else None
    body = names.settings(body)
    if account and (body.get("rules") or "srd") == "books" and not names.has_books(account["packs"]):
        raise HTTPException(403, "ces règles ne sont pas ouvertes à votre compte")
    try:
        if body.get("engine") and body["engine"] not in engines.ENGINES:
            raise ValueError(f"moteur inconnu : {body['engine']!r}")
        if body.get("systeme") == "pf2" and not os.environ.get("DND_PF2"):
            raise ValueError("Pathfinder n'est pas encore ouvert sur ce serveur")
        made = registry.create(body.get("name"), body.get("rules") or "srd", body.get("engine"), body.get("model"), body.get("effort"), body.get("systeme"))
    except ValueError as e:
        raise HTTPException(400, str(e))
    if account:
        people.join(made["id"], account["id"], "maitre")
    try:          # the world it plays in: Les Terres shared by every table, unless another instance was picked (Alex, 14 Dec 2026)
        wid = WORLDS.create(body["nouveau_monde"]) if body.get("nouveau_monde") else str(body.get("monde") or worlds.DEFAULT)
    except ValueError:
        wid = worlds.DEFAULT
    if wid != worlds.DEFAULT and WORLDS.exists(wid):
        worlds.choose(registry.home / made["id"], wid)
        live = registry.live.get(made["id"])
        if live:
            live.use_world()
    return made


def table_code() -> str:
    code = os.environ.get("DND_TABLE_CODE", "")
    try:                                              # kept out of the repository: a line TABLE_CODE=... in .credentials
        for line in (ROOT / ".credentials").read_text(encoding="utf-8").splitlines():
            if line.strip().startswith("TABLE_CODE="):
                code = line.split("=", 1)[1].strip().strip("\"'")
    except OSError:
        pass
    return code


@app.post("/api/unlock")
async def unlock(body: dict):
    """The table master's code opens the free editing of the sheets on one screen (a line TABLE_CODE=... in .credentials). The players' sheets
    follow the rules: what does not exist in the books is the GM's to invent, not theirs."""
    code = table_code()
    if not code:
        raise HTTPException(404, "aucun code de table n'est défini")
    if str(body.get("code") or "").strip() != code:
        raise HTTPException(403, "code refusé")
    return {"ok": True}


@app.get("/api/bastion")
async def bastion_rules():
    """The bastion rules the sheets show (facilities, orders): none when the table plays with the SRD alone."""
    return table.bastions.data if table.bastions else {}


@app.get("/api/characters")
async def list_characters():
    out = SHEETS.sheets(table.char_dir)
    for sheet in out:          # a sheet written before DND-pu6 shows its Fighting Style counted too
        styles.settle(sheet, weapon_of)
    return out


@app.put("/api/characters/{char_id}")
async def save_character(char_id: str, sheet: dict, request: Request):
    if not ID_RE.match(char_id):
        raise HTTPException(400, "identifiant invalide")
    table.char_dir.mkdir(parents=True, exist_ok=True)
    sheet["id"] = char_id
    path = table.char_dir / f"{char_id}.json"
    try:
        before = read_sheet(path)
    except (OSError, ValueError):
        before = None
    loaded, code = sheet.pop("_avant", None), str(sheet.pop("_code", None) or "").strip()
    if before and not names.edit_free() and not (code and code == table_code()):
        # A sheet that follows the rules: what the class, the level and the books decide is not changed by hand. The level goes up only
        # through « Monter de niveau », by one, to the level the GM granted in the game running (then everything that follows from it moves too).
        granted = int(table.state.get("niveau") or 0) if table.state.get("started") and str(table.state.get("niveau") or "").isdigit() else 0
        try:
            was, now = int(before.get("niveau") or 1), int(sheet.get("niveau") or 1)
        except (TypeError, ValueError):
            was, now = 0, -1
        if not (now == was + 1 and now <= granted):
            kept = ["niveau", "classe", "espece", "historique", "sauvegardes", "emplacements", "caracteristiques", "modificateurs", "pv_max", "maitrise"]
            if str(before.get("sous_classe") or "").strip():          # chosen once, at the level that gives it
                kept.append("sous_classe")
            for key in kept:
                if key in before:
                    sheet[key] = before[key]
                else:
                    sheet.pop(key, None)
        for key in ("po", "pa", "pc"):          # the purse is the GM's to change (purchases, loot), never the player's by hand (Alex, 20 Nov)
            if key in before:
                sheet[key] = before[key]
            else:
                sheet.pop(key, None)
    if table.bastions and (isinstance(sheet.get("bastion"), dict) or (before or {}).get("bastion")):          # the table's bastion state is its own
        bastion.clean(table.bastions, sheet, before, free=names.edit_free() or bool(code and code == table_code()))
    if before:          # a sheet keeps the rules it was made for (D&D when it has none)
        sheet.pop("systeme", None)
        if before.get("systeme"):
            sheet["systeme"] = before["systeme"]
    sheet.pop("compte", None)          # whose character it is: its maker's account, then only the table's master changes it (/joueur)
    sheet.pop("compte_email", None)
    if before and before.get("compte_email"):
        sheet["compte_email"] = before["compte_email"]
    who = getattr(request.state, "account", None) if accounts.ON else None
    if before and before.get("compte"):
        sheet["compte"] = before["compte"]
    elif not before and who:
        sheet["compte"] = who["id"]
    for key in ("deja_joue", "contrats_faits"):          # what the character has played and lived is the table's record, not the player's
        if before and before.get(key) is not None:
            sheet[key] = before[key]
        elif not before:
            sheet.pop(key, None)
    if isinstance(loaded, dict) and before:          # the table wrote the purse or the bag since this screen loaded the sheet: what the player did not change is the table's
        same = lambda a, b: json.dumps(a, sort_keys=True, ensure_ascii=False) == json.dumps(b, sort_keys=True, ensure_ascii=False)
        for key in ("po", "pa", "pc", "inventaire"):
            if key in loaded and key in before and same(sheet.get(key), loaded[key]):
                sheet[key] = before[key]
    write_sheet(path, sheet)
    asyncio.create_task(table.send({"type": "characters"}, log=False))      # every screen reloads the sheets
    table.plan_bastion(sheet)
    rest = lambda x: {k: v for k, v in (x or {}).items() if k != "bastion"}          # the bastion's orders and name are not news for the GM: its turns tell it
    if table.brain and rest(sheet) != rest(before) and sheet.get("nom"):
        asyncio.create_task(table.sheet_changed(sheet, before))
    return sheet


def own_sheets(account: dict) -> list[tuple[str, Path, dict]]:
    """The sheets of this account on the tables it sits at: (table id, file, sheet)."""
    out = []
    for tid in people.tables_of(account):
        for f in sorted((registry.home / tid / "characters").glob("*.json")):
            try:
                sheet = read_sheet(f)
            except (OSError, ValueError):
                continue
            if sheet.get("compte") == account["id"]:
                out.append((tid, f, sheet))
    return out


def campaign_with(folder: Path, name: str) -> str:
    """The campaign of this table that the character is playing (one of its sessions had them), if any."""
    for f in sorted((folder / "campaigns").glob("*.json")):
        try:
            c = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        for s in c.get("seances") or []:
            fin = s.get("etat_fin") or {}
            if name in (fin.get("joueurs") or []) or name in (fin.get("pv") or {}):
                return c.get("nom") or f.stem
    return ""


@app.get("/api/mes-personnages")
async def my_characters_everywhere(request: Request):
    """The lobby's « Mes personnages » (Alex, 4 Dec 2026): one's characters on all one's tables, each once, with the tables it is at and the
    campaign it is in there; and, at the tables one leads, the characters nobody owns yet (to give to a player from the table)."""
    account = getattr(request.state, "account", None) if accounts.ON else None
    if not account:
        raise HTTPException(401)
    mine = people.tables_of(account)
    names_of = {t["id"]: t["name"] for t in registry.list()}
    workshops = {t["id"] for t in registry.list() if t.get("atelier")}
    out: dict[str, dict] = {}
    for tid, role in mine.items():
        live = registry.live.get(tid)
        for f in sorted((registry.home / tid / "characters").glob("*.json")):
            try:
                sheet = read_sheet(f)
            except (OSError, ValueError):
                continue
            owned = sheet.get("compte") == account["id"]
            if not owned and not (role == "maitre" and not sheet.get("compte")):
                continue
            key = f"{f.stem}:{sheet.get('compte') or tid}"
            c = out.setdefault(key, {"id": f.stem, "nom": sheet.get("nom", f.stem), "classe": sheet.get("classe", ""), "niveau": sheet.get("niveau", 1),
                                     "systeme": sheet.get("systeme") or "dnd5", "portrait": sheet.get("portrait", ""), "a_moi": owned,
                                     "pour": "" if owned else str(sheet.get("compte_email") or ""), "tables": []})
            playing = bool(live and live.state.get("started") and sheet.get("nom") in {s.get("nom") for s in live.party()})
            c["tables"].append({"id": tid, "nom": names_of.get(tid, tid), "campagne": campaign_with(registry.home / tid, sheet.get("nom", "")), "en_partie": playing,
                                "atelier": tid in workshops})
    return sorted(out.values(), key=lambda c: c["nom"].lower())


def _world_place(mid: str, pos: dict | None, cache: dict) -> dict:
    """Where a roster position is on its world map: {"lieu": place name} or {"vers": the place it walks to}, names only."""
    if mid not in cache:
        cache[mid] = None
        with contextlib.suppress(OSError, ValueError):
            if re.fullmatch(r"[a-z0-9-]+", mid or ""):
                cache[mid] = json.loads((DATA / "monde" / f"{mid}.json").read_text(encoding="utf-8")).get("lieux") or {}
    places = cache[mid] or {}
    if not pos:
        return {}
    if pos.get("lieu") in places:
        return {"lieu": places[pos["lieu"]].get("nom", "")}
    if pos.get("a") in places:
        return {"vers": places[pos["a"]].get("nom", "")}
    return {}


def _last_session(tid: str, lang: str) -> dict | None:
    """The latest session written in one of this table's campaigns: its campaign, adventure, date, where it stopped and who played."""
    best = None
    for f in sorted((registry.home / tid / "campaigns").glob("*.json")):
        try:
            c = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        seances = c.get("seances") or []
        if not seances:
            continue
        last, fin = seances[-1], seances[-1].get("etat_fin") or {}
        if best is None or str(last.get("date") or "") > best["date"]:
            best = {"campagne": c.get("id") or f.stem, "nom": c.get("nom") or f.stem, "aventure": c.get("aventure") or "", "date": str(last.get("date") or ""),
                    "seances": len(seances), "ou": (last.get("memoire") or {}).get("ou_on_en_est") or "",
                    "joueurs": list(fin.get("joueurs") or sorted(fin.get("pv") or {}))}
    if not best:
        return None
    faces = {}
    for f in (registry.home / tid / "characters").glob("*.json"):
        with contextlib.suppress(OSError, ValueError):
            sheet = read_sheet(f)
            faces[sheet.get("nom", "")] = sheet.get("portrait", "")
    best["joueurs"] = [{"nom": n, "portrait": faces.get(n, "")} for n in best["joueurs"]]
    if best["aventure"]:
        with contextlib.suppress(OSError, ValueError, IndexError):
            best["titre"] = adventure_path(best["aventure"], lang).read_text(encoding="utf-8").splitlines()[0].lstrip("# ").strip()
        with contextlib.suppress(OSError, ValueError):
            best["image"] = json.loads(adventure_path(best["aventure"], lang, ".fiche.json").read_text(encoding="utf-8")).get("image") or ""
    return best


@app.get("/api/accueil")
async def home_summary(request: Request, lang: str = "fr"):
    """The home screen in one call (DND-2hot, docs/etude_ecran_depart.html): one's characters, each once, with the tables it is at, where
    and on which day it stands in each world it walked, and the game it plays in now; one's tables, with the game going on there (who
    plays, where the group is) and their last written session; the session to « Continuer ». Names, portraits and places only."""
    account = getattr(request.state, "account", None) if accounts.ON else None
    if not tables.MULTI or not account:
        raise HTTPException(401)
    lang = lang if lang in ("fr", "en") else "fr"
    mine = people.tables_of(account)
    listed = {t["id"]: t for t in registry.list()}
    locks, maps, rosters = LOCKS.all(), {}, {}
    out_tables, persos = [], {}
    for tid, role in mine.items():
        t = listed.get(tid)
        if not t:
            continue
        wid = worlds.chosen(registry.home / tid)
        live = registry.live.get(tid)
        started = bool(live and live.state.get("started") and live.clients)
        info = {"id": tid, "nom": t["name"], "role": role, "regles": t.get("rules") or "srd", "systeme": t.get("systeme") or "dnd5",
                "monde": {"id": wid, "nom": WORLDS.name(wid)}, "atelier": bool(t.get("atelier"))}
        if not info["atelier"]:
            members = people.members_full(tid)
            info["seul"] = role == "maitre" and len(members) == 1          # « ma table »: only its master sits there (decision 6)
            info["joueurs"] = len(members)
            info["en_partie"] = started
            if started:
                info["partie"] = {"scene": live.state.get("scene") or "", "persos": [{"nom": s.get("nom", ""), "portrait": s.get("portrait", ""), "joueur": s.get("joueur", "")} for s in live.party()
                                  if not live.cast or s.get("nom") in live.cast],
                                  "lieu": ((live.state.get("monde") or {}).get("groupe") or {}).get("nom", ""), "jour": live.state.get("jour") or 0,
                                  "aventure": live.state.get("adventure") or live.state.get("aventure") or ""}
            info["rassemble"] = bool(live and not started and getattr(live, "gathering", None))          # « Ready? » asked: the game is about to start
            info["derniere"] = _last_session(tid, lang)
            out_tables.append(info)
        for f in sorted((registry.home / tid / "characters").glob("*.json")):
            try:
                sheet = read_sheet(f)
            except (OSError, ValueError):
                continue
            if sheet.get("compte") != account["id"]:
                continue
            c = persos.setdefault(f.stem, {"id": f.stem, "nom": sheet.get("nom", f.stem), "classe": sheet.get("classe", ""), "sous_classe": sheet.get("sous_classe", ""),
                                           "espece": sheet.get("espece", ""), "niveau": sheet.get("niveau", 1), "portrait": sheet.get("portrait", ""),
                                           "systeme": system_of(sheet), "tables": [], "mondes": [], "en_partie": None})
            playing = bool(started and sheet.get("nom") in {s.get("nom") for s in live.party()} and (not live.cast or sheet.get("nom") in live.cast))
            c["tables"].append({"id": tid, "nom": t["name"], "atelier": bool(t.get("atelier")), "en_partie": playing,
                                "campagne": "" if t.get("atelier") else campaign_with(registry.home / tid, sheet.get("nom", ""))})
            key = f"{account['id']}/{f.stem}"
            if wid not in rosters:
                rosters[wid] = WORLDS.roster(wid).all()
            r = rosters[wid].get(key)
            if r and not any(m["id"] == wid for m in c["mondes"]):
                mid = r.get("carte") or ""
                pos = ((r.get("cartes") or {}).get(mid) or {}).get("groupe")
                c["mondes"].append({"id": wid, "nom": WORLDS.name(wid), "jour": r.get("jour") or 0, **_world_place(mid, pos, maps)})
            lk = locks.get(key)
            other = table_by_id(lk.get("table")) if lk else None
            if lk and other is not None and other.state.get("started") and other.clients:
                c["en_partie"] = {"table": lk.get("table"), "nom": lk.get("nom") or listed.get(lk.get("table"), {}).get("name", "")}
            elif playing and not c["en_partie"]:
                c["en_partie"] = {"table": tid, "nom": t["name"]}
    for c in persos.values():          # the table it lives at: its workshop, else the first one
        home = next((x for x in c["tables"] if x["atelier"]), None) or (c["tables"][0] if c["tables"] else None)
        c["maison"] = home["id"] if home else ""
        c["tables"] = [x for x in c["tables"] if not x["atelier"]]
    sessions = [t for t in out_tables if t.get("derniere")]
    best = max(sessions, key=lambda t: t["derniere"]["date"], default=None)
    return {"moi": {"nom": account.get("nom") or "", "id": account["id"]},
            "persos": sorted(persos.values(), key=lambda c: c["nom"].lower()),
            "tables": sorted(out_tables, key=lambda t: (not t["en_partie"], t.get("seul", False), t["nom"].lower())),
            "continuer": {"table": best["id"], "table_nom": best["nom"], "role": best["role"], **best["derniere"]} if best else None}


@app.post("/api/accueil/seul")
async def play_alone(body: dict, request: Request):
    """« Jouer seul » from the home screen (DND-2hot, decision 7): one's character goes to one's own table in its world (made if needed),
    where and when it stands. Playing in a game at another table, it leaves that game first, out of a fight (as « Partir de mon côté »:
    that table's GM tells the farewell). Returns the address that opens the table with the character played and the open world chosen."""
    account = getattr(request.state, "account", None) if accounts.ON else None
    if not tables.MULTI or not account:
        raise HTTPException(401)
    cid = str(body.get("id") or "")
    if not re.fullmatch(r"[a-z0-9_-]{1,60}", cid):
        raise HTTPException(400, "personnage inconnu")
    found = [(tid, f, sheet) for tid, f, sheet in own_sheets(account) if f.stem == cid]
    if not found:
        raise HTTPException(404, "personnage inconnu")
    workshops = {t["id"] for t in registry.list() if t.get("atelier")}
    key = f"{account['id']}/{cid}"
    lk = LOCKS.all().get(key) or {}
    playing = [tid for tid, f, sheet in found if tid not in workshops and (lambda live: bool(live and live.state.get("started") and live.clients
               and sheet.get("nom") in ((live.cast or set()) | {s.get("nom") for s in live.party()})))(registry.live.get(tid))]
    where = lk.get("table") if lk.get("table") in {tid for tid, _, _ in found} else (playing[0] if playing else "")
    other = registry.live.get(where) if where else None
    sheet = next((s for tid, f, s in found if tid == where), None) or max(found, key=lambda x: x[1].stat().st_mtime)[2]
    name = sheet.get("nom", "")
    if other is not None and other.state.get("started"):
        if other.state.get("combat") and name in ((other.cast or set()) | {s.get("nom") for s in other.party()}):
            raise HTTPException(409, {"key": "world.not_in_fight", "text": "pas pendant un combat"})
        await other.part_ways(name)
    home = next((tid for tid, f, s in found if tid == where), None) or next((tid for tid, f, s in found if tid not in workshops), None) or found[0][0]
    wid = worlds.chosen(registry.home / home) if home not in workshops else worlds.DEFAULT
    systeme = system_of(sheet) if system_of(sheet) == "pf2" or system_of(sheet) in OWN_SYSTEMS else None
    rules = "srd" if systeme else ((registry.settings(home) or {}).get("rules") or "srd")
    there = own_table(account, rules, systeme, wid)
    dest = registry.home / there["id"] / "characters" / f"{cid}.json"
    if not dest.exists():
        write_sheet(dest, sheet)
        live = registry.live.get(there["id"])
        if live:
            asyncio.create_task(live.send({"type": "characters"}, log=False))
    return {"ok": True, "table": there["id"], "table_nom": there["name"], "parti": bool(other is not None and where),
            "url": f"/t/{there['id']}/?avec={cid}&lancer=monde-ouvert"}


@app.get("/api/mes-persos")
async def my_characters(request: Request):
    """The characters of this account on its other tables, that it may bring to this one."""
    account = getattr(request.state, "account", None) if accounts.ON else None
    if not account or not table.id:
        raise HTTPException(404)
    here = {p.stem for p in table.char_dir.glob("*.json")}
    names_of = {t["id"]: t["name"] for t in registry.list()}
    seen, out = set(), []
    for tid, f, sheet in own_sheets(account):
        if tid == table.id or f.stem in here or f.stem in seen:
            continue
        seen.add(f.stem)
        out.append({"id": f.stem, "nom": sheet.get("nom", f.stem), "classe": sheet.get("classe", ""), "niveau": sheet.get("niveau", 1),
                    "systeme": sheet.get("systeme") or "dnd5", "table": tid, "table_nom": names_of.get(tid, tid)})
    return out


@app.post("/api/characters/amener")
async def bring_character(body: dict, request: Request):
    """One's own character, brought from another of one's tables: the same sheet, kept the same on both from now on."""
    account = getattr(request.state, "account", None) if accounts.ON else None
    if not account or not table.id or request.state.role not in ("maitre", "joueur", "super_admin"):
        raise HTTPException(403, "réservé aux joueurs de la table")
    found = next(((f, sheet) for tid, f, sheet in own_sheets(account) if tid == str(body.get("table")) and f.stem == str(body.get("id"))), None)
    if not found and SHEETS.on() and ID_RE.match(str(body.get("id") or "")):          # from « Dans ce monde »: one's own sheet, wherever it sits (DND-e38)
        canon = SHEETS.canonical(f"{account['id']}/{body['id']}")
        with contextlib.suppress(OSError, ValueError):
            found = (canon, json.loads(canon.read_text(encoding="utf-8")))
    if not found:
        raise HTTPException(404, "ce personnage n'est pas à vous")
    f, sheet = found
    dest = table.char_dir / f.name
    if dest.exists():
        raise HTTPException(409, "un personnage du même nom est déjà à cette table")
    table.char_dir.mkdir(parents=True, exist_ok=True)
    gap = level_gap(sheet, table.char_dir)
    write_sheet(dest, sheet)
    asyncio.create_task(table.send({"type": "characters"}, log=False))
    return {**sheet, **({"ecart": gap} if gap else {})}


def level_gap(sheet: dict, char_dir: Path) -> dict | None:
    """A character brought to a table keeps its level (Alex, 14 Dec 2026: « il garde son niveau »; the fights are sized with each character at its own
    level); when it is more than two levels above the table's highest character of the same rules, the screens say so. None otherwise."""
    rules = system_of(sheet)
    others = []
    for f in char_dir.glob("*.json"):
        try:
            other = read_sheet(f)
        except (OSError, ValueError):
            continue
        if other.get("id") != sheet.get("id") and system_of(other) == rules:
            with contextlib.suppress(TypeError, ValueError):
                others.append(int(other.get("niveau") or 1))
    try:
        mine = int(sheet.get("niveau") or 1)
    except (TypeError, ValueError):
        return None
    if others and mine - max(others) > 2:
        return {"niveau": mine, "table": max(others), "de_plus": mine - max(others)}
    return None


@app.post("/api/characters/{char_id}/joueur")
async def give_character(char_id: str, body: dict, request: Request):
    """The table's master says whose character it is (a member of the table); from then on it follows that player's account."""
    if not accounts.ON or not table.id or request.state.role not in ("maitre", "super_admin"):
        raise HTTPException(403, "réservé au maître de table")
    path = table.char_dir / f"{char_id}.json"
    if not ID_RE.match(char_id) or not path.exists():
        raise HTTPException(404, "fiche introuvable")
    sheet = read_sheet(path)
    email = str(body.get("email") or "").strip().lower()
    if email:          # someone without an account yet: theirs at their first sign-in with this Google address (claim_sheets)
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            raise HTTPException(400, "adresse invalide")
        sheet.pop("compte", None)
        sheet["compte_email"] = email
        write_sheet(path, sheet)
        asyncio.create_task(table.send({"type": "characters"}, log=False))
        return sheet
    who = int(body.get("compte") or 0)
    if who not in {m["id"] for m in people.members_full(table.id)}:
        raise HTTPException(400, "ce compte n'est pas à cette table")
    sheet.pop("compte_email", None)
    sheet["compte"] = who
    write_sheet(path, sheet)
    asyncio.create_task(table.send({"type": "characters"}, log=False))
    return sheet


@app.delete("/api/characters/{char_id}")
async def delete_character(char_id: str):
    if not ID_RE.match(char_id):
        raise HTTPException(400, "identifiant invalide")
    path = table.char_dir / f"{char_id}.json"
    if not path.exists():
        raise HTTPException(404, "fiche introuvable")
    path.unlink()
    return {"deleted": char_id}


def custom_file() -> Path:
    return table.char_dir.parent / "custom_equipment.json"      # the table's own items, next to its character sheets


ITEM_KINDS = {"arme", "armure", "bouclier", "objet", "sort"}


def custom_items() -> list:
    try:
        return json.loads(custom_file().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []


@app.get("/api/equipment")
async def equipment():
    """Official SRD equipment, then the items this table added itself (flagged "maison")."""
    official = json.loads((WEB / "equipment.json").read_text(encoding="utf-8"))["objets"]
    return official + [dict(i, maison=True) for i in custom_items() if i["genre"] != "sort"]


def instant_area(name: str) -> bool:
    """A spell that lasts but whose area only picks its targets when cast or exhaled (Dragon's Breath, Fear, Sleep...): its area does not
    stay on the map (a dragon's breath stayed red on the screens, 3 Dec 2026). Flagged "zone_instant" in web/spells.json."""
    try:
        spells = json.loads((WEB / "spells.json").read_text(encoding="utf-8"))["sorts"]
    except (OSError, ValueError, KeyError):
        return False
    return any(s.get("zone_instant") and rules.fold(s.get("nom")) == rules.fold(name) for s in spells)


@app.get("/api/spells")
async def spells():
    """Official SRD spells, then the spells this table added itself (flagged "maison")."""
    official = content.spells(json.loads((WEB / "spells.json").read_text(encoding="utf-8"))["sorts"], table.free)
    return official + [dict(i, maison=True) for i in custom_items() if i["genre"] == "sort"]


@app.put("/api/equipment/custom")
async def save_custom_item(item: dict):
    name = str(item.get("nom") or "").strip()[:80]
    if not name or item.get("genre") not in ITEM_KINDS:
        raise HTTPException(400, "il faut un nom et un genre (arme, armure, bouclier, objet, sort)")
    clean = {"nom": name, "genre": item["genre"], "cat": "Objet maison"}
    if item["genre"] == "sort":
        try:
            clean["niveau"] = min(9, max(0, int(item.get("niveau") or 0)))
            if item.get("zone_forme") in ("sphere", "cone", "ligne", "cube") and float(item.get("zone_taille") or 0) > 0:
                clean["zone"] = {"forme": item["zone_forme"], "taille": float(item["zone_taille"])}
        except (TypeError, ValueError):
            raise HTTPException(400, "le niveau et la taille de zone doivent être des nombres")
        clean["cat"] = "Sort maison"
        clean["classes"] = []
    for k in ("degats", "type", "proprietes", "carac", "dex", "detail"):
        if item.get(k):
            clean[k] = str(item[k]).strip()[:200]
    if item.get("ca") not in (None, ""):
        try:
            clean["ca"] = int(item["ca"])
        except (TypeError, ValueError):
            raise HTTPException(400, "la classe d'armure doit être un nombre")
    items = [i for i in custom_items() if (i["nom"].lower(), i["genre"] == "sort") != (name.lower(), clean["genre"] == "sort")] + [clean]
    custom_file().parent.mkdir(parents=True, exist_ok=True)
    custom_file().write_text(json.dumps(sorted(items, key=lambda i: i["nom"].lower()), ensure_ascii=False, indent=1), encoding="utf-8")
    return clean


@app.delete("/api/equipment/custom/{name}")
async def delete_custom_item(name: str):
    items = custom_items()
    kept = [i for i in items if i["nom"].lower() != name.lower()]
    if len(kept) == len(items):
        raise HTTPException(404, "objet introuvable")
    custom_file().write_text(json.dumps(kept, ensure_ascii=False, indent=1), encoding="utf-8")
    return {"deleted": name}


@app.get("/api/campaigns")
async def campaigns():
    """Campaigns of this table with their journal, for the start panel. Each session says who played in it: the characters of the table
    among the names it kept (an older session kept only the hit points, monsters included)."""
    sheets = {}
    for path in table.char_dir.glob("*.json"):
        try:
            c = read_sheet(path)
            sheets[c.get("nom")] = {k: c.get(k) for k in ("nom", "joueur", "classe", "niveau", "espece", "portrait")}
        except (OSError, ValueError):
            pass
    out = table.campaigns.public()
    for c in out:
        for s in c["seances"]:
            s["joueurs"] = [sheets.get(n) or {"nom": n} for n in s.get("joueurs") or [] if n in sheets or (s.get("joueurs") and not sheets)]
    return out


@app.delete("/api/campaigns/{campaign_id}")
async def campaign_erase(campaign_id: str):
    """Take a saved game off the list (kept aside, see Campaigns.shelve). Not the one being played."""
    if table.campaign and table.campaign.get("id") == campaign_id:
        raise HTTPException(409, "cette partie est en cours")
    if not table.campaigns.shelve(campaign_id):
        raise HTTPException(404, "partie inconnue")
    return {"ok": True}


SYSTEMS = [          # the rules a table can play; a sheet, a campaign or an adventure without "systeme" is D&D (docs/plan_pathfinder.md)
    {"id": "dnd5", "nom": "Donjons et Dragons, 5e édition (2024)", "court": "D&D 2024", "jouable": True},
    {"id": "pf2", "nom": "Pathfinder 2e", "court": "Pathfinder 2e", "jouable": False},
]


def system_of(thing: dict | None) -> str:
    return str((thing or {}).get("systeme") or "dnd5")


def adventure_system(adventure_id: str) -> str:
    try:
        return system_of(json.loads(adventure_path(adventure_id, "fr", ".fiche.json").read_text(encoding="utf-8")))
    except (OSError, ValueError, TypeError):
        return "dnd5"


@app.get("/api/spend")
async def spend():
    """What the game master's model has cost this table: tonight, this month, since the start (Settings)."""
    return table.spending()


@app.get("/api/gm-model")
async def gm_model(request: Request):
    """The GM's model for this table, the ones it may pick, and whether this screen may change it (Settings)."""
    cfg = table.config()
    own = engines.named(cfg.get("engine")).name
    playing = (table.brain.model if table.brain and table.brain.alive else None)
    return {"model": cfg.get("model", "opus"), "playing": playing,
            "offered": models.offered(own, engines.ENGINES, lambda e: e in engines.ENGINES and getattr(engines.ENGINES[e], "ready", lambda: False)()),
            "may_change": not accounts.ON or getattr(request.state, "role", "") in ("maitre", "super_admin")}


@app.post("/api/gm-model")
async def gm_model_set(request: Request):
    """Pick the GM's model for this table: it plays from the next game (a game going on keeps its model and its conversation)."""
    if accounts.ON and getattr(request.state, "role", "") not in ("maitre", "super_admin"):
        raise HTTPException(403, {"key": "master", "text": "réservé au maître de table"})
    body = await request.json()
    entry = models.known(str(body.get("model") or ""))
    if entry is None:
        raise HTTPException(400, {"key": "gm_model.unknown", "text": "modèle inconnu"})
    table.choice_file.parent.mkdir(parents=True, exist_ok=True)
    table.choice_file.write_text(json.dumps({"model": entry["id"]}) + "\n", encoding="utf-8")
    await table.send({"type": "gm_model", "model": entry["id"]}, log=False)
    return await gm_model(request)


@app.get("/api/des-bloques")
async def dice_locks_get(request: Request):
    """Settings, the players' dice: who has them locked, the characters of the game, and whether this screen may change it (DND-efo)."""
    names_in = sorted(table.cast) if table.cast else [str(s.get("nom")) for s in table.party() if s.get("nom")]
    return {"bloques": table.state.get("des_bloques") or [], "noms": names_in,
            "may_change": not accounts.ON or getattr(request.state, "role", "") in ("maitre", "super_admin")}


@app.post("/api/des-bloques")
async def dice_locks_set(request: Request):
    """The table master locks a player's dice, or everybody's (a calm scene, a child who taps): kept in the table's state, so a screen
    that reloads stays locked; the server refuses their rolls unless the GM asks one (Table.roll_gate)."""
    if accounts.ON and getattr(request.state, "role", "") not in ("maitre", "super_admin"):
        raise HTTPException(403, {"key": "master", "text": "réservé au maître de table"})
    body = await request.json()
    was = table.state.get("des_bloques") or []
    table.state["des_bloques"] = dice_locks(body.get("bloques"))
    if table.state["des_bloques"] != was:
        now = table.state["des_bloques"]
        table.rule_notes.append("Le maître de table a " + ("bloqué les dés de tout le monde" if now == ["*"] else f"bloqué les dés de {', '.join(now)}" if now else "rouvert les dés")
                                + " : un joueur bloqué ne lance que les jets que tu demandes avec [JET].")
        table.note({"type": "des_bloques", "bloques": now})
        await table.send({"type": "state", "state": table.state}, log=False)
    return await dice_locks_get(request)


@app.get("/api/code-mj")
async def code_mj_get(request: Request):
    """Settings, « Arbitrage du code » (DND-8dp): the slices the code holds at this table (code_mj.json, else the server's default), the
    ones ready to offer, which needs which, and whether this screen may change them."""
    return {"choix": combat.flags(table.code_file), "tranches": list(combat.READY), "besoin": combat.NEEDS,
            "en_cours": getattr(table, "code_on", None) if table.state.get("started") else None,
            "may_change": not accounts.ON or getattr(request.state, "role", "") in ("maitre", "super_admin")}


@app.post("/api/code-mj")
async def code_mj_set(request: Request):
    """The table master ticks or unticks a slice: kept in the table's code_mj.json, read when the next game starts."""
    if accounts.ON and getattr(request.state, "role", "") not in ("maitre", "super_admin"):
        raise HTTPException(403, {"key": "master", "text": "réservé au maître de table"})
    body = await request.json()
    try:
        own = json.loads(table.code_file.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        own = {}
    own = own if isinstance(own, dict) else {}
    own.update({k: bool(v) for k, v in (body or {}).items() if k in combat.READY})
    table.code_file.parent.mkdir(parents=True, exist_ok=True)
    table.code_file.write_text(json.dumps(own, ensure_ascii=False, indent=1), encoding="utf-8")
    return await code_mj_get(request)


@app.get("/api/mondes")
async def world_instances(request: Request):
    """The world instance this table plays in, the others there are, which tables play in each, and whether this screen may change it."""
    users: dict[str, list[str]] = {}
    if tables.MULTI:
        for t in registry.list():
            if not t.get("atelier"):
                users.setdefault(worlds.chosen(registry.home / t["id"]), []).append(t.get("name") or t["id"])
    master = bool(table.id) and (not accounts.ON or getattr(request.state, "role", "") in ("maitre", "super_admin"))
    return {"monde": table.world_id, "mondes": [{**w, "tables": users.get(w["id"], [])} for w in WORLDS.all()], "may_change": master,
            # the latest facts of this world, for the table's master only (a GM may write there what the players have not learnt yet)
            **({"chronique": [{k: f[k] for k in ("fait", "date", "table") if f.get(k)} for f in table.chronicle.facts()[-10:]]} if master else {})}


@app.post("/api/mondes")
async def world_instance_set(request: Request):
    """Play in another instance of the world from the next game: an existing one ({"monde": id}) or a new one ({"nouveau": "name"})."""
    if not table.id or (accounts.ON and getattr(request.state, "role", "") not in ("maitre", "super_admin")):
        raise HTTPException(403, {"key": "master", "text": "réservé au maître de table"})
    body = await request.json()
    try:
        wid = WORLDS.create(body["nouveau"]) if body.get("nouveau") else str(body.get("monde") or "")
    except ValueError as e:
        raise HTTPException(400, str(e))
    if not WORLDS.exists(wid):
        raise HTTPException(400, {"key": "world.unknown", "text": "monde inconnu"})
    worlds.choose(table.world_folder, wid)
    if not (table.state.get("started") and table.brain):          # between games: at once; a game going on keeps its world until it ends
        table.use_world()
    return await world_instances(request)


# ---- split up, join again in the open world (Alex, 15 Dec 2026, DND-e38, docs/plan_separer_rejoindre.html) ---------------------------
def own_sheet_here(char_id: str) -> tuple[Path, dict]:
    path = table.char_dir / f"{char_id}.json"
    if not ID_RE.match(char_id or "") or not path.exists():
        raise HTTPException(404, {"key": "world.no_sheet", "text": "fiche introuvable"})
    return path, read_sheet(path)


def may_move(request: Request, sheet: dict) -> dict | None:
    """Its player (or the table's master) only. Returns the account (None on a table without accounts)."""
    account = getattr(request.state, "account", None) if accounts.ON else None
    if accounts.ON and not (account and (sheet.get("compte") == account["id"] or getattr(request.state, "role", "") in ("maitre", "super_admin"))):
        raise HTTPException(403, {"key": "world.not_yours", "text": "ce personnage n'est pas à vous"})
    return account


@app.get("/api/monde/persos")
async def world_characters(request: Request):
    """« Dans ce monde » (Alex, 15 Dec 2026: « Tous ceux du monde »): every character of this table's world instance, from every table,
    with where it stands and its day, and the table whose game it plays in now. Names, portraits, places and table names only: never
    an account or an address. One's own characters say so, to be brought here."""
    account = getattr(request.state, "account", None) if accounts.ON else None
    every, locks = table.roster.all(), LOCKS.all()
    here = {table.char_key(s) for s in SHEETS.sheets(table.char_dir)}
    playing = {table.char_key(s) for s in table.party()} if table.state.get("started") else set()
    maps: dict[str, World] = {}
    out = []
    for key, r in every.items():
        mid = r.get("carte") or ""
        if mid not in maps:
            maps[mid] = World(DATA / "monde")
            with contextlib.suppress(OSError, ValueError):
                if re.fullmatch(r"[a-z0-9-]+", mid):
                    maps[mid].data, maps[mid].id = json.loads((DATA / "monde" / f"{mid}.json").read_text(encoding="utf-8")), mid
        view = maps[mid]
        pos = ((r.get("cartes") or {}).get(mid) or {}).get("groupe")
        lk = locks.get(key) or {}
        other = table_by_id(lk.get("table")) if lk else None
        live = bool(lk) and other is not None and bool(other.state.get("started")) and bool(other.clients)
        mine = bool(account) and r.get("compte") == account["id"]
        out.append({"nom": r.get("nom") or "", "portrait": r.get("portrait") or "", "lieu": view.place_name(pos),
                    "jour": r.get("jour") or 0, "en_partie": lk.get("nom") if live else "", "ici": key in here, "en_jeu_ici": key in playing,
                    "a_moi": mine, **({"id": key.split("/", 1)[1] if "/" in key else key.split(":", 1)[-1]} if mine else {})})
    return {"monde": WORLDS.name(table.world_id), "persos": sorted(out, key=lambda c: (not c["a_moi"], c["nom"].lower()))}


@app.get("/api/monde/rejoindre")
async def join_preview(request: Request, id: str = ""):
    """What joining this table's game would mean for one's character, said before it is done (DND-2hot, decision 8): the game it plays in
    elsewhere (it leaves it), and in the open world the road from where it stands to the group, in days, and the day everyone moves to."""
    path, sheet = own_sheet_here(str(id or ""))
    may_move(request, sheet)
    key = table.char_key(sheet)
    lk = LOCKS.all().get(key) or {}
    other = table_by_id(lk.get("table")) if lk and lk.get("table") != (table.id or "famille") else None
    out = {"nom": sheet.get("nom", ""), "joue_a": (lk.get("nom") or "") if other is not None and other.state.get("started") and other.clients else ""}
    if table.state.get("started") and table.open_world() and table.world.data:
        rec = table.roster.get(key) or {}
        mid = table.world.id
        frm = ((rec.get("cartes") or {}).get(mid) or {}).get("groupe")
        here = dict(table.world.party)
        group_day = table.day_exact()
        own = float(rec["jour"]) if isinstance(rec.get("jour"), (int, float)) else group_day
        way = 0
        if frm and frm != here:
            way = table.world.days_between(frm, roads=list({*table.world.known["routes"], *(((rec.get("cartes") or {}).get(mid) or {}).get("connu") or {}).get("routes", [])}))
        out.update({"de": table.world.place_name(frm) if frm else "", "a": table.world.place_name(here), "jours": way,
                    "jour": max(group_day, own + (way or 0)), "jour_groupe": group_day})
    return out


@app.post("/api/monde/reprendre")
async def take_back(body: dict, request: Request):
    """« Le reprendre »: one's character playing in a game at another table comes back to be played here; the other GM learns it with
    their next message (Alex, 15 Dec 2026)."""
    if not SHEETS.on():
        raise HTTPException(404)
    path, sheet = own_sheet_here(str(body.get("id") or ""))
    may_move(request, sheet)
    key = table.char_key(sheet)
    lk = LOCKS.all().get(key) or {}
    if lk and lk.get("table") != (table.id or "famille"):
        other = table_by_id(lk.get("table"))
        if other is not None:
            await other.taken_back(sheet.get("nom", ""), table.label)
        LOCKS.update({key: None})
    return {"ok": True, "nom": sheet.get("nom")}


def own_table(account: dict, rules: str, systeme: str | None, wid: str, besides: str = "") -> dict:
    """The player's own table in this world instance, for these rules: one they lead (« Table de <name> » first), or a new one."""
    mine = people.tables_of(account)
    found = [t for t in registry.list() if not t.get("atelier") and mine.get(t["id"]) == "maitre" and t["id"] != besides
             and (t.get("rules") or "srd") == rules and t.get("systeme") == systeme and worlds.chosen(registry.home / t["id"]) == wid]
    name = f"Table de {account.get('nom') or 'joueur'}"[:60]
    pick = next((t for t in found if t["name"] == name), found[0] if found else None)
    if pick:
        return {"id": pick["id"], "name": pick["name"]}
    made = registry.create(name, rules, systeme=systeme)
    people.join(made["id"], account["id"], "maitre")
    if wid != worlds.DEFAULT:
        worlds.choose(registry.home / made["id"], wid)
    return {"id": made["id"], "name": made["name"], "nouvelle": True}


@app.post("/api/monde/partir")
async def part_ways(body: dict, request: Request):
    """« Partir de mon côté » (Alex, 15 Dec 2026: « Sa propre table, un geste »): out of a fight, the character leaves the game here where
    and when it is, and its player's own table in the same instance (made if needed) has it, to be played from there."""
    path, sheet = own_sheet_here(str(body.get("id") or ""))
    account = may_move(request, sheet)
    name = sheet.get("nom", "")
    if table.state.get("started") and table.state.get("combat"):
        raise HTTPException(409, {"key": "world.not_in_fight", "text": "pas pendant un combat"})
    if table.state.get("started") and table.cast is not None and name in table.cast | {s.get("nom") for s in table.party()}:
        await table.part_ways(name)
    if not (account and tables.MULTI and SHEETS.on()) or sheet.get("compte") != account["id"]:          # the master sends it away: its player opens their table
        return {"ok": True, "nom": name}
    owner = account
    systeme = system_of(sheet) if system_of(sheet) == "pf2" or system_of(sheet) in OWN_SYSTEMS else None
    rules = "srd" if systeme or table.free else "books"
    there = own_table(owner, rules, systeme, table.world_id, besides=table.id)
    dest = registry.home / there["id"] / "characters" / path.name
    if not dest.exists():
        write_sheet(dest, sheet)
        live = registry.live.get(there["id"])
        if live:
            asyncio.create_task(live.send({"type": "characters"}, log=False))
    return {"ok": True, "nom": name, "table": there["id"], "table_nom": there["name"], "url": f"/t/{there['id']}/"}


@app.post("/api/monde/separer")
async def split_up(request: Request):
    """« Se séparer » (the real disband): the table's master ends the session, its journal is written, every character keeps its place and
    day in the world, and each player may open their own table."""
    if accounts.ON and getattr(request.state, "role", "") not in ("maitre", "super_admin"):
        raise HTTPException(403, {"key": "master", "text": "réservé au maître de table"})
    if not table.state.get("started"):
        raise HTTPException(409, {"key": "server.not_started", "text": "La partie n'est pas commencée."})
    names = [s.get("nom") for s in table.party() if s.get("nom")]
    table.positions_keep()
    await table.send({"type": "separes", "noms": names}, log=False)
    asyncio.create_task(table.finish())
    return {"ok": True, "noms": names}


@app.get("/api/systems")
async def systems():
    """The rules a screen may choose: Pathfinder is playable only on a table started with DND_PF2=1 (the trial and test tables) until
    it is ready for the family (docs/plan_pathfinder.md)."""
    on = bool(os.environ.get("DND_PF2")) and pf2_rules is not None
    listed = [{**s, "jouable": True} if s["id"] == "pf2" and on else s for s in SYSTEMS]
    # the family's own light systems (server/prive/): playable, never chosen by default (a screen asks for them), each with its screen module
    listed += [{"id": m.ID, "nom": m.NOM, "court": m.COURT, "jouable": True, "prive": True, "script": m.SCRIPT} for m in OWN_SYSTEMS.values()]
    if table.id:          # a table of the server plays the rules it was made with (Alex, 4 Dec 2026): its screens are not asked again
        own = system_of(table.settings)
        listed = [{**s, "jouable": s["id"] == own} for s in listed]
    return listed


PF2_FILES = {"ascendances", "historiques", "classes", "dons", "competences", "actions", "etats", "sorts", "equipement"}


@app.get("/api/pf2/{name}")
async def pf2_data(name: str):
    """Pathfinder's rules data for the screens (character creation, the sheet): data/pf2/<name>.json in the table's language, our own words."""
    if name not in PF2_FILES:
        raise HTTPException(404, "inconnu")
    return JSONResponse(pf2_lang.data(name, table.lang))          # an English table gets the English words (data/pf2/en)


def follows(adventure_id: str) -> list[str]:
    """The adventures this one can be the next chapter of ("Suite de : `id`, `id`" in its text)."""
    path = DATA / "adventures" / f"{adventure_id}.md"
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,80}", adventure_id or "") or not path.exists():
        return []
    m = re.search(r"^Suite de : (.+)$", path.read_text(encoding="utf-8"), re.M)
    return re.findall(r"[a-z0-9][a-z0-9-]+", m.group(1)) if m else []


@app.get("/api/adventures")
async def adventures():
    out = []
    trial = bool(os.environ.get("DND_ESSAI"))
    for p in sorted((DATA / "adventures").glob("*.md"), key=lambda p: (not (trial and p.stem.startswith("essai-")), p.name)):          # the trial table offers its trial adventure first
        if p.stem.startswith("essai-") and not trial:      # trial adventures show on the trial table only
            continue
        first = adventure_path(p.stem, table.lang).read_text(encoding="utf-8").splitlines()[0].lstrip("# ").strip()
        try:          # what the players may read before choosing, with nothing of the plot: a hook, the length, the advised party
            card = json.loads(adventure_path(p.stem, table.lang, ".fiche.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            card = {}
        out.append({"id": p.stem, "title": first, "suite_de": follows(p.stem), "fiche": card, "systeme": system_of(card)})
    return out


@app.get("/api/portraits")
async def portraits():
    """Portraits a player can pick for a character."""
    return sorted(p.name for p in (WEB / "art").glob("pj_*.jpg"))


def _studio_job(job_id: str) -> dict:
    job = studio.jobs.get(job_id)
    if not job:
        raise HTTPException(404, "cet essai n'existe plus")
    return job


async def _studio_words(details) -> str:
    """The player's words, put into English for the painter (it follows French badly). As written if that fails, or in the tests."""
    words = " ".join(str(details or "").split())[:300]
    if not words or os.environ.get("DND_ART") == "off":
        return words
    english = await brain_ask("You translate a short French description of a fantasy character's looks into plain English for an image "
                              "generator. Answer with the translation only, on one line, as a comma-separated list of visual traits. "
                              "No names, no comments.", words, model="haiku", timeout=40)
    return " ".join(english.split())[:400] or words


@app.post("/api/histoire")
async def story_help(ask: dict):
    """One turn of the assistant that helps a player write a character's story (sheet, tab Histoire): it asks a few short questions with
    ready-made answers, then writes the story. The page keeps the conversation and sends it whole each time."""
    sheet = ask.get("fiche") if isinstance(ask.get("fiche"), dict) else {}
    facts = "\n".join(f"- {k} : {str(sheet.get(k))[:300]}" for k in ("nom", "espece", "classe", "sous_classe", "niveau", "historique", "age", "apparence", "notes", "histoire") if sheet.get(k))
    talk = [m for m in ask.get("messages") or [] if isinstance(m, dict) and m.get("texte")][-20:]
    said = "\n".join(f"{'Assistant' if m.get('qui') == 'assistant' else 'Joueur'} : {str(m['texte'])[:1200]}" for m in talk)
    cfg = table.config()
    answer = await brain_ask((ROOT / "prompts" / "histoire.md").read_text(encoding="utf-8"),
                             f"La fiche du personnage :\n{facts or '- (presque vide)'}\n\nLa conversation jusqu'ici :\n{said or '(rien encore : pose ta première question)'}\n\nRéponds par l'objet JSON.",
                             model=cfg.get("assistant", "sonnet"), timeout=90)
    m = re.search(r"\{.*\}", answer or "", re.S)
    try:
        out = json.loads(m.group(0)) if m else {}
    except ValueError:
        out = {}
    if not isinstance(out, dict) or not (out.get("dire") or out.get("histoire")):
        raise HTTPException(502, "l'assistant n'a pas répondu")
    story = out.get("histoire")
    return {"dire": str(out.get("dire") or "")[:1500], "propositions": [str(x)[:200] for x in (out.get("propositions") or []) if x][:4] if not story else [],
            "histoire": str(story)[:3000] if story else None}


SKILL_NAMES = ("Acrobaties", "Arcanes", "Athlétisme", "Discrétion", "Dressage", "Escamotage", "Histoire", "Intimidation", "Investigation", "Médecine",
               "Nature", "Perception", "Perspicacité", "Persuasion", "Religion", "Représentation", "Survie", "Tromperie")          # the sheets' skills (web/app.js SKILL_AB)


@app.post("/api/historique-perso")
async def own_background(ask: dict):
    """A background of one's own (Alex, 13 Dec 2026: « créer un historique custom, peut-être avec même un assistant »), as the SRD's
    « Creating a Background » builds one: three abilities, one Origin feat, two skills, one tool, 50 gp of gear. The player says in a
    sentence what the character did before; the model proposes the name and the choices, and only names from the table's own lists come
    back (the page lets the player change any of them)."""
    texte = str(ask.get("texte") or "").strip()[:600]
    if not texte:
        raise HTTPException(400, "décrivez l'historique en une phrase")
    lists = ask.get("listes") if isinstance(ask.get("listes"), dict) else {}
    feats = [str(x) for x in lists.get("dons") or []][:40]
    tools = [str(x) for x in lists.get("outils") or []][:80]
    fighting = [str(x) for x in lists.get("styles") or []][:12]          # the Fighting Styles this table allows (none: not asked)
    skills = list(SKILL_NAMES)
    prompt = ("Tu aides un joueur de D&D (règles 2024) à créer un historique sur mesure, selon la méthode du SRD : trois caractéristiques "
              "en rapport avec le passé du personnage (FOR ou DEX pour un passé physique, CON pour l'endurance, INT ou SAG pour l'esprit, CHA pour "
              "le contact), un don d'origine, deux compétences, un outil. Réponds uniquement par un objet JSON : "
              '{"nom": "nom court de l\'historique", "resume": "une phrase à la deuxième personne", "caracteristiques": ["XXX","XXX","XXX"], '
              '"don": "...", "competences": ["...","..."], "outil": "..."}. '
              f"Caractéristiques : FOR DEX CON INT SAG CHA. Dons possibles : {', '.join(feats)}. Compétences possibles : {', '.join(skills)}. "
              f"Outils possibles : {', '.join(tools)}. N'utilise que ces noms, exactement. "
              # every choice the player says goes on the sheet (DND-pu6: numegonov said « Archerie », nothing kept it)
              "Si le joueur dit d'autres choix pour son personnage, ajoute-les tous à l'objet JSON, rien ne doit se perdre : "
              '"style_de_combat" (un style de combat qu\'il nomme' + (f", parmi : {', '.join(fighting)}" if fighting else "") + ', sinon null), '
              '"competences_classe" (les compétences qu\'il veut en plus, parmi les compétences possibles, sinon []), '
              '"autres" (tout autre choix dit, en phrases courtes : un don, un sort, une arme préférée..., sinon []).')
    cfg = table.config()
    answer = await brain_ask(prompt, f"Classe du personnage : {str(ask.get('classe') or '?')[:40]}. Son passé : {texte}", model=cfg.get("assistant", "sonnet"), timeout=60)
    m = re.search(r"\{.*\}", answer or "", re.S)
    try:
        out = json.loads(m.group(0)) if m else {}
    except ValueError:
        out = {}
    if not isinstance(out, dict) or not out.get("nom"):
        raise HTTPException(502, "l'assistant n'a pas répondu")
    abil = [a for a in dict.fromkeys(str(x).upper()[:3] for x in out.get("caracteristiques") or []) if a in ("FOR", "DEX", "CON", "INT", "SAG", "CHA")][:3]
    return {"nom": str(out.get("nom"))[:40], "resume": str(out.get("resume") or "")[:300], "caracteristiques": abil,
            "don": next((f for f in feats if f == out.get("don")), None), "competences": [x for x in dict.fromkeys(out.get("competences") or []) if x in skills][:2],
            "outil": next((x for x in tools if x == out.get("outil")), None),
            "style_de_combat": next((x for x in fighting if rules.fold(x) == rules.fold(out.get("style_de_combat"))), None),
            "competences_classe": [x for x in dict.fromkeys(out.get("competences_classe") or []) if x in skills][:4],
            "autres": [str(x)[:160] for x in (out.get("autres") or []) if isinstance(x, str) and x.strip()][:6]}


# ---- the floor of a map's painting (DND-9j9): the calibration page web/calage.html, on the trial and test tables only ----------------
def _sol_allowed() -> None:
    if not (os.environ.get("DND_ESSAI") or os.environ.get("DND_EDIT") == "free"):
        raise HTTPException(403, "le calage des cartes se fait sur la table d'essai")


def _sol_map(nom: str) -> tuple[Path, dict]:
    path = DATA / "maps" / f"{nom}.json"
    if not re.fullmatch(r"[a-z0-9_]+", nom or "") or not path.exists():
        raise HTTPException(404, "carte inconnue")
    return path, json.loads(path.read_text(encoding="utf-8"))


@app.get("/api/sol")
async def sol_list():
    _sol_allowed()
    out = []
    for path in sorted((DATA / "maps").glob("*.json")):
        m = json.loads(path.read_text(encoding="utf-8"))
        if m.get("image"):
            out.append({"nom": path.stem, "image": m["image"], "cale": bool(m.get("sol") and m.get("sol_grille"))})
    return out


@app.get("/api/sol/{nom}")
async def sol_get(nom: str):
    _sol_allowed()
    _, m = _sol_map(nom)
    cols, rows = m["cols"], m["rows"]
    return {"nom": nom, "image": m["image"], "cols": cols, "rows": rows, "sol": m.get("sol") or [[0, 0], [1, 0], [1, 1], [0, 1]],
            "sol_pins": m.get("sol_pins") or [], "sol_grille": m.get("sol_grille") or m.get("grille") or ["." * cols] * rows,
            "sol_zones": m.get("sol_zones") or m.get("zones") or {}, "sol_objets": [{"nom": o["nom"], "case": o.get("case")} for o in (m.get("sol_objets") or m.get("objets") or [])],
            "cale": bool(m.get("sol") and m.get("sol_grille"))}


def _sol_shape(ask: dict, m: dict) -> tuple[list, list]:
    sol, pins = ask.get("sol"), ask.get("sol_pins") or []
    ok = lambda v: isinstance(v, (int, float)) and -5 < v < 5
    if not (isinstance(sol, list) and len(sol) == 4 and all(isinstance(p, list) and len(p) == 2 and all(map(ok, p)) for p in sol)):
        raise HTTPException(400, "sol: quatre coins")
    if not (isinstance(pins, list) and len(pins) <= 60 and all(isinstance(p, list) and len(p) == 4 and all(isinstance(v, (int, float)) for v in p) for p in pins)):
        raise HTTPException(400, "sol_pins")
    return [[round(float(v), 5) for v in p] for p in sol], [[round(float(v), 5) for v in p] for p in pins]


@app.post("/api/sol/{nom}/brouillon")
async def sol_draft(nom: str, ask: dict):
    """The walls read from the flat grid through this calibration: a first draft to correct by hand."""
    _sol_allowed()
    _, m = _sol_map(nom)
    sol, pins = _sol_shape(ask, m)
    draft = floorgrid.convert({k: v for k, v in m.items() if not k.startswith("sol")} | {"sol_pins": pins}, sol)
    return {"sol_grille": draft["sol_grille"]}


@app.post("/api/sol/{nom}")
async def sol_save(nom: str, ask: dict):
    _sol_allowed()
    path, m = _sol_map(nom)
    sol, pins = _sol_shape(ask, m)
    cols, rows, grid = m["cols"], m["rows"], ask.get("sol_grille")
    if not (isinstance(grid, list) and len(grid) == rows and all(isinstance(r, str) and len(r) == cols and set(r) <= set(".#o~x") for r in grid)):
        raise HTTPException(400, "sol_grille")
    m.update({"sol": sol, "sol_pins": pins, "sol_grille": grid})
    inside = lambda c: isinstance(c, list) and len(c) == 2 and 0 <= c[0] < cols and 0 <= c[1] < rows
    zones = ask.get("sol_zones")
    if isinstance(zones, dict) and all(inside(v) for v in zones.values()):
        m["sol_zones"] = {k: [int(v[0]), int(v[1])] for k, v in zones.items() if k in (m.get("zones") or {}) or k in (m.get("sol_zones") or {})}
    moved = {o.get("nom"): o.get("case") for o in ask.get("sol_objets") or [] if isinstance(o, dict) and inside(o.get("case"))}
    if moved and m.get("sol_objets"):
        m["sol_objets"] = [{**o, "case": [int(moved[o["nom"]][0]), int(moved[o["nom"]][1])]} if o["nom"] in moved else o for o in m["sol_objets"]]
    m = floorgrid.convert(m, None, places=False)          # what is still missing (places, things, decor) carried over from the flat map
    path.write_text(json.dumps(m, ensure_ascii=False, indent=1) + chr(10), encoding="utf-8")
    return {"ok": True}


@app.post("/api/studio")
async def studio_create(ask: dict):
    """A portrait made for one character: a first try, from the sheet's species, class, sex and the player's own words."""
    return studio.create(ask.get("espece"), ask.get("classe"), ask.get("sexe"), await _studio_words(ask.get("details")))


@app.post("/api/studio/figurine")
async def studio_refigure(ask: dict):
    """Another figurine for the portrait the sheet has now, with the player's remarks; the portrait itself does not change."""
    job = studio.refigure(str(ask.get("portrait") or ""), ask.get("espece"), ask.get("classe"), ask.get("sexe"), await _studio_words(ask.get("details")))
    if not job:
        raise HTTPException(404, "portrait inconnu")
    return job


@app.get("/api/studio/{job_id}")
async def studio_state(job_id: str):
    return studio.public(_studio_job(job_id))


@app.post("/api/studio/{job_id}/refaire")
async def studio_redo(job_id: str, ask: dict):
    job = _studio_job(job_id)
    return studio.redo(job, ask.get("espece"), ask.get("classe"), ask.get("sexe"), await _studio_words(ask.get("details")))


@app.post("/api/studio/{job_id}/choisir/{n}")
async def studio_choose(job_id: str, n: int):
    return studio.choose(_studio_job(job_id), n)


@app.post("/api/studio/{job_id}/garder")
async def studio_keep(job_id: str):
    return studio.keep(_studio_job(job_id))


@app.delete("/api/studio/{job_id}")
async def studio_drop(job_id: str):
    studio.drop(_studio_job(job_id))
    return {"ok": True}


@app.get("/api/audio-cues")
async def audio_cues():
    return json.loads((DATA / "audio_cues.json").read_text(encoding="utf-8"))


MUSIC = Path(os.environ.get("DND_MUSIC") or ROOT / "audio" / "music")          # the house's music; candidates/ holds other pieces for the same moods
AMBIENCE = Path(os.environ.get("DND_AMBIENCE") or ROOT / "audio" / "ambience")          # the house's ambient loops, the same way
MUSIC_NOTES = Path(os.environ.get("DND_MUSIC_NOTES") or DATA / "musiques_avis.json")
MUSIC_OWN = Path(os.environ.get("DND_MUSIC_OWN") or MUSIC_NOTES.with_name("musiques_perso.json"))          # the pieces the table added itself (files, YouTube links): kept out of git
MUSIC_OWN_DIR = Path(os.environ.get("DND_MUSIC_OWN_DIR") or DATA / "musique_perso")          # their files: private, served only by /api/musics/fichier/ (never by /audio/)
SOUND_FAMILIES = DATA / "audio_families.json"          # the families of the panel, and for each id its name and when the GM plays it
SOUNDS = {"music": (lambda: MUSIC, "/audio/music", ""), "ambience": (lambda: AMBIENCE, "/audio/ambience", "amb:")}          # folder, address, prefix of the ids
MOODS = [("combat", "Combat"), ("boss", "Combat contre un grand adversaire"), ("tension", "Tension"), ("mystere", "Mystère"), ("triste", "Tristesse"), ("victoire", "Victoire")]
MUSIC_NAMES = {"epic": "Épique"}
MUSIC_WORDS = {"epic": "dans l'esprit des grandes musiques de films et de séries de fantasy : lente, cuivres graves, violoncelles, timbales, peu d'aigus",
               "combat_a": "aventure héroïque, thème aux cors et trompettes, orchestre complet", "combat_b": "escarmouche sombre, cordes graves et percussions, discrète sous la voix",
               "combat_c": "celtique rapide, violon, bodhran et flûte",
               "boss_a": "lent et lourd : cuivres graves, violoncelles, tambours de guerre ; le plus sombre et le plus régulier",
               "boss_b": "taïkos et timbales, cordes graves grondantes en boucle ; plus d'élan",
               "tension_a": "ostinato de marimba et piano, cordes pincées, balais sur la caisse",
               "tension_b": "trémolo d'altos et violoncelles, pizzicati, percussions douces ; la plus calme",
               "victoire_ace": "victoire solennelle, tubas, cors en sourdine, timbales et cordes graves ; sans cuivres brillants"}
MUSIC_FILES = {".mp3": "audio/mpeg", ".ogg": "audio/ogg", ".m4a": "audio/mp4", ".wav": "audio/wav"}
MUSIC_MAX = 30 * 1024 * 1024
YT_ERRORS = {2, 100, 101, 150}          # the video does not exist, or its owner does not let it play on other sites: no use trying again
YT_ID = re.compile(r"^(?:https?://)?(?:www\.|m\.|music\.)?(?:youtube\.com/(?:watch\?(?:.*&)?v=|shorts/|embed/|live/)|youtu\.be/)([A-Za-z0-9_-]{11})(?:[?&#/].*)?$")


def _sound_kind(kind: str) -> str:
    if kind not in SOUNDS:
        raise HTTPException(404, "ni musique ni ambiance")
    return kind


def _music_notes_file() -> Path:
    return table.folder / "musiques_avis.json" if table.folder else MUSIC_NOTES          # another table of the server keeps its own choices


def _music_own_file() -> Path:
    return table.folder / "musiques_perso.json" if table.folder else MUSIC_OWN


def _music_own_dir() -> Path:
    """The files the table sent. They used to sit in audio/music/perso/, which /audio/ serves to anyone: moved once, on first use."""
    folder = table.folder / "musique_perso" if table.folder else MUSIC_OWN_DIR
    old = MUSIC / "perso" / table.id if table.id else MUSIC / "perso"
    if old.is_dir():
        for f in old.iterdir():
            if f.is_file() and f.suffix in MUSIC_FILES:
                folder.mkdir(parents=True, exist_ok=True)
                if not (folder / f.name).exists():
                    shutil.move(str(f), str(folder / f.name))
    return folder


def _read_json(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def _music_notes() -> dict:
    """The table's yes and no on the pieces of the house. A new table of the server starts from the family's choices."""
    own = _music_notes_file()
    return _read_json(own if own.exists() else MUSIC_NOTES, {})


def _music_moods(kind: str = "music") -> list[tuple[str, str]]:
    """Every music (or ambience) the GM can call (data/audio_cues.json); the six first musics with their old names."""
    cues = _read_json(DATA / "audio_cues.json", {})
    if kind == "ambience":
        return [(m, label) for m, label in (cues.get("ambience") or {}).items() if m != "silence"]
    called = cues.get("music") or dict(MOODS)
    named = dict(MOODS)
    order = [m for m in named if m in called] + [m for m in called if m not in named and m != "silence"]
    return [(m, named.get(m) or called[m]) for m in order]


def _sort_of(p: dict) -> str:
    return p.get("sorte") or "music"          # the pieces added before the ambiences had one are music


def music_list(kind: str = "music") -> list[dict]:
    """Every piece of music (or ambient loop) of the table, mood by mood: the first one, the candidates beside it
    (<folder>/candidates/<mood>_*), then the table's own pieces (a file it sent, a YouTube link). "on": the table lets the game
    play it; "en_jeu": the game plays it (on, and not a link that would not play here). A mood with nothing on plays its first piece.
    The ids of the music are their file names; those of the ambiences start with "amb:" so the two never meet."""
    folder, url, prefix = SOUNDS[kind][0](), SOUNDS[kind][1], SOUNDS[kind][2]
    notes, own = _music_notes(), [p for p in _read_json(_music_own_file(), []) if _sort_of(p) == kind]
    moods = list(dict.fromkeys(m for m, _ in _music_moods(kind)))
    out = []
    for mood, label in dict(_music_moods(kind)).items():
        rows = []
        if (folder / f"{mood}.ogg").exists() or (folder / f"{mood}.mp3").exists():
            rows.append({"id": prefix + mood, "nom": "Version d'origine", "cle": "", "detail": "", "src": f"{url}/{mood}", "type": "maison", "origine": True})
        longer = [m for m in moods if m != mood and m.startswith(mood + "_")]          # "marche" must not take the pieces of "marche_feerique"
        tries = sorted(t for t in (folder / "candidates").glob(f"{mood}_*.ogg") if not any(t.stem.startswith(m + "_") or t.stem == m for m in longer)) if (folder / "candidates").is_dir() else []
        for t in tries:
            key = t.stem[len(mood) + 1:]
            letter, other = key.split("_")[0], "_" in key
            letter, nth = letter.rstrip("0123456789"), letter[len(letter.rstrip("0123456789")):]          # "epic2": the second piece of the epic family
            word = f"{mood}_{letter}" if f"{mood}_{letter}" in MUSIC_WORDS else letter if letter in MUSIC_WORDS else ""
            rows.append({"id": prefix + t.stem, "nom": f"{MUSIC_NAMES.get(letter) or (letter.upper() if len(letter) == 1 else letter.capitalize())}{' ' + nth if nth else ''}{' bis' if other else ''}",
                         "src": f"{url}/candidates/{t.stem}", "cle": word, "autre": other, "n": int(nth) if nth else 0, "lettre": letter, "type": "maison",
                         "detail": MUSIC_WORDS.get(word, "") + (" (autre moteur)" if other else "")})
        for r in rows:
            note = notes.get(r["id"], {})
            r.update(on=note.get("avis") == "oui", avis=note.get("avis"), commentaire=note.get("commentaire", ""), erreur="")
        prefix_t = f"/t/{table.id}" if table.id else ""          # an <audio> is not sent through the page's fetch: the table's address is in the link
        for p in own:
            if p.get("ambiance") != mood:
                continue
            row = {"id": p["id"], "nom": p.get("nom") or "", "cle": "", "detail": "", "type": p["type"], "on": bool(p.get("en_jeu")), "avis": None,
                   "commentaire": p.get("commentaire", ""), "erreur": p.get("erreur", "")}
            if p["type"] == "youtube":
                row.update(src=f"yt:{p['video']}:{p['id']}", lien=f"https://www.youtube.com/watch?v={p['video']}")
            else:
                row["src"] = f"{prefix_t}/api/musics/fichier/{p['fichier']}"
            rows.append(row)
        if rows and not any(r["on"] for r in rows):
            rows[0]["on"] = True
        playing = [r for r in rows if r["on"] and not r["erreur"]] or [r for r in rows if not r["erreur"]][:1]
        for r in rows:
            r.update(ambiance=mood, sorte=kind, titre=label, en_jeu=any(r["id"] == p["id"] for p in playing), choix=len(rows) > 1)
        out += rows
    return out


_CALLS: dict = {}
_CALL_WORDS = re.compile(r"\b(musiques?|music|ambiances?|ambiences?|lieux?|location|place|sons?|bruitages?|sfx|lumi[eè]res?|lights?)\b"
                         r"|\[(MUSIQUE|AMBIANCE|MUSIC|AMBIENCE):([a-z0-9_]+)\]", re.I)


def _calls_in(text: str) -> dict[str, set]:
    """The musics and ambiences an adventure's text asks for: "musique `tension` puis `combat`", "ambiance `taverne`", [MUSIQUE:id].
    In each sentence a backticked id belongs to the last of these words before it (a place, a light or a sound ends the run)."""
    out = {"music": set(), "ambience": set()}
    for line in text.splitlines():
        for part in re.split(r"(?<=[.;!?])\s+", line):
            kind, pos = None, 0
            for m in _CALL_WORDS.finditer(part):
                if m.group(2):
                    out["music" if m.group(2).upper() in ("MUSIQUE", "MUSIC") else "ambience"].add(m.group(3))
                    continue
                if kind:
                    out[kind].update(re.findall(r"`([a-z0-9_]+)`", part[pos:m.start()]))
                w = m.group(1).lower()
                kind, pos = ("music" if w.startswith(("music", "musique")) else "ambience" if w.startswith("ambi") else None), m.end()
            if kind:
                out[kind].update(re.findall(r"`([a-z0-9_]+)`", part[pos:]))
    return out


def _title_parts(title: str, lang: str) -> dict:
    m = re.match(r"^(.*?), chapitre (\d+)\s*:\s*(.+)$" if lang == "fr" else r"^(.*?), [Cc]hapter (\d+)\s*:\s*(.+)$", title)
    return {"serie": m.group(1), "chapitre": int(m.group(2)), "titre": m.group(3)} if m else {"serie": "", "chapitre": 0, "titre": title}


def adventure_calls() -> tuple[dict, dict]:
    """For each kind, each id: the adventures that call it; and each adventure's title in French and English (first line of its file).
    Read again when an adventure file changes."""
    files = sorted((DATA / "adventures").glob("*.md"))
    files = [p for p in files if not p.stem.startswith("essai-") or os.environ.get("DND_ESSAI")]          # trial adventures belong to the trial table
    stamp = tuple((p.name, p.stat().st_mtime) for p in files) + tuple((p.name, p.stat().st_mtime) for p in sorted((DATA / "adventures" / "en").glob("*.md")))
    if _CALLS.get("stamp") == stamp:
        return _CALLS["calls"], _CALLS["titles"]
    calls: dict = {"music": {}, "ambience": {}}
    titles = {}
    for p in files:
        en = DATA / "adventures" / "en" / p.name
        fr_text = p.read_text(encoding="utf-8")
        en_text = en.read_text(encoding="utf-8") if en.exists() else ""
        first = lambda text: (text.splitlines() or [""])[0].lstrip("# ").strip()
        titles[p.stem] = {"fr": _title_parts(first(fr_text), "fr"), "en": _title_parts(first(en_text) or first(fr_text), "en" if en_text else "fr")}
        for text in (fr_text, en_text):
            for kind, ids in _calls_in(text).items():
                for i in ids:
                    calls[kind].setdefault(i, [])
                    if p.stem not in calls[kind][i]:
                        calls[kind][i].append(p.stem)
    _CALLS.update(stamp=stamp, calls=calls, titles=titles)
    return calls, titles


def sound_categories(kind: str) -> dict:
    """The panel's families (data/audio_families.json) and every mood of this kind the GM can call: its family, its name and when
    the GM plays it, in French and English, and the adventures that call it. An id the file does not know goes to "autres"."""
    known = _read_json(SOUND_FAMILIES, {}).get(kind) or {}
    families = known.get("families") or []
    if not any(f["id"] == "autres" for f in families):
        families = families + [{"id": "autres", "fr": "Autres", "en": "Others"}]
    fams = {f["id"] for f in families}
    calls, titles = adventure_calls()
    cats = []
    for mood, label in _music_moods(kind):
        own = (known.get("cats") or {}).get(mood) or {}
        plain = {"nom": mood.replace("_", " ").capitalize(), "quand": label}
        used = calls[kind].get(mood, [])
        cats.append({"id": mood, "famille": own.get("famille") if own.get("famille") in fams else "autres",
                     "fr": own.get("fr") or plain, "en": own.get("en") or own.get("fr") or plain,
                     "aventures": [{"id": a, **titles[a]} for a in used if a in titles]})
    return {"families": families, "categories": cats}


def _music_may_change(request: Request) -> None:
    """With accounts, the table's master chooses its music; a table on the home wifi lets anyone at it choose, as for the other settings."""
    if accounts.ON and getattr(request.state, "role", "") not in ("maitre", "super_admin"):
        raise HTTPException(403, {"key": "master", "text": "réservé au maître de table"})


def _music_keep(notes: dict | None = None, own: list | None = None) -> None:
    if notes is not None:
        path = _music_notes_file()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(notes, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if own is not None:
        path = _music_own_file()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(own, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def _music_settle(kind: str, mood: str, notes: dict, own: list) -> None:
    """What the page shows becomes what is written: a mood that played its first piece by default now has it said yes to,
    so that switching another piece on does not switch the first one off behind the table's back."""
    for r in music_list(kind):
        if r["ambiance"] != mood or not r["on"]:
            continue
        if r["type"] == "maison" and notes.get(r["id"], {}).get("avis") != "oui":
            notes[r["id"]] = {"nom": r["nom"], "ambiance": mood, **({"sorte": kind} if kind != "music" else {}), "commentaire": r["commentaire"], **notes.get(r["id"], {}), "avis": "oui"}
        for p in own:
            if p["id"] == r["id"]:
                p["en_jeu"] = True


@app.get("/api/musics")
async def musics(request: Request, kind: str = "music"):
    """Every piece of one kind ("music" or "ambience"), mood by mood (see music_list), with the panel's families and moods
    (sound_categories). The header X-Music-Edit says whether this browser may change them."""
    kind = _sound_kind(kind)
    try:
        _music_may_change(request)
        edit = "1"
    except HTTPException:
        edit = "0"
    return JSONResponse({"pieces": music_list(kind), **sound_categories(kind)}, headers={"X-Music-Edit": edit})


@app.get("/api/music-tracks")
async def music_tracks(kind: str = "music"):
    """What the game plays for each mood (kind=ambience: each ambience): every piece that is on (the screens take them in turn).
    A file of the house without its ending (the screen tries .ogg then .mp3), a file the table sent with its ending, a YouTube video
    as yt:<video>:<piece>."""
    out: dict[str, list[str]] = {}
    for m in music_list(_sound_kind(kind)):
        if m["en_jeu"]:
            out.setdefault(m["ambiance"], []).append(m["src"])
    return out


def _music_piece(music: str) -> dict:
    found = next((m for kind in SOUNDS for m in music_list(kind) if m["id"] == music), None)
    if not found:
        raise HTTPException(404, "musique inconnue")
    return found


@app.post("/api/musics/{music}/avis")
async def music_note(music: str, body: dict):
    """Keep what the table says of one piece: "avis" ("oui", "non" or null) and "commentaire". Only the keys sent change.
    A piece of the table's own keeps only its comment here (it is switched on and off by /jeu)."""
    found = _music_piece(music)
    if body.get("avis") not in ("oui", "non", None) or not isinstance(body.get("commentaire", ""), str):
        raise HTTPException(400)
    if found["type"] != "maison":
        own = _read_json(_music_own_file(), [])
        for p in own:
            if p["id"] == music and "commentaire" in body:
                p["commentaire"] = body["commentaire"].strip()[:500]
        _music_keep(own=own)
        return {"ok": True}
    notes = _music_notes()
    note = {"avis": found["avis"], "commentaire": found["commentaire"], **{k: body[k] for k in ("avis", "commentaire") if k in body}}
    note["commentaire"] = (note["commentaire"] or "").strip()[:500]
    if note["avis"] or note["commentaire"]:
        notes[music] = {"nom": found["nom"], "ambiance": found["ambiance"], **({"sorte": found["sorte"]} if found["sorte"] != "music" else {}), **note}
    else:
        notes.pop(music, None)
    _music_keep(notes=notes)
    return {"ok": True}


@app.post("/api/musics/{music}/jeu")
async def music_switch(music: str, body: dict, request: Request):
    """Switch one piece on or off for the game ({"on": true|false}). The last piece on of a mood stays on."""
    _music_may_change(request)
    found, on = _music_piece(music), body.get("on")
    if not isinstance(on, bool):
        raise HTTPException(400)
    mood, kind = found["ambiance"], found["sorte"]
    if not on and found["on"] and sum(1 for m in music_list(kind) if m["ambiance"] == mood and m["on"]) <= 1:
        raise HTTPException(409, {"key": "last", "text": "la dernière musique en jeu d'une ambiance reste en jeu"})
    notes, own = _music_notes(), _read_json(_music_own_file(), [])
    _music_settle(kind, mood, notes, own)
    if found["type"] == "maison":
        notes[music] = {"nom": found["nom"], "ambiance": mood, **({"sorte": kind} if kind != "music" else {}), "commentaire": found["commentaire"], **notes.get(music, {}), "avis": "oui" if on else "non"}
    for p in own:
        if p["id"] == music:
            p["en_jeu"] = on
            if on:
                p.pop("erreur", None)          # switched on again: given another chance
    _music_keep(notes=notes, own=own)
    return {"ok": True, "pieces": [m for m in music_list(kind) if m["ambiance"] == mood]}


def _music_new(kind: str, mood: str, own: list) -> tuple[str, int]:
    if mood not in dict(_music_moods(kind)):
        raise HTTPException(404, "ambiance inconnue")
    mine = [p for p in own if p.get("ambiance") == mood and _sort_of(p) == kind]
    if len(mine) >= 40:
        raise HTTPException(400, {"key": "many", "text": "40 musiques ajoutées pour cette ambiance au plus"})
    n = 1 + max([int(p["id"].rsplit("_", 1)[1]) for p in mine if p["id"].rsplit("_", 1)[1].isdigit()] or [0])
    return (f"perso_{mood}_{n}" if kind == "music" else f"perso_amb_{mood}_{n}"), n


def _music_name(name, fallback: str) -> str:
    return " ".join(str(name or "").split())[:80] or fallback


def _music_add(kind: str, mood: str, piece: dict, own: list) -> dict:
    notes = _music_notes()
    _music_settle(kind, mood, notes, own)          # what played before keeps playing, the new piece joins it
    own.append({**piece, "sorte": kind} if kind != "music" else piece)
    _music_keep(notes=notes, own=own)
    return next(m for m in music_list(kind) if m["id"] == piece["id"])


@app.post("/api/musics/{mood}/fichier")
async def music_upload(mood: str, request: Request, fichier: UploadFile, nom: str = Form(""), kind: str = "music"):
    """A music file (or an ambient loop, kind=ambience) the table sends (mp3, ogg, m4a, wav; 30 MB at most), kept in the table's
    private folder (data/musique_perso/, or the folder of another table of the server) and played like the others."""
    _music_may_change(request)
    kind = _sound_kind(kind)
    ext = Path(fichier.filename or "").suffix.lower()
    if ext not in MUSIC_FILES:
        raise HTTPException(400, {"key": "type", "text": "fichier mp3, ogg, m4a ou wav seulement"})
    own = _read_json(_music_own_file(), [])
    pid, n = _music_new(kind, mood, own)
    folder = _music_own_dir()
    folder.mkdir(parents=True, exist_ok=True)
    path, size = folder / f"{'amb_' if kind == 'ambience' else ''}{mood}_{n}{ext}", 0
    head = b""
    with path.open("wb") as f:
        while chunk := await fichier.read(1 << 20):
            size += len(chunk)
            if size > MUSIC_MAX:
                f.close()
                path.unlink(missing_ok=True)
                raise HTTPException(413, {"key": "size", "text": "30 Mo au plus"})
            head = head or chunk[:16]
            f.write(chunk)
    sound = head[:3] == b"ID3" or (len(head) > 1 and head[0] == 0xFF and head[1] & 0xE0 == 0xE0) or head[:4] in (b"OggS", b"RIFF") or head[4:8] == b"ftyp"
    if size < 1000 or not sound:
        path.unlink(missing_ok=True)
        raise HTTPException(400, {"key": "sound", "text": "ce fichier n'est pas un son"})
    return _music_add(kind, mood, {"id": pid, "ambiance": mood, "type": "fichier", "fichier": path.name,
                                   "nom": _music_name(nom, Path(fichier.filename or "").stem.replace("_", " ")), "en_jeu": True}, own)


def _youtube_title(video: str) -> tuple[str, int]:
    """The title of a video, and YouTube's answer: 401 or 403 when its owner does not let other sites play it, 404 when it does not exist.
    0 when YouTube could not be asked (no internet): the link is kept, the screens will tell."""
    import urllib.error
    import urllib.request
    try:
        with urllib.request.urlopen(f"https://www.youtube.com/oembed?format=json&url=https%3A//www.youtube.com/watch%3Fv%3D{video}", timeout=6) as r:
            return str(json.loads(r.read().decode("utf-8")).get("title") or ""), 200
    except urllib.error.HTTPError as e:
        return "", e.code
    except Exception:
        return "", 0


@app.post("/api/musics/{mood}/lien")
async def music_link(mood: str, body: dict, request: Request, kind: str = "music"):
    """A YouTube link ({"lien", "nom"}): played on the screens that play the sound, through YouTube's own player.
    Spotify and Deezer links are refused for now: their players cannot be driven from the page without a paid account."""
    _music_may_change(request)
    kind = _sound_kind(kind)
    link = str(body.get("lien") or "").strip()
    if re.search(r"(^|[/.])(spotify\.com|deezer\.com|deezer\.page\.link|spoti\.fi)([/:]|$)", link, re.I):
        raise HTTPException(400, {"key": "streaming", "text": "Spotify et Deezer ne sont pas encore possibles : un lien YouTube ou un fichier"})
    m = YT_ID.match(link)
    if not m:
        raise HTTPException(400, {"key": "link", "text": "lien YouTube non reconnu"})
    own = _read_json(_music_own_file(), [])
    pid, _ = _music_new(kind, mood, own)
    title, status = await asyncio.to_thread(_youtube_title, m.group(1))
    if status in (401, 403):
        raise HTTPException(422, {"key": "embed", "text": "cette vidéo ne peut pas être jouée hors de YouTube (son auteur l'a refusé)"})
    if status in (400, 404):
        raise HTTPException(422, {"key": "missing", "text": "cette vidéo n'existe pas ou n'est pas publique"})
    return _music_add(kind, mood, {"id": pid, "ambiance": mood, "type": "youtube", "video": m.group(1),
                                   "nom": _music_name(body.get("nom"), title or f"YouTube {m.group(1)}"), "en_jeu": True}, own)


@app.delete("/api/musics/{music}")
async def music_remove(music: str, request: Request):
    """Take off one of the table's own pieces (its file goes too). The pieces of the house are switched off, never removed."""
    _music_may_change(request)
    own = _read_json(_music_own_file(), [])
    piece = next((p for p in own if p["id"] == music), None)
    if not piece:
        raise HTTPException(404, "seules les musiques ajoutées par la table s'enlèvent")
    if piece.get("fichier"):
        (_music_own_dir() / piece["fichier"]).unlink(missing_ok=True)
    _music_keep(own=[p for p in own if p["id"] != music])
    return {"ok": True}


@app.post("/api/musics/{music}/probleme")
async def music_trouble(music: str, body: dict):
    """A screen could not play a YouTube piece: YouTube's error code. Video gone or not allowed on other sites: the game stops
    asking for it and the list shows why; the table switches it on again to give it another try."""
    own = _read_json(_music_own_file(), [])
    code = body.get("code")
    for p in own:
        if p["id"] == music and p["type"] == "youtube" and code in YT_ERRORS:
            p["erreur"] = "introuvable" if code in (2, 100) else "integration"
            _music_keep(own=own)
            return {"ok": True, "marque": True}
    return {"ok": True, "marque": False}


@app.get("/api/musics/fichier/{name}")
async def music_file(name: str):
    """A file the table sent: under /api/, so it passes the table's checks (who_asks) like the rest of its data."""
    if not re.fullmatch(r"[a-z0-9_]{1,80}_\d{1,4}\.(mp3|ogg|m4a|wav)", name):
        raise HTTPException(404)
    path = _music_own_dir() / name
    if not path.is_file():
        raise HTTPException(404)
    return FileResponse(path, media_type=MUSIC_FILES[path.suffix])


VOICE_NOTES = Path(os.environ.get("DND_VOICE_NOTES") or DATA / "voix_avis.json")          # the table's yes or no on each voice, from the audition page (web/voix.html)
VOICE_LINES = {
    "MJ": "La brume monte du port, et quelque part sous vos pieds, quelque chose gratte.",
    "Maëlle": "Écoutez. Vingt pièces d'or chacun, et la cave est sûre avant ce soir.",
    "Corentin": "Je vous jure, ça grattait sous la trappe, toute la nuit, j'ai pas dormi !",
    "Ysolde": "Asseyez-vous, mon cœur. Personne ne monte au phare avant demain.",
    "Gwenaël": "La lumière. Il faut la lumière.",
    "Le Gardien": "Qui ose troubler ma veille ? Redescendez, ou la mer vous prendra.",
}
POOL_LINES = ["Halte ! Personne ne passe sans l'accord du capitaine.", "Trois pièces d'argent la nuit, la soupe est comprise.",
              "J'ai vu des lanternes dans la crique, mais je n'ai rien dit à personne.", "Vous cherchez des ennuis, étrangers ? Vous êtes au bon endroit.",
              "Ah, de mon temps, la marée ne montait pas si haut, ça non.", "Prenez ce que vous voulez, mais laissez-moi la vie sauve !"]


def voice_list() -> list[dict]:
    """Every voice the table uses or tries: the story's, the pool given to passing NPCs, then the candidates; each with its line and the table's word on it."""
    notes = json.loads(VOICE_NOTES.read_text(encoding="utf-8")) if VOICE_NOTES.exists() else {}
    out, n = [], 0
    for v in tts.cast():
        line = VOICE_LINES.get(v["role"]) or POOL_LINES[n % len(POOL_LINES)]
        n += v["pool"]
        out.append({"id": v["voice"], "nom": v.get("name") or v["voice"], "role": v["role"], "groupe": "reserve" if v["pool"] else "histoire", "phrase": line})
    seen = {v["id"] for v in out}
    out += [{"id": v["voice"], "nom": v["name"], "role": "", "groupe": "essai", "phrase": v["phrase"]} for v in tts.candidates() if v["voice"] not in seen]
    traits = {v["voice"]: v for v in tts.cast() + tts.candidates()}
    for v in out:
        t, note = traits[v["id"]], notes.get(v["id"], {})
        v.update(genre=t.get("genre", ""), age=t.get("age", ""), ton=t.get("ton", ""), avis=note.get("avis"), commentaire=note.get("commentaire", ""))
    return out


@app.get("/api/voices")
async def voices():
    return voice_list()


@app.get("/api/voices/{voice}/sample")
async def voice_sample(voice: str):
    found = next((v for v in voice_list() if v["id"] == voice), None)
    if not found:
        raise HTTPException(404)
    source = next(v for v in tts.cast() + tts.candidates() if v["voice"] == voice)
    path = await tts.synth(found["phrase"], found["role"] or "PNJ", {k: source[k] for k in ("voice", "settings", "rate", "pitch") if k in source})
    return FileResponse(path, media_type="audio/mpeg")


@app.post("/api/voices/{voice}/avis")
async def voice_note(voice: str, body: dict):
    """Keep what the table says of one voice: "avis" (yes "oui", no "non", or null to take it back) and "commentaire" (free words). Only the keys sent change."""
    found = next((v for v in voice_list() if v["id"] == voice), None)
    if not found or body.get("avis") not in ("oui", "non", None) or not isinstance(body.get("commentaire", ""), str):
        raise HTTPException(400)
    notes = json.loads(VOICE_NOTES.read_text(encoding="utf-8")) if VOICE_NOTES.exists() else {}
    note = {"avis": found["avis"], "commentaire": found["commentaire"], **{k: body[k] for k in ("avis", "commentaire") if k in body}}
    note["commentaire"] = (note["commentaire"] or "").strip()[:500]
    if note["avis"] or note["commentaire"]:
        notes[voice] = {"nom": found["nom"], "role": found["role"] or found["groupe"], "genre": found["genre"], "age": found["age"], **note}
    else:
        notes.pop(voice, None)
    VOICE_NOTES.write_text(json.dumps(notes, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"ok": True}


@app.get("/api/voice-setup")
async def voice_setup(request: Request):
    """Settings → Voices (web/voices.js): the engine, the named roles' voices, the pool's voices on or off (tts.setup), and whether
    this browser may change them (the table's master with accounts, anyone at a home table, as for the music)."""
    try:
        _music_may_change(request)
        edit = True
    except HTTPException:
        edit = False
    return {**tts.setup(table.lang, table.voice_choices()), "edit": edit}


@app.post("/api/voice-setup")
async def voice_setup_change(request: Request, body: dict):
    """One change: {"engine": "edge" | "eleven"}, {"role": role, "voice": pool voice name or "" for the adventure's own},
    {"voice": pool voice name, "on": bool}, or {"voice": pool voice name, "description": the table's words for it, "" for the
    platform's}. A game in progress hears it at once; the GM gets its new list of voices."""
    _music_may_change(request)
    lang, choices = table.lang, table.voice_choices()
    now = tts.setup(lang, choices)
    names = {p["name"] for p in now["pool"]}
    mine = choices.setdefault(lang, {}).setdefault(now["engine"], {})
    tell_gm = False
    if "engine" in body:
        if body["engine"] not in tts.ENGINES:
            raise HTTPException(400, {"key": "engine", "text": "moteur inconnu"})
        if body["engine"] == "eleven" and not now["eleven_key"]:
            raise HTTPException(400, {"key": "no_key", "text": "ELEVENLABS_API_KEY absent de .credentials"})
        choices["engine"], tell_gm = body["engine"], True
    elif "role" in body:
        role, name = body["role"], str(body.get("voice") or "")
        if role not in {r["role"] for r in now["roles"]} or (name and name not in names):
            raise HTTPException(400, {"key": "voice", "text": "voix ou rôle inconnu"})
        speakers = mine.setdefault("speakers", {})
        for other in [r for r, n in speakers.items() if n == name and r != role]:
            speakers.pop(other)                                  # one voice, one role
        if name:
            speakers[role] = name
        else:
            speakers.pop(role, None)
        tell_gm = True
    elif isinstance(body.get("v3"), dict):          # expressive ElevenLabs voices (Eleven v3), for the narrator and for the other characters
        v3 = choices.setdefault("v3", {})
        for k in ("MJ", "pnj"):
            if isinstance(body["v3"].get(k), bool):
                v3[k] = body["v3"][k]
    elif "voice" in body and isinstance(body.get("description"), str):
        name, said = body["voice"], " ".join(body["description"].split())[:240]
        if name not in names:
            raise HTTPException(400, {"key": "voice", "text": "voix inconnue"})
        desc = mine.setdefault("desc", {})
        default = next(p["default"] for p in now["pool"] if p["name"] == name)
        if said and said != default:
            desc[name] = said
        else:
            desc.pop(name, None)                                 # empty, or the platform's own words: back to them
        tell_gm = True
    elif "voice" in body and isinstance(body.get("on"), bool):
        name = body["voice"]
        if name not in names:
            raise HTTPException(400, {"key": "voice", "text": "voix inconnue"})
        off = set(mine.get("off") or [])
        (off.discard if body["on"] else off.add)(name)
        usual = [p for p in now["pool"] if not p["child"] and not p["role"] and p["name"] not in off]
        if not usual:
            raise HTTPException(400, {"key": "last", "text": "il faut au moins une voix pour les personnages de passage"})
        mine["off"], tell_gm = sorted(off), True
    else:
        raise HTTPException(400, {"key": "what", "text": "rien à changer"})
    path = table.voice_file()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(choices, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    if tell_gm and table.state.get("started"):
        table.notes_due = [n for n in table.notes_due if not n.startswith("# VOIX DES")] + [tts.casting_section(lang, choices)]
    return {**tts.setup(lang, choices), "edit": True}


@app.get("/api/voice-setup/sample")
async def voice_setup_sample(who: str, engine: str = ""):
    """One line in the table's language, said by a voice of the pool (by name) or a named role's own voice."""
    lang = table.lang
    engine = engine if engine in tts.ENGINES else tts.setup(lang, table.voice_choices())["engine"]
    if engine == "eleven" and not tts.credential("ELEVENLABS_API_KEY"):
        raise HTTPException(400, {"key": "no_key", "text": "ELEVENLABS_API_KEY absent de .credentials"})
    voice = tts.setup_voice(lang, engine, who)
    if not voice:
        raise HTTPException(404)
    path = await tts.synth(tts.sample_line(lang, who), who, {k: voice[k] for k in ("voice", "settings", "rate", "pitch") if k in voice}, lang=lang, engine=engine, choices=table.voice_choices())
    return FileResponse(path, media_type="audio/mpeg")


STT_KEEP_HOURS = float(os.environ.get("DND_STT_KEEP_HOURS") or 0)          # 0: nothing kept (the default)
STT_KEEP_COUNT = 20


def stt_keep(data: bytes, who: str, text: str, words) -> None:
    """The last recordings and what was understood of them, kept a while to find out what goes wrong (Alex, 14 Dec 2026: « souvent
    quand Mathis parle, ça transcrit n'importe quoi », then « Oui, 24 h puis effacé » for the 20 last ones). Off unless
    DND_STT_KEEP_HOURS is set; older ones and those past the count are deleted at each new one."""
    if STT_KEEP_HOURS <= 0:
        return
    folder = (table.folder or RUNTIME) / "stt_echos"
    folder.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S") + f"-{secrets.token_hex(2)}"
    name = re.sub(r"[^A-Za-z0-9_-]", "_", who or "table")[:30]
    (folder / f"{stamp}_{name}.webm").write_bytes(data)
    (folder / f"{stamp}_{name}.json").write_text(json.dumps({"qui": who, "texte": text, "mots": words or [], "langue": table.lang,
                                                             "moteur": "scribe" if SCRIBE else "whisper"}, ensure_ascii=False), encoding="utf-8")
    clips = sorted(folder.glob("*.webm"), key=lambda c: c.stat().st_mtime_ns)          # oldest first
    old = time.time() - STT_KEEP_HOURS * 3600
    for clip in clips:
        if clip.stat().st_mtime < old or clip in clips[:-STT_KEEP_COUNT]:
            clip.unlink(missing_ok=True)
            clip.with_suffix(".json").unlink(missing_ok=True)


@app.post("/api/stt")
async def stt(audio: UploadFile, who: str = Form("")):
    data = await audio.read()
    if len(data) < 2000:
        return {"text": ""}
    RUNTIME.mkdir(parents=True, exist_ok=True)          # a fresh install has no runtime/ yet (seen on the public repository's CI)
    with tempfile.NamedTemporaryFile(suffix=".webm", delete=False, dir=RUNTIME) as f:
        f.write(data)
        tmp = f.name
    try:
        # the names Scribe listens for: the characters, and whoever stands on the map (its NPCs and monsters: "Ysolde" was heard "Isolde")
        words = None
        if SCRIBE:          # ... and the adventure's title, for its places ("Brumesel" was heard "Brumazel")
            words = [c.get("nom", "") for c in table.party()] + [str(t.get("nom", "")) for t in ((table.state.get("carte") or {}).get("pions") or [])]
            with contextlib.suppress(OSError, ValueError, IndexError, TypeError, KeyError):
                words.append(adventure_path(table.state["adventure"], table.lang).read_text(encoding="utf-8").splitlines()[0].lstrip("# ").strip())
        text = await asyncio.to_thread(transcribe, tmp, table.lang, words)
    finally:
        Path(tmp).unlink(missing_ok=True)
    with contextlib.suppress(OSError):
        stt_keep(data, who[:40], text, words)
    return {"text": text}


@app.get("/tts/{name}")
async def tts_file(name: str):
    if not re.fullmatch(r"[0-9a-f]{20}\.mp3", name):
        raise HTTPException(404)
    path = tts.CACHE / name
    if not path.exists():
        raise HTTPException(404)
    return FileResponse(path, media_type="audio/mpeg")


def lamp_tables() -> list:
    """The tables up now that drive a room's lamps (each picks its room in Settings; the family table the salon by default)."""
    return [t for t in (famille, *registry.live.values()) if t.lights.room]


async def lamps_told() -> None:
    """Every table with a room: whether its lamps answer now (a relay came or left)."""
    for t in lamp_tables():
        await t.send({"type": "lamp", "on": not t.lights.paused, "available": t.lights.enabled}, log=False)


@app.get("/api/lumieres")
async def lights_get(request: Request):
    """Settings, « Lumières » (DND-ds4): this table's room, the rooms the relay (or this PC) has, who holds the room, who may change it."""
    return {**table.lights.status(), "may_change": not accounts.ON or getattr(request.state, "role", "") in ("maitre", "super_admin")}


@app.post("/api/lumieres")
async def lights_set(request: Request):
    """Pick the room whose lamps this table drives ("" = none): kept with the table, and at once if a game is going on."""
    if accounts.ON and getattr(request.state, "role", "") not in ("maitre", "super_admin"):
        raise HTTPException(403, {"key": "master", "text": "réservé au maître de table"})
    body = await request.json()
    room = str(body.get("room") or "")
    if room and room not in table.lights.rooms():
        raise HTTPException(400, {"key": "lights.unknown", "text": "pièce inconnue"})
    await table.lights.set_room(room)
    await table.send({"type": "lamp", "on": not table.lights.paused, "available": table.lights.enabled, "room": room}, log=False)
    return await lights_get(request)


@app.websocket("/lights-relay")
async def lights_relay(ws: WebSocket):
    """The relay at home (tools/lights_relay.py) when the table runs away from the house (DND_LIGHTS=relay, docs/plan_cloud.html):
    it brings its token, and the lamps' calls go through it. A second relay replaces the first."""
    want = accounts.secret("DND_LIGHTS_RELAY_TOKEN")
    got = ws.headers.get("x-relay-token") or ""
    if os.environ.get("DND_LIGHTS") != "relay" or not want or not hmac.compare_digest(want, got):
        await ws.close(code=4403)
        return
    await ws.accept()
    old = RELAY.ws
    await RELAY.attach(ws)
    if old is not None:
        with contextlib.suppress(Exception):
            await old.close(code=4409)
    try:          # a relay that knows rooms says them first (an older one says nothing: the server's own file gives the rooms)
        RELAY.answer(await asyncio.wait_for(ws.receive_json(), 2))
    except asyncio.TimeoutError:
        pass
    except Exception:
        RELAY.detach(ws)
        return
    for t in lamp_tables():
        asyncio.create_task(t.lights.relay_joined(bool(t.state.get("started"))))
    await lamps_told()
    try:
        while True:
            RELAY.answer(await ws.receive_json())
    except Exception:
        pass
    finally:
        RELAY.detach(ws)
        if not RELAY.connected:
            await lamps_told()


@app.websocket("/ws")
async def ws_endpoint(ws: WebSocket):
    role, account = "", None
    if accounts.ON:          # a screen is let in by its account: a member of the table, or the server's owner for the server's own table
        account = people.who(ws.cookies.get(accounts.COOKIE))
        role = (people.role(table.id, account) if table.id else ("super_admin" if account and account["role"] == "super_admin" else "")) if account else ""
        if not role and table.id and people.screen_of(ws.cookies.get(accounts.SCREEN_COOKIE)) == table.id:
            role = "ecran"
        origin = ws.headers.get("origin")
        if not role or (origin and origin.split("://", 1)[-1] != ws.headers.get("host")):
            await ws.close(code=4401 if not account else 4403)
            return
    await ws.accept()
    table.clients.add(ws)
    await ws.send_json({"type": "state", "state": table.state})
    if table.history:
        await ws.send_json({"type": "history", "items": table.history})
    try:
        while True:
            msg = await ws.receive_json()
            kind = msg.get("type")
            if role in ("ecran", "spectateur") and kind not in ("hello", "light", "beat", "seen"):          # they follow the game: no seat, no word, no move
                continue
            if kind == "hello":
                seat = [str(n)[:40] for n in msg.get("seat", [])][:3] if role not in ("ecran", "spectateur") else []          # the characters chosen on this screen, each on one screen only
                screen = str(msg.get("id") or "")[:40]
                for w, d in list(table.devices.items()):           # the same screen coming back (page reloaded, connection half closed): its old seats are its own
                    if w is not ws and screen and d.get("id") == screen:
                        d["seat"] = []
                        table.clients.discard(w)
                take = {str(n)[:40] for n in msg.get("take") or []} & set(seat)          # "play it here": a seat left on a screen nobody is at any more is taken over
                for w, d in list(table.devices.items()):
                    lost = sorted(take & set(d.get("seat", []))) if w is not ws else []
                    if lost:
                        d["seat"] = [n for n in d["seat"] if n not in take]
                        try:
                            await w.send_json({"type": "seat", "refused": lost})
                        except Exception:
                            table.clients.discard(w)
                taken = {n for w, d in table.devices.items() if w is not ws and w in table.clients for n in d.get("seat", [])}
                if taken & set(seat):
                    await ws.send_json({"type": "seat", "refused": sorted(taken & set(seat))})
                    seat = [n for n in seat if n not in taken]
                if accounts.ON and account and role not in ("maitre", "super_admin"):          # another player's character: only the master gives it to a screen (DND-2hot, decision 4)
                    theirs = others_characters(account)
                    if theirs & set(seat):
                        await ws.send_json({"type": "seat", "refused": sorted(theirs & set(seat))})
                        seat = [n for n in seat if n not in theirs]
                held = table.held_elsewhere(set(seat))          # playing in a game at another table: one game at a time (DND-e38)
                if held:
                    seat = [n for n in seat if n not in {h["nom"] for h in held}]
                table.devices[ws] = {"sound": bool(msg.get("sound")), "seat": seat, "id": screen, "role": role, "account": (account or {}).get("id"), "nom": (account or {}).get("nom") or ""}
                if held:
                    await table.refuse_held(held, only=ws)
                await table.presence()
                if table.gathering:          # a screen arriving or ticking during « Ready? »: it is in the list
                    await table.gather_news()
                for name in seat:          # sitting down during a game with a character not in it: it joins
                    if table.state.get("started") and table.cast and name not in table.cast:
                        asyncio.create_task(table.join(name))
            elif kind == "leave":
                mine = table.devices.get(ws, {}).get("seat", [])
                asyncio.create_task(table.leave([str(n)[:40] for n in msg.get("noms") or [] if str(n) in mine]))
            elif kind == "gather" and not table.settings.get("atelier"):
                asyncio.create_task(table.gather(ws, str(msg.get("adventure", "")), str(msg.get("campaign") or ""), str(msg.get("campaign_name") or "")))
            elif kind == "ready" and table.gathering:
                me = table.devices.get(ws, {}).get("id", "")
                (table.gathering["ready"].add if msg.get("on", True) else table.gathering["ready"].discard)(me)
                await table.gather_news()
            elif kind == "gather_go" and table.gathering:
                await table.gather_go()
            elif kind == "gather_cancel" and table.gathering:
                await table.gather_cancel()
            elif kind == "start" and table.settings.get("atelier"):          # a workshop makes characters; nobody plays there
                await ws.send_json({"type": "error", "text": "Ici, on crée ses personnages : la partie se joue à une table."})
            elif kind == "start":
                asyncio.create_task(table.start(str(msg.get("adventure", "")), str(msg.get("campaign") or ""), str(msg.get("campaign_name") or "")))
            elif kind == "end":
                asyncio.create_task(table.finish(str(msg.get("campaign_name") or "")))
            elif kind == "move":
                # always answer with the real positions: a refused move snaps the token back on every screen
                turn = (table.state.get("combat") or {}).get("tour")              # in a fight a character moves on its own turn only
                if str(msg.get("nom", "")) in table.devices.get(ws, {}).get("seat", []) and (not turn or turn == msg.get("nom")):
                    # "saut": a long jump in a straight line; "elan": the screen saw a run-up of 3 m first (the full jump, else half)
                    walk = table.walk_in_fight if turn else (lambda *a: asyncio.sleep(0, table.board.move_player(*a)))
                    if await walk(str(msg.get("nom", "")), msg.get("x"), msg.get("y"), bool(msg.get("saut")), msg.get("elan") is not False):
                        if table.board.sprung:
                            table.trap_sprung()
                        elif not turn:
                            table.sneak_walk(str(msg.get("nom", "")))
                            table.walked(str(msg.get("nom", "")))
                table.state["carte"] = table.board.public()
                await table.send({"type": "state", "state": table.state}, log=False)
            elif kind == "climb":
                # down a ladder, up a drainpipe, into the alley: a character of this screen, outside a fight or on its own turn
                turn = (table.state.get("combat") or {}).get("tour")
                name = str(msg.get("nom", ""))
                if name in table.devices.get(ws, {}).get("seat", []) and (not turn or turn == name):
                    await table.climb(name, msg.get("lien"), msg.get("case"))
            elif kind == "shove":
                # Shove: a character of this screen, outside a fight or on its own turn, pushes or knocks down somebody in contact
                turn = (table.state.get("combat") or {}).get("tour")
                name = str(msg.get("nom", ""))
                if name in table.devices.get(ws, {}).get("seat", []) and (not turn or turn == name):
                    await table.shove(ws, name, str(msg.get("cible", ""))[:40], str(msg.get("choix", "")))
            elif kind == "aim":
                # a player aims a spell's area: previews go back to that screen only, a confirmed area is placed for everyone
                caster, target = str(msg.get("origine", ""))[:40], msg.get("cible")
                seen = (table.board.public() or {}).get("pions", [])
                if caster not in table.devices.get(ws, {}).get("seat", []) or not any(p["nom"] == caster and p["pj"] for p in seen):
                    continue
                area = {"nom": str(msg.get("nom", ""))[:40], "forme": msg.get("forme"), "taille": msg.get("taille")}
                mode = msg.get("mode")
                if mode == "soi":
                    area["centre"] = caster
                elif isinstance(target, list) and len(target) == 2 and all(isinstance(v, int) for v in target):
                    area.update({"origine": caster, "vers": target} if mode == "depuis" else {"centre": target})
                    toward = msg.get("vers")          # a wall: laid from the square chosen towards this one
                    if mode == "mur" and isinstance(toward, list) and len(toward) == 2 and all(isinstance(v, int) for v in toward) and toward != target:
                        area["vers"] = toward
                else:
                    continue
                if msg.get("deplace"):          # a lasting area moved by its caster (Rayon de lune, Sphère de feu...)
                    if not msg.get("confirme"):
                        await ws.send_json({"type": "aim", "cells": table.board.effect_cells({**(table.board.area(caster, area["nom"]) or {}), **area})})
                    elif table.board.move_area(caster, area["nom"], target):
                        table.rule_notes.append(f"{caster} déplace la zone de {area['nom']}.")
                        table.state["carte"] = table.board.public()
                        await table.send({"type": "state", "state": table.state}, log=False)
                elif msg.get("confirme"):
                    if msg.get("dure") and not instant_area(area["nom"]):          # a spell that lasts: its area stays, follows its caster when centred on him, may be moved
                        table.board.lay_area(area, caster, msg.get("bouge") if isinstance(msg.get("bouge"), dict) else None)
                        table.board.areas[table.board._area_key(caster, area["nom"])]["depuis"] = table.turn_no
                    else:
                        table.board._set_effect(area)
                    table.state["carte"] = table.board.public()
                    await table.send({"type": "state", "state": table.state}, log=False)
                else:
                    await ws.send_json({"type": "aim", "cells": table.board.effect_cells(area)})
            elif kind == "light" and table.devices.get(ws, {}).get("sound"):
                asyncio.create_task(table.lights.apply(str(msg.get("id", ""))[:40]))
            elif kind == "lamp":                       # one lamp for the whole table: any screen may hand it to the game or take it back
                await table.lights.pause(not msg.get("on"))
                await table.send({"type": "lamp", "on": not table.lights.paused}, log=False)
            elif kind == "reset":
                asyncio.create_task(table.reset())
            elif kind == "beat" and table.devices.get(ws, {}).get("sound"):
                # the screen that plays the voice says which line it starts and ends: the silent screens show their subtitles with it
                try:
                    out = {"type": "beat", "seq": int(msg.get("seq")), "on": bool(msg.get("on"))}
                except (TypeError, ValueError):
                    out = None
                for other in [c for c in table.clients if c is not ws] if out else []:
                    try:
                        await other.send_json(out)
                    except Exception:
                        pass
            elif kind == "throw":
                # dice thrown by hand on one screen: the other screens replay the same gesture (the result comes after, with the player's message)
                num = lambda v, lo, hi: max(lo, min(hi, float(v))) if isinstance(v, (int, float)) and not isinstance(v, bool) else 0.0
                dice = [{"d": int(num(x.get("d"), 2, 100)), "v": int(num(x.get("v"), 1, 100))} for x in (msg.get("dice") or [])[:12] if isinstance(x, dict)]
                pair = lambda v, lo, hi: [num(v[0], lo, hi), num(v[1], lo, hi)] if isinstance(v, list) and len(v) == 2 else [0.0, 0.0]
                if dice:
                    out = {"type": "throw", "who": str(msg.get("who") or "")[:40], "dice": dice, "from": pair(msg.get("from"), 0, 1), "vel": pair(msg.get("vel"), -6, 6),
                           "seed": int(num(msg.get("seed"), 0, 2 ** 31))}
                    table.note({"type": "throw", "who": out["who"], "dice": dice, "screen": table.devices.get(ws, {}).get("seat")})
                    # held until its roll comes in and the table accepts it (Table.release_throw): a refused roll is shown nowhere (DND-efo)
                    table.held_throws = {**getattr(table, "held_throws", {}), token_key(out["who"]): (out, ws, time.time())}
                    if not DICE_GATE:          # an older test table: replayed at once, as before
                        await table.release_throw(out["who"])
            elif kind == "seen":
                # a screen says which faces it showed for somebody else's throw: kept in the log, to check that every screen sees the same dice
                ints = lambda v: [int(x) for x in v[:12] if isinstance(x, (int, float)) and not isinstance(x, bool)] if isinstance(v, list) else None
                table.note({"type": "seen", "who": str(msg.get("who") or "")[:40], "screen": table.devices.get(ws, {}).get("seat"), "sent": ints(msg.get("sent")),
                            "faces": ints(msg.get("faces")), **({"skipped": str(msg.get("skipped"))[:80]} if msg.get("skipped") else {})})
            elif kind == "voyage" and table.world.data and isinstance(msg.get("vers"), str):
                seat = table.devices.get(ws, {}).get("seat", [])
                speaker = str(msg.get("who") or "")
                asyncio.create_task(table.set_out(speaker if speaker in seat else seat[0] if seat else "Table", msg["vers"][:60], str(msg.get("text") or "").strip()))
            elif kind == "say" and str(msg.get("text", "")).strip():
                seat = table.devices.get(ws, {}).get("seat", [])              # a screen speaks as its own character, or as the table
                roll = msg.get("roll") if isinstance(msg.get("roll"), dict) else None      # a die thrown on that screen, shown on the others
                if roll:
                    roll = {k: (v if isinstance(v, (int, float)) else str(v)[:60]) for k, v in roll.items() if k in ("qui", "jet", "de", "resultat", "bonus", "total")}
                speaker = str(msg.get("who") or "")
                table.disengage_heard(speaker if speaker in seat else seat[0] if seat else "", str(msg["text"]))
                if table.stand_heard(speaker if speaker in seat else seat[0] if seat else "", str(msg["text"])):
                    asyncio.create_task(table.send({"type": "state", "state": table.state}, log=False))          # the screens drop « À terre » at once
                table.sneak_heard(speaker if speaker in seat else seat[0] if seat else "", str(msg["text"]))
                asyncio.create_task(table.play(str(msg["text"]).strip()[:2000], speaker if speaker in seat else seat[0] if seat else "Table", roll))
    except WebSocketDisconnect:
        pass
    finally:
        table.clients.discard(ws)
        table.devices.pop(ws, None)
        await table.presence()
        if table.gathering:
            await table.gather_news()


app.mount("/audio", StaticFiles(directory=ROOT / "audio"), name="audio")
app.mount("/static", StaticFiles(directory=WEB), name="static")


def lan_ip() -> str:
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("192.168.1.1", 80))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


def ensure_cert(ip: str) -> tuple[Path, Path]:
    """Self-signed certificate: browsers only give the microphone to HTTPS pages on the LAN."""
    from cryptography import x509
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import rsa
    from cryptography.x509.oid import NameOID

    cert_dir = RUNTIME / "tls"
    cert_dir.mkdir(parents=True, exist_ok=True)
    cert_path, key_path, ip_path = cert_dir / "cert.pem", cert_dir / "server.key", cert_dir / "ip.txt"
    if cert_path.exists() and key_path.exists() and ip_path.exists() and ip_path.read_text() == ip:
        return cert_path, key_path
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "DND table")])
    now = dt.datetime.now(dt.timezone.utc)
    cert = (x509.CertificateBuilder().subject_name(name).issuer_name(name).public_key(key.public_key())
            .serial_number(x509.random_serial_number()).not_valid_before(now - dt.timedelta(days=1))
            .not_valid_after(now + dt.timedelta(days=825))
            .add_extension(x509.SubjectAlternativeName([
                x509.DNSName("localhost"), x509.IPAddress(ipaddress.ip_address("127.0.0.1")),
                x509.IPAddress(ipaddress.ip_address(ip))]), critical=False)
            .sign(key, hashes.SHA256()))
    key_path.write_bytes(key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.TraditionalOpenSSL,
                                           serialization.NoEncryption()))
    cert_path.write_bytes(cert.public_bytes(serialization.Encoding.PEM))
    ip_path.write_text(ip)
    return cert_path, key_path


if __name__ == "__main__":
    if os.environ.get("DND_PROXY"):          # on a rented server (deploy/, docs/plan_cloud.html): Caddy holds the real certificate in front
        print(f"Table DND derrière le proxy : http://127.0.0.1:{PORT}/", flush=True)
        uvicorn.run(tables.prefixed(app, registry), host="127.0.0.1", port=PORT, proxy_headers=True, forwarded_allow_ips="127.0.0.1", log_level="warning")
        sys.exit(0)
    ip = lan_ip()
    cert, key = ensure_cert(ip)
    print(f"Table DND : https://{ip}:{PORT}/  (local : https://localhost:{PORT}/)", flush=True)
    uvicorn.run(tables.prefixed(app, registry), host="0.0.0.0", port=PORT, ssl_certfile=str(cert), ssl_keyfile=str(key), log_level="warning")
