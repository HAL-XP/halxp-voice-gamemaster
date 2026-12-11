"""The Pathfinder bestiary (data/pf2/creatures.json, tools/pf2_build.py): the same interface as server/monsters.py's Bestiary, so the
table hands the GM a creature's block when it places it ("fiche": its French or English name). Blocks in French, metres."""
from __future__ import annotations

import json
import unicodedata
from pathlib import Path


def _key(text: str) -> str:
    text = unicodedata.normalize("NFD", str(text)).encode("ascii", "ignore").decode().lower()
    return " ".join(text.replace("-", " ").replace("’", "'").split())


def _signed(n) -> str:
    return f"+{n}" if isinstance(n, (int, float)) and n >= 0 else str(n)


RIDERS_EN = {
    "Grab": "Grab (1 action, right after a successful Strike that has it): it attempts to Grab the target with what hit, without counting or "
            "taking the multiple attack penalty; or, on a creature it already holds, it extends the grabbed condition to the end of its next turn.",
    "Knockdown": "Knockdown (1 action, right after a successful Strike that has it): it attempts to Trip the target, without counting or taking "
                 "the multiple attack penalty.",
    "Push": "Push (1 action, right after a successful Strike that has it): it attempts to Shove the target, without counting or taking the multiple "
            "attack penalty; if a distance is given, the target is pushed that far on a success.",
}
# the spells some creatures cast that are not in the players' list (data/pf2/sorts.json): their effect in our words (Player Core)
SPELLS_OUT = {
    "Courageous Anthem": ("hymne de composition (1 action, 18 m autour) : elle et ses alliés gagnent +1 de statut aux jets d'attaque, aux dégâts et aux sauvegardes contre la peur pendant 1 round",
                          "composition (1 action, 60-foot emanation): it and its allies gain a +1 status bonus to attack rolls, damage rolls and saves against fear for 1 round"),
    "Triple Time": ("composition (1 action, 18 m autour) : elle et ses alliés gagnent +3 m de statut à toutes leurs Vitesses pendant 1 round",
                    "composition (1 action, 60-foot emanation): it and its allies gain a +10-foot status bonus to all Speeds for 1 round"),
    "Uplifting Overture": ("composition (1 action, 18 m) : compte comme s'être préparée à Aider un allié à un test de compétence ; en Aidant, elle lance Représentation, et un échec devient une réussite",
                           "composition (1 action, 60 feet): counts as having prepared to Aid an ally's skill check; when it Aids, it rolls Performance, and a failure becomes a success"),
    "Soothe": ("2 actions, 9 m : soigne 1d10+4 PV d'une créature consentante, qui gagne +2 de statut aux sauvegardes contre le mental pendant 1 minute",
               "2 actions, 30 feet: heals a willing creature 1d10+4 HP, and it gains a +2 status bonus to saves against mental effects for 1 minute"),
    "Suggestion": ("2 actions, 9 m, Volonté (neutralisation) : sur un échec, la cible suit une suggestion raisonnable pendant 1 minute (1 heure sur un échec critique) ; sur une réussite, rien",
                   "2 actions, 30 feet, Will (incapacitation): on a failure the target follows a reasonable suggestion for 1 minute (1 hour on a critical failure); on a success, nothing"),
    "One with Plants": ("2 actions : se change en plante ou se fond dans une plante assez grande, 10 minutes ; immobile, elle entend ce qui se passe dehors",
                        "2 actions: turns into a plant or melds into a large enough plant for 10 minutes; motionless, it hears what goes on outside"),
    "Nature's Pathway": ("1 minute : entre dans un arbre et ressort d'un arbre de la même espèce, à 8 km au plus", "1 minute: steps into a tree and out of another tree of the same kind up to 5 miles away"),
    "Read Omens": ("10 minutes : un conseil énigmatique sur un événement de la semaine à venir", "10 minutes: a cryptic piece of advice about an event within the coming week"),
}
LABELS = {
    "fr": {"creature": "créature", "ac": "CA", "hp": "PV", "fort": "Vigueur", "ref": "Réflexes", "will": "Volonté", "speed": "vitesse", "senses": "Sens", "languages": "Langues",
           "immunities": "Immunités", "resist": "Résistances", "weak": "Faiblesses", "melee": "Corps à corps", "ranged": "Distance", "action": "1 action", "damage": "dégâts",
           "spells": "Sorts", "dc": "DD", "out": "Sorts hors de la liste de la table", "map": "(Pénalité d'attaques multiples : -5 puis -10, -4 puis -8 avec agile. 3 actions par tour et 1 réaction.)",
           "sizes": {"TP": "très petite", "P": "petite", "M": "moyenne", "G": "grande", "TG": "très grande", "Gig": "gigantesque"}},
    "en": {"creature": "creature", "ac": "AC", "hp": "HP", "fort": "Fort", "ref": "Ref", "will": "Will", "speed": "Speed", "senses": "Senses", "languages": "Languages",
           "immunities": "Immunities", "resist": "Resistances", "weak": "Weaknesses", "melee": "Melee", "ranged": "Ranged", "action": "1 action", "damage": "damage",
           "spells": "Spells", "dc": "DC", "out": "Spells outside the table's list", "map": "(Multiple attack penalty: -5 then -10, -4 then -8 with agile. 3 actions a turn and 1 reaction.)",
           "sizes": {"TP": "tiny", "P": "small", "M": "medium", "G": "large", "TG": "huge", "Gig": "gargantuan"}},
}

