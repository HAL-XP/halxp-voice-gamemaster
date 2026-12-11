"""Traps the table keeps itself: the eight example traps of the SRD 5.2.1 (data/pieges.json), laid on a map as things of the trap
kinds of data/objets_carte.json (each kind carries a "piege" field naming its trap).

A trap is hidden from the players until somebody finds it ("cache"), and is "armé", "désamorcé" or "déclenché". The board
(server/tactical.py) sees what sets one off: a character walking onto it, or the GM saying it went off. This module turns that
into the rules: who is caught, the saving throw the table asks each character (with its DC for the party's levels), the damage the
table rolls once the save is in, half on a success when the trap says so, the condition on a failure, and the lines told to the GM.
The GM narrates; it rolls only for its own creatures, with the numbers given here.

The numbers of each trap come in fours, for the party's levels 1-4, 5-10, 11-16 and 17-20 (the SRD's "At Higher Levels")."""
import json
import random
import re
from pathlib import Path

from .rules import fold, _set_conds, _conds

_FILE = Path(__file__).resolve().parent.parent / "data" / "pieges.json"
LABELS = {
    "fr": "Sauvegarde de {carac} (DD {dd}) contre {piege}",
    "en": "{carac} saving throw (DC {dd}) against {piege}",
}
CARAC_EN = {"Force": "Strength", "Dextérité": "Dexterity", "Constitution": "Constitution", "Intelligence": "Intelligence",
            "Sagesse": "Wisdom", "Charisme": "Charisma"}
DMG_EN = {"contondants": "Bludgeoning", "perforants": "Piercing", "tranchants": "Slashing", "de feu": "Fire", "de poison": "Poison"}
# a Pathfinder table (DND-dfr, 11 Dec 2026): the same traps played with its rules, the save that matches, the DC of the party's level
# (GM Core, DCs by level) and four degrees of success (basic save: critical success nothing, success half, failure all and the
# condition, critical failure double and the condition); a natural 20 or 1 moves the degree by one
PF2_SAVE = {"Dextérité": "Réflexes", "Constitution": "Vigueur", "Force": "Vigueur", "Sagesse": "Volonté", "Intelligence": "Volonté", "Charisme": "Volonté"}
PF2_SAVE_EN = {"Réflexes": "Reflex", "Vigueur": "Fortitude", "Volonté": "Will"}
PF2_DC = {0: 14, 1: 15, 2: 16, 3: 18, 4: 19, 5: 20, 6: 22, 7: 23, 8: 24, 9: 26, 10: 27, 11: 28, 12: 30, 13: 31, 14: 32, 15: 34, 16: 35, 17: 36, 18: 38, 19: 39, 20: 40}
PF2_LABELS = {"fr": "Sauvegarde de {save} (DD {dd}) contre {piege}", "en": "{save} save (DC {dd}) against {piege}"}
SKILLS = {"perception": "Perception", "investigation": "Investigation", "escamotage": "Escamotage", "sleight of hand": "Escamotage"}


def catalog() -> dict:
    if not hasattr(catalog, "_data"):
        catalog._data = json.loads(_FILE.read_text(encoding="utf-8"))["pieges"] if _FILE.exists() else {}
    return catalog._data


def tier(level) -> int:
    try:
        level = int(level)
    except (TypeError, ValueError):
        level = 1
    return 0 if level <= 4 else 1 if level <= 10 else 2 if level <= 16 else 3


def party_level(sheets: list[dict]) -> int:
    levels = []
    for s in sheets:
        try:
            levels.append(int(s.get("niveau") or 1))
        except (TypeError, ValueError):
            levels.append(1)
    return round(sum(levels) / len(levels)) if levels else 1


def roll(expr: str, rng=random) -> tuple[int, list[int]]:
    """"2d10" -> (total, faces)."""
    m = re.fullmatch(r"(\d+)d(\d+)", expr.strip())
    if not m:
        return 0, []
    faces = [rng.randint(1, int(m.group(2))) for _ in range(int(m.group(1)))]
    return sum(faces), faces


def dc(trap: dict, level: int) -> int | None:
    save = trap.get("sauvegarde")
    return int(save["dd"][tier(level)]) if save else None


