"""Opportunity attacks played by the table (DND-0kx, Alex 3 Dec 2026: "il faut que les ennemis puissent réagir si on quitte leur
proximité"). In a fight, a character who walks out of a creature's reach gives it an opportunity attack (2024 rules, "Opportunity
Attacks"): it uses its Reaction to make one melee attack against the character, right before the character leaves its reach. Not if
the character took the Disengage action this turn, nor if the creature has no Reaction left, cannot act (Incapacitated and the
conditions that include it), or is dead. The table rolls it from the creature's stat block (its best melee attack), takes the damage
off the character's hit points and tells the GM; a character dropped to 0 stops where it was struck. A creature with no stat block the
table can read is left to the GM, as before (server/tactical.py _watch)."""
import random
import re

from . import traps
from .rules import fold

ATTACK = re.compile(r"Melee(?: or Ranged)? Attack Roll:\s*([+-]\d+),\s*reach (\d+) ft\..*?Hit:\s*\d+\s*\(([^)]+)\)\s*([A-Za-z]+) damage(?:\s*plus\s*\d+\s*\(([^)]+)\)\s*([A-Za-z]+) damage)?")
CANNOT_ACT = {"incapable", "incapacite", "incapacitated", "paralyse", "paralysed", "paralyzed", "etourdi", "stunned", "inconscient", "unconscious",
              "petrifie", "petrified", "mort", "dead"}
FOE_WORSE = {"a terre", "prone", "aveugle", "blinded", "empoisonne", "poisoned", "entrave", "restrained"}           # its roll has Disadvantage
TARGET_EASIER = {"a terre", "prone", "aveugle", "blinded", "entrave", "restrained", "paralyse", "paralyzed", "etourdi", "stunned", "inconscient", "unconscious"}
DAMAGE_FR = {"bludgeoning": "contondants", "piercing": "perforants", "slashing": "tranchants", "fire": "de feu", "cold": "de froid", "poison": "de poison",
             "acid": "d'acide", "lightning": "de foudre", "necrotic": "nécrotiques", "radiant": "radiants", "force": "de force", "psychic": "psychiques",
             "thunder": "de tonnerre"}


def dice_total(expr: str, rng=random) -> int:
    """ "2d6+5", "1d8 - 1", "3d4": the total."""
    total = 0
    for sign, n, d, flat in re.findall(r"([+-]?)\s*(?:(\d*)d(\d+)|(\d+))", expr.replace(" ", "")):
        k = -1 if sign == "-" else 1
        total += k * (sum(rng.randint(1, int(d)) for _ in range(int(n or 1))) if d else int(flat))
    return max(0, total)


