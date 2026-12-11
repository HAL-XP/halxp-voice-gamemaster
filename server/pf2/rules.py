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
- Rest of 8 hours: hit points back equal to Constitution modifier (at least 1) times level; fatigued gone; doomed and drained -1;
  spell slots back with the daily preparations (p. 439; GM Core p. 42).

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
    if re.search(r"\b(attaque|frappe|attack|strike)\b", label) and fight.get("tour") == name:
        made = dict(pf.get("attaques") or {})
        before = made.get(name, 0)
        made[name] = before + 1
        pf["attaques"] = made
        state["pf2"] = pf
        if before:
            agile = bool(roll.get("agile"))
            pen = attack_penalty(before, agile)
            if "pam" not in roll and "penalite" not in label:          # the Pathfinder sheet takes it itself and says so in the roll's name
                lines.append(f"{name} : {before + 1}e attaque de son tour, pénalité d'attaques multiples {pen}{' (arme agile)' if agile else ''} : "
                             f"{total} devient {total + pen}.")
                total += pen
    ask = next((a for a in state.get("jets") or [] if a.get("qui") == name and a.get("dd") and a.get("regle") != "recuperation"
                and fold(a.get("jet"))[:6] == label[:6]), None)
    dc = int(ask["dd"]) if ask else (int(m.group(1)) if (m := re.search(r"\b(?:dd|dc) (\d+)", label)) else None)
    if dc is not None:
        lines.append(f"{name} : {total} contre DD {dc}, {DEGREE_FR[degree(total, dc, die)]}" + (" (20 naturel : un degré de mieux)" if die == 20 else " (1 naturel : un degré de moins)" if die == 1 else "") + ".")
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
        out.append(f"REPOS de 8 heures fait par la table pour {name} : {back} points de vie rendus, plus de fatigue, condamné et drainé baissent de 1, "
                   "sorts rendus avec les préparatifs quotidiens. Ne les renvoie pas.")
    return out


# D&D's concentration has no place here (a Pathfinder effect is sustained with an action): the same calls, doing nothing
def concentration_spells(spells: list[dict], sheets: list[dict]) -> dict[str, str]:
    return {}


def concentrating(state: dict, name: str) -> str | None:
    return None


def on_cast(state: dict, who: str, text: str, roll: dict | None, known: dict[str, str]) -> list[str]:
    return []