def damage_words(trap: dict, level: int) -> str:
    """"2d10 dégâts contondants" (or "1d6 contondants + 2d8 perforants")."""
    parts = trap["degats"][tier(level)]
    return " + ".join(f"{d} {kind}" for d, kind in parts) if parts else "aucun dégât"


def rules_line(trap: dict, level: int) -> str:
    """What the GM is told of a trap for this party: its rule, save, damage and how to find and disarm it."""
    save = trap.get("sauvegarde")
    bits = [trap["regle"]]
    if save:
        bits.append(f"sauvegarde de {save['carac']} DD {dc(trap, level)}" + (", moitié des dégâts si réussie" if trap.get("moitie") else ""))
    if trap["degats"][tier(level)]:
        bits.append(("par fléchette " if trap.get("flechettes") else "") + "dégâts " + damage_words(trap, level))
    if trap.get("rate"):
        bits.append(f"raté : {trap['rate'].lower()}" + (f" pendant {trap['rate_duree']}" if trap.get("rate_duree") else ""))
    if trap.get("apres"):
        bits.append(trap["apres"])
    bits.append("le trouver : " + " ; ".join(f"action {d['action']}, Sagesse ({d['comp']})" if d["comp"] == "Perception" else
                                               f"action {d['action']}, Intelligence ({d['comp']})" for d in trap["detecte"][:1])
                + f" DD {trap['detecte'][0]['dd']} ({trap['detecte'][0]['quoi']})")
    bits.append("le désamorcer : " + trap["desamorce"])
    return " ; ".join(bits)


def prompt_lines() -> list[str]:
    """For the GM's instructions: each trap kind, and how to lay one."""
    out = ["# PIÈGES (la table les tient elle-même)", "",
           "Un piège est un objet de la carte d'un des genres ci-dessous. Il est caché des joueurs tant que personne ne l'a trouvé ; ses états : armé, désamorcé, déclenché.",
           "La table le déclenche quand un personnage passe dessus, demande elle-même la sauvegarde à chaque personnage pris, avec son DD selon le niveau du groupe, lance les dégâts, "
           "applique l'état et te dit le résultat : raconte-le, ne le refais pas. Pour tes créatures prises dedans, tu lances avec les nombres donnés.",
           "Un personnage qui cherche (Fouille : Sagesse (Perception) ; Étude : Intelligence (Investigation)) près d'un piège caché et atteint son DD le trouve : la table le montre sur la carte. "
           "Demande ce jet quand un joueur fouille ou examine ; un indice dans ta description (poussière dérangée, fil qui brille, trous dans le mur) récompense les joueurs attentifs.",
           "Pour poser un piège : dans `objets`, {\"nom\": \"…\", \"genre\": \"<genre>\", \"case\": [col, ligne]} (caché d'office ; \"source\": [col, ligne] pour la statue qui crache le feu ou la niche du rocher, \"vers\": [col, ligne] pour la direction du rocher). "
           "Pour le désamorcer (pointe coincée, fil coupé, glyphe gratté) : \"etat\": \"désamorcé\". Pour qu'il parte sans qu'on marche dessus (serrure forcée, levier) : \"etat\": \"déclenché\", et \"qui\": le nom de celui qui l'a fait partir.",
           "Une chute (sauter d'une falaise, tomber d'un toit, d'une échelle) : dans `pions`, {\"nom\": \"…\", \"chute\": <mètres>} (et la `case` où il atterrit). "
           "La table lance 1d6 contondants par 3 m de chute (20d6 au plus), retire les points de vie et met À terre ; pour tes créatures elle te donne les dés. "
           "Sauter en longueur ou en hauteur coûte du déplacement, pas une action : le joueur a ses distances sur son écran (bouton Sauter).",
           "Un levier (ou tout objet) peut agir sur d'autres quand il change d'état : \"agit\": {\"baissé\": {\"grille du nord\": \"ouverte\", \"filet\": \"déclenché\"}, \"levé\": {\"grille du nord\": \"fermée\"}}. "
           "Tu changes seulement le levier (avec \"qui\") : la table fait le reste et te le dit. "
           "Une combinaison : \"condition\": {\"si\": {\"levier A\": \"baissé\", \"levier B\": \"levé\"}, \"alors\": \"ouvert\", \"sinon\": \"fermé\"} sur l'objet qui en dépend.",
           "Pas trop de pièges : un piège est une surprise brève ou une énigme à résoudre ensemble, jamais un piège impossible à voir et à éviter.",
           "Un autre objet caché qu'une fouille trouve toute seule (une porte secrète, un coffre sous une dalle) : \"cache\": true, \"trouver\": {\"comp\": \"Perception\" ou \"Investigation\", \"dd\": 15} ; "
           "la table le montre quand un personnage à 3 m au plus atteint ce DD. Le genre « porte secrète » se pose dans un mur comme une porte, caché d'office.", ""]
    for kind, t in catalog().items():
        out.append(f"- {t['nom']} (genre « {genre_of(kind)} ») : {rules_line(t, 1)} Plus haut niveau : les nombres montent d'eux-mêmes.")
    return out + [""]


