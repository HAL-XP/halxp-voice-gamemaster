"""The things that change, place by place (chests, doors, trapdoors, fires, furniture): written into data/maps/<place>.json under "objets".
Run it after any of the map builders, which rewrite those files whole. Kinds and states: data/objets_carte.json.

A thing marked "peint" is already painted on the map as it first stands: the players can touch it, and its own picture only shows once it has changed
(the painted trapdoor opens, the painted brazier is knocked over). The others are pictures laid on the map.
Usage: python tools/build_map_objects.py
"""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KINDS = json.loads((ROOT / "data" / "objets_carte.json").read_text(encoding="utf-8"))["genres"]


def thing(nom, genre, case, etat=None, taille=None, note="", peint=False, cache=False, angle=0, dx=0, dy=0, echelle=1, variante=None, **more):
    out = {"nom": nom, "genre": genre, "case": list(case)}
    if genre == "table ronde" or (genre == "chaise" and variante == "b"):          # painted in perspective and round: never turned
        angle = 0
    for k, v in (("etat", etat), ("taille", taille and list(taille)), ("note", note), ("peint", peint), ("cache", cache), ("angle", angle), ("dx", dx), ("dy", dy)):
        if v:
            out[k] = v
    if echelle != 1:
        out["echelle"] = echelle
    if variante is not None:          # which picture of the stock: "" the first, "b" or "c" (otherwise drawn from the thing's name)
        out["variante"] = variante
    for k, v in more.items():          # a trap's "source" / "vers" (squares), "manuel"; a hidden thing's "trouver": {"comp": "Perception" or "Investigation", "dd": N}
        assert k in ("source", "vers", "manuel", "trouver", "agit", "condition"), (nom, k)
        out[k] = list(v) if isinstance(v, tuple) else v
    return out


def seat(nom, case, table, lean=0, dx=0, dy=0, **more):
    """A chair drawn at its table. Chairs are painted in perspective, so they are never turned round: there is one picture for each of
    the four ways a chair faces, and the one taken has its back on the far side of the table, whose middle is given in squares
    (3.5 is the middle of column 3). lean: a few degrees off, twelve at most, so that not all sit square."""
    vx, vy = case[0] + .5 + dx - table[0], case[1] + .5 + dy - table[1]
    face = ("", "e", "s", "o")[round(math.degrees(math.atan2(vx, -vy)) / 90) % 4]
    out = thing(nom, "chaise", case, angle=max(-12, min(12, lean)) % 360, dx=dx, dy=dy, **more)
    if face:
        out["face"] = face
    return out


