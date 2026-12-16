"""The world map of a campaign: a painted region, its places, the roads between them, and journeys played by stages.

No grid here. The party is one piece that stands in a place or moves along a road, a day at a time; when something matters on the way
the GM switches to a tactical map as usual. The players only see what they know: the maps they carry are objects of the game, each
showing some places and roads (a map can be wrong), and what they have been to is added as they go.

Data: data/monde/<id>.json
  {"nom", "image", "aventures": [adventure ids this world serves],
   "lieux": {id: {"nom", "x", "y", "genre", "note"}},                 x, y: 0..1 on the picture
   "routes": [{"id", "de", "a", "jours", "genre": "route|sentier|mer", "trace": [[x, y], ...]}],
   "cartes": {id: {"nom", "aspect", "lieux": [...], "routes": [...], "faux": "what is wrong with it, for the GM", "note": "what the players read on it"}},
   "depart": {"lieu": id, "cartes": [ids]},
   "cadre": [x0, y0, x1, y1], "echelle": k,                            optional: the land as first painted, in a picture grown k times around it
   "regions": [{"id", "nom", "boite": [x0, y0, x1, y1], "aventures": [...]}]}    lands painted later in that margin (tools/world_region.py)
The margin around the "cadre" is the unknown lands: misty, barely sketched, with no place on it until a region is painted there for a new
campaign or one-shot. The screens show the "cadre", grown only to take in what the party knows beyond it.
The GM drives it with [MONDE] {json} lines (see prompt_section). What the party knows and where it is are kept in the campaign."""
from __future__ import annotations

import json
import unicodedata
from pathlib import Path


def _key(text) -> str:
    text = unicodedata.normalize("NFD", str(text or "")).encode("ascii", "ignore").decode().lower()
    return " ".join(text.replace("-", " ").replace("_", " ").replace("'", " ").split())


def _fresh(url: str) -> str:
    """The picture's address carries its date: a phone that kept the old map in its cache asks for the new one once it is changed
    (Alex, 14 Dec 2026, saw the map from before « La Grande Baie »: pictures are served without a cache rule, so a browser keeps them for days)."""
    path = Path(__file__).resolve().parent.parent / "web" / url.removeprefix("/static/")
    try:
        return f"{url}?v={int(path.stat().st_mtime)}" if url.startswith("/static/") else url
    except OSError:
        return url

