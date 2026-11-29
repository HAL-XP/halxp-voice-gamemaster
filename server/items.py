"""Magic items: kept out of the GM's head and handed over when one comes into play.

The GM gets the list of names by rarity; it asks for an item's text ("fiches": ["Bag of Holding"]) or simply hands the item to a
character ("butin"), and the text rides along with the next message from the table. Data: data/objets_magiques.json (tools/build_items.py).
"""
from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path

RARITY = {"Common": "courant", "Uncommon": "peu courant", "Rare": "rare", "Very Rare": "très rare", "Legendary": "légendaire",
          "Artifact": "artéfact", "Rarity Varies": "rareté variable"}
ORDER = list(RARITY)


def _key(text: str) -> str:
    text = unicodedata.normalize("NFD", str(text)).encode("ascii", "ignore").decode().lower()
    return " ".join(re.sub(r"[^a-z0-9+ ]", " ", text).split())


class Catalog:
    def __init__(self, *paths: Path):
        self.all: dict[str, dict] = {}
        for path in paths:                  # the first file is the reference
            if path.exists():
                for item in json.loads(path.read_text(encoding="utf-8")).get("objets", []):
                    self.all.setdefault(_key(item["nom"]), item)

    def find(self, name: str) -> dict | None:
        key = _key(name or "")
        if not key:
            return None
        if key in self.all:
            return self.all[key]
        bonus = re.match(r"^(?:\+\d )?(.*?)(?: \+\d)?$", key).group(1)          # "+1 Longsword", "Shield +2": the general entry
        if bonus != key or "+" in key:
            family = "shield" if "shield" in key else "armor" if re.search(r"armor|mail|plate|leather|hide", key) else \
                "ammunition" if re.search(r"arrow|bolt|bullet|ammunition", key) else "weapon"
            return self.all.get(_key(f"{family}, +1, +2, or +3"))
        for other in (key + "s", key.rstrip("s"), key.replace("potion ", "potions ")):          # "Potion of Healing" is filed under "Potions of Healing"
            if other in self.all:
                return self.all[other]
        hits = [v for k, v in self.all.items() if k.startswith(key) or key.startswith(k)]
        return hits[0] if len(hits) == 1 else None

    def prompt_section(self) -> str:
        if not self.all:
            return ""
        by: dict[str, list[str]] = {}
        for item in self.all.values():
            by.setdefault(item["rarete"][0] if item["rarete"] else "Rarity Varies", []).append(item["nom"])
        lines = ["# OBJETS MAGIQUES (secret du MJ)", "",
                 f"{len(self.all)} objets magiques ont leur texte complet, que tu n'as pas en tête. Voici leurs noms (en anglais, tels qu'il faut les écrire), par rareté. "
                 "Pour des personnages de niveau 1 à 4 : objets courants et peu courants, un objet rare au plus pour une grande occasion.", ""]
        for rarity in ORDER:
            if by.get(rarity):
                lines.append(f"- {RARITY[rarity].capitalize()} : " + ", ".join(sorted(by[rarity])))
        lines += ["",
                  'Pour lire le texte d\'un objet (ou la fiche d\'une créature du bestiaire) avant de t\'en servir, demande-le dans `[ETAT]` : `{"fiches": ["Bag of Holding"]}`. '
                  "Tu le reçois avec le message suivant de la table. Fais-le avant de décrire les effets d'un objet que tu ne connais pas par cœur.",
                  'Quand un personnage obtient un objet (trouvé, acheté, reçu, volé), magique ou non, inscris-le sur sa fiche avec `"butin"` dans `[ETAT]` : '
                  '`{"butin": {"Brannoc": [{"nom": "Potion de soins", "fiche": "Potion of Healing", "qte": 2, "detail": "Rend 2d4 + 2 points de vie, action bonus pour la boire."}]}}`. '
                  "`nom` : le nom français montré au joueur. `fiche` : le nom anglais exact de la liste, pour un objet magique seulement. `qte` : combien il en gagne ; "
                  "un nombre négatif quand il en utilise, en donne ou en perd (`-1` pour une potion bue), avec le même `nom`. "
                  "`detail` : une phrase en français, avec les chiffres utiles, de ce que le joueur sait de l'objet ; pour un objet non identifié, seulement ce qu'il en voit. Ce texte s'affiche sur la fiche, il n'est pas lu à voix haute : écris-y les dés et les nombres en chiffres (2d4 + 2). "
                  "Quand un objet est identifié plus tard, renvoie-le avec le `nom` déjà inscrit, `qte` 0, son vrai nom dans `renomme`, sa `fiche` et son nouveau `detail`. "
                  "L'objet apparaît aussitôt dans l'équipement du joueur et y reste d'une séance à l'autre. Un objet qui demande une harmonisation : dis-le, et rappelle la limite de trois objets harmonisés.", ""]
        return "\n".join(lines)

    @staticmethod
    def sheet(item: dict) -> str:
        return f"{item['nom']} ({item['titre']}) : {item['texte']}"

    @staticmethod
    def label(item: dict) -> str:
        """What the sheet shows next to an item nobody described: its kind, rarity and attunement, in French."""
        rare = ", ".join(RARITY[r] for r in item["rarete"]) or "rareté inconnue"
        return f"Objet magique, {rare}" + (", harmonisation requise" if item["harmonisation"] else "")
