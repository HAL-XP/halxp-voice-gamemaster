"""Campaign memory: after each session the GM's archivist writes a journal entry; the next session starts from the journal.

One JSON file per campaign: {"id", "nom", "aventure", "en_cours": log path of a session not closed yet, "seances": [{"date", "memoire", "etat_fin"}]}.
A session that stopped without being closed (crash, power cut, reset) is summarised from its log the next time the campaign is opened.
"""
import datetime as dt
import json
import re
import unicodedata
from pathlib import Path

from .brain import ask

PROMPT = Path(__file__).resolve().parent.parent / "prompts" / "campaign_summary.md"
MAX_TRANSCRIPT = 120_000        # characters sent to the archivist; a long session keeps its beginning and its end


def slug(name: str) -> str:
    s = unicodedata.normalize("NFD", name).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:40] or "campagne"


def transcript(log: Path) -> str:
    """What was said during a session, from its log: one line per speaker turn."""
    lines = []
    try:
        rows = log.read_text(encoding="utf-8").splitlines()
    except OSError:
        return ""
    for raw in rows:
        try:
            m = json.loads(raw)
        except ValueError:
            continue
        if m.get("type") == "say":
            lines.append(f"{m.get('speaker', 'MJ')} : {m.get('text', '')}")
        elif m.get("type") == "player":
            lines.append(f"[{m.get('who') or 'Joueur'}] {m.get('text', '')}")
    text = "\n".join(lines)
    if len(text) > MAX_TRANSCRIPT:
        half = MAX_TRANSCRIPT // 2
        text = text[:half] + "\n(… milieu de séance coupé …)\n" + text[-half:]
    return text


def parse_memory(answer: str) -> dict | None:
    m = re.search(r"\{.*\}", answer or "", re.S)
    try:
        data = json.loads(m.group(0)) if m else None
    except ValueError:
        return None
    return data if isinstance(data, dict) and data.get("resume") else None


