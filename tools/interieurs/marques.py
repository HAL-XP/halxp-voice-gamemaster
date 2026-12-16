"""The outdoor side of the door rule (DND-anc) for what the lots do not make: the doors between two maps made before (EXISTING), and the
marks of the buildings with no map of their own (MARKS: "ici", painted roofless on that map, its inside is played there; "aucun", no
map, the GM plays it in words from the doorstep). A lot that links a building replaces its mark (tools/build_interior_maps.py doors).
The old maps' painted ways out (DND-b1jo, Alex 16 Dec 2026, idea 3): a door, stair, trapdoor or ladder that the adventures send to a map
that exists is an EXISTING link, both ways ("dehors" may be any map: the link there says "sens" "entrer", "bas" or "haut"; "sortie" may
say its own "moyen", a trapdoor above a stair; on a calibrated board, "sol_cases" and "sol_arrivee" by hand, and that board is always the
"dehors"); "sortie": None when the other map is painted again for other places (the taverne is also the Coucou d'Or and the Chardon):
one way only. One that leads to no map is marked "aucun" (played in words), or "ici" when where it leads is painted on the same map."""

EXISTING = [
    {"dehors": "basse_cour_de_hautemure", "decor": None, "nom": "grande porte du donjon", "en": "the keep's great door", "cases": [[11, 1], [12, 1]],
     "dehors_arrivee": [11, 3], "vers": "grande_salle_de_hautemure", "dedans": [9, 12], "dans": "la grande salle",
     "sortie": {"nom": "grandes portes", "en": "the great doors", "cases": [[9, 14], [10, 14]]}},
    {"dehors": "cour_de_griffemont", "decor": "façade du grand donjon", "nom": "grande porte du donjon", "en": "the keep's great door", "cases": [[11, 2], [12, 2]],
     "dehors_arrivee": [11, 5], "vers": "salle_de_griffemont", "dedans": [6, 12], "dans": "la grande salle du baron",
     "sortie": {"nom": "grande porte", "en": "the great door", "cases": [[6, 14], [7, 14]]}},
    {"dehors": "donjon_de_corbelle", "decor": None, "nom": "trappe de la crypte", "en": "the crypt trapdoor", "cases": [[20, 3]], "dehors_arrivee": [20, 4],
     "vers": "crypte_de_corbelle", "dedans": [11, 3], "moyen": "trappe", "sens": "bas",
     "sortie": {"nom": "escalier de la crypte", "en": "the crypt stair", "cases": [[11, 0], [12, 0]]}},
    {"dehors": "place_des_lanternes", "decor": None, "nom": "porte de la Maison des Clés", "en": "the door of the House of Keys", "cases": [[13, 1]],
     "dehors_arrivee": [13, 2], "vers": "maison_des_cles", "dedans": [12, 12], "dans": "la Maison des Clés",
     "sortie": {"nom": "porte de la rue", "en": "the street door", "cases": [[11, 13], [12, 13]]}},
    # ---- DND-b1jo: the old maps' painted ways out, read on the paintings and in the adventures that use them
    # Brumesel's lighthouse (phare-de-brumesel.md): « Par la trappe, un escalier taillé dans la roche descend à une grotte marine »
    {"dehors": "grotte", "decor": None, "nom": "escalier du phare", "en": "the stair up to the lighthouse",
     "cases": [[9, 3], [9, 2], [10, 2], [10, 1], [11, 1], [11, 0], [12, 0]], "sol_cases": [[15, 2], [16, 2], [17, 1], [18, 1]],
     "dehors_arrivee": [9, 6], "sol_arrivee": [14, 3], "vers": "phare_bas", "dedans": [11, 9], "sens": "haut", "moyen": "escalier",
     "dans": "le rez-de-chaussée du phare",
     "sortie": {"nom": "trappe de la grotte", "en": "the cave trapdoor", "cases": [[11, 7, 12, 8]], "moyen": "trappe"}},
    # the arched door, « entrée par la cave »: the cave is under the taverne (monde-ouvert.md: « la grotte des naufrageurs `grotte`, sous la
    # taverne »; essai-la-cave-du-fanal.md: the cellar trapdoor, then a smugglers' passage down to the cave). One way: the taverne is painted
    # again as other inns (the Coucou d'Or, the Chardon, whose « trappe de la cave » « n'y sert pas »), so its trapdoor never leads here
    {"dehors": "grotte", "decor": None, "nom": "porte cintrée", "en": "the arched door", "cases": [[6, 3, 7, 4]], "sol_cases": [[13, 1]],
     "dehors_arrivee": [6, 5], "sol_arrivee": [12, 2], "vers": "taverne", "dedans": [6, 8], "sens": "haut", "moyen": "porte",
     "dans": "la cave de la taverne du Fanal, par le boyau des contrebandiers", "sortie": None},
    {"dehors": "phare_bas", "decor": None, "nom": "échelle de l'étage", "en": "the ladder up", "cases": [[15, 4, 16, 5]], "dehors_arrivee": [15, 6],
     "vers": "phare_haut", "dedans": [9, 6], "sens": "haut", "moyen": "echelle", "dans": "le sommet du phare",
     "sortie": {"nom": "trappe de l'échelle", "en": "the ladder's trapdoor", "cases": [[8, 4, 9, 5]], "moyen": "trappe"}},
    # the cliff path « mène au phare par le nord »; the lighthouse door is « seule sortie vers le sentier »
    {"dehors": "sentier", "decor": None, "nom": "porte du phare", "en": "the lighthouse door", "cases": [[17, 0, 20, 0]], "dehors_arrivee": [19, 1],
     "vers": "phare_bas", "dedans": [9, 6], "dans": "le rez-de-chaussée du phare",
     "sortie": {"nom": "porte d'entrée", "en": "the front door", "cases": [[8, 3, 10, 5]]}},
    # Cimeclaire (unique-quatre-cloches-de-cimeclaire.md): « L'escalier de la crypte, au fond du cellier, descend dans le froid »
    {"dehors": "monastere_cimeclaire", "decor": None, "nom": "escalier de la crypte", "en": "the crypt stair", "cases": [[12, 2]], "dehors_arrivee": [12, 2],
     "vers": "crypte_cimeclaire", "dedans": [12, 5], "sens": "bas", "moyen": "escalier", "dans": "la crypte et la glacière",
     "sortie": {"nom": "escalier du cellier", "en": "the stair up to the cellar", "cases": [[12, 0, 12, 2]]}},
    # « au fond du réfectoire, à l'est, la porte du Pont du Ciel »; the bridge's terrace: « la porte du Pont du Ciel est derrière, hors de la carte »
    {"dehors": "pont_du_ciel", "decor": None, "nom": "porte du Pont du Ciel", "en": "the Sky Bridge door", "cases": [[1, 5, 1, 11]], "dehors_arrivee": [2, 8],
     "vers": "monastere_cimeclaire", "dedans": [21, 10], "dans": "le réfectoire du monastère",
     "sortie": {"nom": "porte du Pont du Ciel", "en": "the Sky Bridge door", "cases": [[22, 10], [23, 6, 23, 10]]}},
    # Clavière's Carillon (braise-2): the tower stair behind its grille, « En haut de l'escalier de la tour : la salle des rouages »
    {"dehors": "atelier_horloger", "decor": None, "nom": "escalier de la tour", "en": "the tower stair", "cases": [[18, 0]], "dehors_arrivee": [18, 0],
     "vers": "grande_horloge", "dedans": [5, 13], "sens": "haut", "moyen": "escalier", "dans": "la salle des rouages de la Grande Horloge",
     "sortie": {"nom": "escalier en colimaçon", "en": "the spiral stair", "cases": [[1, 11, 4, 14]]}},
    # (braise-4) « au fond, une porte de cave qui donne sur l'Escalier des Fondateurs » ... « En bas ... la Porte des Sept »
    {"dehors": "chancellerie", "decor": None, "nom": "Escalier des Fondateurs", "en": "the Founders' Stair", "cases": [[14, 0, 16, 0]], "dehors_arrivee": [15, 0],
     "vers": "porte_des_sept", "dedans": [2, 13], "sens": "bas", "moyen": "escalier", "dans": "la salle de la Porte des Sept",
     "sortie": {"nom": "Escalier des Fondateurs", "en": "the Founders' Stair", "cases": [[0, 12, 0, 14]]}},
    # the Abbey of Silence (trois-vagues-2): « Sous la tour, une grille, un escalier qui tourne, une porte ferrée gravée de trois vagues »
    {"dehors": "abbaye_cloitre", "decor": None, "nom": "escalier de la crypte", "en": "the crypt stair", "cases": [[11, 1, 12, 1]], "dehors_arrivee": [11, 1],
     "vers": "crypte_cloche", "dedans": [12, 2], "sens": "bas", "moyen": "escalier", "dans": "la crypte de la Cloche Noyée",
     "sortie": {"nom": "porte ferrée et marches", "en": "the iron-bound door and steps", "cases": [[11, 0, 13, 0]]}},
    # the promontory (trois-vagues-1): the sealed door, « derrière, l'escalier de la crique (lieu crique_promontoire) »
    {"dehors": "ruines_temple", "decor": None, "nom": "escalier derrière la porte scellée", "en": "the stair behind the sealed door", "cases": [[7, 3]],
     "dehors_arrivee": [7, 3], "vers": "crique_promontoire", "dedans": [5, 2], "sens": "bas", "moyen": "escalier", "dans": "la crique sous le promontoire",
     "sortie": {"nom": "escalier de la falaise", "en": "the cliff stair", "cases": [[4, 1, 5, 1]]}},
    # Port-Lumineux (trois-vagues-5): « L'arrivée : par la chaussée ... Puis trois cents marches » (the guardians' stair)
    {"dehors": "quai_des_fanaux", "decor": None, "nom": "chaussée du Fanal-Roi", "en": "the Fanal-Roi causeway", "cases": [[10, 15, 11, 15]],
     "dehors_arrivee": [11, 14], "vers": "fanal_roi", "dedans": [11, 4], "sens": "haut", "moyen": "escalier",
     "dans": "le sommet du Fanal-Roi, trois cents marches plus haut",
     "sortie": {"nom": "escalier des gardiens", "en": "the guardians' stair", "cases": [[11, 2, 12, 2]]}},
]

