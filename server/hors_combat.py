"""The code holds the out-of-combat state too (DND-p8x, after DND-8dp; Alex, 16 Dec 2026: « 2, 3 et 4 »). Three slices, each a key
of the table's code_mj.json like the combat's (server/combat.py), on by default and switched in Settings, « Arbitrage du code »:

- "repos": short and long rests, the Hit Point Dice and the features that come back. The GM grants a rest with an intent
  ([ETAT] {"repos": "court"} or "long", or {"court": [names]}); the table does it. A use of a feature is counted when the player says
  it on its screen (« J'utilise Second souffle », Rage, Action Surge) or when the GM writes "usage".
- "jets": a check or a save the GM asks with a DC ([JET] {"qui", "jet", "de", "dd"}) is judged by the table: total against the DC,
  the GM told « réussi » or « raté ». No natural 20 or 1 for them; "verdict" in [ETAT] is the GM's override, logged.
- "objets": coins and things on the sheet are changed by intents ("or", "donne", "retire"; "butin" as before); the table refuses
  what does not add up (spending coins one does not have, giving away what one does not carry).

Rules read in the SRD 5.2.1 (data/srd/srd_5.2.1.txt), « Rules Glossary » unless said otherwise:
- Short Rest: 1 hour; at least 1 Hit Point to start it. « Spend Hit Point Dice »: roll the die, add the Constitution modifier, regain
  that many Hit Points, minimum of 1 per die. Features recharged by a Short Rest come back as they say.
- Long Rest: at least 8 hours; at least 1 Hit Point to start it. « Regain All HP »: all lost Hit Points AND ALL spent Hit Point Dice
  (the 2024 rules; the 2014 rules gave back half the dice). « Exhaustion Reduced »: its level decreases by 1. Features recharged by a
  Long Rest come back. Temporary Hit Points last until depleted or a Long Rest (« Temporary Hit Points », Playing the Game).
- « Rolling 20 or 1 » (Playing the Game): only an attack roll hits on a natural 20 and misses on a natural 1; an ability check or a
  saving throw compares its total to the DC, nothing else (« D20 Tests », step 3). « Exhaustion [Condition] »: a D20 Test is reduced
  by 2 times the Exhaustion level.
- « Coins » (Equipment): 1 GP = 10 SP = 100 CP; an EP is half a GP, a PP ten GP.
- The features' recharges, from the classes' texts: Rage, Channel Divinity (Cleric, Paladin), Wild Shape, Second Wind: one expended
  use back on a Short Rest, all on a Long Rest. Action Surge: « until you finish a Short or Long Rest ». Monk's Focus Points: all back
  at the end of a Short or Long Rest. Bardic Inspiration: all on a Long Rest, and on a Short Rest too from Bard level 5 (Font of
  Inspiration). Sorcery Points, Favored Enemy (Hunter's Mark without a slot): all on a Long Rest. A Warlock's Pact Magic slots:
  all on a Short or Long Rest.

Everything here works on the table's state (the dict the screens receive) and the sheets; the functions return what to tell the GM."""
from __future__ import annotations

import json
import re
from pathlib import Path

from .rules import fold, _conds, _set_conds

ROOT = Path(__file__).resolve().parent.parent

# ---------------------------------------------------------------- Hit Point Dice ----
_DIE: dict[str, int] | None = None


def hit_die(sheet: dict) -> int:
    """The class's Hit Point Die (web/options.json, from the SRD's class tables): Barbarian d12, Fighter/Paladin/Ranger d10, ..."""
    global _DIE
    if _DIE is None:
        try:
            _DIE = {fold(c["nom"]): int(c["de_vie"]) for c in json.loads((ROOT / "web" / "options.json").read_text(encoding="utf-8"))["classes"] if c.get("de_vie")}
        except (OSError, ValueError, KeyError, TypeError):
            _DIE = {}
    return _DIE.get(fold(sheet.get("classe")), 8)


def level(sheet: dict) -> int:
    try:
        return min(20, max(1, int(sheet.get("niveau") or 1)))
    except (TypeError, ValueError):
        return 1