def melee(beast: dict | None) -> dict | None:
    """The creature's best melee attack: {"nom", "bonus", "reach" (squares), "dice", "kind", "dice2", "kind2"}, or None."""
    best = None
    for act in (beast or {}).get("actions") or []:
        name, text = (act[0], act[1]) if isinstance(act, (list, tuple)) and len(act) > 1 else ("", str(act))
        m = ATTACK.search(text or "")
        if not m:
            continue
        a = {"nom": name or "attaque", "bonus": int(m.group(1)), "reach": max(1, int(m.group(2)) // 5), "dice": m.group(3).replace(" ", ""),
             "kind": m.group(4).lower(), "dice2": (m.group(5) or "").replace(" ", ""), "kind2": (m.group(6) or "").lower()}
        if not best or a["bonus"] > best["bonus"]:
            best = a
    return best


def _conds(state: dict, name: str) -> set:
    return {fold(c) for c in ((state.get("etats") or {}).get(name) or [])}


def leaves(path: list, foe: dict, reach: int) -> int | None:
    """The index of the last square of the walk still in the creature's reach, right before a square out of it; None if the walk
    never leaves its reach."""
    near = [max(abs(x - foe["x"]), abs(y - foe["y"])) <= reach for x, y in path]
    for i in range(len(near) - 1):
        if near[i] and not near[i + 1]:
            return i
    return None


def strikes(path: list, mover: dict, foes: list[dict], beast_of, state: dict, reacted: set, disengaged: bool) -> list[dict]:
    """Who strikes and where, in the order the walk meets them: [{"foe": token, "attack": melee(...), "at": index in path}]. Creatures
    without a readable attack come back with "attack": None (the GM plays them)."""
    if disengaged or not path or len(path) < 2:
        return []
    out = []
    for foe in foes:
        if foe.get("pj") == mover.get("pj") or foe.get("mort") or foe.get("neutre") or foe.get("cache") or fold(foe["nom"]) in reacted:
            continue
        if _conds(state, foe["nom"]) & CANNOT_ACT:
            continue
        attack = melee(beast_of(foe["nom"]))
        at = leaves(path, foe, attack["reach"] if attack else 1)
        if at is not None:
            out.append({"foe": foe, "attack": attack, "at": at})
    return sorted(out, key=lambda s: s["at"])


def resolve(state: dict, target: str, ac: int, strike: dict, foes_ledger: dict, lang: str = "fr", rng=random) -> dict:
    """One opportunity attack rolled by the table: {"roll": as the screens show a roll, "hit": bool, "damage": n, "down": bool, "line": for the GM}."""
    foe, a = strike["foe"], strike["attack"]
    worse = bool(_conds(state, foe["nom"]) & FOE_WORSE)
    better = bool(_conds(state, target) & TARGET_EASIER)
    edge = "" if worse == better else ("avantage" if better else "desavantage")
    d = [rng.randint(1, 20), rng.randint(1, 20)] if edge else [rng.randint(1, 20)]
    d20 = max(d) if edge == "avantage" else min(d) if edge == "desavantage" else d[0]
    total = d20 + a["bonus"]
    hit = d20 != 1 and (d20 == 20 or total >= ac)
    crit = d20 == 20
    en = lang == "en"
    label = (f"Opportunity attack ({a['nom']}) against {target}" if en else f"Attaque d'opportunité ({a['nom']}) contre {target}")
    roll = {"qui": foe["nom"], "jet": label, "de": "d20", "resultat": d20, "bonus": a["bonus"], "total": total, **({"des": d, "avantage": edge} if edge else {})}
    dmg, words = 0, []
    if hit:
        for expr, kind in ((a["dice"], a["kind"]), (a["dice2"], a["kind2"])):
            if not expr:
                continue
            if crit:          # a critical hit: the attack's dice twice, the flat bonus once
                expr = re.sub(r"(\d+)d(\d+)", lambda m: f"{int(m.group(1)) * 2}d{m.group(2)}", expr)
            n = dice_total(expr, rng)
            dmg += n
            words.append(f"{n} dégâts {DAMAGE_FR.get(kind, kind)}" if not en else f"{n} {kind} damage")
    left = traps._hurt(state, target, dmg) if dmg else ""
    h = (state.get("pv") or {}).get(target) or {}
    down = bool(dmg) and isinstance(h.get("pv"), (int, float)) and h["pv"] <= 0
    head = (f"ATTAQUE D'OPPORTUNITÉ, lancée par la table : {target} est sorti de l'allonge de {foe['nom']} (ta créature), qui utilise sa réaction : "
            f"{a['nom']}, d20 {'+'.join(map(str, d)) if len(d) > 1 else d20}{' (' + edge + ')' if edge else ''} {a['bonus']:+d} = {total} contre CA {ac}")
    line = head + (f", {'CRITIQUE, ' if crit else ''}touché : {' + '.join(words)} ; {left}" + (f" ; {target} tombe à 0 et s'arrête là" if down else "")
                   if hit else ", raté") + ". Raconte-le, ne relance rien ; sa réaction est dépensée pour ce round."
    return {"roll": roll, "hit": hit, "damage": dmg, "down": down, "line": line}


SNEAK_WORDS = re.compile(r"discretement|discret|furtiv|faufil|a pas de loup|sans bruit|sans un bruit|en silence|me cache|nous cach|on se cache|en douce|sneak|stealth|quietly")
LOUD_WORDS = re.compile(r"\battaqu|\bje lance\b|\bcrie|\bhurle|\bfrappe|\btire\b|attack|shout")
SIGHT = 8          # squares (12 m): a creature who could see somebody walk by that close, in a place of the map


def passive(beast: dict | None) -> int:
    """A creature's passive Perception, from its senses ("Passive Perception 12"), else 10."""
    m = re.search(r"Passive Perception\s*(\d+)", (beast or {}).get("senses") or "")
    return int(m.group(1)) if m else 10


def watchers(path: list, mover: dict, foes: list[dict], beast_of, sees) -> list[tuple[str, int]]:
    """Out of a fight, the creatures a sneaking character walks by: [(name, passive Perception)], each one whose eyes the walk comes
    within SIGHT squares of, with a clear line (sees(foe, square))."""
    out = []
    for foe in foes:
        if foe.get("pj") == mover.get("pj") or foe.get("mort") or foe.get("neutre") or foe.get("cache"):
            continue
        if any(max(abs(x - foe["x"]), abs(y - foe["y"])) <= SIGHT and sees(foe, (x, y)) for x, y in path[1:]):
            out.append((foe["nom"], passive(beast_of(foe["nom"]))))
    return out


def judge(name: str, total: int, against: list) -> str:
    """A Stealth check against each watcher's passive Perception (2024 rules: the Hide action's check, or a sneaking walk), for the GM."""
    unseen = [f"{n} ({pp})" for n, pp in against if total >= pp]
    seen = [f"{n} ({pp})" for n, pp in against if total < pp]
    return (f"DISCRÉTION, jugée par la table : {name} fait {total} contre la Perception passive de chacun. "
            + (f"Passe inaperçu de : {', '.join(unseen)}. " if unseen else "")
            + (f"REPÉRÉ par : {', '.join(seen)} : à toi de jouer leur réaction. " if seen else "")
            + "Ne relance pas ce jet.")
