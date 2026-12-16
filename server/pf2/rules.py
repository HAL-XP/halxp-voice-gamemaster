"""The Pathfinder 2e rules the table keeps itself (step 2 of docs/plan_pathfinder.md), from the Remaster books' text
(runtime/pf2/raw, Player Core chapters 8-9 and the conditions appendix; checked on 4 Dec 2026):

- Degrees of success: meet or beat the DC = success; beat it by 10 = critical success; miss it by 10 = critical failure. A natural
  20 makes the result one degree better, a natural 1 one degree worse (Player Core p. 401).
- Proficiency bonus: untrained 0; trained, expert, master, legendary = level + 2, 4, 6, 8 (p. 11).
- Multiple attack penalty: the second attack of a turn -5, the third and later -10; with an agile weapon -4 and -8; it counts every
  check with the attack trait, on the creature's own turn only (p. 402).
- Actions: 3 and a reaction at the start of each turn; slowed N takes N of them, stunned N takes N then drops by what it took (and
  overrides slowed), quickened gives 1 more (pp. 446).
- Frightened N: drops by 1 at the end of each of the creature's turns (p. 444).
- At 0 hit points a character is knocked out: dying 1 (2 on a critical hit), plus its wounded value; unconscious; it moves in the
  initiative to just before the turn that dropped it (p. 410). Damage while dying: dying +1 (+2 on a critical). At the start of each
  of its turns, a recovery check: flat check, DC 10 + dying; critical success -2, success -1, failure +1, critical failure +2
  (p. 411). Dying 4 (less its doomed value) kills. Back to 1 hit point or more, or dying down to 0: no longer dying, wounded +1.
- Hero Points: at most 3; spending all of them when dying would rise stabilises at 0 hit points without more wounded (p. 413).
- Conditions with a value (Player Core pp. 442-447): frightened N and sickened N, a status penalty to all checks and DCs; clumsy N
  (Dexterity: AC, Reflex, ranged attacks, Acrobatics, Stealth, Thievery), enfeebled N (Strength: melee attacks, Athletics, damage),
  drained N (Constitution: Fortitude; and level x N hit points off the maximum), stupefied N (Intelligence, Wisdom, Charisma: Will,
  Perception, spell attacks and DCs); fatigued -1 status to AC and saves; unconscious -4 status to AC, Perception and Reflex. Status
  penalties do not add up: the worst counts. Off-guard -2 circumstance to AC (prone, grabbed, restrained, unconscious make it); prone
  -2 circumstance to attack rolls (pp. 443-446, 'Bonuses and penalties' p. 399).
- A Strike against a creature whose stat block the table knows: its degree against the creature's AC, the AC lowered by the
  creature's own conditions (off-guard, frightened...); a critical hit doubles the damage (p. 404).
- A Hero Point rerolls a check (the second result stands); all of them, at least 1, save a dying character (p. 413).
- Rest of 8 hours: hit points back equal to Constitution modifier (at least 1) times level; fatigued gone; doomed and drained -1;
  spell slots back with the daily preparations (p. 439; GM Core p. 42).

- Hunt Prey (Player Core p. 154): one creature at a time, until the next daily preparations. Hunter's edge: flurry, the multiple attack
  penalty against the prey -3/-6 (agile -2/-4), with Masterful Hunter and a master weapon -2/-4 (agile -1/-2); precision, the first hit
  on the prey in a round deals 1d8 precision damage more (2d8 at 11th, 3d8 at 19th; Masterful Hunter: the second hit 1d8, at 19th 2d8 and
  a third 1d8); outwit, +2 circumstance to Deception, Intimidation, Stealth and Recall Knowledge against the prey (+4 with Masterful Hunter
  and master in that skill), +1 to AC against its attacks (+2 with master armour).
- Compositions (Player Core p. 97): one composition spell a turn, one active at a time (a new one ends the last). Courageous Anthem
  (p. 370): 1 round, the bard and its allies +1 status to attack rolls, damage rolls and saves against fear.
- Focus spells (p. 298): 1 Focus Point; a composition or hex cantrip none; not castable above half the level rounded up. Hexes (p. 181):
  one a turn, a second one fails and its actions are lost.

Same interface as server/rules.py (on_state, on_roll, asked_by_table, rest, on_cast, concentration_spells, concentrating), over the
same state: "etats" (conditions per name, French: « effrayé 2 », « mourant 1 »), "pv", "jets", "combat"; plus "pf2" for what only
these rules keep (actions left, attacks made this turn, hero points). Every function returns the lines to tell the GM."""
import re
import unicodedata

DEGREES = ["echec_critique", "echec", "reussite", "reussite_critique"]
DEGREE_FR = {"echec_critique": "échec critique", "echec": "échec", "reussite": "réussite", "reussite_critique": "réussite critique"}
RANKS = {"non qualifié": 0, "qualifié": 2, "expert": 4, "maître": 6, "légendaire": 8}
RECOVERY = "Test de récupération"
LABELS = {"fr": {"recovery": "Test de récupération (test nu DD {dc})"}, "en": {"recovery": "Recovery check (flat check DC {dc})"}}


def fold(text) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", str(text or "")) if unicodedata.category(c) != "Mn").casefold().replace("’", "'").strip()


# ---------------------------------------------------------------------------------------------------------------- numbers ----
def degree(total: int, dc: int, natural: int | None = None) -> str:
    """The degree of success of a check (natural: the d20's own face, for the natural 20 and natural 1 rule)."""
    step = 3 if total >= dc + 10 else 2 if total >= dc else 0 if total <= dc - 10 else 1
    if natural == 20:
        step = min(3, step + 1)
    elif natural == 1:
        step = max(0, step - 1)
    return DEGREES[step]


def proficiency(level: int, rank: str | int) -> int:
    """The proficiency bonus: rank as a word (« expert ») or as 0-4 (untrained to legendary)."""
    if isinstance(rank, int):
        return 0 if rank <= 0 else level + 2 * min(rank, 4)
    extra = RANKS.get(fold(rank).replace("maitre", "maître").replace("legendaire", "légendaire").replace("qualifie", "qualifié"), 0)
    return level + extra if extra else 0


