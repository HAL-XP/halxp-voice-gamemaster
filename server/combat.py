"""The code holds the pen, the GM dictates (DND-8dp; docs/etude_code_vs_mj.html, Alex 15-16 Dec 2026: « le code tient l'état, le MJ
dicte des intentions et raconte », combat first, in slices, each behind a table setting).

Slices, each a key of the table's code_mj.json (Settings, « Arbitrage du code »), else of DND_CODE_MJ ("on", "off" or a list), else DEFAULT:
- "etat": one writer for the combat state. Hit points (characters and the enemies' ledger), conditions, the order of the fight and
  whose turn it is, spell slots and concentration are written by the code only. What the GM writes in [ETAT] for them is an intent
  (« Golgoth perd 7 points de vie »: "degats": {"Golgoth": 7}): the table applies it, or refuses it with a note the GM reads with the
  next message. An explicit "force": true is the GM's override, kept in the journal.
- "touche": the code decides whether a player's attack hits (total against the target's AC, natural 20 and 1); [TOUCHE] overrides.
- "monstres": the code rolls the monsters' attacks from their stat blocks; the GM names attack and target; « adoucir » softens.
- "confirmer": an unclear sentence in a fight becomes two buttons on the player's screen.
Out of combat (DND-p8x, server/hors_combat.py has their rules):
- "repos": short and long rests done by the table, the Hit Point Dice and the features' uses counted.
- "jets": a check or a save asked with a DC is judged by the table (total against the DC); "verdict" overrides.
- "objets": coins and things on the sheets changed by intents ("or", "donne", "retire"), what does not add up refused.

Everything here works on the table's state (the dict the screens receive) and on the GM's ledger of the enemies (Table.foes); the
functions return the lines to tell the GM. Rules read in the 2024 Basic Rules (data/livres/d_d_basic_rules_2024.txt): « Dropping to
0 Hit Points » (a monster dies at 0, a character falls Unconscious, Massive Damage), « Unconscious [Condition] » (Incapacitated and
Prone; still Prone when it ends), « Temporary Hit Points » (lost first, they do not add up)."""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

from .rules import fold, _conds, _set_conds

SLICES = ("etat", "touche", "monstres", "confirmer", "repos", "jets", "objets")
DEFAULT = {k: True for k in SLICES}          # a slice is on by default once its tests pass
READY = SLICES          # the slices offered in Settings
NEEDS = {"touche": "etat", "monstres": "etat", "repos": "etat"}          # hits, monsters and rests only where the code holds the hit points
CODE_HELD = ("concentration", "rage")          # conditions the code's own rules start and end: an empty list from the GM keeps them


def flags(file: Path | None = None, env: str | None = None) -> dict[str, bool]:
    """The slices on for a table: its own choice (code_mj.json), else the server's (DND_CODE_MJ), else DEFAULT."""
    out = dict(DEFAULT)
    said = os.environ.get("DND_CODE_MJ", "") if env is None else env
    said = said.strip().casefold()
    if said in ("off", "0", "non", "aucun"):
        out = {k: False for k in SLICES}
    elif said in ("on", "1", "oui", "tout"):
        out = {k: True for k in SLICES}
    elif said:
        named = {w.strip() for w in said.split(",")}
        out = {k: k in named for k in SLICES}
    try:
        own = json.loads(file.read_text(encoding="utf-8")) if file else {}
    except (OSError, ValueError):
        own = {}
    if isinstance(own, dict):
        out.update({k: bool(own[k]) for k in SLICES if k in own})
    for k, need in NEEDS.items():
        out[k] = out[k] and out[need]
    return out


BLOCK = re.compile(r"<<(code|mj):(\w+)>>(\n)?(.*?)<</\1:\2>>(?(3)\n?)", re.S)          # a block on its own lines, or inline


def prompt(text: str, on: dict[str, bool]) -> str:
    """The GM's instructions for the slices on: a block <<code:etat>>…<</code:etat>> stays when "etat" is on, <<mj:etat>>…<</mj:etat>>
    when it is off (the instructions of before). A block may hold another slice's block: the outer one is resolved first, then what
    it kept."""
    while True:
        done = BLOCK.sub(lambda m: m.group(4) if bool(on.get(m.group(2))) == (m.group(1) == "code") else "", text)
        if done == text:
            return done
        text = done


