"""Table server: serves the page over HTTPS on the LAN, transcribes the mic, runs the GM brain, voices its lines.

Run: python -m server.app   (from the repo root)
"""
import asyncio
import datetime as dt
import contextlib
import hmac
import ipaddress
import os
import json
import random
import re
import shutil
import secrets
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
from . import models, worlds
from . import bastion, bastion_map, floorgrid, opportunity, names, accounts, backup, balance, content, engines, rules, shove, studio, tables, traps, treasure, tts
from .brain import Brain, ask as brain_ask
from .lights import Lights, RELAY
from .campaign import Campaigns
from .items import Catalog
from .monsters import Bestiary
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


def write_sheet(path: Path, sheet: dict) -> None:
    """Writes a character sheet; with accounts, the same sheet on its owner's other tables follows (Alex, 4 Dec 2026: a character
    belongs to its player's account and is the same on every table it was brought to). The last one written wins."""
    text = json.dumps(sheet, ensure_ascii=False, indent=1)
    path.write_text(text, encoding="utf-8")
    owner = sheet.get("compte")
    if not (accounts.ON and tables.MULTI and owner and sheet.get("id")):
        return
    for other in registry.home.glob(f"*/characters/{sheet['id']}.json"):
        if other.resolve() == path.resolve():
            continue
        try:
            if json.loads(other.read_text(encoding="utf-8")).get("compte") != owner:          # another player's character with the same id
                continue
        except (OSError, ValueError):
            continue
        other.write_text(text, encoding="utf-8")
        live = registry.live.get(other.parent.parent.name)
        if live and MAIN_LOOP:
            MAIN_LOOP.call_soon_threadsafe(lambda t=live: asyncio.ensure_future(t.send({"type": "characters"}, log=False)))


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
        # the room's lamps answer to the family table only: the server's own, or the table named by DND_LIGHTS_TABLE (online, the family plays at /t/<id>)
        self.lights = Lights(DATA / "lights.json" if tid == os.environ.get("DND_LIGHTS_TABLE", "") else DATA / "tables" / "aucune_lampe.json")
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
        return view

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
            try:
                await ws.send_json({**base, "taken": sorted(others)})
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
        sheets = [s for s in (json.loads(p.read_text(encoding="utf-8")) for p in sorted(self.char_dir.glob("*.json"))) if system_of(s) == rules]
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
            own = [s["nom"] for s in sheets if s.get("compte") == d["account"] and s.get("nom") and s["nom"] not in taken]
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
        sheets = [s for s in (json.loads(p.read_text(encoding="utf-8")) for p in sorted(self.char_dir.glob("*.json"))) if system_of(s) == rules]
        if self.cast is None:
            self.cast = {n for w, d in self.devices.items() if w in self.clients for n in d.get("seat", [])}
        if self.cast:
            return [s for s in sheets if s.get("nom") in self.cast]
        return sheets

    def system_prompt(self, adventure_id: str) -> str:
        base = content.gm_rules((ROOT / "prompts" / "gm_system.md").read_text(encoding="utf-8"), self.free)
        if self.pf2:          # Pathfinder: the D&D prompt with its own sections laid over (server/pf2/prompt.py)
            base = pf2_prompt.merge(base, (ROOT / "prompts" / "gm_system_pf2.md").read_text(encoding="utf-8"))
        parts = [base]
        own = models.prompt(self.config().get("model", "opus"))          # what this model tends to get wrong at a spoken table (prompts/models/)
        if own:
            parts.append(own)
        adv = adventure_path(adventure_id, self.lang)
        if adv.exists():
            parts.append("# AVENTURE (secret du MJ, ne jamais lire tel quel aux joueurs)\n\n" + adv.read_text(encoding="utf-8"))
        if self.campaign:
            parts.append(self.campaigns.prompt_section(self.campaign))
        srd = DATA / "srd" / "monsters.md"
        if srd.exists() and not self.pf2:
            parts.append(srd.read_text(encoding="utf-8"))
        if self.bestiary.all:
            parts.append(self.bestiary.prompt_section())
        if self.items.all and not self.pf2:
            parts.append(self.items.prompt_section())
        audio = json.loads((DATA / "audio_cues.json").read_text(encoding="utf-8"))
        parts.append("# REPÈRES AUDIO DISPONIBLES\n\n" + "\n".join(
            f"- {kind} : {', '.join(sorted(audio[kind]))}" for kind in ("ambience", "music", "sfx")))
        casting = tts.casting_section(self.lang, self.voice_choices())
        if casting:
            parts.append(casting)
        chars = self.party()
        parts.append(self.B.prompt_section(chars))
        if not self.pf2:          # the D&D treasure budget; Pathfinder's comes with its own (GM Core table 10-9)
            parts.append(treasure.prompt_section(chars))
        parts.append(self.board.prompt_section())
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
        if life.exists():                     # what each way of living means at the table (the players read the same cards on their sheet)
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
        engine, exact = self.engine_for(cfg)
        self.brain = Brain(self.system_prompt(adventure_id), model=cfg.get("model", "opus"), engine=engine if exact else cfg.get("engine"))
        self.brain.exact = exact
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
        self.state = {"started": True, "scene": "", "combat": None, "hp": {}, "adventure": adventure_id, "carte": None,
                      "campagne": {"id": self.campaign["id"], "nom": self.campaign["nom"], "seance": len(self.campaign["seances"]) + 1} if self.campaign else None,
                      "monde": self.world_view(), "jour": (self.campaign or {}).get("jour") or 0}
        if self.pf2:          # the rules the screens follow, and each character's first Hero Point of the session (Player Core p. 413)
            names = [s.get("nom") for s in self.party() if s.get("nom")]
            self.state.update(systeme="pf2", pf2={"pj": names, "heroisme": {n: 1 for n in names}})
        if self.campaign:
            self.campaigns.begin(self.campaign, self.log_file)
        await asyncio.to_thread(backup.snapshot, self.char_dir, "debut")          # the sheets and the campaigns as they are when the game starts
        self.board.reset(self.party())
        last = (self.campaign["seances"][-1].get("etat_fin") or {}) if self.campaign and self.campaign.get("seances") else {}
        self.board.dead = {token_key(n): n for n in last.get("morts") or []}
        await self.send({"type": "state", "state": self.state})
        await asyncio.gather(self.brain.start(), self.lights.snapshot(),
                             *([] if os.environ.get("DND_TTS") == "off" else [tts.warm_up()]))
        if self.campaign and self.campaign["seances"]:
            await self.play(f"(Début de la séance {len(self.campaign['seances']) + 1} de la campagne. Ouvre par un « Précédemment » de trois ou quatre phrases "
                            "tiré du journal, puis reprends exactement là où le groupe s'était arrêté : place la carte et les pions de ce lieu." + self.roll_call() + ")", who=None)
        else:
            await self.play("(Début de séance. Ouvre l'aventure : plante le décor de la première scène. Les personnages commencent reposés, comme après un repos long : "
                            "points de vie au maximum, tous les emplacements de sorts et toutes les capacités disponibles, quoi qu'il se soit passé dans une partie précédente.)", who=None)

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

    def settle(self, who: str | None, roll: dict | None) -> bool:
        """A table message came in: which of the rolls asked for it answers. A roll answers the request it names (else the oldest one
        asked of that character), plain words answer everything asked of the speaker. The name is compared loosely, and the roll's own
        "qui" counts too. Requests three messages old are dropped, and so is an initiative once the fight has a turn."""
        jets = self.state.get("jets") or []
        if not jets:
            return False
        names = {str(n).casefold().strip() for n in (who, (roll or {}).get("qui")) if n}
        mine = [a for a in jets if str(a.get("qui", "")).casefold().strip() in names]
        gone = mine
        if roll and len(mine) > 1:
            label = str(roll.get("jet", "")).casefold()
            gone = [next((a for a in mine if str(a.get("jet", "")).casefold() and str(a.get("jet", "")).casefold() in label), mine[0])]
        fight = self.state.get("combat") if isinstance(self.state.get("combat"), dict) else {}
        stale = [a for a in jets if self.turn_no - int(a.get("t") or 0) >= 3 or (fight.get("tour") and "initiative" in str(a.get("jet", "")).casefold())]
        keep = [a for a in jets if not any(a is g for g in gone) and not any(a is x for x in stale)]
        if len(keep) == len(jets):
            return False
        self.state["jets"] = keep
        return True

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
    def R(self):
        return pf2_rules if self.pf2 else rules

    @property
    def B(self):
        return pf2_balance if self.pf2 else balance

    def war_casters(self) -> set:
        """Characters with the War Caster feat: advantage on the saves that keep Concentration."""
        return {sh.get("nom") for sh in self.party() if re.search(r"mage de guerre|war caster", json.dumps(sh, ensure_ascii=False), re.I)}

    def roll_call(self) -> str:
        """Who is missing tonight and who is new, against the last session of the campaign: the GM must know, and play for those who are there."""
        last = (self.campaign["seances"][-1].get("etat_fin") or {}) if self.campaign and self.campaign["seances"] else {}
        every = {json.loads(p.read_text(encoding="utf-8")).get("nom") for p in self.char_dir.glob("*.json")}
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
                now = json.loads(path.read_text(encoding="utf-8"))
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
                latest = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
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
                sheet = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            if sheet.get("nom") in playing and bastion.has_bastion(self.bastions, sheet):
                out.append((path, sheet))
        return out

    async def pass_days(self, days: float, home: set | None = None, force_turn: bool = False) -> None:
        """Time goes on: every 7th day is a bastion turn for each character of the game who has a bastion."""
        if not self.bastions:
            return
        holder = self.campaign if self.campaign else self.state
        before = float(holder.get("jour") or 0)
        after = before + max(0.0, float(days))
        holder["jour"] = round(after, 2)
        self.state["jour"] = holder["jour"]
        turns = int(after // self.bastions.turn) - int(before // self.bastions.turn) + (1 if force_turn else 0)
        if self.campaign:
            self.campaigns.save(self.campaign)
        if turns <= 0:
            await self.send({"type": "state", "state": self.state}, log=False)
            return
        owners, rng = self._owners(), random.SystemRandom()
        for path, sheet in owners:
            present = (sheet.get("nom") in home) if home is not None else self.at_home(sheet)
            for _ in range(min(turns, 12)):          # months away: twelve turns at most are told, the rest is quiet
                self.notes_due += bastion.turn(self.bastions, sheet, int(after), present, rng)
                present = present and home is not None          # orders are for one turn: the next turns away keep the bastion going
            write_sheet(path, sheet)
        if owners:
            await self.send({"type": "characters"}, log=False)
        await self.send({"type": "state", "state": self.state}, log=False)          # the day shown on the sheets

    async def bastion_line(self, patch: dict) -> None:
        if not self.bastions:
            self.notes_due.append("(bastion : cette table joue avec les règles du SRD seul, sans bastions.)")
            return
        if patch.get("jours"):
            try:
                await self.pass_days(float(patch["jours"]))
            except (TypeError, ValueError):
                pass
        if patch.get("tour"):
            names_home = patch.get("presents")
            await self.pass_days(0, home=set(names_home) if isinstance(names_home, list) else {s.get("nom") for s in self.party()}, force_turn=True)
        if patch.get("qui"):
            rng, found = random.SystemRandom(), False
            for path in sorted(self.char_dir.glob("*.json")):
                try:
                    sheet = json.loads(path.read_text(encoding="utf-8"))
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
                sheet = json.loads(path.read_text(encoding="utf-8"))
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
                sheet = json.loads(path.read_text(encoding="utf-8"))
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
        sheet = next((json.loads(p.read_text(encoding="utf-8")) for p in sorted(self.char_dir.glob("*.json"))
                      if json.loads(p.read_text(encoding="utf-8")).get("nom") == name), None)
        if not sheet:
            return
        self.cast.add(name)
        await self.sheet_changed(sheet, None)

    async def leave(self, names: list[str]) -> None:
        """A player leaves the game while the others play on: the character goes out of the scene (its token off the map, out of the
        fight's order), its hit points and sheet are kept, and it may come back later by sitting down again."""
        if not self.state.get("started"):
            return
        if not self.cast:          # nobody was ticked at the start: everyone with a sheet was in the game
            self.cast = {s.get("nom") for s in self.party() if s.get("nom")}
        gone = [n for n in dict.fromkeys(names) if n in self.cast]
        if not gone:
            return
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
        campaign, end = self.campaign, {k: self.state.get(k) for k in ("pv", "etats", "emplacements", "argent", "lieu", "scene", "niveau", "moment")}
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
                sheet = json.loads(path.read_text(encoding="utf-8"))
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
                sheet = json.loads(path.read_text(encoding="utf-8"))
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
        async with self.busy:
            if self.brain:
                await self.brain.stop()
            if self.state.get("started"):
                await asyncio.to_thread(backup.snapshot, self.char_dir, "fin")          # and as the game leaves them
            self.brain = None
            self.campaign = None
            self.log_file = None
            self.state = {"started": False, "scene": "", "combat": None, "hp": {}, "carte": None}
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
            await self.send({"type": "error", "key": "server.roll_twice", "params": twice,
                             "text": f"{twice['who']} a déjà fait ce jet ({twice['jet']}, {twice['total']}) : on garde le premier, celui-ci ne compte pas."})
            return
        async with self.busy:
            self.turn_no += 1
            ruled = self.R.on_roll(self.state, who, roll) + self.R.on_cast(self.state, who or "", text, roll, self.concentration_spells())
            ruled += self.link_roll(who, roll) + self.trap_roll(who, roll) + self.sneak_roll(who, roll)
            for thing, far in self.board.far_things(who or "", text):          # words about a thing out of reach: the token goes there first
                self.rule_notes.append(f"{who} n'est pas à côté de « {thing} » (à {far:g} m). S'il agit dessus, fais-le d'abord y aller : "
                                       f"déplace son pion à côté avec [CARTE] avant de raconter le geste ; s'il n'y a pas de chemin à pied, dis-le.")
            self.rule_notes += ruled
            if ruled:
                self.sync_areas((self.state.get("combat") or {}).get("tour"))          # a spell cast or a concentration broken: its area too
            if self.settle(who, roll) or ruled:                # that player answered, or the request is too old: it goes away
                await self.send({"type": "state", "state": self.state}, log=False)
            combat = self.state.get("combat")
            if who and combat and str(combat.get("tour", "")).casefold() == who.casefold() and text.strip().casefold().startswith(("je termine mon tour", "i end my turn")):
                combat["fini"] = who            # ended, whatever the GM does with the turn marker next: the screens stop saying it is that character's turn
                await self.send({"type": "state", "state": self.state}, log=False)
            if who is not None:
                await self.send({"type": "player", "who": who, "text": text, **({"roll": roll} if roll else {})})
            await self.send({"type": "thinking", "on": True})
            message = f"[{who}] {text}" if who else text
            if self.world.data:
                message += "\n" + self.world.note()
            if self.foes:                                    # the GM's ledger of the enemies' hit points, handed back each turn
                message += "\n(points de vie des ennemis, pour toi seul : " + ", ".join(
                    f"{n} {h.get('pv')}/{h.get('max', '?')}" for n, h in self.foes.items()) + ")"
            if self.board.active:
                message += "\n" + self.board.note()
                weighed = self.balance_line()
                if weighed:
                    message += "\n" + weighed
            if self.rule_notes:                              # decided by the table's code: the GM tells it, he does not judge it again
                message += "\n(règles tenues par la table, à raconter telles quelles : " + " ".join(self.rule_notes) + ")"
                self.rule_notes = []
            if self.sheets_due or self.notes_due:            # the creatures placed and the texts asked for last turn, once
                message += "\n(fiches, pour toi seul :\n" + "\n".join([type(self.bestiary).sheet(m) for m in self.sheets_due] + self.notes_due) + ")"
                self.sheets_due, self.notes_due = [], []
            if getattr(self, "length_note", ""):          # the last reply ran long: told once, with this message
                message += "\n(" + self.length_note + ")"
                self.length_note = ""
            dice = gm_dice()
            self.note({"type": "gm_dice", "dice": dice})          # kept in the journal only: what really fell, to compare with what the GM wrote
            message += "\n" + dice
            pending: list[asyncio.Task] = []
            spoken: list[str] = []           # what the voice says this turn: measured afterwards
            place_was = self.board.place
            placed: list[dict] = []          # tokens the GM placed this turn, kept if the place changes afterwards
            async for ev in self.brain.turn(message):
                kind = ev["kind"]
                if kind == "say":
                    spoken.append(ev["text"])
                    self.seq += 1
                    seq = self.seq
                    await self.send({"type": "say", "seq": seq, "speaker": ev["speaker"], "text": tts.strip_tags(ev["text"])})          # the voice acts the [tags], the screen does not show them
                    pending.append(asyncio.create_task(self._voice(seq, ev["speaker"], ev["text"], "combat" if self.state.get("combat") else None)))
                elif kind in ("ambience", "music", "sfx", "light"):
                    if kind in ("ambience", "music"):           # remembered, so a screen that reloads gets the scene's sound back
                        self.state["sons"] = {**(self.state.get("sons") or {}), kind: ev["id"]}
                    self.seq += 1
                    await self.send({"type": "cue", "seq": self.seq, "cue": kind, "id": ev["id"]})
                    # lights follow the GM's voice: the screen that plays the sound asks for them when its speech
                    # reaches the cue. With no such screen, change them right away.
                    if kind == "light" and not any(d.get("sound") for ws, d in self.devices.items() if ws in self.clients):
                        asyncio.create_task(self.lights.apply(ev["id"]))
                elif kind == "dice":
                    self.seq += 1
                    await self.send({"type": "dice", "seq": self.seq, "roll": ev["roll"]})
                elif kind == "ask":
                    ask = {k: str(v)[:80] for k, v in ev["ask"].items() if k in ("qui", "jet", "de", "avantage") and v}
                    ask["t"] = self.turn_no             # several rolls may be asked of one character at once (weapon damage, then the die of a curse)
                    if self.R.asked_by_table(self.state, ask):          # the table already asks it, with its DC: not twice
                        continue
                    same = lambda a: a.get("qui") == ask.get("qui") and a.get("jet") == ask.get("jet")
                    key = (token_key(ask.get("qui") or ""), self.roll_name(ask.get("jet")))
                    if key in self.answered and self.turn_no > self.answered[key]["t"]:          # asked again after the GM heard the answer: a new roll
                        del self.answered[key]
                    self.state["jets"] = ([a for a in self.state.get("jets") or [] if not same(a)] + [ask])[-8:]
                    self.seq += 1            # numbered like speech: the screens show it when the voice gets there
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
                        if beast and beast["nom"] not in self.sheets_given:
                            self.sheets_given.add(beast["nom"])
                            self.sheets_due.append(beast)
                    self.board.apply(ev["patch"])
                    self.trap_sprung()          # a trap set off by the GM: the table resolves it, and the GM narrates the outcome right after
                    self.state["carte"] = self.board.public()
                    self.seq += 1
                    await self.send({"type": "state", "state": self.state, **({} if first else {"seq": self.seq})})
                elif kind == "world" and self.world.data:
                    was = dict(self.world.party)
                    self.notes_due += ["(monde : " + n + ")" for n in self.world.apply(ev["patch"])]
                    self.world_facts(ev["patch"])          # a fact for every table of this world, a contract done
                    walked = self.travel_days(was, self.world.party)          # days of travel: the bastions' time goes on
                    if walked:
                        await self.pass_days(walked)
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
                    before = {"pv": dict(self.state.get("pv") or {}), "combat": dict(was) if isinstance(was, dict) else None}
                    self.state.update(ev["patch"])
                    self.rule_notes += self.R.on_state(self.state, before, self.turn_no, self.war_casters(), self.lang)          # concentration saves, death saves
                    if isinstance(rest, dict):
                        for kind in ("long", "court"):
                            if isinstance(rest.get(kind), list):
                                self.rule_notes += self.R.rest(self.state, kind, rest[kind], self.board.pcs)
                    self.sync_areas((before["combat"] or {}).get("tour"))          # lasting areas: ended with their spell, drifting clouds
                    if "combat" in ev["patch"] and not self.state.get("combat"):          # the fight is over: the ledger is closed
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
            await self.send({"type": "thinking", "on": False})
            self.length_note = self.too_long(spoken, self.board.place != place_was)
            if pending:
                await asyncio.gather(*pending, return_exceptions=True)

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


famille = Table()                    # the server's own table: its addresses, its files and its settings are what they always were
registry = tables.Registry(Path(os.environ["DND_TABLES_DIR"]) if os.environ.get("DND_TABLES_DIR") else DATA / "tables", lambda tid, chosen, folder: Table(tid, chosen, folder))
table = tables.Current(famille)      # in a request: the table the request is about (/t/<id>/...), else the family table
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
    await famille.lights.restore()
    if os.environ.get("DND_LIGHTS_TABLE") and tables.MULTI and os.environ["DND_LIGHTS_TABLE"] in registry.live:
        await registry.live[os.environ["DND_LIGHTS_TABLE"]].lights.restore()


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
ACCOUNT_WIDE = ("/api/tables", "/api/mes-personnages", "/api/systems", "/api/atelier")          # asked of the server by a signed-in account, about all its tables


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
            sheet = json.loads(f.read_text(encoding="utf-8"))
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


@app.get("/api/me")
async def me(request: Request):
    """Who is signed in on this browser. A server without accounts says so."""
    account = getattr(request.state, "account", None) if accounts.ON else None
    return {"comptes": accounts.ON, "google": accounts.ON and people.configured(),
            "compte": {k: account[k] for k in ("nom", "email", "role", "packs")} if account else None,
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
    if not table.free and name in ("options", "subclass_levels", "class_levels", "class_features", "feat_abilities", "spells") and not reads_books(request):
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
    systeme = "pf2" if wanted == "pf2" else None
    rules = "srd" if systeme else names.RULES.get(wanted, wanted)
    if rules not in ("srd", "books"):
        raise HTTPException(400, "règles inconnues")
    plays_books = any((registry.settings(t) or {}).get("rules") == "books" for t in people.tables_of(account))          # a player of a table with the books
    if rules == "books" and not names.has_books(account["packs"]) and not plays_books:
        raise HTTPException(403, "ces règles ne sont pas ouvertes à votre compte")
    if systeme and not os.environ.get("DND_PF2"):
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
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(table.char_dir.glob("*.json"))]


@app.put("/api/characters/{char_id}")
async def save_character(char_id: str, sheet: dict, request: Request):
    if not ID_RE.match(char_id):
        raise HTTPException(400, "identifiant invalide")
    table.char_dir.mkdir(parents=True, exist_ok=True)
    sheet["id"] = char_id
    path = table.char_dir / f"{char_id}.json"
    try:
        before = json.loads(path.read_text(encoding="utf-8"))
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
                sheet = json.loads(f.read_text(encoding="utf-8"))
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
                sheet = json.loads(f.read_text(encoding="utf-8"))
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
            other = json.loads(f.read_text(encoding="utf-8"))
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
    sheet = json.loads(path.read_text(encoding="utf-8"))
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
            c = json.loads(path.read_text(encoding="utf-8"))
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


@app.get("/api/systems")
async def systems():
    """The rules a screen may choose: Pathfinder is playable only on a table started with DND_PF2=1 (the trial and test tables) until
    it is ready for the family (docs/plan_pathfinder.md)."""
    on = bool(os.environ.get("DND_PF2")) and pf2_rules is not None
    listed = [{**s, "jouable": True} if s["id"] == "pf2" and on else s for s in SYSTEMS]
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
    skills = list(SKILL_NAMES)
    prompt = ("Tu aides un joueur de D&D (règles 2024) à créer un historique sur mesure, selon la méthode du SRD : trois caractéristiques "
              "en rapport avec le passé du personnage (FOR ou DEX pour un passé physique, CON pour l'endurance, INT ou SAG pour l'esprit, CHA pour "
              "le contact), un don d'origine, deux compétences, un outil. Réponds uniquement par un objet JSON : "
              '{"nom": "nom court de l\'historique", "resume": "une phrase à la deuxième personne", "caracteristiques": ["XXX","XXX","XXX"], '
              '"don": "...", "competences": ["...","..."], "outil": "..."}. '
              f"Caractéristiques : FOR DEX CON INT SAG CHA. Dons possibles : {', '.join(feats)}. Compétences possibles : {', '.join(skills)}. "
              f"Outils possibles : {', '.join(tools)}. N'utilise que ces noms, exactement.")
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
            "outil": next((x for x in tools if x == out.get("outil")), None)}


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