def genre_of(kind: str) -> str:
    return {"plafond": "plafond piégé", "filet": "filet piégé", "statue": "statue de feu", "fosse": "fosse cachée", "pieux": "fosse à pieux",
            "flechettes": "fléchettes empoisonnées", "aiguille": "aiguille empoisonnée", "rocher": "rocher roulant"}[kind]


def _label(trap: dict, level: int, lang: str) -> str:
    save = trap["sauvegarde"]
    carac = save["carac"] if lang == "fr" else CARAC_EN.get(save["carac"], save["carac"])
    return LABELS.get(lang, LABELS["fr"]).format(carac=carac, dd=dc(trap, level), piege=trap["nom"] if lang == "fr" else trap["en"])


def _hurt(state: dict, name: str, amount: int) -> str:
    """Take hit points off a character (temporary ones first). Returns what is left, for the GM."""
    pv = dict(state.get("pv") or {})
    h = pv.get(name)
    if not isinstance(h, dict) or not isinstance(h.get("pv"), (int, float)):
        return ""
    h = dict(h)
    temp = int(h.get("temp") or 0)
    used = min(temp, amount)
    if used:
        h["temp"] = temp - used
    h["pv"] = max(0, int(h["pv"]) - (amount - used))
    pv[name] = h
    state["pv"] = pv
    return f"il lui reste {h['pv']}/{h.get('max', '?')} points de vie"


def _apply_damage(state: dict, trap: dict, level: int, name: str, half: bool, rng=random) -> tuple[int, str]:
    total, words = 0, []
    count = 1
    if trap.get("flechettes"):
        count, _ = roll(trap["flechettes"], rng)
    for _ in range(count):
        for expr, kind in trap["degats"][tier(level)]:
            n, faces = roll(expr, rng)
            total += n
            words.append(f"{expr} {kind} = {n}")
    if half:
        total //= 2
    left = _hurt(state, name, total) if total else ""
    darts = f"{count} fléchette{'s' if count > 1 else ''} : " if trap.get("flechettes") else ""
    return total, darts + ", ".join(words) + (" ; moitié : " + str(total) if half and words else "") + (f" ; {left}" if left else "")


def pf2_dc(level) -> int:
    try:
        return PF2_DC[max(0, min(20, int(level)))]
    except (TypeError, ValueError):
        return PF2_DC[1]