class Campaigns:
    def __init__(self, root: Path):
        self.root = root

    def _path(self, cid: str) -> Path:
        return self.root / f"{cid}.json"

    def load(self, cid: str) -> dict | None:
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,40}", cid or ""):
            return None
        try:
            return json.loads(self._path(cid).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None

    def save(self, c: dict) -> None:
        self.root.mkdir(parents=True, exist_ok=True)
        self._path(c["id"]).write_text(json.dumps(c, ensure_ascii=False, indent=1), encoding="utf-8")

    def create(self, name: str, adventure: str, systeme: str = "dnd5") -> dict:
        name = name.strip()[:60] or "Campagne"
        cid, n = slug(name), 2
        while self._path(cid).exists():
            cid, n = f"{slug(name)[:36]}-{n}", n + 1
        c = {"id": cid, "nom": name, "aventure": adventure, "systeme": systeme, "en_cours": None, "seances": []}
        self.save(c)
        return c

    def public(self) -> list:
        """For the start panel: every campaign with its journal, most recently played first."""
        out = []
        for p in self.root.glob("*.json") if self.root.exists() else []:
            c = self.load(p.stem)
            if c:
                out.append({"id": c["id"], "nom": c["nom"], "aventure": c.get("aventure", ""), "systeme": c.get("systeme") or "dnd5", "a_rattraper": bool(c.get("en_cours")),
                            "seances": [{"date": s["date"], "joueurs": (s.get("etat_fin") or {}).get("joueurs") or sorted((s.get("etat_fin") or {}).get("pv") or {}),
                                         **{k: s["memoire"].get(k) for k in ("titre", "resume", "fils_ouverts", "ou_on_en_est")}}
                                        for s in c["seances"]]})
        return sorted(out, key=lambda c: c["seances"][-1]["date"] if c["seances"] else "", reverse=True)

    def shelve(self, cid: str) -> bool:
        """A saved game is taken off the list. Nothing is destroyed: its file goes to the folder "corbeille" next to the others, with the
        time in its name, where it can be taken back by hand if this was a mistake."""
        if not self.load(cid):
            return False
        bin_ = self.root / "corbeille"
        bin_.mkdir(parents=True, exist_ok=True)
        self._path(cid).rename(bin_ / f"{cid}.{dt.datetime.now():%Y%m%d-%H%M%S}.json")
        return True

    def begin(self, c: dict, log: Path) -> None:
        c["en_cours"] = str(log)
        self.save(c)

    async def close(self, c: dict, end_state: dict | None = None, model: str = "sonnet") -> dict | None:
        """Summarise the session in progress into the journal. Returns the new entry, or None when nothing was played."""
        log = Path(c["en_cours"]) if c.get("en_cours") else None
        text = transcript(log) if log else ""
        entry = None
        if len(text) > 400:                                    # a session of a few words is not worth a journal entry
            memory = parse_memory(await ask(PROMPT.read_text(encoding="utf-8"), "Transcription de la séance :\n\n" + text, model))
            if memory is None:                                 # never lose a session: keep the end of it as it was said
                memory = {"titre": "Séance non résumée", "resume": "Le résumé automatique a échoué. Fin de la séance telle qu'elle a été dite : " + text[-2500:]}
            stamp = dt.datetime.fromtimestamp(log.stat().st_mtime) if log and log.exists() else dt.datetime.now()
            entry = {"date": stamp.strftime("%Y-%m-%d %H:%M"), "memoire": memory, "etat_fin": end_state or {}}
            c["seances"].append(entry)
        c["en_cours"] = None
        self.save(c)
        return entry

    def prompt_section(self, c: dict) -> str:
        if not c["seances"]:
            return (f"# CAMPAGNE « {c['nom']} »\n\nC'est la première séance de cette campagne : les joueurs reviendront, avec les mêmes personnages. "
                    "Laisse des fils ouverts et des personnages qu'on aura envie de retrouver.")
        parts = [f"# CAMPAGNE « {c['nom']} » : JOURNAL (secret du MJ)\n\nCette table a déjà joué {len(c['seances'])} séance(s). Ce journal fait foi : "
                 "ne contredis jamais ce qui s'y est passé, ne rejoue pas les scènes déjà jouées, garde aux PNJ leur attitude et leur mémoire. "
                 "Si l'aventure écrite plus haut est déjà terminée d'après le journal, poursuis avec une suite originale dans le même monde, "
                 "nourrie par les fils ouverts."]
        for n, s in enumerate(c["seances"], 1):
            m, last = s["memoire"], n == len(c["seances"])
            block = [f"## Séance {n}, {s['date'][:10]} : {m.get('titre', '')}", m.get("resume", "")]
            if last or n >= len(c["seances"]) - 2:              # the three latest sessions in full, older ones as a summary
                for label, key in (("PNJ", "pnj"), ("Lieux", "lieux"), ("Butin", "butin")):
                    items = m.get(key) or []
                    if items:
                        block.append(f"{label} : " + " ; ".join(
                            f"{i.get('nom', '')} ({i.get('role', '')}) : {i.get('attitude', '')}" if isinstance(i, dict) else str(i) for i in items))
                if isinstance(m.get("personnages"), dict) and m["personnages"]:
                    block.append("Personnages : " + " ; ".join(f"{k} : {v}" for k, v in m["personnages"].items()))
            if m.get("fils_ouverts"):
                block.append("Fils ouverts : " + " ; ".join(map(str, m["fils_ouverts"])))
            if last:
                block.append("Où on en est : " + str(m.get("ou_on_en_est", "")))
                end = s.get("etat_fin") or {}
                if end.get("pv"):
                    block.append("Points de vie en fin de séance : " + ", ".join(f"{k} {v.get('pv')}/{v.get('max')}" for k, v in end["pv"].items())
                                 + ". Décide avec les joueurs s'ils se sont reposés depuis.")
                if end.get("lieu"):
                    block.append(f"Dernier lieu affiché sur la carte : {end['lieu']}.")
                if end.get("morts"):
                    block.append("Morts laissés sur place (si tu reposes leur pion, mets `\"mort\": true` ; la table le fait sinon) : " + ", ".join(end["morts"]) + ".")
                if end.get("niveau"):
                    block.append(f"Niveau accordé au groupe à la dernière séance : {end['niveau']}. Les fiches jointes disent qui l'a déjà pris.")
            parts.append("\n".join(b for b in block if b))
        return "\n\n".join(parts)