def attack_penalty(attacks_before: int, agile: bool = False) -> int:
    """The multiple attack penalty of an attack, given how many attacks came before it this turn."""
    if attacks_before <= 0:
        return 0
    return (-4 if agile else -5) if attacks_before == 1 else (-8 if agile else -10)


def flurry_penalty(attacks_before: int, agile: bool = False, masterful: bool = False) -> int:
    """The ranger's flurry edge against its prey (Player Core p. 154): -3/-6 (agile -2/-4); Masterful Hunter with a master weapon -2/-4 (agile -1/-2)."""
    if attacks_before <= 0:
        return 0
    second, third = ((-1, -2) if agile else (-2, -4)) if masterful else ((-2, -4) if agile else (-3, -6))
    return second if attacks_before == 1 else third


PRECISION = ((19, "3d8"), (11, "2d8"), (1, "1d8"))          # the first hit on the prey in a round (Player Core p. 154)
PRECISION_MASTER = {19: ["2d8", "1d8"], 17: ["1d8"]}          # Masterful Hunter: the second hit (and at 19th the third)


def precision_die(level: int, nth: int, masterful: bool) -> str | None:
    """The precision dice of the nth hit (1, 2, 3...) on the prey this round, or None."""
    if nth == 1:
        return next(d for lv, d in PRECISION if level >= lv)
    more = next((v for lv, v in sorted(PRECISION_MASTER.items(), reverse=True) if level >= lv), []) if masterful else []
    return more[nth - 2] if 0 <= nth - 2 < len(more) else None


def prey(state: dict, name: str) -> str | None:
    """The creature a ranger hunts (Hunt Prey), by its token's name."""
    return ((state.get("pf2") or {}).get("proie") or {}).get(name)


def _same(a, b) -> bool:
    return bool(a) and bool(b) and fold(a) == fold(b)


ANTHEM = ("hymne de courage", "courageous anthem")


def anthem(state: dict) -> str | None:
    """The bard whose Courageous Anthem is active, if any."""
    for bard, c in ((state.get("pf2") or {}).get("composition") or {}).items():
        if isinstance(c, dict) and fold(c.get("sort")) in ANTHEM:
            return bard
    return None


def _turn_key(state: dict) -> str | None:
    fight = state.get("combat") if isinstance(state.get("combat"), dict) else {}
    return f"{fight.get('round')}|{fight.get('tour')}" if fight.get("tour") else None


# ------------------------------------------------------------------------------------------- conditions with a value ----
SKILL_ABILITY = {"acrobatie": "DEX", "acrobatics": "DEX", "arcanes": "INT", "arcana": "INT", "athletisme": "FOR", "athletics": "FOR",
                 "artisanat": "INT", "crafting": "INT", "supercherie": "CHA", "deception": "CHA", "diplomatie": "CHA", "diplomacy": "CHA",
                 "intimidation": "CHA", "connaissance": "INT", "lore": "INT", "medecine": "SAG", "medicine": "SAG", "nature": "SAG",
                 "occultisme": "INT", "occultism": "INT", "representation": "CHA", "performance": "CHA", "religion": "SAG", "societe": "INT",
                 "society": "INT", "discretion": "DEX", "stealth": "DEX", "survie": "SAG", "survival": "SAG", "larcin": "DEX", "thievery": "DEX"}
SAVE_ABILITY = {"vigueur": "CON", "fortitude": "CON", "reflexes": "DEX", "reflex": "DEX", "volonte": "SAG", "will": "SAG"}
BY_ABILITY = {"FOR": "affaibli", "DEX": "maladroit", "CON": "draine", "INT": "stupefie", "SAG": "stupefie", "CHA": "stupefie", "INT_SAG_CHA": "stupefie"}
OFF_GUARD = ("pris au depourvu", "a terre", "agrippe", "entrave", "inconscient", "off-guard", "prone", "grabbed", "restrained", "unconscious")
# the English names a table in English writes
EN_COND = {"frightened": "effraye", "sickened": "malade", "clumsy": "maladroit", "enfeebled": "affaibli", "drained": "draine",
           "stupefied": "stupefie", "fatigued": "fatigue", "unconscious": "inconscient", "prone": "a terre"}
# Maneuvers with the attack trait (Player Core pp. 233-234): they count toward the multiple attack penalty like a Strike
ATTACK_SKILL_ACTIONS = ("saisir", "agripper", "pousser", "croc-en-jambe", "croc en jambe", "desarmer", "repositionner", "grapple", "shove", "trip",
                        "disarm", "reposition")


def _cond_values(conds: list[str]) -> dict[str, int]:
    """{folded French name: value} of a creature's conditions (« Effrayé 2 » -> {"effraye": 2}; no value -> 1)."""
    out = {}
    for c in conds or []:
        f = fold(c)
        name = re.sub(r"\s*\d+\s*$", "", f).strip()
        name = EN_COND.get(name, name)
        out[name] = max(out.get(name, 0), _value(c))
    return out


