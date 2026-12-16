"""How hard a fight is for the characters who are at the table right now.

The 2024 rules give each character an experience budget for a fight, by its level and by the difficulty wanted (low, moderate,
high); the budgets of the characters present are added, and the experience value of every creature in the fight is spent against
that sum. The table does this sum for the GM each time the fight or the party changes: a player who joins in the middle of a game, one
who leaves, a level gained between two scenes all change the next count. Numbers: the table's own rulebook (encounter difficulty)."""

# level -> (low, moderate, high), per character
BUDGET = {1: (50, 75, 100), 2: (100, 150, 200), 3: (150, 225, 400), 4: (250, 375, 500), 5: (500, 750, 1100), 6: (600, 1000, 1400),
          7: (750, 1300, 1700), 8: (1000, 1700, 2100), 9: (1300, 2000, 2600), 10: (1600, 2300, 3100), 11: (1900, 2900, 4100),
          12: (2200, 3700, 4700), 13: (2600, 4200, 5400), 14: (2900, 4900, 6200), 15: (3300, 5400, 7800), 16: (3800, 6100, 9800),
          17: (4500, 7200, 11700), 18: (5000, 8700, 14200), 19: (5500, 10700, 17200), 20: (6400, 13200, 22000)}
# pieces the adventures place by their French type, without naming a sheet
TYPES = {"zombie": "Zombie", "bandit": "Bandit", "malfrat": "Tough", "goule": "Ghoul", "spectre": "Specter", "capitaine bandit": "Bandit Captain",
         "cultiste": "Cultist", "garde": "Guard", "squelette": "Skeleton", "loup": "Wolf", "loup sanguinaire": "Dire Wolf"}


def level(sheet: dict) -> int:
    try:
        return min(20, max(1, int(sheet.get("niveau") or 1)))
    except (TypeError, ValueError):
        return 1


