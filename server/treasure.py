"""How much treasure one chapter may hand out, and the count of what it has handed out so far.

With things to open everywhere on the maps, a party ends an hour of play with a bag full of objects. Three rules hold that back:
a treasure budget for the chapter, by the level of the characters present; containers that are scenery unless their note says what
they hold; and the loot that matters is the loot the adventure names, never an extra magic item made up on the spot.

Numbers: the table's own rulebook for the game master, read in the book itself (treasure hoards: about one per game session, coins
on average and magic items at most, by tier of play; individual treasure of a creature). A chapter here is one game session.
The ceiling on everyday objects is this table's own setting, not a figure of the book."""

# first level, last level, coins of one hoard (average, in gold pieces), magic items of one hoard at most, pocket coins of one creature (average)
TIERS = [(1, 4, 500, 3, 10), (5, 10, 4400, 3, 90), (11, 16, 36000, 4, 1100), (17, 20, 330000, 6, 9000)]
# magic items a party gains over the whole tier, by rarity (common, uncommon, rare, very rare, legendary)
AWARDED = {1: (6, 4, 1, 0, 0), 5: (10, 17, 6, 1, 0), 11: (3, 7, 11, 7, 2), 17: (0, 0, 5, 11, 9)}
RARITIES = ("courants", "peu courants", "rares", "très rares", "légendaires")
CONTAINERS = {"coffre", "tonneau", "caisse", "sac", "bureau"}
EVERYDAY = 2          # everyday objects a character may put in its bag in one chapter


def _level(sheet: dict) -> int:
    try:
        return min(20, max(1, int(sheet.get("niveau") or 1)))
    except (TypeError, ValueError):
        return 1


def tier(sheets: list[dict]) -> tuple[int, int, int, int, int]:
    """The tier of play of this party: the one of its average level."""
    mean = sum(_level(s) for s in sheets) // len(sheets) if sheets else 1
    return next(t for t in TIERS if t[0] <= mean <= t[1])


def budget(sheets: list[dict]) -> dict:
    first, last, coins, items, pocket = tier(sheets)
    return {"niveaux": (first, last), "po": coins, "magiques": items, "poche": pocket, "ordinaires": EVERYDAY * max(1, len(sheets))}


def gold(coins: dict) -> float:
    """A purse in gold pieces (1 po = 10 pa = 100 pc)."""
    def n(k):
        v = coins.get(k)
        return float(v) if isinstance(v, (int, float)) else 0.0
    return n("po") + n("pa") / 10 + n("pc") / 100


def fresh() -> dict:
    return {"po": 0.0, "magiques": 0, "ordinaires": 0}


def thing_note(kind: str, note: str) -> str:
    """What the GM reads after a thing of the map: a container holds what its note says and nothing else; without a note it is scenery."""
    if kind not in CONTAINERS:
        return f". {note}" if note else ""
    return f". {note}" if note else ". Décor : rien d'utile dedans"


def prompt_section(sheets: list[dict]) -> str:
    if not sheets:
        return ""
    b = budget(sheets)
    rar = ", ".join(f"{n} {r}" for n, r in zip(AWARDED[b["niveaux"][0]], RARITIES) if n)
    return ("# BUTIN\n\n"
            f"Budget de ce chapitre pour tout le groupe (niveaux {b['niveaux'][0]} à {b['niveaux'][1]}) : environ {b['po']} pièces d'or de trésor en tout "
            f"(pièces, gemmes, objets de valeur, récompenses), et {b['magiques']} objets magiques au plus, potions et parchemins compris. "
            f"Sur toute la tranche de niveaux, un groupe reçoit en tout : {rar} ; ne donne donc rien de plus rare que cela. "
            f"Une créature vaincue a en poche {b['poche']} pièces d'or en moyenne si elle porte de l'argent ; une bête n'a rien.\n\n"
            "- Le butin qui compte est celui que l'aventure nomme, dans son texte ou dans la note d'un objet du lieu. N'invente aucun objet magique en plus : "
            "si un joueur fouille ailleurs, il trouve au mieux quelques pièces, prises sur le budget.\n"
            "- Un contenant (coffre, tonneau, caisse, sac, bureau) ne contient que ce que sa note dit. Marqué « Décor : rien d'utile dedans », ou posé par toi pour le décor, "
            "il contient du banal que tu décris en une phrase (de la saumure, du linge, des filets) et qui ne va dans aucun sac. Ne récompense pas le fait d'ouvrir tout ce qui s'ouvre.\n"
            f"- N'inscris avec `butin` que ce qui servira : un objet magique, un consommable, un outil, un indice que l'on garde. Le banal ramassé au passage reste dans le récit, "
            f"sans entrer sur la fiche ; vise au plus {EVERYDAY} objets ordinaires par personnage dans le chapitre.\n"
            "- La table tient le compte de ce qui a été donné et te l'écrit dans une ligne `(butin : ...)` chaque fois qu'il change. Quand elle dit que le budget est atteint, "
            "plus de trésor ni d'objet jusqu'à la fin du chapitre, sauf ce que l'aventure nomme et qui n'a pas encore été trouvé.\n")


def line(sheets: list[dict], given: dict) -> str:
    """One line for the GM: what the chapter has handed out, against its budget."""
    if not sheets:
        return ""
    b = budget(sheets)
    po, magic, plain = int(round(given.get("po") or 0)), int(given.get("magiques") or 0), int(given.get("ordinaires") or 0)
    text = (f"(butin, pour toi seul : donné dans ce chapitre {po} pièces d'or sur environ {b['po']}, {magic} objet{'s' if magic > 1 else ''} "
            f"magique{'s' if magic > 1 else ''} sur {b['magiques']} au plus, {plain} objet{'s' if plain > 1 else ''} ordinaire{'s' if plain > 1 else ''} sur {b['ordinaires']}.")
    over = []
    if magic >= b["magiques"]:
        over.append("plus aucun objet magique")
    if po >= b["po"]:
        over.append("plus de pièces ni de valeurs")
    if plain >= b["ordinaires"]:
        over.append("plus d'objet ordinaire sur les fiches")
    if over:
        text += " Budget atteint : " + ", ".join(over) + " jusqu'à la fin du chapitre, sauf ce que l'aventure nomme et qui n'a pas encore été trouvé."
    return text + ")"