def key(name) -> str:
    return " ".join(fold(name).replace("-", " ").split())


def number(v) -> int | None:
    """7, "7", {"n": 7}, {"pv": 7}: 7. Anything else: None."""
    if isinstance(v, dict):
        v = v.get("n", v.get("pv", v.get("valeur")))
    if isinstance(v, bool):
        return None
    try:
        n = int(round(float(v)))
    except (TypeError, ValueError):
        return None
    return n if n >= 0 else None


def hp_max(text) -> int | None:
    """A stat block's hit points: "150 (20d10 + 40)" → 150."""
    m = re.match(r"\s*(\d+)", str(text or ""))
    return int(m.group(1)) if m else None


# ---------------------------------------------------------------- who is who ----
def who(state: dict, foes: dict, name) -> tuple[str, str] | None:
    """("pj", name as the table writes it) for a character with hit points, ("ennemi", name) for one of the ledger, else None."""
    k = key(name)
    if not k:
        return None
    for n in (state.get("pv") or {}):
        if key(n) == k:
            return "pj", n
    for n in foes:
        if key(n) == k:
            return "ennemi", n
    return None


# ---------------------------------------------------------------- hit points ----
def hurt_pc(state: dict, name: str, n: int, crit: bool = False) -> dict:
    """Damage to a character: temporary hit points first, never below 0; Unconscious (and Prone) at 0; Massive Damage kills (the damage
    left over after 0 equals or passes its maximum). Hit at 0: a failed death save (two for a Critical Hit), three when the damage
    reaches its maximum (« Damage at 0 Hit Points »). Returns {"pv", "max", "temp", "down", "dead", "fails"}."""
    pv = dict(state.get("pv") or {})
    h = dict(pv.get(name) or {})
    cur, top, temp = int(h.get("pv") or 0), h.get("max"), int(h.get("temp") or 0)
    deaths = dict(state.get("mort") or {})
    if (deaths.get(name) or {}).get("mort"):
        return {**h, "down": False, "dead": True, "already": True}
    if cur <= 0 and temp <= 0:          # hit at 0: a failed death save, three when the damage reaches its maximum; no longer Stable
        old = deaths.get(name) or {}
        d = {"succes": 0 if old.get("stable") else old.get("succes", 0), "echecs": (0 if old.get("stable") else old.get("echecs", 0)) + (crit and 2 or 1)}
        if isinstance(top, (int, float)) and n >= top:
            d["echecs"] = 3
        if d["echecs"] >= 3:
            d["mort"] = True
        deaths[name] = d
        state["mort"] = deaths
        return {**h, "down": False, "dead": bool(d.get("mort")), "fails": d["echecs"]}
    used = min(temp, n)
    left = n - used
    if used or "temp" in h:
        h["temp"] = temp - used
        if not h["temp"]:
            h.pop("temp")
    over = left - cur
    h["pv"] = max(0, cur - left)
    pv[name] = h
    state["pv"] = pv
    down = cur > 0 and h["pv"] == 0
    dead = down and isinstance(top, (int, float)) and over >= top
    if down:
        conds = _conds(state, name)
        _set_conds(state, name, conds + [c for c in ("Inconscient", "À terre") if not any(fold(x) == fold(c) for x in conds)])
    if dead:
        deaths[name] = {"succes": 0, "echecs": 3, "mort": True}
        state["mort"] = deaths
    return {**h, "down": down, "dead": dead}


def heal_pc(state: dict, name: str, n: int) -> dict:
    """Healing: never above the maximum; from 0, Unconscious ends (still Prone, 2024 rules)."""
    pv = dict(state.get("pv") or {})
    h = dict(pv.get(name) or {})
    cur, top = int(h.get("pv") or 0), h.get("max")
    if (state.get("mort") or {}).get(name, {}).get("mort"):
        return {**h, "dead": True}
    h["pv"] = min(int(top), cur + n) if isinstance(top, (int, float)) else cur + n
    pv[name] = h
    state["pv"] = pv
    if cur <= 0 < h["pv"]:
        _set_conds(state, name, [c for c in _conds(state, name) if not fold(c).startswith("inconscient")])
    return h


