"""Shove (2024 rules), kept by the table itself: an Unarmed Strike that takes one attack of the Attack action. The target, within
reach and no more than one size larger than the pusher, makes a Strength or Dexterity saving throw (its choice: the table takes the
better of the two) against DC 8 + the pusher's Strength modifier + its proficiency bonus. On a failure the pusher chooses: the target
is pushed 1.5 m (5 feet) straight away, or it is knocked Prone.

The board (server/tactical.py Board.shove) moves the token: stopped by a wall or by somebody standing there, over the edge into the
void (a fall), onto a trap (it goes off) or into an open pit (a fall). This module rolls the save, applies the result, and writes the
lines the GM is told: it narrates, it does not decide. The table rolls the falls of the GM's creatures too, and takes the damage off
the GM's ledger of their hit points when it has them.
"""
from __future__ import annotations

import random
import re

from . import traps
from .rules import fold, _conds, _set_conds
from .tactical import _key as board_key

SIZES = ["tiny", "small", "medium", "large", "huge", "gargantuan"]
SIZE_FR = {"tiny": "Très petite", "small": "Petite", "medium": "Moyenne", "large": "Grande", "huge": "Très grande", "gargantuan": "Gigantesque"}
SMALL_SPECIES = ("halfelin", "gnome", "halfling")
CHOICES = ("pousser", "terre")
PRONE = "À terre"
AUTO_FAIL = ("paralyse", "etourdi", "inconscient", "petrifie", "paralyzed", "stunned", "unconscious", "petrified")          # fail Strength and Dexterity saves
CARAC = {"FOR": ("Force", "Strength"), "DEX": ("Dextérité", "Dexterity")}


def dc(sheet: dict) -> int:
    """8 + the pusher's Strength modifier + its proficiency bonus."""
    mods = sheet.get("modificateurs") or {}
    try:
        return 8 + int(mods.get("FOR") or 0) + int(sheet.get("maitrise") or 2)
    except (TypeError, ValueError):
        return 10


def sheet_size(sheet: dict) -> int:
    """A character's size: Small for a halfling or a gnome (or a sheet that says so), Medium otherwise."""
    said = fold(sheet.get("categorie_taille") or sheet.get("size") or "")
    if said in ("p", "petite", "petit", "small", "s"):
        return 1
    return 1 if any(w in fold(sheet.get("espece") or "") for w in SMALL_SPECIES) else 2


def beast_size(beast: dict | None) -> int:
    """A creature's size, the first one its stat block names ("Medium or Small Humanoid" -> Medium); Medium when unknown."""
    words = fold((beast or {}).get("genre") or "").split()
    return next((SIZES.index(w) for w in words if w in SIZES), 2)


def sheet_saves(sheet: dict) -> dict:
    """A character's Strength and Dexterity saves: modifier, plus the proficiency bonus when it is proficient."""
    mods, prof, pb = sheet.get("modificateurs") or {}, set(sheet.get("sauvegardes") or []), int(sheet.get("maitrise") or 2)
    out = {}
    for k in ("FOR", "DEX"):
        try:
            out[k] = int(mods.get(k) or 0) + (pb if k in prof else 0)
        except (TypeError, ValueError):
            out[k] = 0
    return out


def beast_saves(beast: dict | None) -> dict | None:
    """A stat block's Strength and Dexterity saves ("save": "+4"); None without a stat block."""
    if not beast:
        return None
    carac = beast.get("carac") or {}
    out = {}
    for ours, theirs in (("FOR", "STR"), ("DEX", "DEX")):
        m = re.search(r"[-+−]?\d+", str((carac.get(theirs) or {}).get("save") or (carac.get(theirs) or {}).get("mod") or "0"))
        out[ours] = int(m.group(0).replace("−", "-")) if m else 0
    return out


def roll_save(saves: dict, conds: list[str], rng=random) -> dict:
    """The target's save: it picks the better of Strength and Dexterity. Paralyzed, Stunned, Unconscious or Petrified: it fails."""
    k = "FOR" if saves.get("FOR", 0) >= saves.get("DEX", 0) else "DEX"
    auto = any(fold(c) in AUTO_FAIL for c in conds)
    d20 = rng.randint(1, 20)
    return {"carac": k, "d20": d20, "bonus": saves.get(k, 0), "total": d20 + saves.get(k, 0), "auto": auto}


def hurt_foe(foes: dict, name: str, amount: int) -> str:
    """Take damage off the GM's ledger of a creature's hit points, when it keeps one for it."""
    key = next((k for k in foes if fold(k) == fold(name)), None)
    if key is None or not isinstance(foes[key].get("pv"), (int, float)):
        return ""
    foes[key]["pv"] = max(0, int(foes[key]["pv"]) - amount)
    return f" ; il lui reste {foes[key]['pv']}/{foes[key].get('max', '?')} points de vie"


def _prone(state: dict, name: str) -> None:
    if not any(fold(c) == fold(PRONE) for c in _conds(state, name)):
        _set_conds(state, name, _conds(state, name) + [PRONE])