def dice(state: dict, sheet: dict) -> dict:
    """A character's Hit Point Dice as the table holds them: {"reste", "max", "de"}, made from its level when the table has none yet."""
    every = state.setdefault("des_de_vie", {})
    have = every.get(sheet["nom"])
    top = level(sheet)
    if not isinstance(have, dict):
        have = every[sheet["nom"]] = {"reste": top, "max": top, "de": hit_die(sheet)}
    have["max"], have["de"] = top, hit_die(sheet)
    have["reste"] = max(0, min(top, int(have.get("reste", top))))
    return have


def spend_die(state: dict, sheet: dict, total) -> int | None:
    """A Hit Point Die spent: one fewer, and the hit points it gives (the roll's total, minimum 1). None when none is left."""
    have = dice(state, sheet)
    if have["reste"] <= 0:
        return None
    have["reste"] -= 1
    try:
        return max(1, int(total))
    except (TypeError, ValueError):
        return 1


# ---------------------------------------------------------------- features with uses ----
# (key as the sheets' "ressources" write it, folded; the words that name it; recharge: "court1" one use back on a Short Rest and all on
# a Long Rest, "court" all on a Short or Long Rest, "long" all on a Long Rest)
FEATURES = [
    ("rages", r"\brages?\b", "court1"),
    ("conduit divin", r"conduit divin|channel divinity", "court1"),
    ("forme sauvage", r"forme sauvage|wild shape", "court1"),
    ("second souffle", r"second souffle|second wind", "court1"),
    ("fougue", r"\bfougue\b|action surge", "court"),
    ("points de credo", r"points? de credo|focus points?|deluge de coups|defense patiente|pas du vent|flurry of blows|patient defense|step of the wind", "court"),
    ("inspiration bardique", r"inspiration bardique|bardic inspiration", "long"),
    ("points de sorcellerie", r"points? de sorcellerie|sorcery points?", "long"),
]
NAMES = {"rages": "Rage", "conduit divin": "Conduit divin", "forme sauvage": "Forme sauvage", "second souffle": "Second souffle", "fougue": "Fougue",
         "points de credo": "points de crédo", "inspiration bardique": "Inspiration bardique", "points de sorcellerie": "points de sorcellerie"}
_LEVELS: dict | None = None


def _class_row(sheet: dict) -> dict:
    global _LEVELS
    if _LEVELS is None:
        try:
            _LEVELS = json.loads((ROOT / "web" / "class_levels.json").read_text(encoding="utf-8")).get("classes") or {}
        except (OSError, ValueError):
            _LEVELS = {}
    rows = next((v for k, v in _LEVELS.items() if fold(k) == fold(sheet.get("classe"))), {})
    return rows.get(str(level(sheet))) or {}


def _number(v) -> int | None:
    m = re.match(r"\s*\+?(\d+)", str(v if v is not None else ""))
    return int(m.group(1)) if m else None


def top_uses(sheet: dict, key: str) -> int | None:
    """How many uses a character has of a feature: its sheet's « ressources » (else its class table at its level); Action Surge from
    the Fighter's level; Bardic Inspiration from the Charisma modifier (minimum once). None when it does not have it."""
    own = {fold(k): v for k, v in (sheet.get("ressources") or {}).items()} if isinstance(sheet.get("ressources"), dict) else {}
    if key not in own:
        for part in str(_class_row(sheet).get("ressources") or "").split(", "):
            if " : " in part:
                k, v = part.split(" : ", 1)
                own.setdefault(fold(k), v)
    if key in own:
        return _number(own[key])
    cls = fold(sheet.get("classe"))
    if key == "fougue" and cls == "guerrier" and level(sheet) >= 2:
        return 2 if level(sheet) >= 17 else 1
    if key == "inspiration bardique" and cls == "barde":
        try:
            return max(1, int((sheet.get("modificateurs") or {}).get("CHA") or 0))
        except (TypeError, ValueError):
            return 1
    return None


def feature_said(text) -> str | None:
    """The feature with uses a sentence names (« J'utilise Second souffle », « Déluge de coups »), as its key."""
    f = fold(text)
    return next((k for k, words, _ in FEATURES if re.search(words, f)), None)


def use(state: dict, sheet: dict, key: str, n: int = 1) -> tuple[bool, int, int] | None:
    """A use of a feature spent: (spent, left, top). Not spent when none is left. None when the character does not have it."""
    top = top_uses(sheet, key)
    if top is None:
        return None
    every = state.setdefault("usages", {})
    mine = every.setdefault(sheet["nom"], {})
    used = int(mine.get(key) or 0)
    if used + n > top:
        return False, max(0, top - used), top
    mine[key] = used + n
    return True, top - used - n, top


