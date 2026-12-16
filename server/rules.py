"""Rules the table keeps itself, so that the GM never has to remember them (Alex, 19 Nov: "fix the bugs in code, do not fall back on
the GM for everything"). Concentration and death saving throws, from the 2024 rules glossary (data/livres/d_d_basic_rules_2024.txt,
"Concentration" and "Death Saving Throws"):

- Concentration ends the moment its creator casts another spell that needs Concentration, has the Incapacitated condition (which
  Unconscious, Paralyzed, Petrified and Stunned all carry) or dies. Taking damage asks a Constitution saving throw, DC 10 or half
  the damage taken (rounded down), whichever is higher, at most 30.
- At 0 hit points a character makes a death saving throw at the start of each of its turns: 10 or more succeeds; a 1 counts two
  failures; a 20 gives back 1 hit point. Three successes: Stable. Three failures: dead. Damage taken at 0 hit points is one failure.
  Any hit point regained resets both counts.

Everything here works on the table's state (the dict the screens receive): "etats" (conditions per name), "pv" (hit points per
name), "jets" (rolls asked of the players), "combat" (whose turn) and "mort" (the death saving throws counted per name). Each
function returns the lines to tell the GM, who narrates them and never decides them."""
import re
import unicodedata

INCAPACITATED = ("neutralis", "inconscient", "paralys", "petrifi", "etourdi")          # the conditions that carry Incapacitated
CONC = "Concentration"
DEATH = "Jet contre la mort"
LABELS = {          # the rolls the table asks for itself, in the table's language (the screen finds the bonus from these words)
    "fr": {"death": "Jet contre la mort", "conc": "Sauvegarde de Constitution pour garder la concentration (DD {dc})"},
    "en": {"death": "Death saving throw", "conc": "Constitution saving throw to keep concentration (DC {dc})"},
}
CASTS = r"\b(?:lance|casts?)\s+(?:le sort |le |la |l'|the spell )?"          # « X lance Y », « X casts Y »


def _death_label(label: str) -> bool:
    return "contre la mort" in label or "death sav" in label


def _conc_label(label: str) -> bool:
    return "concentration" in label and ("sauvegarde" in label or "saving throw" in label or "save" in label)


def fold(text) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", str(text or "")) if unicodedata.category(c) != "Mn").casefold().replace("’", "'").strip()


def concentration_spells(spells: list[dict], sheets: list[dict]) -> dict[str, str]:
    """Folded name -> name of every spell that needs Concentration: the spell list's own mark, or the word in its summary (a sheet's
    own spells too, homebrew ones included)."""
    out = {}
    for s in list(spells) + [x for sh in sheets for x in (sh.get("sorts_connus") or []) if isinstance(x, dict)]:
        if s.get("nom") and (s.get("concentration") or re.search(r"\bconcentration\b", fold(s.get("detail")))):
            out[fold(s["nom"])] = s["nom"]
            if s.get("en"):                       # a table playing in English names it in English: the same spell
                out[fold(s["en"])] = s["nom"]
    return out


def _conds(state: dict, name: str) -> list[str]:
    return list((state.get("etats") or {}).get(name) or [])


def _set_conds(state: dict, name: str, conds: list[str]) -> None:
    etats = dict(state.get("etats") or {})
    if conds:
        etats[name] = conds
    else:
        etats.pop(name, None)
    state["etats"] = etats


def concentrating(state: dict, name: str) -> str | None:
    """The spell the character concentrates on ("" when the GM wrote only "Concentration"), or None."""
    for c in _conds(state, name):
        if fold(c).startswith("concentration"):
            m = re.search(r"\((.+)\)", c)
            return m.group(1).strip() if m else ""
    return None


def end_concentration(state: dict, name: str) -> str | None:
    """Drops the character's Concentration; returns the spell it was on (None when there was none)."""
    was = concentrating(state, name)
    if was is not None:
        _set_conds(state, name, [c for c in _conds(state, name) if not fold(c).startswith("concentration")])
        state["jets"] = [a for a in state.get("jets") or [] if not (a.get("regle") == "concentration" and a.get("qui") == name)]
    return was