def penalties(conds: list[str], kind: str, ability: str | None = None) -> tuple[int, list[str]]:
    """The penalty conditions put on a roll or a defence, and why (French). kind: "attaque", "test", "sauvegarde", "perception", "ca",
    "dd", "degats"; ability: the attribute the roll uses (FOR, DEX, CON, INT, SAG, CHA) when known. Status penalties: the worst one;
    circumstance penalties: the worst one; the two add up."""
    v = _cond_values(conds)
    status: list[tuple[int, str]] = []
    if kind != "degats":
        for word, label in (("effraye", "effrayé"), ("malade", "malade")):
            if v.get(word):
                status.append((v[word], f"{label} {v[word]}"))
    word = BY_ABILITY.get(ability or "")
    if word and v.get(word) and (kind != "degats" or ability == "FOR"):
        label = {"affaibli": "affaibli", "maladroit": "maladroit", "draine": "drainé", "stupefie": "stupéfié"}[word]
        status.append((v[word], f"{label} {v[word]}"))
    if kind == "ca" and v.get("maladroit") and ability != "DEX":
        status.append((v["maladroit"], f"maladroit {v['maladroit']}"))
    if v.get("fatigue") and kind in ("ca", "sauvegarde"):
        status.append((1, "fatigué"))
    if v.get("inconscient") and (kind in ("ca", "perception") or (kind == "sauvegarde" and ability == "DEX")):
        status.append((4, "inconscient"))
    circ: list[tuple[int, str]] = []
    if kind == "ca" and any(any(k.startswith(w) for w in OFF_GUARD) for k in v):
        circ.append((2, "pris au dépourvu"))
    if kind == "attaque" and v.get("a terre"):
        circ.append((2, "à terre"))
    worst = max(status, default=(0, "")), max(circ, default=(0, ""))
    return -(worst[0][0] + worst[1][0]), [w for n, w in worst if n]


def roll_kind(label: str, weapon_ability: str | None = None) -> tuple[str | None, str | None]:
    """What a roll is, from its name: (kind, attribute) for penalties(); (None, None) for a roll conditions do not touch (a flat check,
    damage, a recovery check)."""
    f = fold(label)
    if re.search(r"\b(test nu|flat|recuperation|recovery|degats|damage|initiative de l'ennemi)\b", f):
        return None, None
    if re.search(r"\b(attaque de sort|spell attack)\b", f):
        return "attaque", "INT_SAG_CHA"
    for word, ab in SAVE_ABILITY.items():
        if re.search(rf"\b{word}\b", f) and re.search(r"\b(sauvegarde|jet|save|saving)\b", f):
            return "sauvegarde", ab
    for word, ab in SKILL_ABILITY.items():
        if re.search(rf"\b{re.escape(word)}\b", f):
            return "test", ab
    if re.search(r"\b(perception|initiative)\b", f):
        return "perception", "SAG"
    if re.search(r"\b(attaque|frappe|attack|strike)\b", f):
        return "attaque", weapon_ability
    return None, None


def is_attack(label: str) -> bool:
    """A check with the attack trait: a Strike, a spell attack, or a maneuver (Grapple, Shove, Trip, Disarm, Reposition)."""
    f = fold(label)
    return bool(re.search(r"\b(attaque|frappe|attack|strike)\b", f)) or any(w in f for w in ATTACK_SKILL_ACTIONS)


BEASTS = None          # tests: a function name -> stat block; at the table, the table's own (server/app.py Table.beast_of)


def _table(state: dict | None):
    """The table this request is about (server/app.py's `table`, a context variable), only when it is the one whose state this is."""
    try:
        from server import app as _app
        found = _app.table._table()
    except Exception:
        return None
    return found if state is None or getattr(found, "state", None) is state else None


def beast(name: str, state: dict | None = None) -> dict | None:
    """The stat block of a creature on the map, by its token's name."""
    if not name:
        return None
    if BEASTS is not None:
        return BEASTS(name)
    tb = _table(state)
    try:
        return tb.beast_of(name) if tb else None
    except Exception:
        return None


def target_of(label: str, roll: dict) -> str | None:
    if roll.get("cible"):
        return str(roll["cible"])
    m = re.search(r"\b(?:contre|sur|against|vs\.?)\s+(.+?)\s*(?:\(|,|$)", str(label or ""), re.I)
    return m.group(1).strip() if m else None


def armor_class(state: dict, target: str) -> tuple[int, list[str]] | None:
    """A creature's AC as it stands: its stat block's, lowered by its conditions (off-guard, frightened, clumsy...)."""
    b = beast(target, state)
    if not b or not isinstance(b.get("ca"), (int, float)):
        return None
    n, why = penalties(_conds(state, target), "ca", "DEX")
    return int(b["ca"]) + n, why


def _value(cond: str) -> int:
    m = re.search(r"(\d+)", cond or "")
    return int(m.group(1)) if m else 1


def _conds(state: dict, name: str) -> list[str]:
    return list(((state.get("etats") or {}).get(name)) or [])


def _set_conds(state: dict, name: str, conds: list[str]) -> None:
    etats = dict(state.get("etats") or {})
    if conds:
        etats[name] = conds
    else:
        etats.pop(name, None)
    state["etats"] = etats


def condition(state: dict, name: str, word: str) -> int:
    """The value of a condition a creature has (0 when it has none): word is its folded start, « mourant », « effraye »..."""
    for c in _conds(state, name):
        if fold(c).startswith(word):
            return _value(c)
    return 0


def set_condition(state: dict, name: str, word: str, label: str, value: int) -> None:
    """Sets (or removes, at 0) a valued condition: label is its French name as the screens show it (« mourant »)."""
    conds = [c for c in _conds(state, name) if not fold(c).startswith(word)]
    if value > 0:
        conds.append(f"{label} {value}")
    _set_conds(state, name, conds)


def _flag(state: dict, name: str, word: str, label: str, on: bool) -> None:
    conds = [c for c in _conds(state, name) if not fold(c).startswith(word)]
    _set_conds(state, name, conds + ([label] if on else []))


def actions_at_turn_start(state: dict, name: str) -> tuple[int, list[str]]:
    """Actions a creature gets as its turn starts, and why: 3, less slowed or stunned (stunned then drops), plus 1 when quickened."""
    why, n = [], 3
    stunned, slowed = condition(state, name, "etourdi"), condition(state, name, "ralenti")
    if stunned:
        lost = min(3, stunned)
        n -= lost
        why.append(f"étourdi {stunned} : {lost} action{'s' if lost > 1 else ''} perdue{'s' if lost > 1 else ''}")
        set_condition(state, name, "etourdi", "étourdi", stunned - lost)
        if slowed > lost:          # stunned overrides slowed; the actions it took count toward slowed's
            n -= slowed - lost
            why.append(f"ralenti {slowed}")
    elif slowed:
        n -= min(3, slowed)
        why.append(f"ralenti {slowed}")
    if any(fold(c).startswith("accelere") for c in _conds(state, name)):
        n += 1
        why.append("accéléré : une action de plus")
    return max(0, n), why


