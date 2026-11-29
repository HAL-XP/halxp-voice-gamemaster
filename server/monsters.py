"""The bestiary: stat blocks kept out of the GM's head and handed over when a creature steps in.

The GM gets the list of names with their challenge rating; it names the creature when it places its token ("fiche": "Dire Wolf"),
and the full block rides along with the next message from the table. Data: data/monstres.json (tools/build_monsters.py).
"""
from __future__ import annotations

import json
import unicodedata
from pathlib import Path


def _key(text: str) -> str:
    text = unicodedata.normalize("NFD", str(text)).encode("ascii", "ignore").decode().lower()
    return " ".join(text.replace("-", " ").replace("’", "'").split())


def _cr(value: str) -> float:
    try:
        return eval(value, {"__builtins__": {}}) if "/" in value else float(value)      # "1/4" or "3"; values come from our own data file
    except Exception:
        return 99.0


class Bestiary:
    def __init__(self, *paths: Path):
        self.all: dict[str, dict] = {}
        for path in paths:                  # the first file is the reference: a later one never replaces its creatures
            if path.exists():
                for m in json.loads(path.read_text(encoding="utf-8")).get("monstres", []):
                    self.all.setdefault(_key(m["nom"]), m)

    def find(self, name: str) -> dict | None:
        return self.all.get(_key(name or ""))

    def prompt_section(self) -> str:
        if not self.all:
            return ""
        by: dict[str, list[str]] = {}
        for m in self.all.values():
            by.setdefault(m["cr"], []).append(m["nom"])
        lines = ["# BESTIAIRE (secret du MJ)", "",
                 f"{len(self.all)} créatures ont une fiche complète, que tu n'as pas en tête. Voici leurs noms (en anglais, tels qu'il faut les écrire), "
                 "classés par indice de dangerosité (FP). Pour 4 personnages de niveau 1 à 3, reste entre FP 0 et FP 2, plusieurs petites créatures valant mieux qu'une grosse.", ""]
        for cr in sorted(by, key=_cr):
            lines.append(f"- FP {cr} : " + ", ".join(sorted(by[cr])))
        lines += ["",
                  "Quand tu fais entrer une de ces créatures, ajoute son nom anglais exact au pion : "
                  '`[CARTE] {"pions": [{"nom": "Loup un", "type": "loup sanguinaire", "fiche": "Dire Wolf", "zone": "quai"}]}`. '
                  "Tu reçois sa fiche avec le message suivant de la table, une seule fois par créature : sers-t'en alors telle quelle (classe d'armure, points de vie, attaques, dégâts), "
                  "et garde-la pour toute la partie. Tant que tu ne l'as pas reçue, ne fais pas attaquer la créature : décris son arrivée et demande l'initiative. "
                  "Les fiches sont en anglais et en pieds : 5 ft. = 1,5 m. Raconte toujours en français, avec le nom français de la créature. "
                  "Une créature de l'aventure qui a déjà ses chiffres plus haut garde ceux de l'aventure.", ""]
        return "\n".join(lines)

    @staticmethod
    def sheet(m: dict) -> str:
        c = m["carac"]
        parts = [f"{m['nom']} ({m['genre']}) : AC {m['ca']}, HP {m['pv']}, Speed {m['vitesse']}, Initiative {m.get('initiative') or '+0'}, CR {m['cr']} (PB {m.get('pb', '')})",
                 "  " + ", ".join(f"{k} {v['score']} ({v['mod']}, save {v['save']})" for k, v in c.items())]
        for label, key in (("Skills", "skills"), ("Vulnerabilities", "vulnerabilities"), ("Resistances", "resistances"), ("Immunities", "immunities"),
                           ("Gear", "gear"), ("Senses", "senses"), ("Languages", "languages")):
            if m.get(key):
                parts.append(f"  {label}: {m[key]}")
        for label, key in (("Traits", "traits"), ("Actions", "actions"), ("Bonus Actions", "bonus_actions"), ("Reactions", "reactions"), ("Legendary Actions", "legendary_actions")):
            if m.get(key):
                parts.append(f"  {label}: " + " ".join(f"{n}. {t}" for n, t in m[key]))
        return "\n".join(parts)