def _spell_said(text: str, known: dict[str, str]) -> str | None:
    """The concentration spell a message casts ("X lance Toile d'araignée.", "Je lance Fléau sur ..."): the longest name found."""
    f = fold(text)
    if "lance " not in f and "cast" not in f:
        return None
    hits = [n for k, n in known.items() if re.search(CASTS + re.escape(k) + r"(?![\w'])", f)]
    return max(hits, key=len) if hits else None


def on_cast(state: dict, who: str, text: str, roll: dict | None, known: dict[str, str]) -> list[str]:
    """A character casts a spell that needs Concentration: the one it held ends, the new one is marked on its token."""
    if not who:
        return []
    spell = _spell_said(text, known) or _spell_said(str((roll or {}).get("jet") or ""), known)
    if not spell:
        return []
    was = concentrating(state, who)
    if was is not None and fold(was) == fold(spell):
        return []
    end_concentration(state, who)
    _set_conds(state, who, _conds(state, who) + [f"{CONC} ({spell})"])
    if was:
        return [f"{who} lance {spell}, un sort de concentration : sa concentration sur {was} prend fin, et l'effet de {was} cesse aussitôt. {who} se concentre maintenant sur {spell}."]
    if was == "":
        return [f"{who} lance {spell}, un sort de concentration : sa concentration précédente prend fin. {who} se concentre maintenant sur {spell}."]
    return [f"{who} se concentre sur {spell}."]


def _hp(h) -> tuple[float, float] | None:
    if isinstance(h, dict) and isinstance(h.get("pv"), (int, float)):
        return float(h["pv"]), float(h.get("temp") or 0)
    return None