# ------------------------------------------------------------------------------------------------------- the table's work ----
def _hp(h) -> float | None:
    return float(h["pv"]) if isinstance(h, dict) and isinstance(h.get("pv"), (int, float)) else None


def _pcs(state: dict) -> set[str]:
    fight = state.get("combat") if isinstance(state.get("combat"), dict) else {}
    pcs = {e.get("nom") for e in fight.get("initiative") or [] if isinstance(e, dict) and e.get("pj")}
    return pcs | set((state.get("pf2") or {}).get("pj") or [])


def _knock_out(state: dict, name: str, by: str | None, crit: bool) -> str:
    """A character drops to 0 hit points: dying 1 (2 on a critical) plus its wounded value, unconscious, moved before the turn that dropped it."""
    wounded = condition(state, name, "blesse")
    dying = (2 if crit else 1) + wounded
    set_condition(state, name, "mourant", "mourant", dying)
    _flag(state, name, "inconscient", "inconscient", True)
    fight = state.get("combat") if isinstance(state.get("combat"), dict) else {}
    order = list(fight.get("initiative") or [])
    me = next((e for e in order if isinstance(e, dict) and e.get("nom") == name), None)
    if me and by and by != name and any(isinstance(e, dict) and e.get("nom") == by for e in order):
        order.remove(me)
        order.insert(next(i for i, e in enumerate(order) if isinstance(e, dict) and e.get("nom") == by), me)
        state["combat"] = {**fight, "initiative": order}
    return (f"{name} tombe à 0 point de vie : mourant {dying}" + (f" (dont blessé {wounded})" if wounded else "") + ", inconscient"
            + (f", et passe juste avant {by} dans l'ordre du combat" if me and by and by != name else "") + "."
            + (" Mourant 4 ou plus : il meurt." if dying >= 4 - condition(state, name, "condamne") else ""))


def _dead_at(state: dict, name: str) -> int:
    return 4 - condition(state, name, "condamne")


def _lose_dying(state: dict, name: str, why: str) -> str:
    set_condition(state, name, "mourant", "mourant", 0)
    wounded = condition(state, name, "blesse") + 1
    set_condition(state, name, "blesse", "blessé", wounded)
    return f"{name} {why} : il n'est plus mourant, et devient blessé {wounded}."


def on_state(state: dict, before: dict, turn_no: int, war_casters: set[str] = frozenset(), lang: str = "fr") -> list[str]:
    """After the GM changed the state. Hit points kept between 0 and the maximum; a character dropping to 0 is knocked out; damage
    while dying raises dying; healing ends it; dying at its limit kills; a turn that ends lowers frightened; a turn that starts gives
    its actions (slowed, stunned, quickened) and asks a dying character its recovery check."""
    lines, pcs = [], _pcs(state)
    pf = dict(state.get("pf2") or {})
    crit = set(pf.pop("critique", []) or [])          # the GM marks a critical hit or a critical failed save: « "pf2": {"critique": [noms]} »
    hit = set(pf.pop("touche", []) or [])          # and a blow on a character already at 0: « "pf2": {"touche": [noms]} »
    by = (state.get("combat") or {}).get("tour") if isinstance(state.get("combat"), dict) else None
    for who_, n in list((pf.get("heroisme") or {}).items()):          # Hero Points: 3 at most, never below 0 (Player Core p. 413)
        if not isinstance(n, int) or not 0 <= n <= 3:
            try:
                fixed = max(0, min(3, int(n)))
            except (TypeError, ValueError):
                fixed = 0
            pf["heroisme"] = {**pf["heroisme"], who_: fixed}
            if isinstance(n, (int, float)) and n > 3:
                lines.append(f"{who_} : 3 points d'héroïsme au plus, la table garde 3.")
    old_pv = before.get("pv") or {}
    for name, h in (state.get("pv") or {}).items():
        if isinstance(h, dict) and isinstance(h.get("pv"), (int, float)) and isinstance(h.get("max"), (int, float)):
            if h["pv"] > h["max"]:
                lines.append(f"{name} : soins plafonnés à son maximum, {h['max']:g} points de vie (la table a corrigé {h['pv']:g}).")
                h["pv"] = h["max"]
            elif h["pv"] < 0:
                h["pv"] = 0
        now, was = _hp(h), _hp(old_pv.get(name))
        if now is None or was is None or name not in pcs:
            continue
        dying = condition(state, name, "mourant")
        if now <= 0 < was:
            lines.append(_knock_out(state, name, by, name in crit))
        elif now > 0 >= was and (dying or any(fold(c).startswith("inconscient") for c in _conds(state, name))):
            _flag(state, name, "inconscient", "inconscient", False)
            lines.append(_lose_dying(state, name, "reprend des points de vie et revient à lui") if dying else f"{name} reprend des points de vie et revient à lui.")
        elif now <= 0 and dying and (name in hit or name in crit):          # hit points cannot go under 0: the GM says the blow landed
            up = 2 if name in crit else 1
            set_condition(state, name, "mourant", "mourant", dying + up)
            lines.append(f"{name} est touché alors qu'il est mourant{' (coup critique)' if up == 2 else ''} : mourant {dying + up}.")
        d = condition(state, name, "mourant")
        if d and d >= _dead_at(state, name):
            set_condition(state, name, "mourant", "mourant", 0)
            _flag(state, name, "mort", "mort", True)
            lines.append(f"{name} atteint mourant {d} : {name} meurt.")
    fight = state.get("combat") if isinstance(state.get("combat"), dict) else {}
    turn = fight.get("tour")
    was_turn = (before.get("combat") or {}).get("tour") if isinstance(before.get("combat"), dict) else None
    if turn != was_turn:
        if was_turn:
            fear = condition(state, was_turn, "effraye")
            if fear:
                set_condition(state, was_turn, "effraye", "effrayé", fear - 1)
                lines.append(f"Fin du tour de {was_turn} : effrayé {fear} devient " + (f"effrayé {fear - 1}." if fear > 1 else "rien, la peur passe."))
        pf["attaques"] = {}
        comp = dict(pf.get("composition") or {})
        if turn and isinstance(comp.get(turn), dict) and comp[turn].get("depuis") != f"{fight.get('round')}|{turn}":          # 1 round: to the start of the bard's next turn
            lines.append(f"Début du tour de {turn} : sa composition {comp[turn].get('sort')} prend fin.")
            comp.pop(turn)
            pf["composition"] = comp
        if turn:
            n, why = actions_at_turn_start(state, turn)
            pf["actions"] = {turn: n}
            if why:
                lines.append(f"Tour de {turn} : {n} action{'s' if n != 1 else ''} ({', '.join(why)}).")
            dying = condition(state, turn, "mourant")
            if dying and turn in pcs:
                dc = 10 + dying
                state["jets"] = [a for a in state.get("jets") or [] if not (a.get("regle") == "recuperation" and a.get("qui") == turn)] + [
                    {"qui": turn, "jet": LABELS.get(lang, LABELS["fr"])["recovery"].format(dc=dc), "de": "d20", "t": turn_no, "regle": "recuperation", "dd": dc}]
                lines.append(f"{turn} commence son tour mourant {dying} : la table lui a demandé son test de récupération (test nu DD {dc}) ; c'est tout son tour.")
    state["pf2"] = pf
    return lines