def uses_line(state: dict, sheets: list[dict]) -> str:
    """The features with uses spent, for the GM: « Golgoth Rage 1/2 ». Nothing when nothing is spent."""
    out = []
    by = {s.get("nom"): s for s in sheets}
    for name, mine in (state.get("usages") or {}).items():
        for key, used in (mine or {}).items():
            top = top_uses(by.get(name) or {}, key)
            if used and top is not None:
                out.append(f"{name} {NAMES.get(key, key)} {max(0, top - int(used))}/{top}")
    return ", ".join(out)


# ---------------------------------------------------------------- rests ----
def resting(state: dict, sheets: list[dict], names) -> list[dict]:
    """The sheets a rest names: a list of names, or everyone of the game ("tous", true, an empty list)."""
    if isinstance(names, str) and fold(names) not in ("tous", "tout le monde", "groupe", "all", ""):
        names = [names]
    if not isinstance(names, list) or not names:
        return [s for s in sheets if s.get("nom")]
    want = {fold(n) for n in names}
    return [s for s in sheets if fold(s.get("nom")) in want]


def _down(state: dict, name: str) -> bool:
    h = (state.get("pv") or {}).get(name)
    return isinstance(h, dict) and isinstance(h.get("pv"), (int, float)) and h["pv"] < 1


def _pact(sheet: dict) -> bool:
    return bool(re.search(r"occultiste|warlock", fold(sheet.get("classe"))))


def short_rest(state: dict, sheets: list[dict], names) -> list[str]:
    """A Short Rest granted: who has at least 1 Hit Point rests; a Warlock's Pact Magic slots come back, one use of Rage, Channel
    Divinity, Wild Shape and Second Wind, all of Action Surge and the Focus Points (and Bardic Inspiration from Bard level 5). The Hit
    Point Dice are the players' rolls, counted as they come. Returns the lines for the GM."""
    out = []
    for sheet in resting(state, sheets, names):
        name = sheet["nom"]
        if _down(state, name):
            out.append(f"{name} est à 0 point de vie : pas de repos tant qu'il ne lui revient pas au moins 1 point de vie (des soins ; stable, il en reprend 1 au bout de 1d4 heures).")
            continue
        back = []
        if _pact(sheet) and (state.get("emplacements") or {}).pop(name, None) is not None:
            back.append("ses emplacements de pacte")
        mine = (state.get("usages") or {}).get(name) or {}
        for key, _, kind in FEATURES:
            used = int(mine.get(key) or 0)
            if not used:
                continue
            if kind == "court" or (key == "inspiration bardique" and level(sheet) >= 5):
                mine[key] = 0
                back.append(f"tous ses usages de {NAMES[key]}")
            elif kind == "court1":
                mine[key] = used - 1
                back.append(f"un usage de {NAMES[key]}")
        have = dice(state, sheet)
        out.append(f"REPOS COURT fait par la table pour {name}" + (" : " + ", ".join(back) + " rendus" if back else "")
                   + f". Dés de vie : il lui en reste {have['reste']} sur {have['max']} (d{have['de']}) ; le joueur les lance s'il veut, la table rend les points de vie.")
    return out


def long_rest(state: dict, sheets: list[dict], names) -> list[str]:
    """A Long Rest granted: who has at least 1 Hit Point gets all its hit points and all its Hit Point Dice back (2024 rules), its
    temporary hit points go, every spell slot and every feature use comes back, death saves are cleared, one level of Exhaustion less."""
    out = []
    for sheet in resting(state, sheets, names):
        name = sheet["nom"]
        if _down(state, name):
            out.append(f"{name} est à 0 point de vie : pas de repos long tant qu'il ne lui revient pas au moins 1 point de vie.")
            continue
        pv = dict(state.get("pv") or {})
        h = dict(pv.get(name) or {})
        top = h.get("max") or sheet.get("pv_max")
        if isinstance(top, (int, float)):
            h.update({"pv": int(top), "max": int(top)})
            h.pop("temp", None)
            pv[name] = h
            state["pv"] = pv
        (state.get("emplacements") or {}).pop(name, None)
        (state.get("mort") or {}).pop(name, None)
        (state.get("usages") or {}).pop(name, None)
        have = dice(state, sheet)
        have["reste"] = have["max"]
        tired = ""
        conds = _conds(state, name)
        worn = [c for c in conds if fold(c).startswith(("epuis", "exhaust"))]
        if worn:
            n = exhaustion(worn)
            left = [c for c in conds if c not in worn] + ([f"Épuisement {n - 1}"] if n > 1 else [])
            _set_conds(state, name, left)
            tired = f", Épuisement {n} → {n - 1}" if n > 1 else ", plus d'Épuisement"
        out.append(f"REPOS LONG fait par la table pour {name} : points de vie au maximum, tous ses dés de vie ({have['max']}), emplacements et capacités rendus, "
                   f"jets contre la mort effacés{tired}. Ne les renvoie pas.")
    return out