class World:
    def __init__(self, root: Path):
        self.root = root
        self.data: dict | None = None
        self.id: str | None = None
        self.known: dict = {"lieux": [], "routes": [], "cartes": []}
        self.party: dict = {}                 # {"lieu": id} or {"route": id, "de": id, "a": id, "jour": n, "jours": n}
        self.shown = False                    # the GM has put the world map on every screen

    # ---- setup ---------------------------------------------------------------------------------------------------
    def open(self, adventure_id: str, saved: dict | None = None) -> bool:
        """The world this adventure is played in, if any, taken up where the campaign left it."""
        self.data, self.id, self.shown = None, None, False
        for path in sorted(self.root.glob("*.json")) if self.root.exists() else []:
            d = json.loads(path.read_text(encoding="utf-8"))
            if adventure_id in d.get("aventures", []):
                self.data, self.id = d, path.stem
                break
        if not self.data:
            return False
        self.known = {"lieux": [], "routes": [], "cartes": []}
        self.party = {}
        if saved and saved.get("monde") == self.id:
            self.known = {k: list(saved.get("connu", {}).get(k, [])) for k in ("lieux", "routes", "cartes")}
            self.party = dict(saved.get("groupe") or {})
            for card in self.data.get("depart", {}).get("cartes", []):          # a map added to the start later reaches the games already begun
                if card not in self.known["cartes"]:          # (Alex, 14 Dec 2026: the Carte du Val-Royal « à tout le monde »)
                    self.give(card)
        else:
            start = self.data.get("depart", {})
            self.party = {"lieu": start.get("lieu") or next(iter(self.data["lieux"]), None)}
            for card in start.get("cartes", []):
                self.give(card)
        if self.party.get("lieu"):
            self._learn([self.party["lieu"]], [])
        return True

    def saved(self) -> dict | None:
        return {"monde": self.id, "connu": self.known, "groupe": self.party} if self.data else None

    # ---- names -----------------------------------------------------------------------------------------------------
    def place(self, ref) -> str | None:
        wanted = _key(ref)
        for pid, p in self.data["lieux"].items():
            if wanted in (_key(pid), _key(p["nom"])):
                return pid
        for pid, p in self.data["lieux"].items():          # tolerant: the model may shorten a name
            if wanted and (wanted in _key(p["nom"]) or _key(p["nom"]) in wanted):
                return pid
        return None

    def road(self, a: str, b: str) -> dict | None:
        return next((r for r in self.data["routes"] if {r["de"], r["a"]} == {a, b}), None)

    def path(self, goal: str) -> list[str] | None:
        """The quickest way, in days, from where the party stands to a place, on the roads it knows: the places one after the other,
        here first. None if the party is on the road, or no known road leads there (Alex, 14 Dec 2026: « cliquer sur la carte pour voyager »)."""
        here = self.party.get("lieu")
        if not here or goal not in self.data["lieux"] or goal == here:
            return None
        best, prev, left = {here: 0.0}, {}, {here}
        roads = [r for r in self.data["routes"] if r["id"] in self.known["routes"]]
        while left:
            at = min(left, key=best.get)
            left.discard(at)
            if at == goal:
                way = [goal]
                while way[-1] != here:
                    way.append(prev[way[-1]])
                return way[::-1]
            for r in roads:
                if at in (r["de"], r["a"]):
                    to = r["a"] if r["de"] == at else r["de"]
                    if best[at] + r["jours"] < best.get(to, float("inf")):
                        best[to], prev[to] = best[at] + r["jours"], at
                        left.add(to)
        return None

    @staticmethod
    def _ends(pos: dict) -> dict[str, float]:
        """The places a position reaches at once, with the days it takes: itself for a place, both ends of the road for a group on its way."""
        if pos.get("lieu"):
            return {pos["lieu"]: 0.0}
        if pos.get("route") and pos.get("de") and pos.get("a"):
            done, total = float(pos.get("jour") or 0), float(pos.get("jours") or 0)
            return {pos["de"]: done, pos["a"]: max(0.0, total - done)}
        return {}

    def days_between(self, frm: dict, to: dict | None = None, roads: list[str] | None = None) -> float | None:
        """Days of the quickest way from one position (a character's) to another (the group's, by default), on these roads (the known
        ones by default). 0 for the same place; None when no known road links them (Alex, 15 Dec 2026: « Route faite, jours ajoutés »)."""
        if not self.data:
            return None
        to = self.party if to is None else to
        start, goal = self._ends(frm), self._ends(to)
        if not start or not goal:
            return None
        if frm.get("lieu") and frm.get("lieu") == to.get("lieu"):
            return 0.0
        known = set(self.known["routes"] if roads is None else roads)
        live = [r for r in self.data["routes"] if r["id"] in known]
        best, left = dict(start), set(start)
        while left:
            at = min(left, key=best.get)
            left.discard(at)
            for r in live:
                if at in (r["de"], r["a"]):
                    nxt = r["a"] if r["de"] == at else r["de"]
                    if best[at] + r["jours"] < best.get(nxt, float("inf")):
                        best[nxt] = best[at] + r["jours"]
                        left.add(nxt)
        got = [best[p] + extra for p, extra in goal.items() if p in best]
        return round(min(got), 2) if got else None

    def learn_all(self, known: dict | None) -> None:
        """What another character knew of the map joins what the group knows (the union, at a meeting)."""
        if not self.data or not isinstance(known, dict):
            return
        self._learn(known.get("lieux") or [], known.get("routes") or [])
        for c in known.get("cartes") or []:
            if c in self.data.get("cartes", {}) and c not in self.known["cartes"]:
                self.known["cartes"].append(c)

    def place_name(self, pos: dict | None) -> str:
        """Where a position is, in words: the place, or « en route vers … »."""
        if not self.data or not pos:
            return ""
        places = self.data["lieux"]
        if pos.get("lieu") in places:
            return places[pos["lieu"]]["nom"]
        if pos.get("a") in places:
            return f"en route vers {places[pos['a']]['nom']}"
        return ""

    def point_of(self, pos: dict | None) -> list[float] | None:
        """A position's point on the picture (the group's own: where())."""
        if not self.data or not pos:
            return None
        keep = self.party
        try:
            self.party = pos
            return self.where()
        finally:
            self.party = keep

    def _card(self, ref) -> str | None:
        wanted = _key(ref)
        return next((cid for cid, c in self.data.get("cartes", {}).items() if wanted in (_key(cid), _key(c["nom"]))), None)

    def _learn(self, places, roads) -> None:
        for p in places:
            if p in self.data["lieux"] and p not in self.known["lieux"]:
                self.known["lieux"].append(p)
        for r in roads:
            if any(x["id"] == r for x in self.data["routes"]) and r not in self.known["routes"]:
                self.known["routes"].append(r)

    def give(self, ref) -> str | None:
        """A map comes into the party's hands: what it shows is now known to them, true or not."""
        cid = self._card(ref)
        if not cid:
            return None
        if cid not in self.known["cartes"]:
            self.known["cartes"].append(cid)
        card = self.data["cartes"][cid]
        self._learn(card.get("lieux", []), card.get("routes", []))
        return cid

    # ---- the GM's moves -------------------------------------------------------------------------------------------
    def apply(self, patch: dict) -> list[str]:
        """One [MONDE] line. Returns notes for the GM (what could not be done)."""
        notes = []
        if "montre" in patch:
            self.shown = bool(patch["montre"])
        for ref in patch.get("cartes") or ([patch["carte"]] if patch.get("carte") else []):
            if not self.give(ref):
                notes.append(f"carte « {ref} » inconnue : vérifie son nom dans la liste des cartes.")
        reveal = patch.get("revele") or {}
        if isinstance(reveal, dict):
            self._learn([p for p in (self.place(x) for x in reveal.get("lieux", [])) if p],
                        [r["id"] for r in self.data["routes"] if _key(r["id"]) in {_key(x) for x in reveal.get("routes", [])}])
        if patch.get("lieu"):                                  # put down somewhere, no journey told
            pid = self.place(patch["lieu"])
            if pid:
                self.party = {"lieu": pid}
                self._learn([pid], [])
            else:
                notes.append(f"lieu « {patch['lieu']} » inconnu sur la carte du monde.")
        if patch.get("voyage"):                                # setting out along one road
            goal = self.place(patch["voyage"].get("vers") if isinstance(patch["voyage"], dict) else patch["voyage"])
            here = self.party.get("lieu") or self.party.get("de")
            road = self.road(here, goal) if goal and here else None
            if road:
                self.party = {"route": road["id"], "de": here, "a": goal, "jour": 0, "jours": road["jours"]}
                self._learn([], [road["id"]])
                self.shown = True
            else:
                near = [self.data["lieux"][r["a"] if r["de"] == here else r["de"]]["nom"] for r in self.data["routes"] if here in (r["de"], r["a"])]
                notes.append(f"aucune route directe d'ici vers « {patch['voyage']} ». D'ici on rejoint : {', '.join(near) or 'rien'}. Voyage d'un lieu voisin à l'autre.")
        if "jour" in patch and self.party.get("route"):        # a day of travel done
            try:
                self.party["jour"] = max(0, min(self.party["jours"], float(patch["jour"])))
            except (TypeError, ValueError):
                pass
            if self.party["jour"] >= self.party["jours"]:
                patch = {**patch, "arrive": True}
        if patch.get("arrive") and self.party.get("route"):
            self.party = {"lieu": self.party["a"]}
            self._learn([self.party["lieu"]], [])
        return notes

    # ---- views ---------------------------------------------------------------------------------------------------
    def where(self) -> list[float] | None:
        """The party's point on the picture."""
        places = self.data["lieux"]
        if self.party.get("lieu") in places:
            p = places[self.party["lieu"]]
            return [p["x"], p["y"]]
        road = next((r for r in self.data["routes"] if r["id"] == self.party.get("route")), None)
        if not road:
            return None
        line = [[places[road["de"]]["x"], places[road["de"]]["y"]], *road.get("trace", []), [places[road["a"]]["x"], places[road["a"]]["y"]]]
        if self.party.get("de") == road["a"]:
            line = line[::-1]
        spans = [((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** .5 for a, b in zip(line, line[1:])]
        left = sum(spans) * (self.party.get("jour", 0) / (self.party.get("jours") or 1))
        for (a, b), span in zip(zip(line, line[1:]), spans):
            if left <= span or (a, b) == (line[-2], line[-1]):
                k = min(1.0, left / span) if span else 0
                return [round(a[0] + (b[0] - a[0]) * k, 4), round(a[1] + (b[1] - a[1]) * k, 4)]
            left -= span
        return line[-1]

    def public(self) -> dict | None:
        """What the screens draw: only the places and roads the party knows."""
        if not self.data:
            return None
        places, cards = self.data["lieux"], self.data.get("cartes", {})
        return {"nom": self.data["nom"], "image": _fresh(self.data["image"]), "montre": self.shown,
                **({"cadre": self.data["cadre"], "echelle": self.data.get("echelle", 1)} if self.data.get("cadre") else {}),
                "lieux": [{"id": p, "nom": places[p]["nom"], "x": places[p]["x"], "y": places[p]["y"], "genre": places[p].get("genre", "lieu")} for p in self.known["lieux"]],
                "routes": [{"id": r["id"], "genre": r.get("genre", "route"), "jours": r["jours"], "de": r["de"], "a": r["a"],
                            "trace": [[places[r["de"]]["x"], places[r["de"]]["y"]], *r.get("trace", []), [places[r["a"]]["x"], places[r["a"]]["y"]]]}
                           for r in self.data["routes"] if r["id"] in self.known["routes"]],
                "cartes": [{"id": c, "nom": cards[c]["nom"], "aspect": cards[c].get("aspect", ""), "note": cards[c].get("note", ""),
                            "lieux": cards[c].get("lieux", []), "routes": cards[c].get("routes", [])} for c in self.known["cartes"] if c in cards],
                "groupe": {**self.party, "point": self.where(),
                           "nom": places[self.party["lieu"]]["nom"] if self.party.get("lieu") in places else
                           f"en route vers {places[self.party['a']]['nom']}" if self.party.get("a") in places else ""}}

    def note(self) -> str:
        """Where the party is, in a line for the GM."""
        if not self.data:
            return ""
        places = self.data["lieux"]
        if self.party.get("route"):
            return (f"(monde : le groupe voyage de {places[self.party['de']]['nom']} vers {places[self.party['a']]['nom']}, "
                    f"jour {self.party['jour']:g} sur {self.party['jours']:g}.)")
        if self.party.get("lieu") in places:
            return f"(monde : le groupe est à {places[self.party['lieu']]['nom']}.)"
        return ""

    def prompt_section(self) -> str:
        if not self.data:
            return ""
        places, roads, cards = self.data["lieux"], self.data["routes"], self.data.get("cartes", {})
        lines = [f"# LE MONDE : {self.data['nom']} (secret du MJ)", "",
                 "Les joueurs ont une carte du monde à l'écran. Ils n'y voient que les lieux et les routes qu'ils connaissent : ceux de leurs cartes "
                 "(des objets du jeu, qu'on trouve, achète ou vole) et ceux où ils sont passés. Toi, tu connais tout.", "", "Lieux :"]
        lines += [f"- {p['nom']} ({p.get('genre', 'lieu')})" + (f" : {p['note']}" if p.get("note") else "") for p in places.values()]
        if self.data.get("cadre"):
            lines += ["", "Au-delà des terres connues, tout autour de la carte : des terres inconnues (brumes, mer ouverte, reliefs à peine esquissés). "
                      "On peut en parler en rumeur ou en légende, mais aucun lieu ni aucune route n'y mène tant qu'une région n'y a pas été ajoutée : "
                      "si le groupe veut y aller, dis que la route se perd et ramène-le vers ce qui existe."]
            for reg in self.data.get("regions", []):
                lines.append(f"Région ajoutée : {reg['nom']}.")
        lines += ["", "Routes (jours à pied) :"]
        lines += [f"- {places[r['de']]['nom']} ↔ {places[r['a']]['nom']} : {r['jours']:g} jour{'s' if r['jours'] > 1 else ''}, {r.get('genre', 'route')}" + (f" ; {r['note']}" if r.get("note") else "") for r in roads]
        if cards:
            lines += ["", "Cartes que le groupe peut obtenir (nom exact à écrire) :"]
            lines += [f"- {c['nom']} : montre " + ", ".join([places[p]["nom"] for p in c.get("lieux", []) if p in places] or ["rien de nouveau"])
                      + (f". ATTENTION, elle ment : {c['faux']}" if c.get("faux") else "") for c in cards.values()]
        lines += ["", "Tu tiens la carte du monde avec des lignes `[MONDE]`, comme `[CARTE]` pour les lieux :",
                  '- `[MONDE] {"voyage": {"vers": "Nom du lieu"}}` : le groupe prend la route vers un lieu voisin (une seule route à la fois). La carte du monde s\'affiche chez tous.',
                  '- `[MONDE] {"jour": 1}` : une journée de marche est faite (le pion avance sur la route). Écris-la avant de raconter cette journée.',
                  '- `[MONDE] {"arrive": true}` : le groupe arrive ; enchaîne avec `[CARTE] {"lieu": ...}` pour le lieu.',
                  '- `[MONDE] {"quitte": "Nom"}` : un personnage dit à voix haute qu\'il part de son côté (le joueur a aussi un bouton pour ça) ; la table le fait sortir de la partie, il garde sa place et son jour dans le monde.',
                  '- `[MONDE] {"passe": 3}` : du temps passe sans voyage (trois jours en ville, une semaine de repos) ; le jour de chaque personnage avance d\'autant.',
                  '- `[MONDE] {"carte": "Nom de la carte"}` : le groupe obtient cette carte ; ce qu\'elle montre apparaît. `[MONDE] {"revele": {"lieux": ["Nom"]}}` : on leur indique un lieu sans carte.',
                  '- `[MONDE] {"montre": true}` ou `false` : affiche ou range la carte du monde sur tous les écrans.',
                  '- `[MONDE] {"contrat_fait": "Nom du contrat"}` : un contrat est mené à bien (ou une quête de ville close) ; la table l\'écrit sur la fiche de chaque personnage présent, '
                  'que le MJ de toute autre table lira (clé `contrats_faits` des fiches). Une fois par contrat, avec son nom tel qu\'il est écrit.', "",
                  "Un voyage se joue par journées, pas case par case. Pour chaque journée : une ou deux phrases de route (le temps, le paysage, l'humeur), "
                  "puis ce qui arrive ce jour-là s'il arrive quelque chose (rencontre, découverte, bivouac), puis demande ce que fait le groupe. "
                  "Quand il faut jouer une scène sur le terrain, passe sur une carte de lieu avec `[CARTE]` et range la carte du monde ; reviens-y ensuite. "
                  "Une journée sans rien se raconte en deux phrases : ne remplis pas la route de combats. "
                  "Au départ, la table coupe la musique et l'ambiance du lieu quitté : mets une ambiance de route qui va au pays traversé "
                  "(vent de montagne, forêt de jour ou de nuit…), et une musique seulement si elle colle au moment ; sinon, laisse le silence.", "",
                  self.note()]
        return "\n".join(lines)