def asked_by_table(state: dict, ask: dict) -> bool:
    label, name = fold(ask.get("jet")), ask.get("qui")
    return ("recuperation" in label or "recovery" in label) and any(a.get("regle") == "recuperation" and a.get("qui") == name for a in state.get("jets") or [])


def on_roll(state: dict, who: str | None, roll: dict | None) -> list[str]:
    """A roll from a screen. A recovery check moves dying by its degree. An attack counts toward the multiple attack penalty (the
    table says which applies when the screen did not take it). A roll the table or the GM asked with a DC gets its degree of success."""
    if not roll:
        return []
    name = str(roll.get("qui") or who or "")
    label = fold(roll.get("jet"))
    try:
        die, total = int(roll.get("resultat")), int(roll.get("total", roll.get("resultat")))
    except (TypeError, ValueError):
        return []
    lines = []
    asked = next((a for a in state.get("jets") or [] if a.get("qui") == name and a.get("regle") == "recuperation"), None)
    if asked and ("recuperation" in label or "recovery" in label):
        dying, dc = condition(state, name, "mourant"), int(asked["dd"])
        state["jets"] = [a for a in state.get("jets") or [] if a is not asked]
        if not dying:
            return []
        deg = degree(die, dc, die)
        new = dying + {"reussite_critique": -2, "reussite": -1, "echec": 1, "echec_critique": 2}[deg]
        if new <= 0:
            lines.append(_lose_dying(state, name, f"réussit son test de récupération ({die} contre DD {dc}, {DEGREE_FR[deg]})") + " Il reste inconscient à 0 point de vie.")
        elif new >= _dead_at(state, name):
            set_condition(state, name, "mourant", "mourant", 0)
            _flag(state, name, "mort", "mort", True)
            lines.append(f"Test de récupération de {name} : {die} contre DD {dc}, {DEGREE_FR[deg]}. Mourant {new} : {name} meurt"
                         + (" (sauf s'il dépense tous ses points d'héroïsme pour se stabiliser)." if heroes(state, name) else "."))
        else:
            set_condition(state, name, "mourant", "mourant", new)
            lines.append(f"Test de récupération de {name} : {die} contre DD {dc}, {DEGREE_FR[deg]}. Il est maintenant mourant {new}.")
        return lines
    pf = dict(state.get("pf2") or {})
    fight = state.get("combat") if isinstance(state.get("combat"), dict) else {}
    if re.search(r"\b(heroisme|hero point)", label):          # a reroll paid with a Hero Point (the screen's button says so in the roll's name)
        n = heroes(state, name)
        if n:
            pf["heroisme"] = {**(pf.get("heroisme") or {}), name: n - 1}
            state["pf2"] = pf
            lines.append(f"{name} dépense un point d'héroïsme pour relancer : le second résultat compte ({total}). Il lui en reste {n - 1}.")
        else:
            lines.append(f"{name} n'a plus de point d'héroïsme : cette relance ne compte pas, le premier résultat reste.")
            return lines
    attack = is_attack(label)
    reroll = bool(re.search(r"\b(heroisme|hero point)", label))
    if attack and not reroll and fight.get("tour") == name:          # a reroll is the same attack again: it does not count twice
        made = dict(pf.get("attaques") or {})
        before = made.get(name, 0)
        made[name] = before + 1
        pf["attaques"] = made
        state["pf2"] = pf
        left = (pf.get("actions") or {}).get(name)
        if isinstance(left, int) and before + 1 > left:
            lines.append(f"{name} : {before + 1}e attaque de son tour, mais il n'avait que {left} action{'s' if left > 1 else ''} ce tour-ci : "
                         "elle ne compte pas, sauf si une capacité lui en donne une de plus.")
        if before:
            agile = bool(roll.get("agile"))
            pen, edge = attack_penalty(before, agile), ""
            p2 = (sheet_of(name, state).get("pf2") or {})
            if p2.get("avantage") == "deluge" and _same(target_of(str(roll.get("jet") or ""), roll), prey(state, name)):          # flurry against the prey
                pen, edge = flurry_penalty(before, agile, bool(p2.get("chasseur_accompli")) and max((p2.get("rangs_armes") or {}).values(), default=0) >= 3), " (Déluge contre sa proie)"
            if "pam" not in roll and "penalite" not in label and "penalty" not in label:          # the Pathfinder sheet takes it itself and says so in the roll's name
                lines.append(f"{name} : {before + 1}e attaque de son tour, pénalité d'attaques multiples {pen}{' (arme agile)' if agile else ''}{edge} : "
                             f"{total} devient {total + pen}.")
                total += pen
    kind, ability = roll_kind(label)
    if kind and not re.search(r"\b(etats|conditions)\b", label):          # the sheet counts its conditions and says so in the roll's name
        pen, why = penalties(_conds(state, name), kind, ability)
        if pen:
            lines.append(f"{name} : {', '.join(why)}, {pen} au jet : {total} devient {total + pen}.")
            total += pen
    bard, pcs = anthem(state), _pcs(state)
    damage = bool(re.search(r"\b(degats|damage)\b", label))
    if bard and (name in pcs or name == bard) and not re.search(r"\b(hymne|anthem)\b", label):          # Courageous Anthem: +1 status to attacks, damage, saves against fear
        if attack or damage or (kind == "sauvegarde" and re.search(r"\b(peur|fear|effroi|terreur)", label)):
            lines.append(f"{name} : Hymne de courage de {bard}, +1 de statut : {total} devient {total + 1}.")
            total += 1
    p2 = (sheet_of(name, state).get("pf2") or {}) if prey(state, name) else {}
    if p2.get("avantage") == "ruse" and kind == "test" and not attack:          # outwit: +2 circumstance against the prey (+4 with Masterful Hunter and master in the skill)
        skill = next((w for w in ("supercherie", "deception", "intimidation", "discretion", "stealth", "se souvenir", "recall knowledge") if w in label), None)
        if skill and (prey(state, name) and fold(prey(state, name)) in label or _same(roll.get("cible"), prey(state, name)) or skill in ("se souvenir", "recall knowledge")):
            fr = {"supercherie": "Supercherie", "deception": "Supercherie", "intimidation": "Intimidation", "discretion": "Discrétion", "stealth": "Discrétion"}.get(skill)
            up = 4 if p2.get("chasseur_accompli") and fr and int((p2.get("competences") or {}).get(fr, 0)) >= 3 else 2
            lines.append(f"{name} : Ruse contre sa proie ({prey(state, name)}), +{up} de circonstance : {total} devient {total + up}.")
            total += up
    if damage and name in ((state.get("pf2") or {}).get("precision_due") or {}):          # the precision dice the table asked are in this damage: asked once
        pf = dict(state.get("pf2") or {})
        pf["precision_due"] = {k: v for k, v in pf["precision_due"].items() if k != name}
        state["pf2"] = pf
    ask = next((a for a in state.get("jets") or [] if a.get("qui") == name and a.get("dd") and a.get("regle") != "recuperation"
                and fold(a.get("jet"))[:6] == label[:6]), None)
    dc = int(ask["dd"]) if ask else (int(m.group(1)) if (m := re.search(r"\b(?:dd|dc) (\d+)", label)) else None)
    nat = " (20 naturel : un degré de mieux)" if die == 20 else " (1 naturel : un degré de moins)" if die == 1 else ""
    if dc is not None:
        deg, better = degree(total, dc, die), ""
        if kind == "sauvegarde":          # Battle Hardened, Evasive Reflexes, Resolute Faith...: a degree one better for that save (the sheet's "ameliore")
            save = next((k for k, ab in (("vigueur", "CON"), ("reflexes", "DEX"), ("volonte", "SAG")) if ab == ability), None)
            up = ((sheet_of(name, state).get("pf2") or {}).get("ameliore") or {}).get(save) or []
            if deg in up and deg in ("reussite", "echec_critique"):
                deg, better = ("reussite_critique", "réussite devenue réussite critique") if deg == "reussite" else ("echec", "échec critique devenu échec")
        lines.append(f"{name} : {total} contre DD {dc}, {DEGREE_FR[deg]}{nat}" + (f" ({better}, capacité de classe)" if better else "") + ".")
    elif attack and not re.search(r"\b(saisir|agripper|pousser|croc|desarmer|repositionner|grapple|shove|trip|disarm|reposition)", label):
        target = target_of(str(roll.get("jet") or ""), roll)
        ac = armor_class(state, target) if target else None
        if ac:
            value, why = ac
            deg = degree(total, value, die)
            lines.append(f"{name} : {total} contre CA {value} de {target}" + (f" ({', '.join(why)} compris)" if why else "") + f", {DEGREE_FR[deg]}{nat}"
                         + (" : coup critique, les dégâts sont doublés." if deg == "reussite_critique" else " : touché, demande les dégâts." if deg == "reussite"
                            else " : raté, pas de dégâts." ))
            p2 = sheet_of(name, state).get("pf2") or {}
            if deg in ("reussite", "reussite_critique") and p2.get("avantage") == "precision" and _same(target, prey(state, name)):          # precision edge
                pf = dict(state.get("pf2") or {})
                rnd = str(fight.get("round") or "")
                hits = dict(pf.get("precision_coups") or {})
                n = (hits.get(name) or {}).get("n", 0) + 1 if (hits.get(name) or {}).get("round") == rnd else 1
                hits[name] = {"round": rnd, "n": n}
                try:
                    level = int(sheet_of(name, state).get("niveau") or 1)
                except (TypeError, ValueError):
                    level = 1
                extra = precision_die(level, n, bool(p2.get("chasseur_accompli")))
                pf["precision_coups"] = hits
                if extra:
                    pf["precision_due"] = {**(pf.get("precision_due") or {}), name: extra}
                    lines.append(f"{name} : {'premier' if n == 1 else f'{n}e'} coup sur sa proie ce round, Précision : {extra} dégâts de précision en plus "
                                 "(la fiche les ajoute à son jet de dégâts ; rien contre une créature sans point faible).")
                state["pf2"] = pf
    return lines