def temp_pc(state: dict, name: str, n: int) -> dict:
    """Temporary hit points: they do not add up, the larger is kept."""
    pv = dict(state.get("pv") or {})
    h = dict(pv.get(name) or {})
    h["temp"] = max(int(h.get("temp") or 0), n)
    pv[name] = h
    state["pv"] = pv
    return h


def hurt_foe(foes: dict, name: str, n: int) -> dict:
    f = foes[name]
    f["pv"] = max(0, int(f.get("pv") or 0) - n)
    return f


def heal_foe(foes: dict, name: str, n: int) -> dict:
    f = foes[name]
    top = f.get("max")
    f["pv"] = min(int(top), int(f.get("pv") or 0) + n) if isinstance(top, (int, float)) else int(f.get("pv") or 0) + n
    return f


def left(h: dict) -> str:
    return f"{h.get('pv')}/{h.get('max', '?')}" + (f", {h['temp']} temporaires" if h.get("temp") else "")


# ---------------------------------------------------------------- conditions ----
def conditions(state: dict, name: str, said) -> tuple[list, list, bool]:
    """The GM's intent on a creature's conditions: ["+À terre", "-Empoisonné"] (a name without a sign is added); [] takes them all off
    but those the code's own rules hold (Concentration, Rage). Returns (added, removed, unsigned: a list without any sign, which may
    have meant to take off what it leaves out)."""
    now = _conds(state, name)
    if isinstance(said, str):
        said = [said]
    if not isinstance(said, list):
        return [], [], False
    if not said:
        gone = [c for c in now if not fold(c).startswith(CODE_HELD)]
        _set_conds(state, name, [c for c in now if fold(c).startswith(CODE_HELD)])
        return [], gone, False
    added, removed, unsigned = [], [], True
    for raw in said:
        s = str(raw).strip()[:40]
        if not s:
            continue
        sign = s[0] if s[0] in "+-−" else "+"
        if s[0] in "+-−":
            unsigned, s = False, s[1:].strip()
        if not s:
            continue
        if sign == "+":
            if not any(fold(c) == fold(s) for c in now):
                now.append(s)
                added.append(s)
        else:
            had = [c for c in now if fold(c) == fold(s) or (fold(s) == "concentration" and fold(c).startswith("concentration"))]
            if had:
                now = [c for c in now if c not in had]
                removed += had
    _set_conds(state, name, now)
    return added, removed, unsigned


# ---------------------------------------------------------------- spell slots ----
def _ints(d) -> dict[str, int]:
    out = {}
    for k, v in (d or {}).items():
        try:
            out[str(k)] = int(v)
        except (TypeError, ValueError):
            pass
    return out


def slots_left(state: dict, sheet: dict) -> dict[str, int]:
    """What a character has left per spell level: the table's count, else its sheet's slots."""
    mine = _ints((state.get("emplacements") or {}).get(sheet.get("nom")))
    return {lvl: max(0, min(top, mine.get(lvl, top))) for lvl, top in _ints(sheet.get("emplacements")).items()}


def spend_slot(state: dict, sheet: dict, level: int, exact: bool = False) -> int | None:
    """Spends the lowest free slot of that level or higher (exactly that level when asked so). Returns the level spent, or None."""
    have = slots_left(state, sheet)
    choices = sorted(int(l) for l, n in have.items() if n > 0 and (int(l) == level if exact else int(l) >= level))
    if not choices:
        return None
    lvl = str(choices[0])
    have[lvl] -= 1
    every = dict(state.get("emplacements") or {})
    every[sheet["nom"]] = have
    state["emplacements"] = every
    return int(lvl)