# ---------------------------------------------------------------- checks and saves against a DC ----
def exhaustion(conds) -> int:
    """The Exhaustion level a creature's conditions carry (« Épuisement 2 »; the word alone is level 1)."""
    worst = 0
    for c in conds or []:
        if fold(c).startswith(("epuis", "exhaust")):
            m = re.search(r"\d+", str(c))
            worst = max(worst, int(m.group(0)) if m else 1)
    return min(6, worst)


DC_SAID = re.compile(r"\b(?:dd|dc)\s*:?\s*(\d{1,2})\b")


def dc_of(raw: dict) -> int | None:
    """The DC of a roll the GM asks: its "dd" (or "dc"), else « DD 15 » in its name."""
    for k in ("dd", "dc", "DD", "DC"):
        if raw.get(k) is not None:
            n = _number(raw[k])
            if n:
                return min(40, n)
    m = DC_SAID.search(fold(raw.get("jet")))
    return int(m.group(1)) if m else None


def judge_check(nat, total, dc: int, worn: int = 0) -> tuple[bool, int, str]:
    """A check or a save against its DC (2024 rules): the total, less 2 per Exhaustion level, must reach the DC; a natural 20 or 1
    changes nothing. (success, total counted, a word for the GM about the natural 20 or 1 or "")."""
    counted = int(total) - 2 * worn
    ok = counted >= dc
    word = ""
    if nat == 20 and not ok:
        word = "un 20 naturel ne réussit pas tout seul un test ni une sauvegarde"
    elif nat == 1 and ok:
        word = "un 1 naturel ne rate pas tout seul un test ni une sauvegarde"
    return ok, counted, word


# ---------------------------------------------------------------- coins ----
COIN_CP = {"pp": 1000, "po": 100, "pe": 50, "pa": 10, "pc": 1}


def purse_of(state: dict, sheet: dict) -> dict:
    """A character's coins: the table's count this game, else its sheet's."""
    own = (state.get("argent") or {}).get(sheet.get("nom")) or {}
    out = {}
    for k in ("po", "pa", "pc"):
        v = own.get(k, sheet.get(k))
        out[k] = int(v) if isinstance(v, (int, float)) and v >= 0 else 0
    return out


def cp(purse: dict) -> int:
    return sum(int(purse.get(k) or 0) * COIN_CP[k] for k in ("po", "pa", "pc"))


def said_cp(v) -> int | None:
    """An "or" intent in copper pieces: a number is gold pieces (-15, 2.5), a dict says its coins ({"po": -1, "pa": 5}). None if unreadable."""
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return int(round(v * 100))
    if isinstance(v, str):
        try:
            return int(round(float(v.replace(",", ".").replace(" ", "")) * 100))
        except ValueError:
            return None
    if isinstance(v, dict):
        total, seen = 0, False
        for k, n in v.items():
            k = fold(k)[:2]
            if k in COIN_CP and isinstance(n, (int, float)) and not isinstance(n, bool):
                total += int(round(n * COIN_CP[k]))
                seen = True
        return total if seen else None
    return None