def heroes(state: dict, name: str) -> int:
    return int(((state.get("pf2") or {}).get("heroisme") or {}).get(name, 0))


def spend_heroes_to_live(state: dict, name: str) -> str | None:
    """All the Hero Points (at least 1) when dying would rise: no longer dying, stable at 0 hit points, no wounded more."""
    n = heroes(state, name)
    if not n:
        return None
    pf = dict(state.get("pf2") or {})
    pf["heroisme"] = {**(pf.get("heroisme") or {}), name: 0}
    state["pf2"] = pf
    set_condition(state, name, "mourant", "mourant", 0)
    _flag(state, name, "mort", "mort", False)
    return f"{name} dépense ses {n} point{'s' if n > 1 else ''} d'héroïsme : il n'est plus mourant, stable à 0 point de vie, sans blessure de plus."


def rest(state: dict, kind: str, names: list, sheets: list[dict]) -> list[str]:
    """A night's rest (8 hours) the GM grants: hit points back (Constitution modifier, at least 1, times level), fatigued gone,
    doomed and drained -1, spell slots back (the daily preparations). Pathfinder has no short rest: 10 minutes are Treat Wounds."""
    if kind != "long":
        return []
    out, by = [], {fold(s.get("nom")): s for s in sheets}
    for name in names or []:
        sheet = by.get(fold(name))
        if not sheet:
            continue
        name = sheet["nom"]
        try:
            con, level = int((sheet.get("modificateurs") or {}).get("CON", 0)), int(sheet.get("niveau") or 1)
        except (TypeError, ValueError):
            con, level = 0, 1
        back = max(1, con) * level
        pv = dict(state.get("pv") or {})
        h = dict(pv.get(name) or {})
        top = h.get("max") or sheet.get("pv_max")
        if isinstance(h.get("pv"), (int, float)) and isinstance(top, (int, float)):
            h["pv"] = min(top, h["pv"] + back)
            pv[name] = h
            state["pv"] = pv
        for word, label in (("condamne", "condamné"), ("draine", "drainé")):
            v = condition(state, name, word)
            if v:
                set_condition(state, name, word, label, v - 1)
        _flag(state, name, "fatigue", "fatigué", False)
        (state.get("emplacements") or {}).pop(name, None)
        pf = dict(state.get("pf2") or {})
        for k in ("focalisation", "source", "proie", "composition", "precision_due", "precision_coups", "malefice"):          # Focus Points, the divine font's spells come back; the prey is lost (daily preparations)
            if name in (pf.get(k) or {}):
                pf[k] = {n: v for n, v in pf[k].items() if n != name}
        state["pf2"] = pf
        out.append(f"REPOS de 8 heures fait par la table pour {name} : {back} points de vie rendus, plus de fatigue, condamné et drainé baissent de 1, "
                   "sorts et points de focalisation rendus avec les préparatifs quotidiens. Ne les renvoie pas.")
    return out