def give_slot(state: dict, sheet: dict, level: int) -> bool:
    have = slots_left(state, sheet)
    top = _ints(sheet.get("emplacements")).get(str(level), 0)
    if str(level) not in have or have[str(level)] >= top:
        return False
    have[str(level)] += 1
    every = dict(state.get("emplacements") or {})
    every[sheet["nom"]] = have
    state["emplacements"] = every
    return True


LEVEL_SAID = re.compile(r"\b(?:au |at )?(?:niveau|level|niv\.?)\s*(\d)\b|\b(\d)(?:e|er|eme|ème|nd|rd|th)? (?:niveau|level)\b")


def spell_cast(text: str, known: list[dict]) -> tuple[dict, int | None] | None:
    """The spell of level 1 or more a message casts (« Je lance Projectile magique sur … », « Sylvaine lance Sommeil au niveau 2 »):
    (the spell, the level said or None). The longest known name wins."""
    f = fold(text)
    if not re.search(r"\b(?:je lance|lance|casts?|i cast)\b", f):
        return None
    best = None
    for s in known:
        name = fold(s.get("nom"))
        try:
            lvl = int(s.get("niveau") or 0)
        except (TypeError, ValueError):
            lvl = 0
        if lvl < 1 or not name:
            continue
        if re.search(r"\b(?:lance|casts?|cast)\s+(?:le sort |le |la |l'|the spell )?" + re.escape(name) + r"(?![\w'])", f):
            if not best or len(name) > len(fold(best.get("nom"))):
                best = s
    if not best:
        return None
    m = LEVEL_SAID.search(f[f.find(fold(best.get("nom"))):])
    said = int(m.group(1) or m.group(2)) if m else None
    return best, said


# ---------------------------------------------------------------- the order of the fight ----
def sort_order(entries: list[dict]) -> list[dict]:
    """Highest initiative first; equal ones keep the order they were given in (the GM settles ties)."""
    def init(e):
        try:
            return float(e.get("init"))
        except (TypeError, ValueError):
            return -99.0
    return sorted(entries, key=init, reverse=True)


def standing(entry: dict, state: dict, foes: dict, dead: set) -> bool:
    """Whether a creature of the order still takes turns: a character does until it dies (at 0 it makes its death saves); an enemy
    not at 0 in the ledger nor lying dead on the map."""
    name = str(entry.get("nom") or "")
    if entry.get("pj") or name in (state.get("pv") or {}):
        return not (state.get("mort") or {}).get(name, {}).get("mort")
    f = next((v for n, v in foes.items() if key(n) == key(name)), None)
    if f is not None and isinstance(f.get("pv"), (int, float)) and f["pv"] <= 0:
        return False
    return key(name) not in dead