OBJECTS = {
    # ---- Le Phare de Brumesel ----
    "phare_bas": [
        # the room is painted empty; the keeper's things lie where the wreckers left them after searching the place
        thing("trappe de la grotte", "trappe", (11, 7), taille=(2, 2), peint=True, note="descend vers la grotte par une échelle de fer ; les naufrageurs la tiennent fermée d'en bas"),
        thing("échelle de l'étage", "echelle", (15, 4), taille=(2, 2), peint=True, note="on y monte un par un ; retirée, on ne monte plus"),
        thing("lit du gardien", "lit", (7, 7), etat="défait", angle=35, dx=.35, echelle=1.05, note="retourné, la paillasse éventrée : on a cherché quelque chose dedans"),
        thing("bureau du gardien", "bureau", (7, 9), etat="fouillé", echelle=1.35, dx=.4, dy=.2, angle=-15, note="papiers épars : des relevés de marées, rien d'autre"),
        thing("bureau des cartes", "bureau", (15, 9), echelle=1.35, dx=-.1, dy=.2, angle=20, note="des cartes de la côte ; une page a été arrachée"),
        thing("coffre du gardien", "coffre", (10, 11), echelle=1.25, dx=-.2, variante="c", note="le journal de Gwenaël et son calendrier des marées"),
        thing("caisses de vivres", "caisse", (16, 8), echelle=1.2, dx=.1, variante=""),
        thing("caisse éventrée", "caisse", (16, 9), etat="ouverte", echelle=1.15, dx=-.1, dy=.3, angle=25),
        thing("tonneau d'huile de baleine", "tonneau", (13, 5), echelle=1.2, dx=.1, variante="b", note="l'huile du feu du phare : ça brûle"),
        thing("chaise brisée", "chaise", (10, 9), etat="brisée", echelle=1.0, dx=-.3, dy=.2),
        seat("chaise du gardien", (14, 10), (13.7, 11.4), lean=15, echelle=1.0, dx=.2, variante=""),
        thing("table du gardien", "table ronde", (13, 11), etat="renversée", echelle=1.5, dx=.2, dy=-.1, angle=10, variante=""),
        thing("sac de toile", "sac", (8, 6), etat="vidé", echelle=1.0, dx=.3, dy=.2),
        thing("lanterne du gardien", "lanterne", (12, 6), etat="éteinte", echelle=.8, dx=-.3, variante=""),
        thing("banc renversé", "banc", (9, 8), etat="renversé", taille=(2, 1), dx=.1, dy=-.3, angle=70),
    ],
    "phare_haut": [
        thing("lampe du phare", "brasier", (11, 7), etat="éteint", taille=(2, 2), peint=True, note="le feu du phare : il faut de l'huile et ôter la barre de fer qui bloque la lentille"),
        thing("trappe de l'échelle", "trappe", (8, 4), etat="ouverte", taille=(2, 2), peint=True, note="seul accès ; refermée et chargée, on ne monte plus"),
    ],
    "grotte": [
        thing("lanterne des naufrageurs", "lanterne", (7, 10), peint=True, note="la seule lumière de la plage : éteinte ou brisée, tout le monde est dans le noir"),
        thing("caisses du butin", "caisse", (5, 7), echelle=1.15, dx=.15, variante="", note="le butin des naufrages : étoffes, vaisselle d'étain"),
        thing("caisse d'huile de lampe", "caisse", (5, 8), echelle=1.1, dx=.2, dy=.1, angle=14, variante="c", note="ça brûle"),
        thing("sac de vaisselle d'étain", "sac", (6, 7), echelle=.95, dx=.1, dy=-.25, variante="b"),
        thing("tonnelets de l'escalier", "tonneau", (10, 6), echelle=1.05, dx=.1, dy=-.2, variante="b", note="huile de lampe : ça brûle"),
        thing("tonnelet d'eau douce", "tonneau", (7, 6), echelle=.9, dx=.3, dy=-.2, variante="c"),
        thing("barils du rivage", "tonneau", (15, 5), echelle=1.1, variante=""),
        thing("cordages mouillés", "corde", (14, 5), echelle=.9, dx=-.1, dy=.2),
        thing("sac de voile", "sac", (9, 9), echelle=.9, dx=.2, variante=""),
        thing("coffre de Morvan", "coffre", (12, 9), cache=True, note="cerclé de fer, à demi enfoui près de la barque : il ne sert que dans « La Cave du Fanal », où on le montre quand le groupe arrive sur la plage"),
    ],
    "taverne": [
        # the room is painted empty: every piece of furniture is a thing, laid off the grid, a little askew, as in a room people use
        thing("longue table", "table", (3, 8), taille=(1, 3), angle=90, dx=.55, variante="b", note="la table commune, il n'y a pas de comptoir : c'est ici qu'on sert ; on peut monter dessus ou la renverser à trois"),
        thing("banc de la longue table", "banc", (5, 8), taille=(1, 3), angle=90, dx=.15, variante=""),
        thing("chandelles de la longue table", "lanterne", (3, 10), echelle=0.56, dx=.55, dy=-.2, variante="c"),
        thing("table du centre", "table ronde", (8, 8), echelle=1.88, dx=.5, dy=.1, angle=20, variante=""),          # its middle: 9.0, 8.6
        seat("chaise bancale", (7, 8), (9.0, 8.6), lean=-12, echelle=0.94, dx=.25, dy=-.2, variante=""),
        seat("chaise du centre", (10, 8), (9.0, 8.6), lean=10, echelle=1.0, dx=-.05, dy=.35, variante=""),
        thing("tabouret", "chaise", (9, 9), echelle=0.88, dx=-.3, dy=.5, angle=10, variante="b"),
        thing("table du fond", "table ronde", (14, 8), echelle=1.88, dx=.5, angle=350, variante="c", note="une vieille carte de la côte y est clouée d'un coup de dague"),
        seat("fauteuil de la patronne", (16, 8), (15.0, 8.5), echelle=1.12, dx=-.05, dy=.1, variante="c"),
        seat("chaise du fond", (13, 8), (15.0, 8.5), lean=8, echelle=1.0, dx=.15, dy=-.1, variante=""),
        thing("table des dés", "table ronde", (12, 11), echelle=1.75, dx=.3, dy=.2, variante="b", note="un damier, des pions : une partie arrêtée en plein milieu"),
        seat("chaise repoussée", (13, 12), (12.8, 11.7), lean=35, echelle=1.0, dx=.1, variante=""),
        thing("table des pêcheurs", "table ronde", (17, 11), echelle=1.75, dx=.3, dy=.1, angle=75, variante=""),
        thing("tabouret des pêcheurs", "chaise", (16, 11), echelle=0.88, dx=-.15, dy=.3, angle=40, variante="b"),
        thing("table du coin", "table ronde", (7, 11), echelle=1.75, dx=.4, dy=.2, angle=310, variante=""),
        seat("chaise du coin", (8, 12), (7.9, 11.7), lean=-8, echelle=1.0, dx=.3, dy=.1, variante=""),
        thing("banc du mur nord", "banc", (8, 5), taille=(2, 1), dy=-.1, variante="c"),
        thing("tonnelet de rhum", "tonneau", (3, 5), echelle=1.06, dx=.1, variante="b"),
        thing("tonnelet de vinaigre", "tonneau", (4, 5), echelle=1.0, dx=.15, dy=.2, variante=""),
        thing("caisse de harengs", "caisse", (5, 5), echelle=1.12, dx=.3, angle=12, variante=""),
        thing("sacs de farine", "sac", (6, 5), echelle=1.25, dx=.3, dy=.1, variante="b"),
        thing("coffre de la patronne", "coffre", (14, 5), etat="verrouillé", echelle=1.06, dx=.3, dy=-.1, variante="b", note="serrure difficulté 13 : le linge, la recette de la semaine (douze pièces d'argent) et un trousseau de clés"),
        thing("feu de la cheminée", "feu", (17, 6), taille=(2, 1), peint=True, note="le feu brûle qui y tombe"),
        thing("trappe de la cave", "trappe", (6, 7), cache=True, note="au pied de la longue table, sous une natte : elle ne sert que dans « La Cave du Fanal », où on la montre dès l'entrée dans la salle"),
        thing("grand tonneau", "tonneau", (20, 9), echelle=1.56, dx=-.1, variante="", note="bière ; percé, il inonde le coin de l'âtre"),
        thing("tonneau de cidre", "tonneau", (20, 10), echelle=1.25, dx=-.05, dy=.2, variante="b"),
        thing("tonneau d'eau", "tonneau", (20, 11), echelle=1.19, dx=-.1, dy=.35, variante="c"),
        thing("sac à dos oublié", "sac", (19, 12), echelle=1.0, dx=.3, dy=.3, angle=30, variante="c", note="sous le banc : celui d'un voyageur parti sans payer ; une corde, un briquet, une lettre d'amour"),
    ],
    "village": [
        # the quay is painted bare: what lies on it is laid as things, off the grid
        thing("caisses de l'entrepôt", "caisse", (14, 6), echelle=1.3, dx=.1, dy=-.3, variante="", note="on peut grimper dessus ou s'abriter derrière"),
        thing("cages à homards", "caisse", (15, 6), echelle=1.15, dx=.3, dy=-.2, angle=18, variante="c"),
        thing("caisse de sel", "caisse", (11, 6), echelle=1.1, dx=-.2, dy=-.3, variante="b"),
        thing("tonneau de saumure", "tonneau", (16, 6), echelle=1.15, dx=.35, dy=-.1, variante="b"),
        thing("tonneau d'eau de pluie", "tonneau", (10, 5), echelle=1.1, dx=.3, dy=-.2, variante="c", note="sous la gouttière"),
        thing("sacs de grain", "sac", (17, 5), echelle=1.05, dx=.1, variante="b"),
        thing("cordages lovés", "corde", (16, 9), echelle=.9, dx=-.2),
        thing("filets en tas", "corde", (3, 9), echelle=1.0, dx=-.2, dy=-.2, etat="coupée", note="des filets à ravauder"),
        thing("caisse du coin ouest", "caisse", (2, 9), echelle=1.05, dx=-.1, dy=-.3, variante=""),
        thing("banc des vieux", "banc", (8, 5), taille=(2, 1), dx=-.3, dy=-.2, variante="c", note="devant la maison éclairée"),
        thing("lanterne du quai", "lanterne", (12, 7), echelle=.8, dx=-.3, variante="b", note="posée par terre près des barques"),
        thing("sac à dos de pêcheur", "sac", (18, 6), echelle=.85, dx=-.2, dy=.2, variante="c"),
    ],
    # ---- Les Trois Vagues, chapitre 1 ----
    "route_cotiere": [
        thing("lanterne scellée", "lanterne", (11, 10), cache=True, note="sous les casseroles de la charrette de Jos : une lueur bleue qui ne chauffe pas ; à montrer quand un personnage la trouve"),
    ],
    "baie_sacree": [
        thing("bûcher de Tanguy", "feu", (16, 7), etat="éteint", taille=(3, 3), peint=True, note="des os, une boucle de ceinture, un lambeau de peau marqué de trois traits"),
        thing("caisses du ponton", "caisse", (18, 6), peint=True),
    ],
    "ruines_temple": [
        thing("brasier du rite", "brasier", (10, 9), peint=True, note="le renverser demande une action et un test de Force difficulté 12 ; le feu se répand sur deux cases autour"),
        thing("porte scellée", "porte", (7, 4), etat="verrouillée", peint=True, note="pas de serrure : un creux rond où l'anneau aux trois vagues s'enfonce et tourne ; derrière, l'escalier de la crique (lieu crique_promontoire)"),
        thing("offrandes sous la dalle", "coffre", (9, 9), cache=True, note="sous une dalle descellée au pied de l'autel : une potion de soins et une perle ; à montrer quand on fouille l'autel"),
        thing("aiguille des offrandes", "aiguille empoisonnée", (9, 9), note="les gardiens du cercle ont piégé le coffret des offrandes : l'aiguille pique qui l'ouvre sans la trouver (indice : une tache brune séchée sur le fermoir)"),
    ],
    "crique_promontoire": [
        thing("globe de la lueur", "lanterne", (16, 9), peint=True, note="un globe de verre scellé à la cire noire, au fond de l'eau : il appelle les noyés ; le briser (CA 12, 5 PV) ou le sortir de l'eau les fait retomber"),
        thing("caisse marquée", "caisse", (8, 3), dx=.1, echelle=1.05, variante="", note="cierges de cire noire à mèche bleue ; au fer, sur le couvercle, une bouche barrée d'un trait ; une ardoise au fond"),
        thing("seconde caisse", "caisse", (9, 3), dx=.2, dy=.1, echelle=.9, variante="c", note="vide ; de la paille et l'odeur de la cire"),
        thing("cordages du fond", "corde", (10, 4), dx=-.2, echelle=.9, note="pour hisser les caisses par l'escalier"),
        thing("tonnelet de sel", "tonneau", (3, 6), dx=.3, echelle=.9, variante="b", note="du gros sel, pour les rites"),
        thing("sac de cire", "sac", (7, 4), dx=.2, dy=.2, echelle=.85, variante="", note="des pains de cire noire, pas encore coulés en cierges"),
        thing("coffre du naufrage", "coffre", (8, 13), cache=True, note="à demi enfoui entre les rochers du sud : vingt-cinq pièces d'or anciennes et une fiole d'antitoxine ; à montrer quand on fouille les rochers"),
    ],
    # ---- Les Trois Vagues, chapitre 2 ----
    "gue_du_bois": [
        thing("caisse de cierges", "caisse", (4, 5), taille=(2, 2), peint=True, note="deux rangs de cierges blonds, et dessous un rang de cierges noirs à mèche bleue"),
    ],
    "abbaye_cloitre": [
        # the picture was emptied of its furniture (19 Nov): every piece of it is a thing
        thing("grille de la crypte", "grille", (11, 2), etat="verrouillée", taille=(2, 1), note="sous la tour : l'escalier de la crypte est derrière ; la clé d'Anselme, l'anneau de cuivre, ou serrure difficulté 15"),
        thing("porte du scriptorium", "porte", (6, 4)),
        thing("pupitre du copiste", "bureau", (3, 3), echelle=1.1, dx=.2, dy=.2, variante=""),
        thing("second pupitre", "bureau", (5, 3), echelle=1.1, dx=-.1, dy=.2, variante="b"),
        thing("tabouret du copiste", "chaise", (4, 4), echelle=.85, dx=-.3, dy=-.1, variante="b"),
        thing("chandelles du scriptorium", "lanterne", (5, 5), echelle=.6, dx=-.1, variante="c"),
        thing("banc du chapitre", "banc", (3, 7), taille=(1, 3), angle=90, dx=.1, variante=""),
        thing("lutrin du chapitre", "livre", (5, 8), etat="fermé", echelle=.9, note="la règle de l'abbaye ; on n'y parle que par ardoise"),
        thing("grand livre", "livre", (4, 11), etat="ouvert", taille=(2, 1), echelle=1.1, note="la chronique de l'abbaye : la première règle est le silence de la cloche d'en bas"),
        thing("rayonnage de la bibliothèque", "caisse", (3, 12), echelle=.9, variante="c", note="des chroniques plus anciennes, illisibles d'humidité"),
        thing("coffre du trésor", "coffre", (5, 12), cache=True, note="le trésor de l'abbaye, que Dom Aubin ouvre à la fin : la lanterne de révélation, deux potions de soins, l'or"),
        thing("porte du comptoir", "porte", (17, 4), etat="verrouillée", note="serrure difficulté 15, ou la clé qu'Anselme porte au cou"),
        thing("registres du cellérier", "bureau", (19, 4), echelle=1.2, dx=.3, variante="c", note="des dons d'un bienfaiteur de Port-Lumineux, des envois de cire de mer vers la Lisière, la Foire aux Sels et le puits"),
        thing("coffret du cellérier", "coffre", (20, 3), etat="verrouillé", echelle=.8, note="la lettre au sceau des trois vagues arrivée ce matin : « Sonnez cette nuit. Trois coups. »"),
        thing("table du réfectoire", "table", (19, 7), taille=(1, 3), angle=90, dx=.5, variante="b"),
        thing("banc du réfectoire", "banc", (18, 7), taille=(1, 3), angle=90, dx=.4, variante=""),
        thing("second banc du réfectoire", "banc", (20, 7), taille=(1, 3), angle=90, dx=.15, variante=""),
        thing("tonneau du réfectoire", "tonneau", (18, 9), echelle=.9, dx=-.3, note="de la petite bière"),
        thing("paillasse des hôtes", "couchage", (18, 11), etat="déplié", echelle=1.1, dx=.2),
        thing("seconde paillasse", "couchage", (20, 11), etat="déplié", echelle=1.1, dx=-.1),
        thing("coffre des hôtes", "coffre", (20, 12), echelle=.8, variante="b"),
        thing("lanterne de la porterie", "lanterne", (10, 12), dx=.3, echelle=.8),
    ],
    "crypte_cloche": [
        thing("corde de la cloche", "corde", (11, 3), taille=(2, 2), peint=True, note="la couper : une attaque contre une classe d'armure 11, 8 points de vie ; coupée, la cloche ne sonne plus"),
        thing("lanterne d'Anselme", "lanterne", (14, 3), echelle=.8, note="posée au sol près de la corde"),
        thing("dalle des gargouilles", "fléchettes empoisonnées", (12, 13), note="au fond de la crypte, les gargouilles crachent des fléchettes quand on marche sur cette dalle (indice : les becs des gargouilles sont noircis, des fléchettes rouillées traînent au sol)"),
    ],
    # ---- Les Trois Vagues, chapitre 3 ----
    "chaussee_noyee": [
        thing("torche de l'ouest", "torche", (10, 6), peint=True, note="allumée par ceux qui guettent la brèche"),
        thing("torche de l'est", "torche", (13, 6), peint=True),
        thing("charrette de sel", "caisse", (6, 7), taille=(3, 2), peint=True, note="quatre sacs de sel gris ; sous les sacs, rien : la bête a été dételée"),
        thing("planche de la brèche", "banc", (11, 7), note="une planche jetée sur la brèche : la renverser coupe le passage du nord de la route"),
        thing("sac du saunier", "sac", (19, 13), cache=True, note="sur l'îlot de l'arbre mort : une reconnaissance de dette au sceau de la Peseuse, déchirée en deux"),
    ],
    "foire_aux_sels": [
        thing("lanterne de l'ouest", "lanterne", (9, 6), peint=True),
        thing("lanterne de l'est", "lanterne", (14, 6), peint=True),
        thing("table des enchères", "table", (8, 11), note="là où le crieur pose les lots ; un marteau de bois, une sonnette"),
        thing("registre des dettes", "bureau", (12, 4), echelle=.85, note="sous l'auvent : le nom de chaque saunier et ce qu'il doit ; le dernier lot de ce soir y est écrit d'une autre encre"),
        thing("coffre de la Peseuse", "coffre", (11, 4), etat="verrouillé", echelle=.8, note="serrure difficulté 15 : les reconnaissances de dette des sauniers, et une lettre au sceau des trois vagues"),
        thing("barriques de saumure", "tonneau", (15, 11), note="on peut en faire rouler une : elle renverse qui est sur son chemin (Dextérité difficulté 12)"),
        thing("caisse de poids de bronze", "caisse", (8, 6), echelle=.8),
        thing("banc des sauniers", "banc", (15, 6)),
        thing("corde du puits", "corde", (13, 7), echelle=.8, note="enroulée sur la margelle : douze mètres, de quoi descendre"),
        thing("trappe de la cave", "trappe", (10, 5), cache=True, note="sous une natte, au seuil de la maison du poids : l'escalier de la cave, qui donne sur les vieilles galeries de sel"),
    ],
    "puits_sans_nom": [
        thing("treuil de la dalle", "levier", (5, 12), note="il descend la dalle qui ferme le puits d'en bas : deux actions, ou une avec un test de Force difficulté 13 ; la dalle baissée, les voix de la place ne descendent plus"),
        thing("corde du seau", "corde", (11, 4), taille=(2, 2), peint=True, note="la couper fait tomber le seau ; elle ne ferme pas le puits"),
        thing("tonneaux de saumure", "tonneau", (7, 13), taille=(3, 2), peint=True),
        thing("lanterne de la rampe", "lanterne", (16, 11), etat="éteinte", peint=True),
        thing("brasero des hommes de la Peseuse", "brasier", (15, 5), note="le renverser répand des braises sur deux cases"),
        thing("échelle de la corniche", "echelle", (19, 7), taille=(2, 2), peint=True, note="retirée, on ne monte plus à la corniche"),
        thing("coffre des sauniers", "coffre", (1, 7), cache=True, note="au fond de la galerie de l'ouest : les offrandes qu'on jetait au puits autrefois, ramassées par quelqu'un"),
        thing("puisard de la galerie", "fosse à pieux", (1, 8), note="qui a ramassé les offrandes garde le chemin : une fosse à pieux sous une croûte de sel, devant le coffre (indice : des traces de pas qui la contournent toutes)"),
    ],
    # ---- Les Trois Vagues, chapitre 4 : Le Chant des Monts-Chauves ----
    "pont_de_corde": [
        thing("cordes du pont, côté ouest", "corde", (5, 8), echelle=.7, note="les deux cordes porteuses de la rive ouest, nouées aux poteaux : classe d'armure 11, 8 points de vie chacune ; coupées toutes les deux, le pont tombe de ce côté"),
        thing("cordes du pont, côté est", "corde", (17, 7), echelle=.7, note="les deux cordes porteuses de la rive est : les péagers menacent de les couper si on force le passage"),
        thing("feu des péagers", "feu", (21, 11), peint=True),
        thing("tas de bûches", "caisse", (22, 10), peint=True, note="abri bas"),
        thing("coffre du péage", "coffre", (20, 10), etat="verrouillé", echelle=.8, note="serrure difficulté 13 : la recette de l'automne, et un billet signé « P.-L. » : « Nul ne monte avant le solstice. Après, laissez passer qui voudra. »"),
        thing("barrière du péage", "banc", (18, 8), angle=90, note="une perche en travers du sentier, à la sortie du pont : la renverser ouvre le passage"),
    ],
    "haut_corn": [
        thing("feu de la veille", "feu", (11, 8), taille=(2, 2), peint=True, note="le grand feu de la veille de fête"),
        thing("table des bergers", "table", (8, 6), taille=(3, 2), peint=True, note="le chœur des bergers y répète"),
        thing("table des carriers", "table", (13, 6), taille=(3, 2), peint=True, note="le chœur des carriers y répète"),
        thing("table de la chapelle", "table", (8, 11), taille=(3, 2), peint=True, note="le chœur de la chapelle y répète"),
        thing("table des anciens", "table", (13, 11), taille=(3, 2), peint=True, note="les vieux du village y jouent aux osselets et fredonnent sans y penser"),
        thing("tonneau de cidre", "tonneau", (16, 5), peint=True),
        thing("caisse de rubans", "caisse", (6, 8), peint=True),
        thing("étui du Chantre", "coffre", (13, 5), etat="verrouillé", cache=True, echelle=.75,
              note="un étui à musique de cuir noir, sous le porche de la chapelle : serrure difficulté 14 ; dedans, les trois cantiques sur un seul feuillet, superposés, et une lettre signée « P.-L. »"),
    ],
    "orgue_de_pierre": [
        thing("veilleuse de l'ouest", "torche", (5, 9), peint=True),
        thing("veilleuse du milieu", "torche", (12, 7), peint=True),
        thing("veilleuse de l'est", "torche", (17, 9), peint=True),
        thing("vanne de l'ouest", "levier", (6, 8), echelle=.8, note="une barre de fer scellée au pied de la bouche de l'ouest : l'abaisser fait tomber la dalle qui ferme son conduit (une action et un test de Force (Athlétisme) difficulté 13, contre le vent)"),
        thing("vanne du milieu", "levier", (11, 6), echelle=.8, note="la barre de fer de la bouche du milieu : même geste, même difficulté"),
        thing("vanne de l'est", "levier", (17, 10), echelle=.8, note="la barre de fer de la bouche de l'est : même geste, même difficulté"),
        thing("coffre du sonneur", "coffre", (15, 6), cache=True, note="au fond de la niche du nord-est, sous la neige : ce que les sonneurs de cor gardaient là-haut pour les nuits de tempête"),
    ],
    # ---- Les Trois Vagues, chapitre 5 : La Dette du Prévôt ----
    "quai_des_fanaux": [
        thing("lanterne du porche, à l'ouest", "lanterne", (8, 4), peint=True, note="une des trois qui brûlent encore"),
        thing("lanterne du porche, à l'est", "lanterne", (14, 4), peint=True),
        thing("lanterne du coin", "lanterne", (1, 8), echelle=.9, variante="b", note="posée par un passant sur une borne : la troisième qui brûle"),
        thing("lanterne de la fontaine", "lanterne", (8, 9), etat="éteinte", echelle=.9, variante="", note="sur son mât : les allumeurs viennent de l'éteindre"),
        thing("lanterne du milieu", "lanterne", (15, 9), etat="éteinte", echelle=.9, variante=""),
        thing("lanterne de la voiture", "lanterne", (22, 9), etat="éteinte", echelle=.9, variante=""),
        thing("grille de la Prévôté", "grille", (11, 4), etat="verrouillée", note="serrure difficulté 15, ou la clef du capitaine Brieg"),
        thing("perches d'allumeur", "echelle", (17, 5), etat="à terre", echelle=.9, note="trois perches à éteignoir posées contre le mur : l'éteignoir est neuf"),
        thing("tonneau d'eau de pluie", "tonneau", (2, 5), echelle=1.1, variante="c"),
        thing("banc de pierre du quai", "banc", (17, 8), taille=(2, 1), variante="b"),
        thing("cordages de la jetée", "corde", (19, 9), echelle=.9),
    ],
    "hotel_de_la_prevote": [
        # the study is painted empty: all its furniture is laid as things
        thing("maquette de la côte", "table ronde", (5, 6), echelle=2.2, dx=.4, dy=.3, variante="c", note="la côte en relief, un petit phare de cuivre pour chaque feu ; presque tous sont couchés, une date sous chacun"),
        thing("bureau du Prévôt", "bureau", (15, 7), echelle=1.7, dx=.3, variante="", note="à fouiller : le journal de bord de la Lumineuse, gonflé d'eau de mer"),
        seat("fauteuil du Prévôt", (16, 6), (15.8, 7.5), echelle=1.2, dx=-.4, dy=.1, variante="c"),
        seat("chaise des visiteurs", (14, 9), (15.8, 7.5), lean=-10, echelle=1.0, dx=.2, variante=""),
        thing("chandelles du bureau", "lanterne", (14, 7), echelle=.5, dx=.5, dy=-.2, variante="c"),
        thing("registre des feux", "livre", (6, 11), etat="ouvert", echelle=1.1, note="sur son lutrin : les comptes de la Prévôté ; dernière ligne, « Reste dû : rien. Reste en caisse : rien. »"),
        thing("coffre de la Prévôté", "coffre", (18, 12), etat="verrouillé", echelle=1.4, dx=-.2, variante="c", note="serrure difficulté 15, la clef est au cou du Prévôt : le Plan des feux, deux potions, une gemme dans un écrin"),
        thing("aiguille de la serrure", "aiguille empoisonnée", (18, 12), note="la serrure du coffre cache une aiguille : elle pique qui l'ouvre sans la clef du Prévôt (indice : un trou d'épingle sous le trou de la serrure)"),
        thing("gardien de bouclier", "statue", (18, 6), echelle=1.3, variante="b", note="une armure d'apparat entre les fenêtres : il s'éveille si on force le coffre, le bureau ou la petite porte ; retire-le alors de la carte et pose son pion"),
        thing("porte du réduit", "porte", (11, 14), etat="verrouillée", note="serrure difficulté 13 ; on entend frapper derrière : Azenor"),
        thing("lit de camp", "lit", (10, 15), etat="défait", taille=(1, 1), echelle=1.3, angle=90, note="dans le réduit"),
        thing("banc des solliciteurs", "banc", (4, 11), taille=(1, 2), angle=90, dx=-.2, variante="c"),
        thing("tabouret de la cheminée", "chaise", (12, 5), echelle=.9, variante="b", peint=True),
    ],
    "fanal_roi": [
        thing("lampe du Fanal-Roi", "brasier", (11, 6), etat="éteint", taille=(2, 2), peint=True, note="le plus grand feu de la côte, froid ; il faut ôter la barre, verser l'huile et allumer"),
        thing("barre de la lentille", "levier", (13, 8), echelle=.9, note="la barre de fer que le Prévôt a coincée dans la lentille : Force (Athlétisme) difficulté 15, ou deux ensemble difficulté 12"),
        thing("trappe de l'escalier", "trappe", (12, 3), etat="ouverte", note="une trappe de fer : fermée, plus personne ne monte ni ne descend"),
        thing("tonneau d'huile", "tonneau", (12, 4), cache=True, echelle=1.1, variante="b", note="celui que le groupe a monté : montre-le quand il arrive en haut de l'escalier"),
        thing("briquet du gardien", "sac", (9, 7), echelle=.6, note="une sacoche tombée près de la lampe : un briquet, de l'amadou sec dans une boîte de fer"),
        thing("caisse de mèches", "caisse", (15, 11), echelle=1.0, variante="b"),
    ],
    # ---- L'Horloge de Maître Cadran ----
    "boutique_cadran": [
        thing("porte de la boutique", "porte", (11, 13), etat="verrouillée", note="la clé d'Honorine l'ouvre ; outils de voleur difficulté 12"),
        thing("porte de l'atelier", "porte", (11, 7), etat="fermée"),
        thing("porte de la vitrine", "porte", (8, 11), etat="ouverte", note="entre le salon et la pièce de la vitrine"),
        thing("porte de la réserve", "porte", (14, 9), etat="fermée"),
        thing("porte de la cour", "porte", (20, 13), etat="verrouillée", note="outils de voleur difficulté 13 ; les hommes de Gaspard la crochètent"),
        thing("grille de la ruelle", "grille", (15, 13), etat="verrouillée", taille=(2, 1), note="vieille grille cadenassée sur la ruelle : Force difficulté 18 ; Ambroise n'en a plus la clé"),
        thing("levier du remontoir", "levier", (5, 3), echelle=.8, note="premier levier : on remonte"),
        thing("levier du balancier", "levier", (5, 4), echelle=.8, note="deuxième levier : on balance"),
        thing("levier de la sonnerie", "levier", (5, 5), echelle=.8, note="troisième levier : on chante"),
        thing("carnet d'Ambroise", "livre", (13, 4), echelle=.8, note="sa dernière page parle de Gaspard ; plus haut : « On remonte, on balance, puis on chante »"),
        thing("lampe de l'établi", "lanterne", (8, 4), echelle=.8),
        thing("coffret des pièces fines", "coffre", (20, 3), etat="verrouillé", echelle=.9, note="serrure difficulté 13 ; clé à la chaîne de montre d'Ambroise ; dedans : quarante roues, une potion de soins, dix pièces d'or"),
        thing("aiguille du coffret", "aiguille empoisonnée", (20, 3), note="indice : un dard gravé sur la serrure, « Qui n'a pas la clé se pique »"),
        thing("filet de la réserve", "filet piégé", (16, 10), note="fil de laiton à hauteur de cheville ; écriteau « Attention, petit voleur, le filet est pour toi »"),
        thing("filet déchiré", "sac", (17, 12), cache=True, note="le filet qui a pris un homme de Gaspard la nuit dernière ; un bouton de veste arraché dedans"),
        thing("caisse de ressorts", "caisse", (19, 12)),
        thing("caisse de cadrans", "caisse", (21, 12), variante="b"),
        thing("tabouret d'Ambroise", "chaise", (9, 3), echelle=.9, variante="b"),
    ],
    "beffroi_vermeil": [
        thing("trappe du beffroi", "trappe", (4, 13), etat="ouverte", note="l'échelle descend aux étages du beffroi"),
        thing("levier de l'heure", "levier", (6, 13), peint=True, note="baissé : le balancier et les rouages s'arrêtent un round"),
        thing("caisse à outils du sonneur", "caisse", (17, 9), taille=(3, 3), peint=True, note="burettes d'huile, clés, une corde"),
        thing("lanterne du sonneur", "lanterne", (18, 8), etat="éteinte", peint=True),
    ],
    # ---- Le Marché de la Lune Creuse ----
    "marche_lune_creuse": [
        thing("trappe de la réserve", "trappe", (16, 4), cache=True, trouver={"comp": "Investigation", "dd": 12},
              note="derrière le comptoir de Grignote, sous un tapis ; mène à reserve_de_grignote"),
        thing("comptoir de Grignote", "table", (14, 5), taille=(4, 2), peint=True, note="le flacon de souvenirs est sur l'étagère du haut"),
        thing("flacon de souvenirs", "lanterne", (17, 4), echelle=.6, note="« Souvenirs d'une herbière, soixante-dix ans, très bon état » : une lueur bleue"),
        thing("étal des rêves", "table", (5, 4), taille=(3, 2), peint=True),
        thing("bocaux de rêves", "lanterne", (7, 5), peint=True, note="six grands bocaux qui brillent, « Lot pour la grande criée »"),
        thing("panier de bocaux", "sac", (9, 8), cache=True, note="le panier d'Ortie, à montrer au final"),
        thing("table des gobelets", "table ronde", (10, 11), variante="b", note="le jeu de Gros-Pouce"),
        thing("étal Plumes et Lucioles", "table", (19, 7), taille=(2, 3), peint=True),
        thing("cage des lucioles", "lanterne", (18, 9), echelle=.8, note="trois esprits follets ; serrure difficulté 13 ; « brisée » quand on l'ouvre"),
        thing("étal du marchand de noms", "table", (19, 10), taille=(2, 3), peint=True),
        thing("caisse de météo en bouteille", "caisse", (7, 11), echelle=.9, note="un orage, du brouillard, un arc-en-ciel"),
        thing("gong de la criée", "lanterne", (10, 6), etat="éteinte", echelle=.8, note="faute d'un genre « gong » : Grignote le frappe pour ouvrir la criée"),
        thing("tonneau de cidre de fée", "tonneau", (18, 7), taille=(1, 2), peint=True),
        thing("caisses du Marché", "caisse", (8, 12), taille=(3, 1), peint=True),
        thing("lanterne de Bourru", "lanterne", (13, 13), echelle=.8),
    ],
    "reserve_de_grignote": [
        thing("fosse du couloir", "fosse à pieux", (7, 7), note="couvre deux cases sur deux ; la rangée du nord, le long du mur, reste sûre ; indices : les traces de pas filent en rang le long du mur, « PAS LÀ, IDIOT » à la craie"),
        thing("dalle qui chante", "fléchettes empoisonnées", (14, 7), note="la dalle du milieu du seuil de la chambre forte ; indices : dalle propre et brillante, trous bourrés de toiles d'araignée, une fléchette dans une poutre"),
        thing("coffre de Grignote", "coffre", (16, 3), etat="verrouillé", note="serrure difficulté 15 ; clé à la ceinture de Grignote ; cent quatre-vingts pièces d'or et des pierres fines"),
        thing("aiguille du coffre", "aiguille empoisonnée", (16, 3), note="indice : une tête de mort souriante peinte sur la serrure, « Bisou piquant »"),
        thing("vieux coffre ventru", "coffre", (16, 12), variante="c", note="c'est une mimique : le MJ retire l'objet et pose le pion quand on le touche"),
        thing("caisse des consignes", "caisse", (21, 3), taille=(1, 3), peint=True, note="sous une bâche : les six bocaux de rêves et les autres lots de la criée"),
        thing("étagère des fioles", "caisse", (17, 3), taille=(2, 1), peint=True),
        thing("tonneau de vin de mûres", "tonneau", (20, 6), taille=(2, 2), peint=True),
        thing("bout de chandelle", "lanterne", (4, 5), etat="éteinte", echelle=.6),
    ],
    # ---- Les Quatre Cloches de Cimeclaire ----
    "monastere_cimeclaire": [
        thing("porte du monastère", "porte", (11, 13), etat="ouverte", taille=(2, 1)),
        thing("porte du cellier", "porte", (11, 3), etat="verrouillée", taille=(2, 1), note="clé à la ceinture de frère Bastien ; outils de voleur difficulté 15, Force difficulté 17"),
        thing("porte de la chapelle", "porte", (16, 5), etat="ouverte"),
        thing("porte de la cellule", "porte", (7, 5), etat="fermée"),
        thing("porte du réfectoire", "porte", (16, 10), etat="ouverte"),
        thing("porte du dortoir", "porte", (7, 9), etat="ouverte"),
        thing("porte du Pont du Ciel", "porte", (22, 10), etat="fermée", note="au fond du réfectoire ; elle s'ouvre sur la terrasse de l'est"),
        thing("cierge de l'aube", "torche", (18, 4), etat="éteinte", echelle=.8, note="Mère Aurore le garde ; allumé devant le Miroir, il montre les vraies formes"),
        thing("banc de la chapelle, à gauche", "banc", (17, 6)),
        thing("banc de la chapelle, à droite", "banc", (19, 5), taille=(2, 2), peint=True),
        thing("registre du cellier", "livre", (12, 2), echelle=.8, note="l'écriture change il y a trois mois ; des quartiers de viande montés de la vallée"),
        thing("tonneaux du cellier", "tonneau", (11, 2), echelle=.9),
        thing("brasero de la cour", "brasier", (14, 10)),
        thing("table du réfectoire", "table", (20, 10), taille=(1, 3), peint=True),
        thing("seconde table du réfectoire", "table", (18, 12)),
        thing("lit de Pio", "lit", (5, 10)),
        thing("lit de Dame Isaure", "lit", (6, 11), etat="défait", note="vide la nuit : elle descend prier devant la porte de fer"),
        thing("sac de Maître Fulbert", "sac", (2, 12), note="carnets, baromètre, le traité sur les gourdes de fer"),
    ],
    "crypte_cimeclaire": [
        thing("porte de la glacière", "porte", (12, 8), etat="verrouillée", note="une porte de fer au bas de l'escalier ; clé de Bastien ; outils de voleur difficulté 16 ; Force difficulté 18"),
        thing("statue de Mère Sigrune", "statue", (17, 3), taille=(2, 3), peint=True, note="la lampe de pierre ; un glyphe minuscule dessus"),
        thing("dalle de la lampe", "statue de feu", (17, 6), taille=(2, 1), source=(17, 4), note="indices : l'épitaphe, les pas gravés qui l'évitent, les brûlures en éventail"),
        thing("reliquaire de la fondatrice", "coffre", (19, 5), variante="c", note="le battant de la cloche du Nord et l'anneau de feuille morte"),
        thing("bloc de glace", "caisse", (3, 9), note="abri"),
        thing("second bloc de glace", "caisse", (10, 8), variante="b", note="abri"),
        thing("paille de frère Côme", "couchage", (4, 5), peint=True),
        thing("paille de sœur Agathe", "couchage", (8, 5), peint=True),
        thing("paille de frère Lucas", "couchage", (9, 5), peint=True),
        thing("torche de la crypte", "torche", (3, 8), etat="éteinte", peint=True),
    ],
    "pont_du_ciel": [
        thing("corde de la cloche du Nord", "corde", (18, 3), echelle=.7, note="la cloche est sans battant tant qu'on ne l'a pas remis (Athlétisme difficulté 13)"),
        thing("corde de la cloche de l'Est", "corde", (22, 8), echelle=.7),
        thing("corde de la cloche du Sud", "corde", (18, 12), echelle=.7),
        thing("corde de la cloche de l'Ouest", "corde", (15, 5), echelle=.7),
    ],
    # ---- La Braise d'En-Dessous, tier 1 : Clavière ----
    "maison_des_cles": [
        thing("porte de la rue", "porte", (11, 13), taille=(2, 1)),
        thing("porte de la salle du coffre", "porte", (11, 5), etat="verrouillée", taille=(2, 1), note="la clé est dans la poche d'Odon ; crochetage difficulté 15 ; enfoncer, Force 17"),
        # the solution: raise the iron, lower the copper, leave the brass alone (raising the brass drops the net on whoever raised it)
        thing("coffre de l'épreuve", "coffre", (3, 11), etat="verrouillé",
              condition={"si": {"levier de fer": "levé", "levier d'airain": "baissé", "levier de cuivre": "baissé"}, "alors": "ouvert", "sinon": "verrouillé"},
              note="s'ouvre seul sur la bonne combinaison ; ou crochetage difficulté 13 ; dedans vingt pièces d'or et une potion de soins"),
        thing("levier de fer", "levier", (3, 8), etat="baissé", echelle=.8),
        thing("levier d'airain", "levier", (3, 9), etat="baissé", echelle=.8, agit={"levé": {"filet de l'épreuve": "déclenché"}}),
        thing("levier de cuivre", "levier", (3, 10), echelle=.8),
        thing("filet de l'épreuve", "filet piégé", (4, 9), manuel=True,
              note="il ne joue pas au passage : le levier d'airain levé le fait tomber sur celui qui l'a levé, et le MJ peut aussi le déclencher ; indice : un filet roulé dans les poutres au-dessus des leviers (Perception 11)"),
        thing("statue du premier maître", "statue", (9, 1), note="un vieux serrurier de pierre qui tient la vitrine dans ses mains"),
        thing("vitrine de la Clé de Fer", "coffre", (9, 2), echelle=.7, note="une vitrine de verre sur les mains de la statue ; ouverte de l'intérieur pendant la Minute Noire, empreinte de main tiède"),
        thing("grille du Souffle", "trappe", (16, 3), echelle=.8, note="tiède, vis récemment dévissées, sceau de la petite clé d'argent ; trop étroite pour un adulte"),
        thing("dalle sans clé (ouest)", "fléchettes empoisonnées", (8, 3), note="indice : la dalle n'a pas de petite clé gravée, trous minuscules dans les murs (Perception 15) ; Crochetout a dit où marcher"),
        thing("dalle sans clé (est)", "fléchettes empoisonnées", (14, 3), note="indice : la dalle n'a pas de petite clé gravée (Perception 15)"),
        thing("dalle sans clé (grille)", "fléchettes empoisonnées", (16, 2), note="indice : la dalle n'a pas de petite clé gravée (Perception 15)"),
        thing("établi de l'ouest", "table", (2, 7), taille=(4, 1), peint=True),
        thing("établi de l'est", "table", (15, 7), taille=(5, 1), peint=True),
        thing("banc", "banc", (5, 11)),
        thing("caisse de cadenas", "caisse", (19, 11)),
    ],
    "place_des_lanternes": [
        thing("étal du fromager", "table", (7, 10)),
        thing("étal des jouets", "table", (16, 5)),
        thing("chariot de marrons", "brasier", (16, 10), note="on peut le renverser : un dé six de feu sur deux cases"),
        thing("caisses", "caisse", (5, 6)),
        thing("caisses du marché", "caisse", (18, 9), variante="b"),
        thing("tonneaux", "tonneau", (4, 9)),
        thing("tonneaux du marché", "tonneau", (19, 6), variante="b"),
        thing("réverbère nord", "lanterne", (8, 2)),
        thing("réverbère sud", "lanterne", (15, 12)),
        thing("réverbère est", "lanterne", (20, 8)),
        thing("réverbère ouest", "lanterne", (3, 7)),
        thing("banc", "banc", (8, 13)),
    ],
    "cachot_du_guet": [
        thing("grille de la cellule I", "grille", (2, 9), etat="verrouillée", taille=(2, 1), note="le levier qui porte le même nombre de traits l'ouvre ; le levier III les ouvre toutes"),
        thing("grille de la cellule II", "grille", (7, 9), etat="verrouillée", taille=(2, 1), note="le levier II l'ouvre ; le levier III les ouvre toutes"),
        thing("grille de la cellule III", "grille", (15, 9), etat="verrouillée", taille=(2, 1), note="le levier III l'ouvre, et toutes les autres ; III et IIII partagent la grande cellule"),
        thing("grille de la cellule IIII", "grille", (19, 9), etat="verrouillée", taille=(2, 1), note="le levier IIII l'ouvre ; le levier III les ouvre toutes"),
        thing("levier I", "levier", (1, 2), echelle=.8, agit={"baissé": {"grille de la cellule I": "ouverte"}, "levé": {"grille de la cellule I": "verrouillée"}}),
        thing("levier II", "levier", (2, 2), echelle=.8, agit={"baissé": {"grille de la cellule II": "ouverte"}, "levé": {"grille de la cellule II": "verrouillée"}}),
        thing("levier III", "levier", (3, 2), echelle=.8, note="cassé : ouvre toutes les grilles à la fois",
              agit={"baissé": {"grille de la cellule I": "ouverte", "grille de la cellule II": "ouverte", "grille de la cellule III": "ouverte", "grille de la cellule IIII": "ouverte"},
                    "levé": {"grille de la cellule I": "verrouillée", "grille de la cellule II": "verrouillée", "grille de la cellule III": "verrouillée", "grille de la cellule IIII": "verrouillée"}}),
        thing("levier IIII", "levier", (4, 2), echelle=.8, agit={"baissé": {"grille de la cellule IIII": "ouverte"}, "levé": {"grille de la cellule IIII": "verrouillée"}}),
        thing("table du poste", "table", (2, 3), peint=True, note="le trousseau de Tourneclé y est « oublié »"),
        thing("chaise du garde", "chaise", (4, 3)),
        thing("coffre du poste", "coffre", (1, 4), etat="verrouillé", note="les affaires du groupe ; la clé est sur le trousseau ; crochetage 12, forcer Force 14"),
        thing("porte vermoulue", "porte", (19, 5), taille=(3, 1), note="Force 10 pour l'ouvrir"),
        thing("grille du palier (ouest)", "grille", (7, 5), taille=(2, 1), peint=True, note="entre la salle de l'escalier et la salle de garde ; elle n'a plus de serrure"),
        thing("grille du palier (est)", "grille", (15, 5), taille=(2, 1), peint=True, note="entre la salle de l'escalier et la salle de garde ; elle n'a plus de serrure"),
        thing("oubliette de Gros-Louis", "fosse cachée", (20, 3), taille=(1, 1), note="indice : un carré de dalles plus propres, un courant d'air froid (Investigation 15) ; Pipette prévient ; une pointe de fer ou un pied de chaise la bloque"),
        thing("échelle du conduit", "echelle", (21, 2), note="remonte à la cour, puis aux toits (lieu toits_de_claviere)"),
        thing("lanterne du couloir", "lanterne", (6, 7)),
        thing("lanterne de la salle", "lanterne", (17, 7)),
    ],
    "toits_de_claviere": [
        thing("planche", "corde", (7, 2), peint=True, note="une planche jetée sur la ruelle ; Acrobaties 10 pour y courir ; raté, chute de trois mètres sur un appentis (un dé six)"),
        thing("tuiles neuves", "fosse cachée", (12, 8), note="un puits de lumière bouché d'une bâche goudronnée, chute de trois mètres dans un grenier ; indice : tuiles d'une autre couleur, aucun pigeon dessus (Perception 12) ; Gaspard le sait"),
        thing("filet du Matou", "filet piégé", (18, 10), note="un fil à la cheville, un filet à pigeons roulé au-dessus (Perception 11) ; on peut y faire passer les poursuivants"),
        thing("nid de Gaspard", "couchage", (19, 12), taille=(3, 2), peint=True),
        thing("pigeonnier", "caisse", (10, 4)),
        thing("pigeonnier du sud", "caisse", (14, 13), variante="b"),
        thing("échelle de la cour", "echelle", (1, 15)),
    ],
    "rues_de_claviere": [          # the streets under the rooftops (tools/paint_rues.py); its "liens" to the roofs are in the map itself
        thing("échelle de la cour", "echelle", (1, 15)),
        thing("trappe du conduit à charbon", "trappe", (1, 14), peint=True, note="le conduit descend au cachot du Guet"),
        thing("lanterne de l'auberge", "lanterne", (10, 8), peint=True),
        thing("lanterne de la cour", "lanterne", (13, 8), peint=True),
    ],
    "chapelle_froide": [
        thing("porte de la chapelle", "porte", (10, 14), etat="ouverte", taille=(5, 1)),
        thing("statue sans tête", "statue", (12, 4), note="un forgeron géant, sa tête de pierre gît à côté ; les mains ouvertes : le salut « Feu donné »"),
        thing("lampe de l'autel", "lanterne", (12, 8), echelle=.7, note="la flamme d'Ardéon, grosse comme un pouce ; Cendrin ne la laisse jamais s'éteindre"),
        thing("feu de Cendrin", "feu", (20, 11), peint=True),
        thing("table de Cendrin", "table ronde", (18, 10)),
        thing("couchage de Pipette", "couchage", (3, 7)),
        thing("couchage des petits", "couchage", (4, 10), variante="b"),
        thing("couchage du fond", "couchage", (3, 12), variante="c"),
        thing("trappe de la crypte", "trappe", (13, 10), cache=True, note="près de l'autel, invisible au tier 1 ; elle servira au tier 4"),
    ],
    "atelier_horloger": [
        thing("porte de l'atelier", "porte", (6, 14), etat="verrouillée", note="un judas de cuivre ; Dame Rouage n'ouvre qu'à qui répare son coucou"),
        thing("établi de Dame Rouage", "table", (11, 3), peint=True),
        thing("établi des rouages", "table", (14, 3), taille=(3, 1), peint=True),
        thing("levier sous l'établi", "levier", (12, 4), cache=True, trouver={"comp": "Investigation", "dd": 13}, echelle=.7,
              agit={"baissé": {"grille de la tour": "ouverte"}, "levé": {"grille de la tour": "verrouillée"}}, note="ouvre la grille de l'escalier ; Dame Rouage le montre si elle a confiance"),
        thing("grille de la tour", "grille", (18, 1), etat="verrouillée", note="le levier sous l'établi l'ouvre ; crochetage 15"),
        thing("dalle qui fait tic", "fléchettes empoisonnées", (18, 3), note="indice : la dalle fait « tic » sous le pied, trous dans les becs des coucous (Perception 15) ; boucher les becs les fait taire"),
        thing("le Veilleur de Bronze", "statue", (19, 5), taille=(1, 3), peint=True),
        thing("plaque du coffre-fort", "statue de feu", (20, 9), source=(19, 7), note="indice : sol noirci en éventail, glyphe sur la poitrine du Veilleur (Perception 10 à côté ; Arcanes 15 ; le gratter désarme)"),
        thing("coffre-fort", "coffre", (21, 9), etat="verrouillé", echelle=1.1, variante="c", note="la fausse Clé d'Airain et le carnet des comptes de la Grande Horloge ; la clé est au cou de Dame Rouage"),
        thing("aiguille du coffre-fort", "aiguille empoisonnée", (21, 9), note="indice : un petit trou brillant dans la serrure (Perception 15) ; ne pique pas avec la clé de Dame Rouage"),
        thing("horloge de parquet", "tonneau", (3, 4), note="une haute horloge : abri"),
        thing("horloge de parquet du sud", "tonneau", (8, 12), variante="b", note="une haute horloge : abri"),
    ],
    "grande_horloge": [
        thing("cœur de l'horloge", "coffre", (13, 1), etat="verrouillé", taille=(2, 2), peint=True,
              note="pas de serrure : s'ouvre quand on met les deux aiguilles de son petit cadran sur minuit ; une mauvaise heure fait sonner la cloche (Constitution 10 ou Assourdi une minute) ; dedans, la vraie Clé d'Airain"),
        thing("vitre du cadran", "porte", (21, 8), note="une vitre à charnière ; dehors, les aiguilles, à quarante mètres au-dessus de la place"),
        thing("levier du balancier", "levier", (10, 3), echelle=.8, note="bloque le balancier (et arrête l'horloge : tout le Carillon le remarque)"),
    ],
    "forge_des_compagnons": [
        thing("grandes portes", "porte", (11, 1), etat="ouverte", taille=(2, 1)),
        thing("foyer du nord-ouest", "feu", (5, 2), etat="éteint", taille=(2, 2), note="reprend si la vanne des Cheminées est ouverte"),
        thing("foyer du nord", "feu", (14, 2), etat="éteint", taille=(2, 1)),
        thing("foyer du sud-ouest", "feu", (5, 13), etat="éteint", taille=(2, 2)),
        thing("grand foyer", "feu", (11, 13), etat="éteint", taille=(3, 2), note="le plus grand des foyers ; reprend si la vanne des Cheminées est ouverte"),
        thing("foyer du sud-est", "feu", (17, 13), etat="éteint", taille=(2, 2)),
        thing("grille du grand foyer", "trappe", (12, 8), peint=True, note="par là montent les oxydeurs et les scarabées ; dessous, un puits tiède"),
        thing("trappe de la Chancellerie", "trappe", (12, 9), etat="verrouillée", echelle=.8,
              note="au fond du puits ; cadenas au sceau de la petite clé d'argent ; crochetage 13 ou Force 15 (Mère Tison a avantage) ; dessous, l'échelle des conduits (lieu conduits_du_souffle)"),
        thing("dent du cadenas", "aiguille empoisonnée", (12, 9), note="indice : petit trou brillant près du trou de la clé (Perception 15) ; Mère Tison : « La Chancellerie, elle met toujours une dent dans ses serrures »"),
        thing("tas de vieux fers", "caisse", (3, 12), note="à jeter aux oxydeurs : ils s'arrêtent pour manger"),
        thing("tabouret", "chaise", (9, 9)),
        thing("tabouret renversé", "chaise", (15, 10), etat="brisée"),
    ],
    "conduits_du_souffle": [
        thing("échelle de la forge", "echelle", (2, 1)),
        thing("plaques sans rivets", "fosse à pieux", (10, 7), taille=(1, 1), note="posée par la Chancellerie ; indice : plaques sans rivets, squelette de rat géant embroché en contrebas (Investigation 15, ou jeter une pierre)"),
        thing("plaques sans rivets (bis)", "fosse à pieux", (11, 7), taille=(1, 1), note="la passerelle fait deux cases de large"),
        thing("étais de la vieille voûte", "plafond piégé", (2, 12), note="indice : gravats frais, clous neufs, fil qui brille (Perception 11)"),
        thing("vanne de la Colline", "levier", (15, 13), note="petite clé d'argent"),
        thing("vanne du Carillon", "levier", (17, 13), note="roue dentée"),
        thing("vanne des Cheminées", "levier", (19, 13), etat="baissé", note="marteau"),
        thing("vanne du Retour", "levier", (21, 12), etat="baissé", note="flamme dans une main ; cadenassée (Force 13, ou Martel) ; jamais plus de deux vannes ouvertes, sinon les tuyaux sautent"),
        thing("plaque des conduits", "sac", (17, 7), echelle=.7, note="la plaque de laiton que Martel donne : le Plan du Souffle"),
    ],
    "four_abandonne": [
        thing("boîte de fer d'Escarbille", "coffre", (9, 7), etat="verrouillé", echelle=.8,
              note="serrure à trois molettes : fer, airain, cuivre (la combinaison est dessinée sur le mur au-dessus du hamac, Investigation 12) ; dedans les clés qu'elle a, un caillou rouge, une poupée brûlée, un petit bonnet roussi"),
        thing("hamac d'Escarbille", "couchage", (4, 6), peint=True),
        thing("fil du nid", "filet piégé", (4, 10), note="posé par Escarbille, sans méchanceté ; indice : fil de cuivre tendu bas, filet à oiseaux roulé dans le haut du four (Perception 11) ; Pipette prévient"),
        thing("trou vers la galerie", "trappe", (4, 9), etat="ouverte", peint=True, note="l'échelle vers la galerie effondrée (lieu conduits_du_souffle)"),
        thing("étagères de pots (nord)", "caisse", (17, 9), taille=(5, 1), peint=True, note="brûlent à partir du deuxième round de l'attaque : un dé six de feu à qui y entre ou y finit son tour"),
        thing("étagères de pots (milieu)", "caisse", (16, 11), taille=(6, 1), peint=True, note="brûlent à partir du deuxième round de l'attaque"),
        thing("étagères de pots (sud)", "caisse", (15, 13), taille=(7, 1), peint=True, note="brûlent à partir du deuxième round de l'attaque"),
        thing("poutre maîtresse", "corde", (19, 4), note="Force 14 en tapant dessus : le pan de toit tombe (un dé six à qui est dessus, il tombe)"),
        thing("tonneau", "tonneau", (11, 11)),
        thing("caisse", "caisse", (14, 6), taille=(2, 1), peint=True),
    ],
    "chancellerie": [
        thing("porte de la cave", "grille", (14, 1), taille=(3, 1), note="l'Escalier des Fondateurs (lieu porte_des_sept) ; les gardes ne descendent pas"),
        thing("grille des archives", "grille", (6, 10), etat="verrouillée", taille=(1, 2),
              note="sans serrure : s'ouvre quand on abaisse les quatre leviers dans l'ordre de la prière (fer, airain, cuivre, argent) ; un mauvais ordre fait sonner l'alarme, deux gardes en deux rounds, et les leviers se relèvent"),
        thing("levier de fer", "levier", (7, 8), echelle=.8),
        thing("levier d'airain", "levier", (7, 9), echelle=.8),
        thing("levier de cuivre", "levier", (7, 12), echelle=.8),
        thing("levier d'argent", "levier", (7, 13), echelle=.8),
        thing("cave à bois", "fosse cachée", (7, 10), taille=(1, 2), note="devant la grille ; indice : le tapis fait un creux, courant d'air chaud (Investigation 15)"),
        thing("REGISTRE DU SOUFFLE", "coffre", (2, 9), note="c'est une mimique (fiche Mimic) ; indice : tiède, pas de poussière dessous, une charnière en forme de dent (Perception 14, Investigation 12)"),
        thing("parchemin du serment", "livre", (4, 13), note="le serment des fondateurs ; en marge, de la main d'Ottilie : « Enfin. »"),
        thing("porte du cabinet", "porte", (17, 6), etat="verrouillée", note="crochetage 15 ; le passe de Crochetout ne l'ouvre pas"),
        thing("dent de la porte du cabinet", "aiguille empoisonnée", (17, 6), note="indice : petit trou brillant (Perception 15)"),
        thing("septième statue", "statue", (16, 4), echelle=1.2, note="plus grande que les autres, la bouche ronde"),
        thing("dalle devant le cabinet", "statue de feu", (16, 6), source=(16, 4), note="indice : tapis brûlé en éventail, glyphe sur le socle (Perception 10 à côté ; Arcanes 15 ; gratter désarme) ; les gardes longent le mur de gauche"),
        thing("bureau de la Chancelière", "bureau", (18, 4), taille=(4, 2), peint=True,
              note="tiroir secret (Investigation 13, ou la baguette des secrets) : le vrai Registre du Souffle et la lettre « Qu'on les accuse. Qu'on les perde. — O. »"),
        thing("cage dorée", "coffre", (21, 3), etat="ouvert", echelle=.6, note="vide : le lit de Monsieur Bouton"),
        thing("cheminée du cabinet", "feu", (21, 6), note="sur le manteau, l'étui de la baguette des secrets"),
        thing("bureau de Grisaille", "bureau", (3, 3), note="les faux aveux au nom de chaque personnage ; dans la corbeille, le mot sur l'embuscade"),
        thing("porte des cuisines", "porte", (17, 11)),
        thing("porte de service", "porte", (22, 10), etat="fermée"),
        thing("statue de fondateur (nord)", "statue", (6, 2), peint=True),
        thing("statue de fondateur (nord-est)", "statue", (11, 2), peint=True),
        thing("statue de fondateur (ouest)", "statue", (2, 5), peint=True),
        thing("statue de fondateur (archives)", "statue", (2, 8), peint=True),
        thing("statue de fondateur (archives, sud)", "statue", (2, 11), peint=True),
        thing("statue de fondateur (cuisines)", "statue", (21, 11), peint=True),
    ],
    "porte_des_sept": [
        thing("Porte des Sept", "coffre", (9, 5), etat="verrouillé", taille=(6, 6), peint=True,
              note="un disque de métal dans le sol ; ne s'ouvre pas au tier 1 ; une clé tournée y reste prise ; quatre serrures de la ville (fer, airain, cuivre, argent), deux lointaines (bois, cendre), une en forme de main"),
        thing("forgeron de gauche", "statue", (9, 4), echelle=1.3),
        thing("forgeron de droite", "statue", (14, 4), echelle=1.3),
        thing("dalle devant la Porte", "statue de feu", (11, 5), source=(9, 4), note="le piège des fondateurs ; indice : sol vitrifié en éventail, glyphe sur le marteau (Perception 10 à côté) ; Escarbille ne craint pas le feu"),
        thing("cage de la Clé d'Argent", "coffre", (11, 3), etat="verrouillé", echelle=.8, note="pendue à une chaîne ; le levier de l'est la descend ; la clé du cadenas est au cou de Mâchefer"),
        thing("dent du cadenas de la cage", "aiguille empoisonnée", (11, 3), note="indice : petit trou brillant (Perception 15)"),
        thing("levier de la cage", "levier", (17, 4)),
        thing("filet de Grisaille", "filet piégé", (13, 5), note="tendu pour Escarbille ; indice : un fil à la cheville devant la Porte, un filet roulé dans la chaîne de la cage (Perception 11)"),
        thing("marche qui bascule", "fosse cachée", (4, 12), taille=(1, 1), note="le piège des fondateurs sur le palier ; indice : ligne fine autour de la dalle, traces de rats qui s'arrêtent net (Investigation 15)"),
        thing("grille du Souffle", "trappe", (20, 1), peint=True, note="dans le coin nord-est : Escarbille arrive et repart par là"),
    ],
    # ---- La Braise d'En-Dessous, tier 2 : la Forêt qui Marche ----
    "ferme_avalee": [
        thing("échelle de l'étage", "echelle", (18, 5), note="contre le pignon de la maison : la famille Mortier est en haut ; la maison penche un peu plus à chaque round du combat"),
        thing("porte couchée", "fosse cachée", (17, 8), note="la cave s'est effondrée sous les racines et la vieille porte de la maison couvre le trou ; indice : la porte grince et bouge sous le pied, de la terre fraîche autour (Investigation 15)"),
        thing("tonneaux", "tonneau", (9, 7)),
        thing("tonneaux de la maison", "tonneau", (16, 7), variante="b"),
        thing("cages à poules", "caisse", (13, 11)),
        thing("charrette cassée", "table", (8, 10), taille=(3, 2), peint=True),
    ],
    "village_racine": [
        # the right order: release the brake (raise it), then let the counterweight go (lower it), then raise the basket; the counterweight let go with the brake on tears the basket off
        thing("levier du frein", "levier", (5, 11), etat="baissé", note="serré ; le lever le desserre"),
        thing("levier du contrepoids", "levier", (6, 11), note="tenu ; le baisser le lâche : le frein d'abord, toujours"),
        thing("levier de la nacelle", "levier", (7, 11), etat="baissé", note="en bas ; le lever fait monter la nacelle (raconté par le MJ)"),
        thing("trappe de la nacelle", "trappe", (4, 13), condition={"si": {"levier du frein": "levé", "levier du contrepoids": "baissé"}, "alors": "ouverte", "sinon": "fermée"},
              note="l'ouverture du plancher où passe la nacelle ; libre quand le frein est desserré et le contrepoids lâché ; le levier de la nacelle la fait alors monter ou descendre (raconté par le MJ)"),
        thing("nacelle qui lâche", "fosse cachée", (4, 14), taille=(1, 1), manuel=True, condition={"si": {"levier du frein": "baissé", "levier du contrepoids": "baissé"}, "alors": "déclenché"},
              note="le contrepoids lâché alors que le frein est encore serré arrache la nacelle : elle tombe avec qui est dedans ; indice : le frein grince quand on touche au contrepoids, et l'Aïeule Bruyère dit « Le frein d'abord, toujours » (Investigation 12 sur le mécanisme)"),
        thing("planche du pont de l'ouest", "filet piégé", (9, 9), note="contre les bêtes qui montent ; indice : un fil fin en travers des planches, un filet roulé sous le pont (Perception 11) ; Tiloup le connaît"),
        thing("plancher de la réserve", "fosse à pieux", (21, 11), taille=(1, 1), note="une trappe à bêtes ; indice : planches neuves sans clous, odeur de résine (Investigation 15) ; Tiloup jure que non, puis manque d'y tomber"),
        thing("pont de l'ouest", "corde", (8, 10), echelle=.7, note="on peut le couper : qui est dessus tombe (vingt mètres, à éviter) ou s'y accroche (Athlétisme 14)"),
        thing("pont du nord", "corde", (12, 7), echelle=.7),
        thing("pont de l'est", "corde", (15, 13), echelle=.7),
        thing("coffre de Bruyère", "coffre", (16, 3), note="ses écorces gravées : la Carte des Saisons"),
        thing("lanterne de la place", "lanterne", (4, 6)),
        thing("lanterne de Bruyère", "lanterne", (13, 2), variante="b"),
        thing("lanterne des cabanes", "lanterne", (18, 12), variante="c"),
        thing("paniers", "caisse", (22, 11)),
        thing("banc du conseil", "banc", (5, 3)),
    ],
    "gue_sans_eau": [
        thing("feuilles bien rangées", "fosse à pieux", (8, 12), note="posée par les bûcherons pour les bêtes ; indice : des feuilles trop bien rangées, odeur de résine fraîche (Investigation 15)"),
        thing("racines sous l'arche", "fosse cachée", (12, 12), taille=(1, 1), note="un ancien trou d'eau couvert de racines ; indice : les racines sonnent creux, le troll n'y marche jamais (Investigation 15, ou observer le troll)"),
        thing("couverture du troll", "sac", (11, 11), note="son trésor : des boutons, une cuillère d'argent, un recueil de ses poèmes, très mauvais, et cent quarante pièces d'or"),
        thing("chêne de Mère Écorce", "statue", (19, 5), taille=(2, 1), peint=True, note="la dryade dort dedans ; une goutte d'eau ou une chanson la réveille"),
    ],
    "creux_des_araignees": [
        thing("fils au ras du sol (ouest)", "filet piégé", (8, 9), note="une toile tendue comme un filet ; indice : des fils qui brillent au ras du sol quand on baisse la lanterne (Perception 11)"),
        thing("fils au ras du sol (est)", "filet piégé", (15, 9), note="une toile tendue comme un filet ; indice : des fils qui brillent au ras du sol (Perception 11)"),
        thing("cocon qui bouge", "sac", (17, 10), note="Tiloup ou un bûcheron, vivant, empoisonné ; à couper vite"),
        thing("cocon d'un voyageur", "sac", (6, 10), variante="b", note="une cape elfique et quarante pièces d'or"),
        thing("cocon", "sac", (13, 6), variante="c"),
        thing("cocon de la tanière", "sac", (10, 5), variante="b"),
    ],
    "clairiere_des_cloches": [
        thing("feu de camp", "feu", (6, 10), etat="éteint", taille=(2, 1)),
        thing("terrier effondré", "fosse cachée", (16, 11), note="un vieux terrier de blaireau sous l'herbe ; les feux follets y mènent ; indice : l'herbe arrachée en rond, qui s'enfonce (Investigation 15)"),
        thing("rondin", "banc", (8, 9)),
        thing("rondin du foyer", "banc", (5, 11), variante="b"),
    ],
    "cour_d_automne": [
        thing("table de l'ouest", "table", (5, 10), taille=(6, 3), peint=True, note="on n'y mange rien sans payer (un souvenir, une chanson, un nom)"),
        thing("table de l'est", "table", (14, 10), taille=(5, 3), peint=True, note="on n'y mange rien sans payer (un souvenir, une chanson, un nom)"),
        thing("lanterne de champignons", "lanterne", (9, 13)),
        thing("lanterne de champignons de l'est", "lanterne", (16, 9), variante="b"),
        thing("lanterne de champignons du trône", "lanterne", (9, 9), variante="c"),
        thing("lanterne de champignons de la danse", "lanterne", (20, 10)),
    ],
    "jardin_des_jeux": [
        thing("coffre de l'aube", "coffre", (8, 4), note="gravé : « La feuille n'est pas ici. » (vrai)"),
        thing("coffre du midi", "coffre", (11, 3), taille=(2, 1), peint=True, note="gravé : « La feuille est dans le coffre du crépuscule. » (faux) ; c'est le bon coffre par la logique ; mais Pampre a la feuille dans sa manche"),
        thing("coffre du crépuscule", "coffre", (15, 4), variante="c", note="gravé : « La feuille est ici. » (faux)"),
        thing("ronces de la serrure (aube)", "aiguille empoisonnée", (8, 4), note="indice : des ronces gravées autour de la serrure (Perception 15)"),
        thing("ronces de la serrure (crépuscule)", "aiguille empoisonnée", (15, 4), note="indice : des ronces gravées autour de la serrure (Perception 15)"),
        thing("mousse trop verte", "fosse cachée", (11, 8), note="indice : un carré de mousse trop vert au milieu de la pelouse (Investigation 15) ; Pampre rit d'avance"),
        thing("feuilles en l'air", "filet piégé", (6, 9), note="dans la haie ; indice : des feuilles mortes accrochées en l'air, immobiles (Perception 11)"),
        thing("banc de Pampre", "banc", (18, 6), taille=(2, 2), peint=True),
    ],
    "chene_qui_dort": [
        thing("nid des oiseaux chanteurs", "sac", (16, 4), echelle=.7, note="les oiseaux chantent la comptine de Clavière"),
        thing("tas de vieilles feuilles", "sac", (6, 12), variante="b", note="elles sentent la cendre (Nature 15)"),
        thing("souche", "banc", (9, 12), taille=(1, 2), peint=True),
        thing("souche de l'est", "banc", (18, 9), taille=(1, 1)),
    ],
    "labyrinthe_des_racines": [
        thing("grille A", "grille", (7, 8), etat="verrouillée", note="racines vivantes ; on peut aussi les couper : CA 15, 40 points de vie, résistance aux dégâts perforants, vulnérabilité au feu"),
        thing("grille B", "grille", (11, 5), etat="verrouillée", note="racines vivantes ; CA 15, 40 points de vie, vulnérabilité au feu"),
        thing("grille C", "grille", (11, 11), etat="verrouillée", note="racines vivantes ; CA 15, 40 points de vie, vulnérabilité au feu"),
        thing("grille D", "grille", (15, 8), etat="verrouillée", note="racines vivantes ; CA 15, 40 points de vie, vulnérabilité au feu"),
        thing("levier de l'entrée", "levier", (2, 7), agit={"baissé": {"grille A": "ouverte"}, "levé": {"grille A": "verrouillée"}}),
        thing("levier du houx", "levier", (8, 7), agit={"baissé": {"grille B": "ouverte", "grille A": "verrouillée"}, "levé": {"grille B": "verrouillée"}}),
        thing("levier du frêne", "levier", (8, 9), agit={"baissé": {"grille C": "ouverte", "grille A": "ouverte"}, "levé": {"grille C": "verrouillée"}}),
        thing("levier du feu", "levier", (8, 2), agit={"baissé": {"grille D": "ouverte"}, "levé": {"grille D": "verrouillée"}}),
        thing("statue d'Ardéon", "statue", (14, 2), note="bronze, les mains ouvertes, à moitié avalée par les racines ; posée là par les fondateurs pour garder la clé"),
        thing("dalle devant la statue", "statue de feu", (14, 3), source=(14, 2), note="indice : la terre brûlée en éventail, un glyphe sur la main de la statue (Perception 10 à côté ; Arcanes 15 ; le gratter désarme)"),
        thing("racine du rosier", "fléchettes empoisonnées", (13, 9), note="des épines tirées par un rosier sauvage quand on marche sur sa racine ; indice : des épines plantées dans les racines d'en face, une racine plus lisse (Perception 15)"),
        thing("rosier sauvage", "caisse", (14, 9), note="un rosier aux longues épines ; le couper ou boucher ses bourgeons arrête la racine"),
        thing("étais de la chambre des bêtes", "plafond piégé", (12, 13), note="un éboulement de terre et de racines retenu par deux étais et un fil (Perception 11)"),
        thing("mousse du couloir de l'est", "fosse à pieux", (19, 8), note="une vieille fosse de chasse des fées ; indice : la mousse est trop épaisse, pas un champignon dessus (Investigation 15)"),
    ],
    "camp_des_bucherons": [
        thing("feu de camp", "feu", (11, 8), taille=(2, 2), peint=True),
        thing("coffre de Brunehaut", "coffre", (13, 6), etat="verrouillé", note="les ordres scellés d'Ottilie, s'il n'a pas été ouvert au chapitre 5 ; la clé est à la ceinture de Brunehaut ; crochetage 15"),
        thing("aiguille du coffre de Brunehaut", "aiguille empoisonnée", (13, 6), note="indice : petit trou brillant (Perception 15) ; Brunehaut ne savait pas qu'il y en avait une"),
        thing("cage du chien clignotant", "coffre", (13, 10), etat="verrouillé", variante="c", note="un jeune chien clignotant de la Cour ; libéré, il revient aider au combat du Cœur-de-Bois"),
        thing("tonneau de poix", "tonneau", (15, 10), taille=(4, 3), peint=True, note="un tonneau percé et enflammé couvre deux cases de feu"),
        thing("tonneau de poix de l'est", "tonneau", (20, 9), taille=(2, 2), peint=True),
        thing("tonneau de poix du sud", "tonneau", (8, 14), taille=(3, 2), peint=True),
        thing("fosse à bêtes (nord)", "fosse à pieux", (11, 3), note="indice : branchages coupés posés à plat, un chiffon blanc noué à l'arbre voisin, le signe des bûcherons pour « attention » (Investigation 15)"),
        thing("fosse à bêtes (sud)", "fosse à pieux", (12, 14), taille=(2, 1), note="indice : branchages coupés posés à plat, un chiffon blanc noué à l'arbre voisin (Investigation 15)"),
        thing("filet à fées (ouest)", "filet piégé", (5, 8), note="indice : un fil à la cheville entre deux souches, un filet lesté dans l'arbre (Perception 11)"),
        thing("filet à fées (est)", "filet piégé", (19, 8), note="indice : un fil à la cheville, un filet lesté dans l'arbre (Perception 11)"),
        thing("table de commandement", "table ronde", (11, 12), taille=(2, 2), peint=True),
    ],
    "coeur_de_bois": [
        thing("racines du Cœur", "coffre", (11, 3), etat="verrouillé", taille=(3, 3), peint=True, note="la Clé de Sève est dans les racines ; elles ne s'ouvrent pas ; la clé tombe seule dans la main d'Escarbille quand elle a éteint le feu"),
        thing("brasero de poix du nord-ouest", "brasier", (7, 8), note="posé par la Compagnie ; à éteindre, ou à renverser loin du bois ; un brasero qui reste allumé met le feu à deux cases de plus par round"),
        thing("brasero de poix du nord-est", "brasier", (17, 8)),
        thing("brasero de poix du sud-ouest", "brasier", (7, 13)),
        thing("brasero de poix du sud-est", "brasier", (17, 13)),
        thing("tonneau de poix", "tonneau", (6, 10)),
        thing("tonneau de poix de l'est", "tonneau", (18, 10), variante="b"),
        thing("filet à fées de la fente", "filet piégé", (19, 4), note="posé par la Compagnie pour prendre les fées qui viendraient défendre le Cœur ; indice : un fil à la cheville dans la fente (Perception 11)"),
    ],
    "jardin_immobile": [
        thing("brasero du nord-ouest", "brasier", (5, 6), etat="éteint", note="allumer un brasero brise l'immobilité dans son quart du jardin : les arbres pétrifiés s'y réveillent et se battent contre la sorcière ; Escarbille retrouve un peu de lumière à chaque brasero"),
        thing("brasero du nord-est", "brasier", (18, 7), etat="éteint"),
        thing("brasero du sud-ouest", "brasier", (3, 10), etat="éteint"),
        thing("brasero du sud-est", "brasier", (18, 12), etat="éteint"),
        thing("statue de bête (renard)", "statue", (5, 8), peint=True, note="de vraies bêtes changées en pierre ; elles se réveillent avec les braseros, affolées, et s'enfuient"),
        thing("statue de bête (créature)", "statue", (16, 8), peint=True),
        thing("statue de bête (sanglier)", "statue", (19, 8), peint=True),
        thing("statue de bête (cerf)", "statue", (11, 13), taille=(2, 1), peint=True),
        thing("trône de racines mortes", "statue", (16, 4), peint=True, note="Escarbille y dort, enchaînée de lierre (une action pour couper, Force 12)"),
        thing("porte de la serre", "porte", (15, 6), etat="fermée"),
        thing("verrière de la serre", "plafond piégé", (15, 5), taille=(1, 1), note="la verrière tombe quand on franchit le seuil de la serre, retenue par un fil ; indice : un fil de lierre gelé tendu au ras du seuil, des éclats de verre déjà tombés (Perception 11)"),
        thing("socle aux épines", "fléchettes empoisonnées", (8, 14), note="des épines pétrifiées qui partent des piliers de la grille ; indice : des trous dans les deux piliers (Perception 15)"),
        thing("dalle sans givre", "fosse cachée", (11, 8), taille=(1, 1), note="au milieu de l'allée ; indice : la seule dalle sans givre (Investigation 15)"),
        thing("coffre de Sinople", "coffre", (14, 11), etat="verrouillé", taille=(2, 1), peint=True,
              note="des pots de fleurs empilés ; dedans, le vrai trésor du dragon (voir le chapitre) ; la clé pend à une corne de Sinople, et la clé de bronze tordue de la bourse de Lichen l'ouvre aussi"),
        thing("épine du coffre de Sinople", "aiguille empoisonnée", (14, 11), note="indice : une épine brillante dans la serrure (Perception 15)"),
    ],
    # ---- La Chute d'Aube-Haute ----
    "quais_d_aube_haute": [
        thing("amarre de proue", "corde", (9, 10), echelle=.7, note="les salamandres y mettent le feu : « coupée » ; on la renoue d'une action, Athlétisme DD 15"),
        thing("amarre du milieu", "corde", (9, 11), echelle=.7, note="idem"),
        thing("amarre de poupe", "corde", (9, 12), echelle=.7, note="idem ; les trois coupées, l'Hirondelle tombe"),
        thing("chaîne du roc", "corde", (17, 11), echelle=.9, note="le harnais en feu de Brise-Nuée ; la couper ou l'éteindre : Athlétisme DD 16, ou un sort de froid"),
        thing("planche du perchoir", "corde", (14, 11), peint=True, note="la planche entre la jetée et le perchoir ; on peut la faire tomber"),
        thing("boule de lest", "rocher roulant", (11, 9), manuel=True, source=(11, 5), vers=(11, 15),
              note="la boule de bronze de la grue, qui dévale la jetée quand la ville penche au troisième round"),
        thing("étal des lampions", "table", (2, 3), taille=(3, 2), peint=True),
        thing("étal de beignets", "table", (15, 4), taille=(1, 2), peint=True),
        thing("lampions de l'ouest", "lanterne", (6, 3)),
        thing("lampions de l'est", "lanterne", (18, 3), variante="b"),
        thing("caisse des artificiers", "caisse", (21, 5), peint=True, note="des fusées, des pétards"),
        thing("tonneau de poudre", "tonneau", (20, 4), taille=(1, 2), peint=True, note="brisé ou touché par le feu : il explose, 4d6 de feu sur deux cases autour"),
    ],
    "clou_du_ciel": [
        thing("levier du Soleil", "levier", (9, 7), note="le vers : « Le Soleil se couche » (baissé)"),
        thing("levier de la Lune", "levier", (14, 7), note="« la Lune se lève » (levé)"),
        thing("levier de l'Étoile", "levier", (10, 4), note="« l'Étoile se couche » (baissé)"),
        thing("mâchoire de la chaîne", "trappe", (13, 8), etat="ouverte",
              condition={"si": {"levier du Soleil": "baissé", "levier de la Lune": "levé", "levier de l'Étoile": "baissé"}, "alors": "fermée", "sinon": "ouverte"},
              note="la mâchoire de bronze au bord du puits ; fermée, le Clou ne peut plus fondre"),
        thing("dalle du contrepoids", "rocher roulant", (5, 11), source=(1, 11), vers=(22, 11),
              note="indices : la rainure, la dalle trop propre, « Qui vient voler le Clou repartira sans jambes »"),
        thing("marche du Gardien", "statue de feu", (19, 6), source=(19, 4), note="indices : dalles noircies devant le jardin, statue bouche ouverte, dalles fondues en éventail"),
        thing("statue du génie de bronze", "statue", (19, 4), peint=True, note="la source du feu"),
        thing("feu des jardins", "feu", (3, 6), etat="éteint", note="allumé au Couchant"),
        thing("feu de la tonnelle", "feu", (21, 6), etat="éteint", note="allumé au Couchant ; la famille de jardiniers est coincée dans le jardin du nord-est"),
        thing("banc du jardin", "banc", (22, 8), taille=(1, 2), peint=True),
        thing("banc de l'ouest", "banc", (5, 7)),
        thing("caisses de la terrasse", "caisse", (16, 10)),
    ],
    "carene_d_aube_haute": [
        thing("grille de l'escalier", "grille", (10, 3), etat="ouverte", taille=(2, 1), note="suit le levier ; de l'escalier, Athlétisme DD 20 pour la soulever"),
        thing("levier de la grille", "levier", (12, 4), etat="baissé", agit={"baissé": {"grille de l'escalier": "ouverte"}, "levé": {"grille de l'escalier": "fermée"}}),
        thing("chaîne du Nord", "corde", (11, 6), echelle=.7, note="« coupée » si le Clou du Nord a fondu"),
        thing("chaîne du Levant", "corde", (15, 10), etat="coupée", echelle=.7, note="le premier Clou perdu"),
        thing("chaîne du Midi", "corde", (11, 14), echelle=.7, note="« coupée » si le Clou du Midi a fondu"),
        thing("chaîne du Couchant", "corde", (7, 9), echelle=.7, note="« coupée » si le Clou du Couchant a fondu"),
        thing("porte du cabinet d'Orsolde", "porte secrète", (21, 9), trouver={"comp": "Perception", "dd": 18}),
        thing("lutrin du pacte", "livre", (23, 9), note="le pacte gravé ; la dernière ligne : « ce qu'il donne de plein gré tient mieux que ce qu'on prend »"),
        thing("fers de la Fournaise", "sac", (4, 8), note="les fers brisés de Khaldrem, encore tièdes"),
        thing("lampe d'Orsolde", "lanterne", (19, 13), etat="éteinte"),
    ],
    # ---- Le Songe d'Orogrand ----
    "oreille_du_titan": [
        thing("sphinx de gauche", "statue", (12, 6), note="un sphinx de pierre accroupi à l'entrée du conduit, la bouche ouverte"),
        thing("sphinx de droite", "statue", (12, 9)),
        thing("dalle du sphinx de gauche", "statue de feu", (14, 7), source=(12, 6),
              note="indices : patte de lion gravée, mur noirci, « Dis ce que tu gardes, et passe » ; se tait pour qui a dit une vraie réponse"),
        thing("dalle du sphinx de droite", "statue de feu", (15, 8), source=(12, 9), note="mêmes indices"),
        thing("brasier du pavillon", "brasier", (8, 7), peint=True),
        thing("brasier du Tympan", "brasier", (21, 3), peint=True),
        thing("porte du trésor", "porte secrète", (20, 12), trouver={"comp": "Investigation", "dd": 20}),
        thing("trésor de Nébride", "coffre", (20, 14), peint=True, note="les présents de mille ans ; chacun y prend une chose au retour"),
    ],
    "table_des_etoiles": [
        thing("chandelle de veille", "torche", (12, 2), etat="éteinte", note="la rallumer calme l'enfant"),
        thing("porte de la boîte", "porte", (19, 6), etat="verrouillée", note="le devant de la boîte ; suit le loquet"),
        thing("loquet de la boîte", "levier", (20, 7), note="énorme : Athlétisme DD 20 pour l'abaisser", agit={"baissé": {"porte de la boîte": "ouverte"}}),
        thing("Pompon", "statue", (18, 3), note="le mouton de bois de l'enfant, grand comme un poney ; qui le porte : vitesse réduite de trois mètres"),
        thing("grand mouton de bois", "statue", (10, 9), taille=(4, 4), peint=True, note="abri"),
        thing("deuxième mouton de bois", "statue", (8, 7), echelle=1.2, note="abri"),
        thing("troisième mouton de bois", "statue", (14, 7), echelle=1.2, note="abri"),
        thing("bille du bord", "rocher roulant", (6, 7), source=(1, 7), vers=(22, 7), note="indices : traînée brillante droite comme une règle, planche qui grince"),
        thing("grosse bille bleue", "rocher roulant", (15, 9), manuel=True, source=(15, 14), vers=(15, 1), note="le MJ la lâche quand l'enfant sanglote"),
        thing("fente entre les planches", "fosse cachée", (14, 4), note="une fente qui s'ouvre entre deux planches ; indices : la planche bâille, un courant d'air (Investigation 15)"),
        thing("toile de l'araignée", "filet piégé", (3, 9), note="la toile tendue au ras de la table ; indices : fils qui brillent, une mouche grosse comme un chien prise dedans"),
    ],
    "paume_du_titan": [
        thing("pierre du serment", "statue", (11, 6), taille=(2, 3), peint=True, note="les deux souverains y posent la main ensemble"),
        thing("brasier du Roi", "brasier", (4, 9)),
        thing("lanterne d'orage de la Reine", "lanterne", (19, 9)),
    ],
    "coeur_du_titan": [
        thing("sablier noir", "lanterne", (12, 10), note="le réceptacle de Véradis, à moitié enfoncé dans la face sud du cœur ; « brisée » quand on le détruit (CA 20, 40 PV) ; le détruire avant qu'il soit recraché tue le titan"),
        thing("grille de la cage d'os", "grille", (4, 6), etat="verrouillée", note="la cloche de verre et sa porte ; outils de voleur DD 22, Dissipation de la magie (test DD 19), ou la briser (CA 18, 60 PV)"),
        thing("fosse aux os", "fosse à pieux", (4, 8), note="indices : os posés trop bien, en dalle ; un os tinte creux"),
        thing("stalactites de cristal rouge", "plafond piégé", (7, 10), note="indices : poussière rouge en cercle, fil d'os tendu à hauteur de cheville"),
    ],
}