def change(purse: dict, delta: int) -> dict | None:
    """The purse after a gain or a payment (in copper pieces), None when it cannot pay. A gain adds its gold, silver and copper; a
    payment keeps as many of the purse's gold pieces as it can and gives the change in silver and copper, like a shopkeeper would."""
    po, pa, pc = (int(purse.get(k) or 0) for k in ("po", "pa", "pc"))
    if delta >= 0:
        return {"po": po + delta // 100, "pa": pa + (delta % 100) // 10, "pc": pc + delta % 10}
    total = po * 100 + pa * 10 + pc + delta
    if total < 0:
        return None
    new_po = min(po, total // 100)
    rest = total - 100 * new_po
    new_pc = rest % 10 + 10 * max(0, (min(pc, rest) - rest % 10) // 10)
    return {"po": new_po, "pa": (rest - new_pc) // 10, "pc": new_pc}


def coins_text(purse: dict) -> str:
    parts = [f"{purse.get(k, 0)} {w}" for k, w in (("po", "po"), ("pa", "pa"), ("pc", "pc")) if purse.get(k) or k == "po"]
    return " ".join(parts)


def amount_text(n: int) -> str:
    n = abs(n)
    return " ".join(x for x in (f"{n // 100} po" if n >= 100 else "", f"{(n % 100) // 10} pa" if (n % 100) // 10 else "", f"{n % 10} pc" if n % 10 else "") if x) or "0 po"


# ---------------------------------------------------------------- things ----
def entries(v) -> list[dict]:
    """The things an intent names: "Potion de soins", ["Corde", {"nom": "Potion de soins", "qte": 2, "fiche": ...}] → [{"nom", "qte", ...}]."""
    if isinstance(v, (str, dict)):
        v = [v]
    out = []
    for e in v if isinstance(v, list) else []:
        if isinstance(e, str) and e.strip():
            out.append({"nom": e.strip()[:80], "qte": 1})
        elif isinstance(e, dict) and str(e.get("nom") or "").strip():
            try:
                q = int(e.get("qte", 1))
            except (TypeError, ValueError):
                q = 1
            out.append({**e, "nom": str(e["nom"]).strip()[:80], "qte": q})
    return out


ARTICLE = re.compile(r"^(?:une? de mes |une? de ses |l'une de mes |ma |mon |mes |sa |son |une? |la |le |les |l'|des |du |de la |my |a |an |the |one of my )+")


def _loose(text) -> str:
    """A name compared loosely: folded, without an article in front nor the plural's s (« une de mes potions de soins » → « potion de soin »)."""
    return " ".join(w[:-1] if len(w) > 3 and w.endswith(("s", "x")) else w for w in ARTICLE.sub("", fold(text)).split())


def carried(sheet: dict, name: str) -> dict | None:
    """The thing of that name in the character's bag (« inventaire »): the same name, else one that starts with it (« Potion de soins »
    finds « Potion de soins (2d4 + 2) »), articles and plurals aside."""
    bag = [i for i in sheet.get("inventaire") or [] if isinstance(i, dict) and i.get("nom")]
    k = fold(name)
    found = next((i for i in bag if fold(i["nom"]) == k), None) or next((i for i in bag if fold(i["nom"]).startswith(k) or k.startswith(fold(i["nom"]))), None)
    if found or not k:
        return found
    k = _loose(name)
    return next((i for i in bag if _loose(i["nom"]) == k), None) or next((i for i in bag if k and (_loose(i["nom"]).startswith(k) or k.startswith(_loose(i["nom"])))), None)


DRINK = [re.compile(p) for p in (r"^je fais boire (?P<item>.+?) a (?P<to>[^,.(]+?)(?: \(action bonus\))?\s*[.!]*$",
                                 r"^i give (?P<item>.+?) to (?P<to>[^,.(]+?) to drink(?: \(bonus action\))?\s*[.!]*$",
                                 r"^je bois (?P<item>.+?)(?: \(action bonus\))?\s*[.!]*$", r"^i drink (?P<item>.+?)(?: \(bonus action\))?\s*[.!]*$")]


def drink_said(text) -> tuple[str, str | None] | None:
    """« Je bois ma potion de soins (action bonus). », « Je fais boire Potion de soins à Lysa » (the bag's buttons, or said): (the
    thing, to whom or None)."""
    f = fold(text).strip()
    for rx in DRINK:
        m = rx.match(f)
        if m:
            return m.group("item").strip(), (m.groupdict().get("to") or "").strip() or None
    return None


HEAL_ROLL = re.compile(r"^(?:soins?|soin|healing|heal)\b|potion de soin|potion of healing|second souffle|second wind")
