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
        assert k in ("source", "vers", "manuel", "trouver", "agit"), (nom, k)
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