# D&D's concentration has no place here (a Pathfinder effect is sustained with an action): the same calls, doing nothing
def concentration_spells(spells: list[dict], sheets: list[dict]) -> dict[str, str]:
    return {}


def concentrating(state: dict, name: str) -> str | None:
    return None


SHEETS = None          # tests: a function name -> character sheet; at the table, the table's own (server/app.py Table.sheet_of)
RANK_SAID = re.compile(r"\b(?:au |at )?(?:rang|rank)\s*(\d+)\b")


def sheet_of(name: str, state: dict | None = None) -> dict:
    if not name:
        return {}
    if SHEETS is not None:
        return SHEETS(name) or {}
    tb = _table(state)
    try:
        return (tb.sheet_of(name) or {}) if tb else {}
    except Exception:
        return {}


def spell_cast(text: str, known: list[dict]) -> tuple[dict, int | None] | None:
    """The spell a message casts (« Kyra lance Soins au rang 2 sur Ulf », « casts Force Bolt »): (the spell of the sheet, the rank said or None)."""
    f = fold(text)
    if not re.search(r"\b(?:je lance|lance|casts?|i cast)\b", f):
        return None
    best = None
    for sp in known:
        name = fold(sp.get("nom"))
        if name and re.search(r"\b(?:lance|casts?|cast)\s+(?:le sort |le |la |l'|the spell )?" + re.escape(name) + r"(?![\w'])", f):
            if not best or len(name) > len(fold(best.get("nom"))):
                best = sp
    if not best:
        return None
    m = RANK_SAID.search(f[f.find(fold(best.get("nom"))):])
    return best, int(m.group(1)) if m else None


def _slots(state: dict, sheet: dict) -> dict[str, int]:
    """Spell slots left per rank: the table's count, else the sheet's slots."""
    top = {str(k): int(v) for k, v in (sheet.get("emplacements") or {}).items() if str(v).isdigit()}
    mine = (state.get("emplacements") or {}).get(sheet.get("nom")) or {}
    return {r: max(0, min(n, int(mine.get(r, n)) if str(mine.get(r, n)).lstrip("-").isdigit() else n)) for r, n in top.items()}


def focus_left(state: dict, sheet: dict) -> int:
    pool = int(((sheet.get("pf2") or {}).get("focalisation_max")) or 0)
    have = ((state.get("pf2") or {}).get("focalisation") or {}).get(sheet.get("nom"))
    return max(0, min(pool, int(have))) if isinstance(have, int) else pool