RIDERS = {
    "Grab": "Saisir (1 action, juste après une Frappe réussie qui le porte) : elle tente de Saisir la cible avec ce qui a frappé, sans compter ni subir la "
            "pénalité d'attaques multiples ; ou, sur une créature qu'elle tient déjà, elle prolonge l'état agrippé jusqu'à la fin de son prochain tour.",
    "Knockdown": "Renversement (1 action, juste après une Frappe réussie qui le porte) : elle tente un Croc-en-jambe sur la cible, sans compter ni subir "
                 "la pénalité d'attaques multiples.",
    "Push": "Repousser (1 action, juste après une Frappe réussie qui le porte) : elle tente de Pousser la cible, sans compter ni subir la pénalité "
            "d'attaques multiples ; si une distance est indiquée, la cible est repoussée de cette distance sur une réussite.",
}


class Bestiary:
    def __init__(self, path: Path, lang: str = "fr"):
        self.all: dict[str, dict] = {}
        self.by_name: dict[str, dict] = {}
        if path.exists():
            rows = json.loads(path.read_text(encoding="utf-8"))
            if lang != "fr":          # an English table: the creatures' words in English (data/pf2/en)
                from .lang import dress, overlay
                words = overlay(path.stem, lang)
                rows = [{**dress(c, words.get(c.get("en"))), "_lang": lang} for c in rows]
            for c in rows:
                if c.get("nom"):
                    c = {**c, "nom_fr": c["nom"], "nom": c["nom"]}
                    self.all[_key(c["nom"])] = c
                    self.by_name[_key(c["en"])] = c

    def find(self, name: str) -> dict | None:
        k = _key(name or "")
        return self.all.get(k) or self.by_name.get(k)

    def prompt_section(self) -> str:
        if not self.all:
            return ""
        by: dict[int, list[str]] = {}
        for c in self.all.values():
            by.setdefault(int(c["niveau"]), []).append(c["nom"])
        lines = ["# BESTIAIRE PATHFINDER (secret du MJ)", "",
                 f"{len(self.all)} créatures ont une fiche complète, que tu n'as pas en tête. Leurs noms, par niveau de créature :", ""]
        for lv in sorted(by):
            lines.append(f"- niveau {lv} : " + ", ".join(sorted(by[lv])))
        lines += ["",
                  "Quand tu fais entrer une de ces créatures, ajoute son nom exact au pion : "
                  '`[CARTE] {"pions": [{"nom": "Gobelin un", "type": "gobelin", "fiche": "Guerrier gobelin", "zone": "porte"}]}`. '
                  "Tu reçois sa fiche avec le message suivant de la table, une fois par créature : joue-la telle quelle (CA, points de vie, "
                  "sauvegardes, Frappes, capacités) pour toute la partie. Tant que tu ne l'as pas reçue, ne la fais pas attaquer : décris son arrivée "
                  "et demande l'initiative.", ""]
        return "\n".join(lines)

    @staticmethod
    def sheet(c: dict) -> str:
        en = c.get("_lang") == "en"          # an English table: its words and feet
        L = LABELS["en" if en else "fr"]
        sizes = L["sizes"]
        kinds = {"sol": "land", "vol": "fly", "nage": "swim", "escalade": "climb", "creusement": "burrow"}
        speeds = ", ".join((f"{kinds.get(k, k)} {round(v / 1.5 * 5)} feet" if en else f"{k} {v:g} m") for k, v in (c.get("vitesses_m") or {}).items() if v is not None)
        head = (f"{c['nom']} ({L['creature']} {c['niveau']}, {', '.join(sizes.get(s, s) for s in c.get('taille') or [])}){'' if en else ' '}: {L['ac']} {c.get('ca')}, {L['hp']} {c.get('pv')}, "
                f"{L['fort']} {_signed(c.get('vigueur'))}, {L['ref']} {_signed(c.get('reflexes'))}, {L['will']} {_signed(c.get('volonte'))}, "
                f"Perception {_signed(c.get('perception'))}, {L['speed']} {speeds or '?'}")
        abbr = {"FOR": "STR", "SAG": "WIS"} if en else {}
        parts = [head, "  " + ", ".join(f"{abbr.get(k, k)} {_signed(v)}" for k, v in (c.get("carac") or {}).items() if v is not None)]
        if c.get("texte"):
            parts.append("  " + c["texte"])
        for label, key in ((L["senses"], "sens"), (L["languages"], "langues"), (L["immunities"], "immunites")):
            v = c.get(key)
            if v:
                parts.append(f"  {label}{'' if en else ' '}: {', '.join(v) if isinstance(v, list) else v}")
        for label, key in ((L["resist"], "resistances"), (L["weak"], "faiblesses")):
            if c.get(key):
                parts.append(f"  {label}{'' if en else ' '}: " + ", ".join(f"{k} {v}" for k, v in c[key].items()))
        for s in c.get("frappes") or []:
            kind = L["melee"] if s.get("type") == "corps a corps" else L["ranged"]
            traits = ", ".join(s.get("traits") or [])
            parts.append(f"  {kind} ({L['action']}){'' if en else ' '}: {s.get('nom') or s['en']} {_signed(s['bonus'])}" + (f" ({traits})" if traits else "")
                         + f", {L['damage']} {s.get('degats') or s.get('degats_en')}")
        for name, ab in (c.get("capacites") or {}).items():
            if isinstance(ab, dict):
                parts.append(f"  {ab.get('nom', name)}{'' if en else ' '}: {ab.get('texte', '')}")
        if c.get("dd_sorts"):
            parts.append(f"  {L['spells']}{'' if en else ' '}: {L['dc']} {c['dd_sorts'][0]}" + (", " + ", ".join((c.get("sorts") or {}).values()) if isinstance(c.get("sorts"), dict) else ""))
            out = [f"{(c.get('sorts') or {}).get(k, k)}{': ' if en else ' : '}{SPELLS_OUT[k][1 if en else 0]}" for k in (c.get("sorts_en") or []) if k in SPELLS_OUT]
            if out:
                parts.append(f"  {L['out']}{'' if en else ' '}: " + " ; ".join(out))
        said = " ".join(str(x.get("degats_en") or "") for x in c.get("frappes") or [])
        for word, rule in (RIDERS_EN if en else RIDERS).items():          # what « plus Saisir » after a Strike means (Rage of Elements pp. 232-233, the Remaster's monster abilities)
            if word in said:
                parts.append("  " + rule)
        parts.append("  " + L["map"])
        return "\n".join(parts)