def spring(state: dict, event: dict, level: int, lang: str, turn_no: int, rng=random, pf2: bool = False) -> list[str]:
    """A trap went off. Characters caught are asked their saving throw (or take what a fall does at once); the GM is told the rest."""
    trap = catalog().get(event.get("piege"))
    if not trap:
        return []
    if pf2 and trap.get("sauvegarde"):          # Pathfinder: its save, its DC
        fr_save = PF2_SAVE.get(trap["sauvegarde"]["carac"], "Réflexes")
        trap = {**trap, "sauvegarde": {**trap["sauvegarde"], "carac": fr_save, "dd": [pf2_dc(level)] * 4}, "pf2": True}
    pcs, others = event.get("pj", []), event.get("autres", [])
    head = (f"PIÈGE : {event['qui']} tombe dans {event.get('objet') or trap['nom']} ({trap['nom']}), déjà ouverte" if event.get("ouverte") and event.get("qui") else
            f"PIÈGE : {event.get('objet') or trap['nom']} ({trap['nom']}) se déclenche" + (f" sous {event['qui']}" if event.get("qui") else ""))
    if not pcs and not others:
        return [head + " ; personne n'est pris dedans."]
    lines = [head + " : " + ", ".join(pcs + others) + (" pris dedans." if len(pcs + others) > 1 else " est pris dedans.")]
    save = trap.get("sauvegarde")
    for name in pcs:
        if save:
            label = (PF2_LABELS.get(lang, PF2_LABELS["fr"]).format(save=save["carac"] if lang == "fr" else PF2_SAVE_EN.get(save["carac"], save["carac"]),
                                                                    dd=dc(trap, level), piege=trap["nom"] if lang == "fr" else trap["en"])
                     if trap.get("pf2") else _label(trap, level, lang))
            ask = {"qui": name, "jet": label, "de": "d20", "t": turn_no, "regle": "piege", "dd": dc(trap, level),
                   "piege": event["piege"], "niveau": level, **({"pf2": True, "carac": save["carac"]} if trap.get("pf2") else {})}
            state["jets"] = [a for a in state.get("jets") or [] if not (a.get("regle") == "piege" and a.get("qui") == name)] + [ask]
            lines.append(f"La table a demandé à {name} une sauvegarde de {save['carac']} DD {dc(trap, level)} ; elle appliquera le résultat elle-même.")
        else:          # a fall: no save
            n, words = _apply_damage(state, trap, level, name, False, rng)
            event.setdefault("degats", {})[name] = n
            lines.append(f"{name} tombe dans la fosse ({trap['profondeur_m'][tier(level)]:g} m) : {n} dégâts ({words}). {trap.get('apres', '')}".strip())
    for name in others:
        if save:
            lines.append(f"{name} (ta créature) : sauvegarde de {save['carac']} DD {dc(trap, level)} ; ratée : {damage_words(trap, level)}"
                         + (f", {trap['rate'].lower()}" if trap.get("rate") else "") + (" ; réussie : moitié." if trap.get("moitie") else " ; réussie : rien.") + " Lance-la toi-même.")
        elif event.get("roule"):          # pushed in by a character (server/shove.py): the table rolls the fall for the GM's creature too
            n, words = _apply_damage(state, trap, level, name, False, rng)
            event.setdefault("degats", {})[name] = n
            lines.append(f"{name} (ta créature) tombe dans la fosse ({trap['profondeur_m'][tier(level)]:g} m) : {n} dégâts ({words}), lancés par la table, à terre.")
        else:
            lines.append(f"{name} (ta créature) tombe dans la fosse : {damage_words(trap, level)}, à lancer toi-même.")
    if trap.get("apres") and save:
        lines.append(trap["apres"][0].upper() + trap["apres"][1:] + ".")
    return lines


def on_roll(state: dict, who: str | None, roll_in: dict | None, rng=random) -> list[str]:
    """A saving throw against a trap came in: the table weighs it against the DC and applies damage and condition."""
    if not roll_in:
        return []
    name = str(roll_in.get("qui") or who or "")
    asked = next((a for a in state.get("jets") or [] if a.get("regle") == "piege" and a.get("qui") == name), None)
    label = fold(roll_in.get("jet"))
    if not asked or not ("sauvegarde" in label or "saving throw" in label or "save" in label):
        return []
    try:
        total = int(roll_in.get("total", roll_in.get("resultat")))
    except (TypeError, ValueError):
        return []
    trap = catalog().get(asked.get("piege"))
    if not trap:
        return []
    level, dd = int(asked.get("niveau") or 1), int(asked["dd"])
    state["jets"] = [a for a in state.get("jets") or [] if a is not asked]
    if asked.get("pf2"):
        return _pf2_outcome(state, trap, level, name, total, dd, roll_in, rng)
    ok = total >= dd
    if ok and not trap.get("moitie"):
        return [f"{name} réussit sa sauvegarde contre {trap['nom']} ({total} contre DD {dd}) : rien ne l'atteint."]
    lines = []
    if trap["degats"][tier(level)]:
        n, words = _apply_damage(state, trap, level, name, ok, rng)
        lines.append(f"{name} {'réussit' if ok else 'rate'} sa sauvegarde contre {trap['nom']} ({total} contre DD {dd}) : {n} dégâts ({words}).")
    else:
        lines.append(f"{name} rate sa sauvegarde contre {trap['nom']} ({total} contre DD {dd}).")
    if not ok and trap.get("rate"):
        cond = trap["rate"]
        if not any(fold(c) == fold(cond) for c in _conds(state, name)):
            _set_conds(state, name, _conds(state, name) + [cond])
        lines.append(f"{name} est {cond.lower()}" + (f" pendant {trap['rate_duree']}" if trap.get("rate_duree") else "")
                     + (f" ({trap['apres']})" if trap.get("apres") and trap["cible"] == "premier" and not trap.get("flechettes") else "") + ".")
    return lines


