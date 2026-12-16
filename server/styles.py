"""Fighting Style feats on a sheet (DND-pu6, Alex 14 Dec 2026: numegonov's Archery not counted on his musket).

Read in the 2024 rules: SRD 5.2.1 « Fighting Style Feats » (Archery, Defense, Great Weapon Fighting, Two-Weapon Fighting) and the
Player's Handbook 2024 p. 208-209 for the others. A style is written on the sheet the way the character creation writes it (the editor's
addFeat): a line « Archerie (style de combat) » in "capacites", which the sheet turns into a card of "capacites_liste".

What this module keeps true on every sheet the server reads or writes:
- a style named only in "capacites_liste" (a card added by hand) gets its line in "capacites", so the next save from the form keeps it;
- Archery's +2 to attack rolls with Ranged weapons is in the stored bonus of those weapons' attack lines. Only a bonus that is exactly
  the plain one (ability modifier + proficiency bonus + the weapon's own +N) is raised: a bonus already raised by hand (numegonov's
  musket at +7) or set to anything else is left alone, so the +2 is never counted twice.
The other styles act at the moment of the roll, on the screen (web/app.js rollDamage) or in the armour class (Defense, armorHint/wornAC).
"""
import re

from . import rules

STYLES = ("Archerie", "Combat à deux armes", "Combat à mains nues", "Combat aux armes à deux mains", "Combat aux armes de lancer",
          "Combat en aveugle", "Défense", "Duel", "Interception", "Protection")
_BY_KEY = {rules.fold(s): s for s in STYLES}


def _named(line: str) -> str | None:
    """The style a line of « capacites » holds: « Archerie (style de combat) : ... », « Archerie », « Style de combat : Archerie »."""
    k = rules.fold(line).strip()
    m = re.match(r"style de combat\s*:\s*(.+)$", k)
    if m:
        k = m.group(1).strip()
    for key, name in _BY_KEY.items():
        if k == key or k.startswith(key + " (") or k.startswith(key + " :"):
            return name
    return None


def of(sheet: dict) -> list[str]:
    """The Fighting Styles the sheet has, by their names in this table's lists."""
    out = []
    for line in str(sheet.get("capacites") or "").splitlines():
        if "choix dit pour le niveau" in rules.fold(line):          # a style the player wants at a later level: not his yet
            continue
        name = _named(line)
        if name and name not in out:
            out.append(name)
    for card in sheet.get("capacites_liste") or []:
        if isinstance(card, dict):
            name = _BY_KEY.get(rules.fold(str(card.get("nom") or "")).strip())
            if name and name not in out:
                out.append(name)
    return out


def _num(text) -> int | None:
    try:
        return int(str(text).replace(" ", "").replace("+", ""))
    except (TypeError, ValueError):
        return None


def plain_bonus(sheet: dict, attack: dict, weapon: dict) -> int | None:
    """The attack bonus the rules give without any style: the weapon's ability modifier, the proficiency bonus, its own +N."""
    mods = sheet.get("modificateurs") or {}
    try:
        f, d, prof = int(mods.get("FOR") or 0), int(mods.get("DEX") or 0), int(sheet.get("maitrise") or 2)
    except (TypeError, ValueError):
        return None
    carac = weapon.get("carac")
    ability = d if carac == "DEX" else max(f, d) if carac == "finesse" else f
    magic = re.search(r"\s([+-]\d+)\s*$", str(attack.get("nom") or ""))
    return ability + prof + (int(magic.group(1)) if magic else 0)


def ranged(weapon: dict | None) -> bool:
    return bool(weapon) and "distance" in rules.fold(weapon.get("cat"))


def settle(sheet: dict, weapon_of) -> bool:
    """Puts the sheet's styles where the rest of the table reads them (see the module's text). True when something changed."""
    if not isinstance(sheet, dict) or sheet.get("systeme") not in (None, "", "dnd5"):
        return False
    styles, changed = of(sheet), False
    if not styles:
        return False
    lines = str(sheet.get("capacites") or "").splitlines()
    written = {_named(l) for l in lines if "choix dit pour le niveau" not in rules.fold(l)}
    for name in styles:
        if name not in written:
            lines.append(f"{name} (style de combat)")
            changed = True
    if changed:
        sheet["capacites"] = "\n".join(lines)
    if "Archerie" in styles:
        for a in sheet.get("attaques") or []:
            if not isinstance(a, dict):
                continue
            w = weapon_of(a.get("nom"))
            if not ranged(w):
                continue
            want, have = plain_bonus(sheet, a, w), _num(a.get("bonus"))
            if want is not None and have == want:
                a["bonus"] = f"{want + 2:+d}"
                changed = True
    return changed