@app.post("/api/stt")
async def stt(audio: UploadFile):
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
    return {"text": text}


@app.get("/tts/{name}")
async def tts_file(name: str):
    if not re.fullmatch(r"[0-9a-f]{20}\.mp3", name):
        raise HTTPException(404)
    path = tts.CACHE / name
    if not path.exists():
        raise HTTPException(404)
    return FileResponse(path, media_type="audio/mpeg")


def lamp_table():
    """The table the room's lamps answer to: the one DND_LIGHTS_TABLE names, else the server's own."""
    tid = os.environ.get("DND_LIGHTS_TABLE", "")
    return (registry.get(tid) if tid and tables.MULTI else None) or famille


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
    home = lamp_table()
    asyncio.create_task(home.lights.relay_joined(bool(home.state.get("started"))))
    await home.send({"type": "lamp", "on": not home.lights.paused, "available": True}, log=False)
    try:
        while True:
            RELAY.answer(await ws.receive_json())
    except Exception:
        pass
    finally:
        RELAY.detach(ws)
        if not RELAY.connected:
            await home.send({"type": "lamp", "on": not home.lights.paused, "available": False}, log=False)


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
                table.devices[ws] = {"sound": bool(msg.get("sound")), "seat": seat, "id": screen, "role": role, "account": (account or {}).get("id")}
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
                    for other in [c for c in table.clients if c is not ws]:
                        try:
                            await other.send_json(out)
                        except Exception:
                            pass
            elif kind == "seen":
                # a screen says which faces it showed for somebody else's throw: kept in the log, to check that every screen sees the same dice
                ints = lambda v: [int(x) for x in v[:12] if isinstance(x, (int, float)) and not isinstance(x, bool)] if isinstance(v, list) else None
                table.note({"type": "seen", "who": str(msg.get("who") or "")[:40], "screen": table.devices.get(ws, {}).get("seat"), "sent": ints(msg.get("sent")),
                            "faces": ints(msg.get("faces")), **({"skipped": str(msg.get("skipped"))[:80]} if msg.get("skipped") else {})})
            elif kind == "say" and str(msg.get("text", "")).strip():
                seat = table.devices.get(ws, {}).get("seat", [])              # a screen speaks as its own character, or as the table
                roll = msg.get("roll") if isinstance(msg.get("roll"), dict) else None      # a die thrown on that screen, shown on the others
                if roll:
                    roll = {k: (v if isinstance(v, (int, float)) else str(v)[:60]) for k, v in roll.items() if k in ("qui", "jet", "de", "resultat", "bonus", "total")}
                speaker = str(msg.get("who") or "")
                table.disengage_heard(speaker if speaker in seat else seat[0] if seat else "", str(msg["text"]))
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
