"""The outdoor side of the door rule (DND-anc) for what the lots do not make: the doors between two maps made before (EXISTING), and the
marks of the buildings with no map of their own (MARKS: "ici", painted roofless on that map, its inside is played there; "aucun", no
map, the GM plays it in words from the doorstep). A lot that links a building replaces its mark (tools/build_interior_maps.py doors)."""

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
]

H, A = "ici", "aucun"
MARKS = {
    "abbaye_cloitre": {"tour du clocher, sans cloche": H},
    "antre_de_la_ronce": {"hutte d'écorce et d'os": H},
    "auberge_de_l_anguille": {"murs de l'auberge": H},
    "basse_cour_de_hautemure": {"chapelle : autel aux cierges, six bancs": H, "cuisines : deux âtres allumés, longue table, tonneaux": H,
                                "écuries : quatre stalles, cloisons de planches, foin": H},
    "bles_de_la_sauvelle": {"grange de pierre": H},
    "chancellerie": {"cuisines : fourneau de fer, tonneau": H},
    "cour_de_griffemont": {"écuries de bois, trois stalles": H},
    "donjon_de_corbelle": {"grand donjon : plancher de planches noircies et trouées": H},
    "entrepot_des_quais": {"murs de l'entrepôt": H},
    "ferme_avalee": {"maison qui penche, toit de chaume": A},
    "foire_aux_sels": {"maison du poids : une halle de bois à auvent, un banc sous le porche": A, "maisons de bois sur pilotis, toits d'ardoise": A},
    "grand_essart": {"murs des cabanes": H},
    "haut_corn": {"chapelle de pierre, porche ouvert, clocheton vide": A, "maison commune, toit d'ardoise": A, "cabane du sonneur de cor": A,
                  "maison de Mamm Goz": A, "auberge du Corn": A},
    "marche_aux_volailles": {"murs des maisons": A},
    "monastere_cimeclaire": {"chapelle : pupitre, armoires, un banc": H},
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
}