def on_cast(state: dict, who: str, text: str, roll: dict | None, known: dict[str, str]) -> list[str]:
    """A player's words. « … dépense tous ses points d'héroïsme pour éviter la mort »: done if dying. A spell cast from the sheet
    (« lance Soins au rang 2 »): a focus spell takes a Focus Point, a spell of rank 1 or more a slot of that rank (the divine font's
    slots first for heal and harm), a cantrip nothing; none left: the spell does not go off."""
    lines, f = [], fold(text)
    if "points d'heroisme pour eviter la mort" in f or "hero points to avoid death" in f:
        if condition(state, who, "mourant"):
            line = spend_heroes_to_live(state, who)
            lines.append(line or f"{who} n'a pas de point d'héroïsme à dépenser : il reste mourant.")
        return lines
    sheet = sheet_of(who, state)
    hunt = re.search(r"\b(?:chasse (?:sa |une )?proie|hunts? (?:its |their |a )?prey)\s*[:,]?\s*(?:contre |against )?(.+?)\s*[.!]?$", text.strip(), re.I)
    if hunt and sheet and ((sheet.get("pf2") or {}).get("proie") or (sheet.get("pf2") or {}).get("classe_id") == "ranger"):          # Hunt Prey: one prey at a time
        name, target = sheet.get("nom") or who, hunt.group(1).strip()
        pf = dict(state.get("pf2") or {})
        old = (pf.get("proie") or {}).get(name)
        pf["proie"] = {**(pf.get("proie") or {}), name: target}
        state["pf2"] = pf
        edge = {"deluge": "Déluge : pénalité d'attaques multiples -3/-6 (agile -2/-4) contre elle", "precision": "Précision : dégâts de précision au premier coup du round",
                "ruse": "Ruse : +2 en Supercherie, Intimidation, Discrétion et pour Se souvenir à son sujet, +1 à la CA contre ses attaques"}.get((sheet.get("pf2") or {}).get("avantage"), "")
        return [f"{name} chasse sa proie : {target}" + (f" (au lieu de {old})" if old and not _same(old, target) else "") + ", jusqu'aux prochains préparatifs. "
                f"+2 de circonstance en Perception pour la Chercher, en Survie pour la Pister ; pas de pénalité au 2e facteur de portée contre elle"
                + (f". {edge}" if edge else "") + ". La table l'applique, ne le recompte pas."]
    if not sheet or not (sheet.get("sorts_connus") or []):
        return lines
    name = sheet.get("nom") or who
    cast = spell_cast(text if not roll else f"{text} {roll.get('jet') or ''}", [x for x in sheet["sorts_connus"] if isinstance(x, dict)])
    if not cast:
        return lines
    spell, said = cast
    pf = dict(state.get("pf2") or {})
    if spell.get("focalise"):
        try:
            level, low = int(sheet.get("niveau") or 1), int(spell.get("niveau_min") or 0)
        except (TypeError, ValueError):
            level, low = 1, 0
        if low > (level + 1) // 2:
            return [f"{name} ne peut pas encore lancer {spell['nom']} : rang minimum {low}, plus que la moitié de son niveau arrondie au-dessus. Le sort ne part pas."]
        key = _turn_key(state)
        if spell.get("malefice") and key:          # one hex a turn (Player Core p. 181)
            if (pf.get("malefice") or {}).get(name) == key:
                return [f"{name} a déjà lancé un maléfice ce tour-ci : {spell['nom']} échoue et ses actions sont perdues (un seul maléfice par tour). Pas de point de focalisation dépensé."]
            pf["malefice"] = {**(pf.get("malefice") or {}), name: key}
        if spell.get("composition"):          # one composition a turn, one active at a time (p. 97)
            comp = dict(pf.get("composition") or {})
            if key and (comp.get(name) or {}).get("depuis") == key:
                return [f"{name} a déjà lancé une composition ce tour-ci : {spell['nom']} ne part pas (une seule composition par tour)."]
            ended = (comp.get(name) or {}).get("sort")
            comp[name] = {"sort": spell["nom"], "depuis": key or ""}
            pf["composition"] = comp
            state["pf2"] = pf
            lines.append(f"{name} lance la composition {spell['nom']}" + (f" ; {ended} prend fin (une seule composition active)" if ended and not _same(ended, spell["nom"]) else "")
                         + (" : jusqu'au début de son prochain tour, lui et ses alliés ont +1 de statut aux jets d'attaque, de dégâts et aux sauvegardes contre la peur ; la table l'ajoute à leurs jets."
                            if fold(spell["nom"]) in ANTHEM else "."))
        if spell.get("tour_de_magie"):          # a composition or hex cantrip: no Focus Point
            state["pf2"] = pf
            return lines or [f"{name} lance {spell['nom']}, tour de magie focalisé : aucun point de focalisation."]
        left = focus_left(state, sheet)
        if not left:
            return [f"{name} n'a plus de point de focalisation pour {spell['nom']} : le sort ne part pas (10 minutes de Refocalisation en rendent un)."]
        pf["focalisation"] = {**(pf.get("focalisation") or {}), name: left - 1}
        state["pf2"] = pf
        return lines + [f"{name} lance {spell['nom']}, sort focalisé : la table a dépensé un point de focalisation (il lui en reste {left - 1}). Ne le recompte pas."]
    try:
        rank = int(spell.get("niveau") or 0)
    except (TypeError, ValueError):
        rank = 0
    if rank < 1:
        return lines          # a cantrip: at will, heightened to half the level rounded up
    font = (sheet.get("pf2") or {}).get("source_divine") or {}
    if font and fold(spell.get("nom")) == fold(font.get("sort")):
        used = int(((pf.get("source") or {}).get(name)) or 0)
        if used < int(font.get("n") or 0):
            pf["source"] = {**(pf.get("source") or {}), name: used + 1}
            state["pf2"] = pf
            return [f"{name} lance {spell['nom']} avec sa source divine (rang {font.get('rang')}) : il lui en reste {int(font['n']) - used - 1}. Ne le recompte pas."]
    have = _slots(state, sheet)
    want = said or rank
    choices = sorted(int(r) for r, n in have.items() if n > 0 and (int(r) == want if said else int(r) >= want))
    if not choices:
        return [f"{name} n'a plus d'emplacement de rang {want}{'' if said else ' ou plus'} pour {spell['nom']} : le sort ne part pas."]
    r = str(choices[0])
    have[r] -= 1
    state["emplacements"] = {**(state.get("emplacements") or {}), name: have}
    return [f"{name} lance {spell['nom']} au rang {r} : la table a dépensé un emplacement de rang {r} (il lui en reste {have[r]}). "
            "N'écris pas \"emplacements\" pour lui, sauf pour un autre sort."]
