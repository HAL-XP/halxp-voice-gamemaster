"""Which rules content a table may show.

The family table plays the full 2024 rules from its own books. A table started with DND_CONTENT=srd shows only what the
System Reference Document 5.2.1 holds (Wizards of the Coast LLC, CC-BY-4.0): the content a public version could carry.
Every list below was checked against the text of the SRD itself (data/srd/srd_5.2.1.txt), on 2026-11-17.
"""
import json
import os
from pathlib import Path

FREE = True          # the public copy holds the free rules only (SRD 5.2.1)

ATTRIBUTION = ("This work includes material from the System Reference Document 5.2.1 (“SRD 5.2.1”) by Wizards of the Coast LLC, "
               "available at https://www.dndbeyond.com/srd. The SRD 5.2.1 is licensed under the Creative Commons Attribution 4.0 "
               "International License, available at https://creativecommons.org/licenses/by/4.0/legalcode.")

# Feats of the SRD 5.2.1 (pages "Feat Descriptions"), under the names this table uses.
FREE_FEATS = {
    "Vigilant", "Initié à la magie", "Sauvagerie martiale", "Doué",                                   # Alert, Magic Initiate, Savage Attacker, Skilled
    "Amélioration de caractéristique", "Lutteur",                                                      # Ability Score Improvement, Grappler
    "Archerie", "Défense", "Combat aux armes à deux mains", "Combat à deux armes",                     # Archery, Defense, Great Weapon Fighting, Two-Weapon Fighting
}
# Class options the SRD does not hold at all: the Battle Master and its maneuvers are not in it.
CLOSED_GROUPS = ("Manœuvre",)


def _free(entry: dict) -> bool:
    return bool(entry.get("srd")) and not entry.get("livre")


def options(data: dict) -> dict:
    out = dict(data)
    out["classes"] = [dict(c, sous_classes=[s for s in c.get("sous_classes", []) if _free(s)]) for c in data["classes"] if not c.get("livre")]
    out["especes"] = [e for e in data["especes"] if _free(e)]
    out["historiques"] = [h for h in data["historiques"] if _free(h)]
    out["dons"] = [dict(g, noms=[n for n in g["noms"] if n in FREE_FEATS]) for g in data["dons"]]
    out["options_classe"] = [g for g in data["options_classe"] if not g["groupe"].startswith(CLOSED_GROUPS)]
    return out


def _classes(data: dict, closed: set[str]) -> dict:
    kept = data["classes"]
    kept = {k: v for k, v in kept.items() if k not in closed} if isinstance(kept, dict) else [c for c in kept if c.get("nom") not in closed]
    return dict(data, classes=kept)


def filtered(name: str, web: Path, free: bool | None = None) -> dict | None:
    """The content of web/<name>.json as a free table may see it; None when the file needs no sorting.
    `free` is the table's own setting; None means the server's (DND_CONTENT)."""
    if not (FREE if free is None else free) or name not in ("options", "subclass_levels", "class_levels", "class_features", "class_mechanics", "feat_abilities", "spells"):
        return None
    data = json.loads((web / f"{name}.json").read_text(encoding="utf-8"))
    if name == "options":
        return options(data)
    if name == "subclass_levels":
        return dict(data, sous_classes={k: v for k, v in data["sous_classes"].items() if _free(v)})
    if name in ("class_levels", "class_features"):
        whole = json.loads((web / "options.json").read_text(encoding="utf-8"))
        return _classes(data, {c["nom"] for c in whole["classes"] if c.get("livre")})
    if name == "class_mechanics":          # what features do to the numbers (web/levels.js): the free classes, and the subclasses the SRD holds
        whole = json.loads((web / "options.json").read_text(encoding="utf-8"))
        subs = json.loads((web / "subclass_levels.json").read_text(encoding="utf-8"))["sous_classes"]
        return dict(_classes(data, {c["nom"] for c in whole["classes"] if c.get("livre")}),
                    sous_classes={k: v for k, v in data["sous_classes"].items() if k in subs and _free(subs[k])})
    if name == "feat_abilities":
        return dict(data, dons={k: v for k, v in data["dons"].items() if k in FREE_FEATS})
    return dict(data, sorts=spells(data["sorts"], True))


def spells(found: list[dict], free: bool | None = None) -> list[dict]:
    """Spells checked against the SRD only; the ones the table took from its books carry 'a_verifier'."""
    return [s for s in found if not s.get("a_verifier")] if (FREE if free is None else free) else found


def books(*paths: Path, free: bool | None = None) -> tuple[Path, ...]:
    """Data files in the order they are read: the first holds the SRD, the others come from the table's books."""
    return paths[:1] if (FREE if free is None else free) else paths


BOOKS_LINE = "Les joueurs peuvent utiliser toute option de leurs livres 2024 (classes, sous-classes, espèces, historiques, dons, sorts, objets)."
FREE_LINE = ("Cette table joue avec les règles libres (SRD 5.2.1) : seules existent les options, les sorts, les objets et les créatures des fiches et des listes "
             "qui te sont fournies. Si un joueur demande une option qui n'y est pas, dis-lui simplement qu'elle n'est pas disponible à cette table.")


def gm_rules(prompt: str, free: bool | None = None) -> str:
    """The GM's instructions: a free table is told that only the content it is given exists."""
    if not (FREE if free is None else free):
        return prompt
    if BOOKS_LINE not in prompt:
        raise RuntimeError("prompts/gm_system.md no longer holds the line about the players' books: update server/content.py")
    return prompt.replace(BOOKS_LINE, FREE_LINE)