def _fall(state: dict, foes: dict, name: str, metres: float, pc: bool, rng=random) -> str:
    """A fall: 1d6 Bludgeoning per 3 m, Prone if it hurts. A character's through server/traps.py fall(); a creature's rolled here too."""
    if pc:
        return traps.fall(state, name, metres, True, rng)
    dice = min(20, int(metres // 3 + 1e-9))
    if dice <= 0:
        return f"{name} tombe de {metres:g} m : moins de 3 m, aucun dégât."
    n, _ = traps.roll(f"{dice}d6", rng)
    _prone(state, name)
    return f"CHUTE : {name} (ta créature) tombe de {metres:g} m : {dice}d6 = {n} dégâts contondants, lancés par la table, à terre" + hurt_foe(foes, name, n) + "."


def resolve(board, state: dict, pusher: dict, target: str, choice: str, beast_of, foes: dict, lang: str = "fr", turn_no: int = 0, rng=random) -> dict:
    """A player's shove, end to end. pusher: its sheet; target: a token's name; choice: "pousser" or "terre"; beast_of(name): the
    stat block of a creature of the map, or None. Returns {"ok": False, "reason": key} when the shove cannot be made, else
    {"ok": True, "roll": the save as the screens show a roll, "failed": bool, "how": what the push did, "lines": for the GM}."""
    if choice not in CHOICES:
        return {"ok": False, "reason": "choice"}
    name = pusher.get("nom") or ""
    place = board.where(name)
    if not place or board.where(target) != place:
        return {"ok": False, "reason": "reach"}
    with board._at(place):
        me, it = board.tokens.get(board_key(name)), board.tokens.get(board_key(target))
        if not me or not it or me is it or it.get("mort") or (it.get("cache") and not it["pj"]):
            return {"ok": False, "reason": "target"}
        if max(abs(me["x"] - it["x"]), abs(me["y"] - it["y"])) != 1:
            return {"ok": False, "reason": "reach"}
        target_pc = it["pj"]
        target = it["nom"]
    sheet = next((s for s in board.pcs if fold(s.get("nom")) == fold(target)), None) if target_pc else None
    beast = None if target_pc else beast_of(target)
    size, mine = (sheet_size(sheet or {}) if target_pc else beast_size(beast)), sheet_size(pusher)
    if size > mine + 1:
        return {"ok": False, "reason": "too_big", "size": SIZES[size]}
    saves = sheet_saves(sheet) if sheet else beast_saves(beast)
    unknown = saves is None
    s = roll_save(saves or {"FOR": 0, "DEX": 0}, _conds(state, target), rng)
    dd = dc(pusher)
    failed = s["auto"] or s["total"] < dd
    fr_carac, en_carac = CARAC[s["carac"]]
    label = (f"{en_carac} saving throw (DC {dd}) against {name}'s Shove" if lang == "en" else f"Sauvegarde de {fr_carac} (DD {dd}) contre la bousculade de {name}")
    roll = {"qui": target, "jet": label, "de": "d20", "resultat": s["d20"], "bonus": s["bonus"], "total": s["total"]}
    head = (f"BOUSCULADE : {name} bouscule {target} (attaque à mains nues, une attaque de son action Attaquer) ; la table a lancé la sauvegarde de "
            f"{fr_carac} de {target} : {s['d20']}{s['bonus']:+d} = {s['total']} contre DD {dd}" + (" (sans fiche : bonus 0)" if unknown else ""))
    if not failed:
        return {"ok": True, "roll": roll, "failed": False, "how": "resisted", "lines": [head + f", réussie : {target} tient bon, rien ne bouge."]}
    head += " (ratée d'office : " + ", ".join(c for c in _conds(state, target) if fold(c) in AUTO_FAIL) + ")" if s["auto"] else ", ratée"
    if choice == "terre":
        _prone(state, target)
        return {"ok": True, "roll": roll, "failed": True, "how": "prone", "lines": [head + f" : {name} choisit de le jeter à terre, {target} est À terre."]}
    res = board.shove(name, target)
    how = res.get("how")
    lines = [head + f" : {name} choisit de le pousser de 1,5 m. " + res.get("line", "")]
    if how == "void":
        lines.append(_fall(state, foes, target, res.get("fall", 0), target_pc, rng))
    events, board.sprung = board.sprung, []
    level = traps.party_level(board.pcs)
    for ev in events:
        ev["roule"] = True                     # the table rolls for the GM's creature as well: it was the players' doing
        lines += traps.spring(state, ev, level, lang, turn_no, rng)
        for who, n in (ev.get("degats") or {}).items():
            if n > 0:
                _prone(state, who)             # a fall into a pit: Prone, like any fall that hurts
            if who not in (ev.get("pj") or []):
                left = hurt_foe(foes, who, n)
                if left:
                    lines.append(f"{who}{left}.")
    falls, board.falls = board.falls, []
    lines += [line for who, metres, pc in falls if (line := traps.fall(state, who, metres, pc, rng))]
    return {"ok": True, "roll": roll, "failed": True, "how": how, "lines": [x for x in lines if x]}