def budget(sheets: list[dict]) -> tuple[int, int, int]:
    """Low, moderate and high budgets of this party, each character counted at its own level. A character alone gets one notch
    lower (Alex, 16 Dec 2026, Mathis alone against five archers: « s'assurer de bien scaler les combats quand un joueur joue tout
    seul »): one action a round against several, no one to get them up when they fall; the book's numbers assume a group."""
    rows = [BUDGET[level(s)] for s in sheets]
    if len(rows) == 1:
        low, mid, high = rows[0]
        return (low // 2, low, mid)
    return tuple(sum(r[i] for r in rows) for i in range(3)) if rows else (0, 0, 0)


def verdict(xp: int, budgets: tuple[int, int, int]) -> str:
    low, mid, high = budgets
    if not high:
        return "inconnue"
    if xp > high * 1.15:
        return "au-delà d'élevée : trop dangereux, retire des créatures ou affaiblis-les"
    if xp > (mid + high) / 2:
        return "élevée : peut tuer un personnage"
    if xp > (low + mid) / 2:
        return "modérée"
    if xp >= low * 0.5:
        return "faible"
    return "très faible : sans enjeu, ajoute des créatures si la scène doit compter"


def who(sheets: list[dict]) -> str:
    levels = sorted(level(s) for s in sheets)
    same = len(set(levels)) == 1
    return (f"{len(levels)} personnage{'s' if len(levels) > 1 else ''} de niveau {levels[0]}" if same and levels
            else f"{len(levels)} personnages de niveaux {', '.join(map(str, levels))}")


def line(sheets: list[dict], foes: list[tuple[str, str | None, int | None]]) -> str:
    """One line for the GM. foes: (token name, sheet name or None, experience value or None) for every hostile creature on the map."""
    if not sheets or not foes:
        return ""
    budgets = budget(sheets)
    known = [f for f in foes if f[2] is not None]
    total = sum(f[2] for f in known)
    kinds: dict[str, list[int]] = {}
    for _, sheet, xp in known:
        kinds.setdefault(sheet or "?", []).append(xp)
    told = ", ".join(f"{len(v)} {k} ({v[0]} PX{' chacun' if len(v) > 1 else ''})" for k, v in kinds.items())
    text = (f"(équilibre, pour toi seul : {who(sheets)}, budget du combat faible {budgets[0]}, modéré {budgets[1]}, élevé {budgets[2]} PX. "
            f"En jeu : {told or 'aucune créature chiffrée'} = {total} PX, difficulté "
            + (f"trop dangereuse pour un personnage seul ({len(foes)} créatures contre une seule action par round)" if len(sheets) == 1 and len(foes) > 2 else verdict(total, budgets)) + ".")
    unknown = len(foes) - len(known)
    if unknown:
        text += f" {unknown} créature{'s' if unknown > 1 else ''} sans fiche du bestiaire : compte-la{'s' if unknown > 1 else ''} toi-même."
    if len(sheets) == 1:
        text += (" Personnage SEUL : budgets déjà abaissés d'un cran ; au plus deux créatures qui agissent, les autres fuient, se rendent ou restent loin ; jamais plusieurs tireurs à la fois sur lui."
                 if len(foes) > 2 else " Personnage SEUL : budgets déjà abaissés d'un cran.")
    elif len(foes) > 2 * len(sheets):
        text += " Plus de deux créatures par personnage : garde-les fragiles, surtout aux niveaux 1 et 2."
    return text + " Ajuste le nombre avant de demander l'initiative si ce n'est pas la difficulté voulue par la scène.)"


def prompt_section(sheets: list[dict]) -> str:
    if not sheets:
        return ""
    low, mid, high = budget(sheets)
    return ("# ÉQUILIBRE DES COMBATS\n\n"
            f"Le groupe au lancement : {who(sheets)}. Budget d'un combat pour ce groupe, en points d'expérience (PX) des créatures : "
            f"faible {low}, modéré {mid}, élevé {high}. Chaque personnage apporte le budget de son propre niveau ; la table refait le compte à chaque combat "
            "avec les personnages présents à ce moment-là (un joueur qui rejoint ou qui part, un niveau gagné) et te l'écrit dans une ligne `(équilibre : ...)`.\n\n"
            "- Faible : une ou deux frayeurs, personne ne tombe. Modéré : sans soins cela peut mal tourner, un personnage fragile peut tomber. "
            "Élevé : peut tuer, à garder pour le sommet de l'aventure.\n"
            "- Vise « modéré » par défaut, « faible » pour un premier combat ou une scène de passage, « élevé » pour la scène finale. "
            "Quand l'aventure donne un nombre de créatures qui ne correspond pas au budget du groupe réel, c'est le budget qui décide : ajoute ou retire des créatures.\n"
            "- Jamais plus de deux créatures par personnage sauf si elles sont fragiles.\n"
            "- Un personnage qui joue SEUL : vise « faible », deux créatures au plus (les contrats sont écrits pour un groupe : divise les bandes, "
            "les autres fuient ou se rendent), jamais plusieurs tireurs à la fois, et une porte de sortie (fuite, reddition, aide d'un PNJ) s'il tombe sous la moitié de ses points de vie.\n"
            "- Pose toujours les ennemis avec leur `fiche` : c'est elle qui permet le compte. La ligne d'équilibre arrive avec le message suivant de la table : "
            "si elle dit « trop dangereux » ou « sans enjeu », corrige tout de suite (renforts, fuyards, créatures retirées) avant que le combat s'installe.\n"
            "- Un combat déjà installé qui tourne à la promenade : ne touche jamais aux dés. Seulement si c'est une scène qui doit compter (le sommet d'un chapitre, "
            "un adversaire nommé de l'aventure) ET qu'elle est vraiment trop facile (après deux tours les ennemis n'ont presque rien fait et vont tomber sans avoir pesé), "
            "tu peux d'abord les faire jouer plus malin (se regrouper, viser le lanceur de sorts, se servir du terrain et des objets du lieu), puis, une seule fois, "
            "faire arriver une petite vague de renforts annoncée dans l'histoire, qui ne fait pas dépasser le budget « modéré ». "
            "Avant cela, pense à la suite : si d'autres combats attendent le groupe avant son prochain repos, ou s'il a déjà dépensé des sorts, des points de vie "
            "ou des capacités, ne renforce rien ; une victoire facile est alors une respiration méritée. Jamais pour un combat de passage ou voulu faible "
            "(des rats au niveau 1 restent des rats).\n")