for place, things in OBJECTS.items():
    path = ROOT / "data" / "maps" / f"{place}.json"
    m = json.loads(path.read_text(encoding="utf-8"))
    names = [t["nom"] for t in things]
    assert len(set(names)) == len(names), (place, "two things with one name")
    for t in things:
        kind = KINDS[t["genre"]]
        assert t.get("etat", kind["defaut"]) in kind["etats"], (place, t["nom"], t.get("etat"))
        w, h = t.get("taille") or kind["taille"]
        x, y = t["case"]
        assert 0 <= x and x + w <= m["cols"] and 0 <= y and y + h <= m["rows"], (place, t["nom"], "off the map")
        if kind["etats"][t.get("etat", kind["defaut"])].get("bloque") is None and not t.get("peint"):
            assert any(m["grille"][y + j][x + i] in ".o~" for i in range(w) for j in range(h)), (place, t["nom"], "laid inside a wall")
    m["objets"] = things
    path.write_text(json.dumps(m, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{place}: {len(things)} things")
for path in (ROOT / "data" / "maps").glob("*.json"):          # a place with nothing listed here has no things (a maze carries its own)
    if path.stem not in OBJECTS:
        m = json.loads(path.read_text(encoding="utf-8"))
        if not m.get("labyrinthe") and m.pop("objets", None) is not None:
            path.write_text(json.dumps(m, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

# ---- the rules of the board itself: every thing listed is accepted where it was put (a door in a line of wall, nothing inside rock or on the way in) ----
import sys
sys.path.insert(0, str(ROOT))
from server.tactical import Board  # noqa: E402

board = Board(ROOT / "data", ROOT / "web" / "art")
board.reset([{"id": "a", "nom": "Essai", "niveau": 1}])
for path in sorted((ROOT / "data" / "maps").glob("*.json")):
    m = json.loads(path.read_text(encoding="utf-8"))
    board._enter(path.stem)
    refused = sorted({o["nom"] for o in m.get("objets", [])} - {o["nom"] for o in board.objects.values()})
    assert not refused, (path.stem, "refused by the rules of the board", refused)
    if m.get("sombre") and not any(board._state(o).get("lumiere") for o in board.objects.values()):
        print(f"  note: {path.stem} is dark and has no light laid in it (the party's own torches light it)")