def _pf2_outcome(state: dict, trap: dict, level: int, name: str, total: int, dd: int, roll_in: dict, rng=random) -> list[str]:
    """Pathfinder's four degrees against a trap: a basic save (critical success nothing, success half, failure all and the condition,
    critical failure double and the condition)."""
    degree = 3 if total >= dd + 10 else 2 if total >= dd else 0 if total <= dd - 10 else 1
    try:
        face = int(roll_in.get("resultat"))
    except (TypeError, ValueError):
        face = None
    if face == 20 and roll_in.get("total") is not None:
        degree = min(3, degree + 1)
    elif face == 1 and roll_in.get("total") is not None:
        degree = max(0, degree - 1)
    word = ["échec critique", "échec", "réussite", "réussite critique"][degree]
    head = f"{name} : {word} à sa sauvegarde contre {trap['nom']} ({total} contre DD {dd})"
    if degree == 3 or (degree == 2 and not trap["degats"][tier(level)]):
        return [head + " : rien ne l'atteint."]
    lines = []
    if trap["degats"][tier(level)]:
        n, words = _apply_damage(state, trap, level, name, degree == 2, rng)
        if degree == 0 and n:          # double: the dice once more, the same amount again
            left = _hurt(state, name, n)
            words += f" ; doublés : {2 * n}" + (f" ; {left}" if left else "")
            n *= 2
        lines.append(f"{head} : {n} dégâts ({words}).")
    else:
        lines.append(head + ".")
    if degree <= 1 and trap.get("rate"):
        cond = trap["rate"]
        if not any(fold(c) == fold(cond) for c in _conds(state, name)):
            _set_conds(state, name, _conds(state, name) + [cond])
        lines.append(f"{name} est {cond.lower()}" + (f" pendant {trap['rate_duree']}" if trap.get("rate_duree") else "") + ".")
    return lines


def fall(state: dict, name: str, metres, pc: bool, rng=random) -> str:
    """A creature falls: the table rolls 1d6 Bludgeoning per 3 m (10 feet) fallen, 20d6 at most, and lays it Prone unless the fall did no
    damage. A character's hit points and conditions are changed here; for the GM's creatures the line gives the dice to roll."""
    try:
        metres = float(metres)
    except (TypeError, ValueError):
        return ""
    dice = min(20, int(metres // 3 + 1e-9))
    if dice <= 0:
        return f"{name} saute ou tombe de {metres:g} m : moins de 3 m, aucun dégât."
    if not pc:
        return f"{name} (ta créature) tombe de {metres:g} m : {dice}d6 dégâts contondants, à lancer toi-même, et À terre s'il en subit."
    n, faces = roll(f"{dice}d6", rng)
    left = _hurt(state, name, n)
    if n > 0 and not any(fold(c) == fold("À terre") for c in _conds(state, name)):
        _set_conds(state, name, _conds(state, name) + ["À terre"])
    return f"CHUTE : {name} tombe de {metres:g} m : {dice}d6 = {n} dégâts contondants, à terre" + (f" ; {left}" if left else "") + "."


def skill_of(label: str) -> str | None:
    """The skill a roll was for ("Sagesse (Perception)" -> "Perception"), when it is one that finds or disarms traps."""
    label = fold(label)
    return next((v for k, v in SKILLS.items() if k in label), None)
