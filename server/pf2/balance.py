"""How hard a fight is, the Pathfinder way (GM Core pp. 56 and 75-76, read on 4 Dec 2026): each creature costs experience by its
level against the party's level (party level -4: 10 XP ... +4: 160 XP); a fight's budget for four characters is trivial 40, low 60,
moderate 80, severe 120, extreme 160, plus 10/20/20/30/40 for each character beyond four (less for each one missing).
Same interface as server/balance.py (level, budget, verdict, line, prompt_section)."""

XP_BY_GAP = {-4: 10, -3: 15, -2: 20, -1: 30, 0: 40, 1: 60, 2: 80, 3: 120, 4: 160}
THREATS = [("trivial", 40, 10), ("faible", 60, 20), ("modéré", 80, 20), ("sévère", 120, 30), ("extrême", 160, 40)]
TYPES: dict[str, str] = {}          # pieces placed by a French type: none yet for Pathfinder


def level(sheet: dict) -> int:
    try:
        return min(20, max(1, int(sheet.get("niveau") or 1)))
    except (TypeError, ValueError):
        return 1


def party_level(sheets: list[dict]) -> int:
    levels = sorted(level(s) for s in sheets)
    return levels[len(levels) // 2] if levels else 1          # the level most of the party has (the middle one)


def xp(creature_level: int, party: int) -> int | None:
    """What a creature costs; None beyond +4 (too strong to count: it is not a fight to offer)."""
    gap = creature_level - party
    if gap < -4:
        return 0
    return XP_BY_GAP.get(gap)


def budget(sheets: list[dict]) -> dict[str, int]:
    extra = len(sheets) - 4
    return {name: max(0, base + extra * step) for name, base, step in THREATS}


def verdict(total: int, budgets: dict[str, int]) -> str:
    if not budgets:
        return "inconnue"
    if total > budgets["extrême"]:
        return "au-delà d'extrême : trop dangereux, retire des créatures"
    if total >= budgets["extrême"]:
        return "extrême : la mort de tout le groupe est possible"
    if total >= budgets["sévère"]:
        return "sévère : peut tuer un personnage"
    if total >= budgets["modéré"]:
        return "modérée"
    if total >= budgets["faible"]:
        return "faible"
    return "triviale : sans enjeu, ajoute des créatures si la scène doit compter"


def who(sheets: list[dict]) -> str:
    return f"{len(sheets)} personnage{'s' if len(sheets) > 1 else ''}, niveau du groupe {party_level(sheets)}"


def line(sheets: list[dict], foes: list[tuple[str, str | None, int | None]]) -> str:
    """One line for the GM. foes: (token name, sheet name or None, creature level or None) for every hostile creature on the map."""
    if not sheets or not foes:
        return ""
    party, budgets = party_level(sheets), budget(sheets)
    known = [(n, s, lv) for n, s, lv in foes if lv is not None]
    costs = [(s or n, lv, xp(lv, party)) for n, s, lv in known]
    too_strong = [c for c in costs if c[2] is None]
    total = sum(c[2] or 0 for c in costs)
    told = ", ".join(f"{name} (niveau {lv}, {cost if cost is not None else 'hors barème'} PX)" for name, lv, cost in costs)
    text = (f"(équilibre, pour toi seul : {who(sheets)} ; budget trivial {budgets['trivial']}, faible {budgets['faible']}, modéré {budgets['modéré']}, "
            f"sévère {budgets['sévère']}, extrême {budgets['extrême']} PX. En jeu : {told or 'aucune créature chiffrée'} = {total} PX, menace {verdict(total, budgets)}.")
    if too_strong:
        text += f" {len(too_strong)} créature{'s' if len(too_strong) > 1 else ''} de plus de 4 niveaux au-dessus du groupe : un combat perdu d'avance, à éviter."
    unknown = len(foes) - len(known)
    if unknown:
        text += f" {unknown} créature{'s' if unknown > 1 else ''} sans fiche : compte-la{'s' if unknown > 1 else ''} toi-même."
    return text + " Ajuste avant de demander l'initiative si ce n'est pas la menace voulue.)"


def prompt_section(sheets: list[dict]) -> str:
    if not sheets:
        return ""
    b = budget(sheets)
    return ("# ÉQUILIBRE DES COMBATS (Pathfinder)\n\n"
            f"Le groupe au lancement : {who(sheets)}. Chaque créature coûte des PX selon son niveau comparé à celui du groupe : "
            "niveau du groupe -4 : 10, -3 : 15, -2 : 20, -1 : 30, égal : 40, +1 : 60, +2 : 80, +3 : 120, +4 : 160 (au-delà, ne l'oppose pas). "
            f"Budget d'un combat pour ce groupe : trivial {b['trivial']}, faible {b['faible']}, modéré {b['modéré']}, sévère {b['sévère']}, extrême {b['extrême']} PX. "
            "La table refait le compte à chaque combat avec les personnages présents et te l'écrit dans une ligne `(équilibre : ...)`.\n\n"
            "- Vise « modéré » par défaut, « faible » pour un premier combat, « sévère » pour le sommet d'une aventure ; « extrême » seulement si la mort de tout "
            "le groupe est un risque voulu.\n"
            "- Formules simples (pour quatre) : un chef de niveau +2 et quatre sbires de niveau -4 (120) ; trois créatures du niveau du groupe (120) ; "
            "une créature du niveau du groupe et deux de niveau -2 (80) ; six créatures de niveau -4 (60).\n"
            "- Pose toujours les ennemis avec leur `fiche` (leur nom dans le bestiaire Pathfinder) : c'est elle qui donne leur niveau et permet le compte.\n")