def on_state(state: dict, before: dict, turn_no: int, war_casters: set[str] = frozenset(), lang: str = "fr") -> list[str]:
    """After the GM changed the state: damage taken asks the Concentration save (or ends it at 0 hit points), conditions that
    incapacitate end it, damage at 0 hit points counts a failed death save, hit points regained reset the count, and a character
    that starts its turn at 0 hit points is asked its death saving throw."""
    lines = []
    for name, h in (state.get("pv") or {}).items():          # hit points never above the maximum nor below 0 (2024 rules; DND-97h)
        if isinstance(h, dict) and isinstance(h.get("pv"), (int, float)) and isinstance(h.get("max"), (int, float)):
            if h["pv"] > h["max"]:
                lines.append(f"{name} : soins plafonnés à son maximum, {h['max']:g} points de vie (la table a corrigé {h['pv']:g}).")
                h["pv"] = h["max"]
            elif h["pv"] < 0:
                h["pv"] = 0
    old_pv, new_pv = before.get("pv") or {}, state.get("pv") or {}
    deaths = dict(state.get("mort") or {})
    for name, h in new_pv.items():
        now, was = _hp(h), _hp(old_pv.get(name))
        if not now or not was:
            continue
        hurt = max(0.0, was[0] - now[0]) + max(0.0, was[1] - now[1])
        if now[0] > 0 and name in deaths:                                   # hit points regained: no more death saves
            deaths.pop(name)
            lines.append(f"{name} reprend des points de vie : ses jets contre la mort sont remis à zéro.")
        if hurt <= 0:
            continue
        if was[0] <= 0 and now[0] <= 0 and not (deaths.get(name) or {}).get("mort"):          # hit while down: one failure, and no longer Stable
            old = deaths.get(name) or {}
            d = {"succes": old.get("succes", 0), "echecs": old.get("echecs", 0) + 1}          # a Stable one starts again from zero (its counts were reset)
            top = h.get("max") if isinstance(h, dict) else None
            if isinstance(top, (int, float)) and hurt >= top:
                d["echecs"] = 3
            deaths[name] = d
            lines.append(_death_line(name, d, "touché à zéro point de vie : un échec" if d["echecs"] < 3 or not top or hurt < top else "touché à zéro point de vie par autant de dégâts que son maximum"))
        elif was[0] > 0 and now[0] <= 0 and not (deaths.get(name) or {}).get("mort"):          # (killed outright by Massive Damage: dead stays dead)
            deaths[name] = {"succes": 0, "echecs": 0}
        spell = concentrating(state, name)
        if spell is None:
            continue
        if now[0] <= 0:
            end_concentration(state, name)
            lines.append(f"{name} tombe à zéro point de vie : sa concentration{' sur ' + spell if spell else ''} prend fin, et l'effet cesse.")
        else:
            dc = min(30, max(10, int(hurt) // 2))
            ask = {"qui": name, "jet": LABELS.get(lang, LABELS["fr"])["conc"].format(dc=dc), "de": "d20", "t": turn_no, "regle": "concentration", "dd": dc}
            if name in war_casters:
                ask["avantage"] = "avantage"
            state["jets"] = [a for a in state.get("jets") or [] if not (a.get("regle") == "concentration" and a.get("qui") == name)] + [ask]
            lines.append(f"{name} subit {int(hurt)} dégâts en se concentrant{' sur ' + spell if spell else ''} : la table lui a demandé une sauvegarde de Constitution DD {dc}.")
    for name in list((state.get("etats") or {})):
        down = [c for c in _conds(state, name) if fold(c).startswith(INCAPACITATED)]
        if down and concentrating(state, name) is not None:
            spell = end_concentration(state, name)
            lines.append(f"{name} est {down[0].lower()} : sa concentration{' sur ' + spell if spell else ''} prend fin, et l'effet cesse.")
    if deaths or "mort" in state:
        state["mort"] = deaths
    fight = state.get("combat") if isinstance(state.get("combat"), dict) else {}
    turn, before_turn = fight.get("tour"), (before.get("combat") or {}).get("tour") if isinstance(before.get("combat"), dict) else None
    if turn and turn != before_turn and not (deaths.get(turn) or {}).get("stable") and not (deaths.get(turn) or {}).get("mort"):
        h = _hp(new_pv.get(turn))
        if h and h[0] <= 0:
            deaths.setdefault(turn, {"succes": 0, "echecs": 0})
            state["mort"] = deaths
            state["jets"] = [a for a in state.get("jets") or [] if not (a.get("regle") == "mort" and a.get("qui") == turn)] + [
                {"qui": turn, "jet": LABELS.get(lang, LABELS["fr"])["death"], "de": "d20", "t": turn_no, "regle": "mort"}]
            lines.append(f"{turn} commence son tour à zéro point de vie : la table lui a demandé son jet contre la mort ; c'est tout son tour.")
    return lines


def _death_line(name: str, d: dict, why: str) -> str:
    if d.get("echecs", 0) >= 3:
        d["mort"] = True
        return f"{name}, {why} : trois échecs, {name} meurt."
    if d.get("succes", 0) >= 3:
        d.update(stable=True, succes=0, echecs=0)          # becoming Stable resets both counts
        return f"{name}, {why} : trois réussites, {name} est stable (inconscient, mais ne fait plus de jets contre la mort)."
    return f"{name}, {why} ({d.get('succes', 0)} réussite{'s' if d.get('succes', 0) > 1 else ''}, {d.get('echecs', 0)} échec{'s' if d.get('echecs', 0) > 1 else ''})."


def asked_by_table(state: dict, ask: dict) -> bool:
    """The GM asks a roll the table already asks (a Concentration save, a death saving throw): his request is dropped."""
    label, name = fold(ask.get("jet")), ask.get("qui")
    rule = "concentration" if "concentration" in label else "mort" if _death_label(label) else None
    return bool(rule) and any(a.get("regle") == rule and a.get("qui") == name for a in state.get("jets") or [])


def on_roll(state: dict, who: str | None, roll: dict | None) -> list[str]:
    """A roll came in from a screen: a death saving throw is counted, a Concentration save is weighed against its DC."""
    if not roll:
        return []
    name = str(roll.get("qui") or who or "")
    label, die = fold(roll.get("jet")), roll.get("resultat")
    try:
        die, total = int(die), int(roll.get("total", die))
    except (TypeError, ValueError):
        return []
    lines = []
    deaths = dict(state.get("mort") or {})
    hp = _hp((state.get("pv") or {}).get(name))
    if _death_label(label) and (name in deaths or (hp and hp[0] <= 0)) and not (deaths.get(name) or {}).get("stable") and not (deaths.get(name) or {}).get("mort"):
        d = dict(deaths.get(name) or {"succes": 0, "echecs": 0})
        if die == 20:
            deaths.pop(name)
            pv = dict(state.get("pv") or {})
            if isinstance(pv.get(name), dict):
                pv[name] = {**pv[name], "pv": 1}
                state["pv"] = pv
            _set_conds(state, name, [c for c in _conds(state, name) if not fold(c).startswith("inconscient")])
            lines.append(f"Jet contre la mort de {name} : vingt naturel. {name} reprend 1 point de vie et revient à lui.")
        else:
            if die == 1:
                d["echecs"] = d.get("echecs", 0) + 2
                why = "un naturel, deux échecs"
            elif die >= 10:
                d["succes"] = d.get("succes", 0) + 1
                why = f"{die}, une réussite"
            else:
                d["echecs"] = d.get("echecs", 0) + 1
                why = f"{die}, un échec"
            lines.append(_death_line(name, d, f"jet contre la mort : {why}"))
            deaths[name] = d
        state["mort"] = deaths
        state["jets"] = [a for a in state.get("jets") or [] if not (a.get("regle") == "mort" and a.get("qui") == name)]
    elif _conc_label(label):
        m = re.search(r"\b(?:dd|dc) (\d+)", label)
        asked = next((a for a in state.get("jets") or [] if a.get("regle") == "concentration" and a.get("qui") == name), None)
        dc = int(asked["dd"]) if asked else int(m.group(1)) if m else None
        if dc is None or concentrating(state, name) is None:
            return []
        if total >= dc:
            lines.append(f"{name} réussit sa sauvegarde de concentration ({total} contre DD {dc}) : la concentration tient.")
            state["jets"] = [a for a in state.get("jets") or [] if a is not asked]
        else:
            spell = end_concentration(state, name)
            lines.append(f"{name} rate sa sauvegarde de concentration ({total} contre DD {dc}) : sa concentration{' sur ' + spell if spell else ''} prend fin, et l'effet cesse.")
    return lines


def rest(state: dict, kind: str, names: list, sheets: list[dict]) -> list[str]:
    """A rest the GM grants ("repos": {"long": [...]} or {"court": [...]}), done by the table (2024 rules, DND-97h). Long: all hit
    points back, temporary ones gone, every spell slot back, death saves cleared, one level of Exhaustion less. Short: a warlock's
    Pact Magic slots back (the hit dice spent are the players' rolls). Returns the lines for the GM."""
    out = []
    by = {fold(s.get("nom")): s for s in sheets}
    for name in names or []:
        sheet = by.get(fold(name))
        if not sheet:
            continue
        name = sheet["nom"]
        if kind == "long":
            pv = dict(state.get("pv") or {})
            h = dict(pv.get(name) or {})
            top = h.get("max") or sheet.get("pv_max")
            if isinstance(top, (int, float)):
                h.update({"pv": top, "max": top}); h.pop("temp", None); pv[name] = h; state["pv"] = pv
            (state.get("emplacements") or {}).pop(name, None)
            (state.get("mort") or {}).pop(name, None)
            conds = _conds(state, name)
            tired = [c for c in conds if fold(c).startswith(("epuis", "exhaust"))]
            if tired:
                n = int((re.search(r"\d+", tired[0]) or [1])[0]) if re.search(r"\d+", tired[0]) else 1
                rest_conds = [c for c in conds if c not in tired] + ([re.sub(r"\d+", str(n - 1), tired[0])] if n > 1 else [])
                _set_conds(state, name, rest_conds)
            out.append(f"REPOS LONG fait par la table pour {name} : points de vie au maximum, emplacements de sorts rendus, jets contre la mort effacés"
                       + (", un niveau d'Épuisement en moins" if tired else "") + ". Ne les renvoie pas.")
        elif kind == "court":
            if re.search(r"occultiste|warlock", fold(sheet.get("classe"))):
                (state.get("emplacements") or {}).pop(name, None)
                out.append(f"REPOS COURT, fait par la table pour {name} : ses emplacements de pacte sont rendus. Ses dés de vie, c'est lui qui les lance.")
    return out