H, A = "ici", "aucun"
MARKS = {
    "abbaye_cloitre": {"tour du clocher, sans cloche": H, "porterie : la grande porte du sud et ses marches": A},
    "antre_de_la_ronce": {"hutte d'écorce et d'os": H},
    "auberge_de_l_anguille": {"murs de l'auberge": H},
    "basse_cour_de_hautemure": {"chapelle : autel aux cierges, six bancs": H, "cuisines : deux âtres allumés, longue table, tonneaux": H,
                                "écuries : quatre stalles, cloisons de planches, foin": H},
    "bles_de_la_sauvelle": {"grange de pierre": H},
    "chancellerie": {"cuisines : fourneau de fer, tonneau": H, "cour des cuisines": A, "porte d'entrée de la Chancellerie, au sud": A},
    "cour_de_griffemont": {"écuries de bois, trois stalles": H},
    "donjon_de_corbelle": {"grand donjon : plancher de planches noircies et trouées": H},
    "entrepot_des_quais": {"murs de l'entrepôt": H},
    "ferme_avalee": {"maison qui penche, toit de chaume": A},
    "foire_aux_sels": {"maison du poids : une halle de bois à auvent, un banc sous le porche": A, "maisons de bois sur pilotis, toits d'ardoise": A},
    "grand_essart": {"murs des cabanes": H},
    "haut_corn": {"chapelle de pierre, porche ouvert, clocheton vide": A, "maison commune, toit d'ardoise": A, "cabane du sonneur de cor": A,
                  "maison de Mamm Goz": A, "auberge du Corn": A},
    "marche_aux_volailles": {"murs des maisons": A},
    "monastere_cimeclaire": {"chapelle : pupitre, armoires, un banc": H, "escalier du chemin du col": A},
    "peage_des_bornes": {"tour du péage": H, "remise de pierre": H},
    "place_de_rochebise": {"murs de l'église": H, "murs des maisons": H},
    "pont_de_corde": {"cabane de péage en pierre, toit d'ardoise": A},
    "quai_aux_barges": {"murs de la Halle aux Draps": H, "murs de l'entrepôt": H},
    "route_campagne": {"moulin à eau": H},
    "rues_de_claviere": {"façade de l'auberge, sa double porte de chêne et ses deux fenêtres allumées": A,
                         "maisons de trois étages, leurs toits d'ardoise au-dessus": A},
    "village": {"maison à la porte ouverte, lumière chaude qui déborde sur les pavés": A, "maisons aux fenêtres éclairées, volets clos, toits d'ardoise": A,
                "entrepôt à double porte de bois et petit perron de trois marches": A},
    "village_avale": {"église : quatre bancs, la cloche au-dessus du chœur": H, "maison aux ronces": H},
    # DND-b1jo: the old maps' painted ways out that lead to no map ("aucun", played in words) or to a place painted on the same map ("ici")
    "taverne": {"porte d'entrée, dans le mur sud": A},          # the quay outside (`village`) has no tavern painted, and the taverne is other inns too
    "crypte_cimeclaire": {"soupirail de l'ouest": A, "ancien passage du sud": A},
    "atelier_horloger": {"ruelle du Carillon, devant la porte": A},
    "grande_horloge": {"envers du grand cadran de verre": H},          # its hinged pane opens onto the clock hands, painted here
    "porte_des_sept": {"grille du Souffle, dans le coin nord-est": A, "vieille porte murée du sud": A},
    "egouts_de_griffemont": {"grille d'arrivée d'eau": A, "grille de sortie": A, "escalier de la tour": A},          # the baron's tower has no map
    "cabinet_d_orbrun": {"escalier à vis": A},          # down the old tower: no map
    "carene_d_aube_haute": {"escalier de la Régente": A, "niche du mur est": A},          # the palace is `hotel_de_la_prevote` painted again: no link
    "oreille_du_titan": {"escalier du trésor": H},          # Nébride's treasure is painted at its foot
}
