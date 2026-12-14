"""The two Dormants of the Terres (DND-y6m, Alex 11 Dec 2026, step 3 of the open world): Ardéon's fire in the east and the Sleeper
of the Breakers' sea in the west, two old powers that stir with what the party does, from one adventure and one campaign to the next.

The content is data/meta_terres.json: for each power, what feeds it and what calms it, and four stages (asleep 0, stirring 3, signs 6,
waking 9, out of 10), each with its rumours, road encounters, contract twists and changed places for the GM to weave in. How awake each
power is belongs to the world instance the table plays in (server/worlds.py; Les Terres is shared by every table): its monde_meta.json, with the omens seen.

The GM moves it with an [EVEIL] line: {"feu": 1, "raison": "why"}, {"mer": -1, ...}, and {"presage": "what the party saw"} to write an
omen in the party's list (the world map's side shows it). The players never see the numbers."""
from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

KEEP_OMENS, SHOWN_OMENS, KEEP_LOG = 30, 8, 40


class Meta:
    def __init__(self, content: Path, state: Path):
        self.content_path, self.path = content, state
        try:
            self.c = json.loads(content.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            self.c = None                    # a copy without it (the public one): no Dormants
        self.s: dict = {}

    # ---- which games ---------------------------------------------------------------------------------------------
    def applies(self, adventure_id: str | None) -> bool:
        if not self.c or not adventure_id:
            return False
        if any(bad in adventure_id for bad in self.c.get("sauf", [])):
            return False
        return any(adventure_id == a or (a.endswith("-") and adventure_id.startswith(a)) for a in self.c.get("aventures", []))

    # ---- the table's state ----------------------------------------------------------------------------------------
    def load(self) -> dict:
        try:
            got = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            got = {}
        start = (self.c or {}).get("depart", {})
        self.s = {**{p: start.get(p, 0) for p in (self.c or {}).get("puissances", {})}, "presages": [], "journal": [], **(got if isinstance(got, dict) else {})}
        return self.s

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.s, ensure_ascii=False, indent=1), encoding="utf-8")

    def stage(self, power: str) -> dict:
        level = self.s.get(power, 0)
        return [p for p in self.c["puissances"][power]["paliers"] if p["seuil"] <= level][-1]

    # ---- the GM's moves -------------------------------------------------------------------------------------------
    def apply(self, patch: dict, day=None) -> list[str]:
        """One [EVEIL] line. Returns notes for the GM: a stage crossed, or what could not be done."""
        self.load()          # read again: other tables of the same world may have moved it (server/worlds.py)
        notes, top = [], self.c.get("max", 10)
        for power, info in self.c["puissances"].items():
            if power not in patch:
                continue
            try:
                delta = max(-3, min(3, int(round(float(patch[power])))))          # one deed moves a power by three at most
            except (TypeError, ValueError):
                notes.append(f"éveil : « {power} » attend un nombre, comme 1 ou -1.")
                continue
            before = self.stage(power)
            self.s[power] = max(0, min(top, self.s.get(power, 0) + delta))
            after = self.stage(power)
            self.s["journal"] = (self.s.get("journal", []) + [{"date": dt.date.today().isoformat(), "jour": day, "puissance": power, "delta": delta,
                                                                "niveau": self.s[power], "raison": str(patch.get("raison", ""))[:200]}])[-KEEP_LOG:]
            if after["seuil"] != before["seuil"]:
                notes.append(f"éveil : {info['nom']} passe de « {before['nom']} » à « {after['nom']} ». {after['mj']} Fais-le sentir dès que l'occasion vient, "
                             "par un signe, sans l'expliquer.")
        for key in patch:
            if key not in self.c["puissances"] and key not in ("raison", "presage", "puissance"):
                notes.append(f"éveil : « {key} » inconnu ; les puissances sont {', '.join(self.c['puissances'])}.")
        omen = str(patch.get("presage") or "").strip()
        if omen:
            self.s["presages"] = (self.s.get("presages", []) + [{"texte": omen[:240], "jour": day,
                                                                  **({"puissance": patch["puissance"]} if patch.get("puissance") in self.c["puissances"] else {})}])[-KEEP_OMENS:]
        self.save()
        return notes

    # ---- views ----------------------------------------------------------------------------------------------------
    def public(self) -> list[dict]:
        """The omens the party has seen, last ones last: words only, never the numbers."""
        return [{"texte": o["texte"], **({"jour": o["jour"]} if o.get("jour") is not None else {})} for o in self.s.get("presages", [])[-SHOWN_OMENS:]]

    def prompt_section(self) -> str:
        if not self.c:
            return ""
        if not self.s:
            self.load()
        top = self.c.get("max", 10)
        lines = [f"# {self.c['nom'].upper()} : LA TRAME DE FOND DU MONDE (secret du MJ)", "", self.c["secret"], "",
                 "Ce fil passe sous toutes les aventures des Terres, d'une campagne à l'autre. Il ne remplace jamais l'aventure du soir : "
                 "il lui donne de la profondeur. Où en est chaque puissance (les joueurs ne voient jamais ces nombres) :"]
        for power, info in self.c["puissances"].items():
            st = self.stage(power)
            lines += ["", f"## {info['nom']} ({info['titre']}) : éveil {self.s.get(power, 0)} sur {top}, « {st['nom']} »", st["mj"]]
            for label, key in (("Rumeurs possibles", "rumeurs"), ("Sur les routes", "routes"), ("Contrats qui tournent", "contrats")):
                if st.get(key):
                    lines.append(f"{label} : " + " / ".join(st[key]))
            if st.get("lieux"):
                lines.append(f"Ce qui a changé : {st['lieux']}")
            lines.append("La nourrit : " + " ; ".join(info["nourrit"]) + ".")
            lines.append("L'apaise : " + " ; ".join(info["apaise"]) + ".")
        hi = {p: self.s.get(p, 0) for p in self.c["puissances"]}
        if all(v >= 6 for v in hi.values()) and self.c.get("ensemble"):
            lines += ["", self.c["ensemble"][0]["mj"]]
        if len(hi) == 2 and abs(list(hi.values())[0] - list(hi.values())[1]) >= 4 and len(self.c.get("ensemble", [])) > 1:
            lines += ["", self.c["ensemble"][1]["mj"]]
        lines += ["", "Comment t'en servir :",
                  "- Au plus un signe par séance tant qu'une puissance « frémit », un ou deux quand elle donne des « signes ». Un signe se montre, il ne s'explique pas : "
                  "un détail étrange dans une rumeur, une rencontre sur la route, un contrat qui tourne autrement. Rien du tout quand elle dort.",
                  "- Ne nomme pas Ardéon ni la Dormeuse aux joueurs tant qu'ils ne l'ont pas appris en jeu (ils les connaissent s'ils ont joué leurs campagnes).",
                  "- Quand le groupe fait quelque chose qui nourrit ou apaise une puissance, écris une ligne : "
                  '`[EVEIL] {"feu": 1, "raison": "ils ont vendu la braise volée"}` ou `[EVEIL] {"mer": -1, "raison": "ils ont rallumé le phare"}`. '
                  "1 pour un acte, 2 pour un grand (la fin d'un chapitre), 3 pour un tournant de campagne (le Fanal-Roi éteint, la braise délivrée).",
                  '- Quand le groupe voit un signe, écris-le pour leur liste de présages : `[EVEIL] {"presage": "La mer a rendu une cloche qui sonne seule", "puissance": "mer"}` '
                  "(une phrase, ce qu'ils ont vu, pas ce que ça veut dire).",
                  "- À 9, la puissance est presque réveillée : ce n'est plus un signe, c'est l'aventure. Dis-le à la table en fin de séance pour qu'on la prépare."]
        return "\n".join(lines)