def next_turn(fight: dict, state: dict, foes: dict, dead: set) -> tuple[str | None, int]:
    """Who plays after the creature whose turn it is, and in which round (the round goes up when the order starts again)."""
    order = [e for e in fight.get("initiative") or [] if isinstance(e, dict) and e.get("nom")]
    rnd = int(fight.get("round") or 1)
    if not order:
        return None, rnd
    at = next((i for i, e in enumerate(order) if key(e["nom"]) == key(fight.get("tour"))), -1)
    for step in range(1, len(order) + 1):
        i = at + step
        e = order[i % len(order)]
        if standing(e, state, foes, dead):
            return e["nom"], rnd + (i // len(order) if at >= 0 else 0)
    return None, rnd


# ---------------------------------------------------------------- slice « touche »: the code decides the hits ----
TARGET = [re.compile(p) for p in (r"^j'attaque (.+?) avec ", r"^i attack (.+?) with ", r" contre (.+?)(?:,| :|$)", r" against (.+?)(?:,| :|$)",
                                  r"^je lance .+? sur (.+?)(?:,| :|$)", r"^i cast .+? on (.+?)(?:,| :|$)")]


def target_of(label) -> str | None:
    """The target a roll names: « J'attaque Loup un avec Hache », « Attaque, Mousquet contre Loup sanguinaire », « Je lance Rayon de
    givre sur Loup deux », « Dégâts de Hache contre Loup un ». The name as written (case kept)."""
    text = str(label or "").strip()
    low = fold(text)
    for rx in TARGET:
        m = rx.search(low)
        if m:
            start = m.start(1)
            name = text[start:start + len(m.group(1))].strip(" .")
            return name or None
    return None


def verdict(nat: int, total: int, ac: int, crit_at: int = 20) -> tuple[bool, bool]:
    """An attack roll against an Armor Class (2024 rules): a natural 20 (or the feature's lower number) hits and is a Critical Hit, a
    natural 1 misses, otherwise the total must reach the AC. (hit, critical)."""
    if nat == 1:
        return False, False
    if nat >= crit_at:
        return True, True
    return total >= ac, False


DAMAGE_EN = {"tranchant": "slashing", "perforant": "piercing", "contondant": "bludgeoning", "feu": "fire", "froid": "cold", "foudre": "lightning",
             "tonnerre": "thunder", "acide": "acid", "poison": "poison", "necrotique": "necrotic", "radiant": "radiant", "force": "force", "psychique": "psychic"}


def damage_kind(text) -> str | None:
    """The damage type a message or a weapon says, in English as the stat blocks write it (« total 8 tranchant » → slashing)."""
    f = fold(text)
    found = [(f.rfind(fr), en) for fr, en in DAMAGE_EN.items() if re.search(r"\b" + fr, f)] + [(f.rfind(en), en) for en in DAMAGE_EN.values() if re.search(r"\b" + en, f)]
    return max(found)[1] if found else None


def weigh(n: int, kind: str | None, beast: dict | None) -> tuple[int, str]:
    """Resistance halves (rounded down), Vulnerability doubles, Immunity cancels (« Resistance and Vulnerability », 2024 rules), from
    the stat block's lists. (damage, the word for the GM or "")."""
    if not kind or not beast:
        return n, ""
    has = lambda k: kind in [w.strip().casefold() for w in re.split(r"[,;]", str(beast.get(k) or ""))]          # noqa: E731
    if has("immunities"):
        return 0, "immunisé"
    if has("resistances"):
        n, word = n // 2, "résistance, moitié"
    else:
        word = ""
    if has("vulnerabilities"):
        n, word = n * 2, (word + ", " if word else "") + "vulnérable, double"
    return n, word


# ---------------------------------------------------------------- slice « monstres »: the code rolls the monsters' attacks ----
ATTACK_ROLL = re.compile(r"(Melee|Ranged|Melee or Ranged) Attack Roll:\s*([+-]\d+),\s*(?:reach|range)[^.]*\.(?:\s*or range[^.]*\.)?\s*Hit:\s*\d+\s*\(([^)]+)\)\s*([A-Za-z]+) damage"
                         r"(?:,?\s*plus\s*\d+\s*\(([^)]+)\)\s*([A-Za-z]+) damage(?!\s*if))?", re.I)
KIND_FR = {"bludgeoning": "contondants", "piercing": "perforants", "slashing": "tranchants", "fire": "de feu", "cold": "de froid", "poison": "de poison",
           "acid": "d'acide", "lightning": "de foudre", "necrotic": "nécrotiques", "radiant": "radiants", "force": "de force", "psychic": "psychiques", "thunder": "de tonnerre"}


def attacks(beast: dict | None) -> list[dict]:
    """A stat block's attacks with an attack roll: [{"nom", "bonus", "dice", "kind", "dice2", "kind2", "portee"}] (« Melee Attack Roll: +4,
    reach 5 ft. Hit: 5 (1d6 + 2) Piercing damage »). Saving-throw actions (a breath, a web) stay the GM's."""
    out = []
    for act in (beast or {}).get("actions") or []:
        name, text = (act[0], act[1]) if isinstance(act, (list, tuple)) and len(act) > 1 else ("", str(act))
        m = ATTACK_ROLL.search(text or "")
        if m:
            out.append({"nom": re.sub(r"\s*\(.*?\)\s*$", "", name or "Attaque"), "bonus": int(m.group(2)), "dice": m.group(3).replace(" ", ""), "kind": m.group(4).lower(),
                        "dice2": (m.group(5) or "").replace(" ", ""), "kind2": (m.group(6) or "").lower(), "portee": m.group(1).lower()})
    return out


def multiattack(beast: dict | None) -> int:
    """How many attacks its Multiattack makes (« makes two attacks », « makes three Bite attacks »), else 1."""
    words = {"two": 2, "three": 3, "four": 4, "five": 5, "deux": 2, "trois": 3}
    for act in (beast or {}).get("actions") or []:
        if isinstance(act, (list, tuple)) and len(act) > 1 and fold(act[0]).startswith(("multiattack", "attaques multiples")):
            m = re.search(r"makes (\w+)", str(act[1]))
            if m and m.group(1).lower() in words:
                return words[m.group(1).lower()]
            return 2
    return 1


def roll_dice(expr: str, rng, twice: bool = False) -> tuple[int, list[int]]:
    """ "2d4+2": (total, faces). A Critical Hit rolls the dice twice, the flat bonus once."""
    total, faces = 0, []
    for sign, n, d, flat in re.findall(r"([+-]?)\s*(?:(\d*)d(\d+)|(\d+))", expr.replace(" ", "")):
        k = -1 if sign == "-" else 1
        if d:
            got = [rng.randint(1, int(d)) for _ in range(int(n or 1) * (2 if twice else 1))]
            faces += got
            total += k * sum(got)
        else:
            total += k * int(flat)
    return max(0, total), faces


def preroll(a: dict, rng) -> dict:
    """One attack rolled ahead: two d20 (the second for Advantage or Disadvantage), its damage and its Critical Hit's."""
    d = [rng.randint(1, 20), rng.randint(1, 20)]
    dmg, faces = roll_dice(a["dice"], rng)
    crit, cfaces = roll_dice(a["dice"], rng, twice=True)
    if a.get("dice2"):
        n2, f2 = roll_dice(a["dice2"], rng)
        c2, cf2 = roll_dice(a["dice2"], rng, twice=True)
        dmg, faces, crit, cfaces = dmg + n2, faces + f2, crit + c2, cfaces + cf2
    return {"d20": d, "degats": dmg, "faces": faces, "critique": crit, "faces_crit": cfaces}


EASIER = ("a terre", "aveugle", "entrave", "paralyse", "etourdi", "inconscient", "petrifie")          # attacks against it have Advantage (Prone: within 5 ft)
WORSE = ("a terre", "aveugle", "empoisonne", "entrave", "effraye")          # its own attacks have Disadvantage
AUTO_CRIT = ("paralyse", "inconscient")          # a hit from within 5 ft is a Critical Hit


def edge(attacker_conds: list, target_conds: list, melee: bool, near: bool) -> str:
    """Advantage or Disadvantage from the conditions (2024 Rules Glossary: Blinded, Frightened, Invisible, Paralyzed, Petrified, Poisoned,
    Prone, Restrained, Stunned, Unconscious): Prone helps an attack from within 5 ft and hinders one from farther; both at once cancel out."""
    a = {fold(c) for c in attacker_conds}
    t = {fold(c) for c in target_conds}
    better = any(c in t for c in EASIER if c != "a terre") or ("a terre" in t and near) or "invisible" in a
    worse = any(c in a for c in WORSE) or ("a terre" in t and not near) or "invisible" in t
    return "" if better == worse else "avantage" if better else "desavantage"


def strike(a: dict, rolled: dict, ac: int, how: str = "", auto_crit: bool = False) -> dict:
    """An attack rolled ahead, played against an AC: {"nat", "total", "hit", "crit", "degats"}."""
    d1, d2 = rolled["d20"]
    nat = max(d1, d2) if how == "avantage" else min(d1, d2) if how == "desavantage" else d1
    hit, crit = verdict(nat, nat + a["bonus"], ac)
    crit = hit and (crit or auto_crit)
    return {"nat": nat, "total": nat + a["bonus"], "hit": hit, "crit": crit, "degats": (rolled["critique"] if crit else rolled["degats"]) if hit else 0}
