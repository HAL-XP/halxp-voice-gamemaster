# Essai : La Cave du Fanal

Mini-aventure originale d'essai, quinze à vingt minutes, pour 1 à 4 personnages de niveau 2. Elle sert à essayer la table : une scène de discussion, un jet de compétence, un combat court sur la carte, un butin inscrit sur les fiches, et un passage de niveau à la fin. Va vite : pas de longue description, une ou deux phrases par réplique, et enchaîne.

Elle se passe à Brumesel, un village de pêcheurs, mais ne dépend d'aucune autre histoire : n'évoque ni phare éteint, ni naufrageurs, ni gardien.

## L'essentiel pour le MJ

Sous la taverne du Fanal, une vieille cave donne sur un boyau de contrebandiers qui descend jusqu'à une grotte marine. Il y a vingt ans, la barque du contrebandier **Morvan le Borgne** s'y est brisée avec son équipage et son dernier coffre. La grande marée de cette nuit a rouvert le boyau, et les noyés de Morvan remontent gratter sous la trappe de la cave. Ils veulent une seule chose : que personne ne touche au coffre.

## Personnages non joueurs

- **Maëlle**, la jeune maire. Directe, parle vite. Tic : un « Écoutez. » quand elle s'impatiente, rarement. Elle paie vingt pièces d'or par personne pour que la cave soit sûre avant l'ouverture de la taverne.
- **Corentin**, quatorze ans, commis de la taverne. Nerveux, parle trop. C'est lui qui a entendu gratter. Il tient la lanterne et n'entre pas dans la grotte.

## Lieux (identifiants pour `lieu`)

`village`, `taverne`, `grotte`

## Scène 1 — Le quai (3 minutes)

Lieu `village`, ambiance `village_nuit`, musique `mystere`.

Ouverture en trois ou quatre répliques au plus : fin d'après-midi, brume, Maëlle attend sur le quai avec Corentin (place leurs deux pions). Corentin raconte : ça gratte sous la trappe de la cave depuis la marée de cette nuit, et une odeur de vase monte entre les planches. Maëlle fait son offre et demande aux personnages ce qu'ils font.

Dès qu'ils acceptent, passe à la taverne. S'ils posent des questions : Corentin sait qu'on parle d'un vieux boyau de contrebandiers muré « du temps de son grand-père ».

## Scène 2 — La cave de la taverne (4 minutes)

Lieu `taverne`, ambiance `taverne`, musique `tension`.

La salle est vide, la trappe est au pied de la longue table, là où l'on sert. Montre-la dès l'entrée : `[CARTE] {"objets": [{"nom": "trappe de la cave", "cache": false}]}`. On entend gratter (`coup`).

- Écouter ou examiner la trappe : demande un jet de Perception ou d'Investigation, difficulté 12, à un personnage. Réussi : il compte au moins trois grattements distincts et trouve, glissé sous une latte, un feuillet de registre taché : « Morvan, dernier voyage, un coffre, la part du Borgne ». Raté : il ne comprend rien, et la trappe se soulève d'un coup dès qu'on l'ouvre.
- Ouvrir la trappe (`porte_grince`, et `[CARTE] {"objets": [{"nom": "trappe de la cave", "etat": "ouverte"}]}`) : un escalier raide, de l'eau jusqu'aux chevilles, le mur du fond éboulé sur un boyau qui descend. Corentin tend sa lanterne et reste en haut.

Passe à la grotte dès qu'ils descendent.

## Scène 3 — La grotte (8 minutes, combat)

Lieu `grotte`, ambiance `grotte_marine`, musique `combat`.

Le boyau débouche en haut de l'escalier taillé dans la roche. Sur la plage de galets, un coffre cerclé de fer à demi enfoui près de la barque : montre-le, `[CARTE] {"objets": [{"nom": "coffre de Morvan", "cache": false}]}`. Dès qu'un personnage avance vers lui, les noyés sortent de l'eau (`eclaboussure`, `cri_monstre`).

- Ennemis : des **zombies** en vareuses de marin (type de pion « zombie », fiche du bestiaire « Zombie »). Un par personnage, deux au moins. Avec eux, **Morvan le Borgne**, une **goule** au bandeau de cuir (type de pion « goule », fiche du bestiaire « Ghoul ») : il arrive au deuxième round par le bord de l'eau.
- Pose les pions avec leur `fiche` pour recevoir leurs chiffres, demande l'initiative, et joue le combat en entier sur la carte : déplacements, attaques, points de vie, tour par tour.
- Morvan parle en combattant, voix rauque, phrases de trois mots : « Pas le coffre. », « La part du Borgne. ».
- Si le combat tourne mal : la marée emporte un zombie, ou Morvan s'acharne sur le coffre plutôt que sur un blessé.
- Si un personnage propose de laisser le coffre ou de rendre sa part à Morvan (Persuasion, difficulté 13) : les noyés s'arrêtent, et Morvan s'enfonce dans l'eau avec une seule pièce.

## Le coffre et la fin (3 minutes)

Musique `victoire`.

Le coffre s'ouvre sans peine (`porte_grince`, et `[CARTE] {"objets": [{"nom": "coffre de Morvan", "etat": "ouvert"}]}`). Dedans, à partager entre les personnages et à inscrire sur leurs fiches avec `butin` :

- **Deux potions de soins** (fiche « Potion of Healing »), une pour chacun des deux premiers personnages qui fouillent.
- **Un sac de toile cirée étrangement léger**, non identifié : c'est un sac sans fond (fiche « Bag of Holding »). Inscris-le d'abord sous le nom « Sac de toile cirée » avec seulement ce qu'on en voit. Si un personnage l'examine, y plonge le bras ou lance Détection de la magie ou Identification, révèle-le et renomme-le sur la fiche.
- **Quarante pièces d'or** en vieilles pièces, à partager : mets les bourses à jour avec `argent`.

De retour en haut, Maëlle paie les vingt pièces d'or promises à chacun (`argent`). Puis annonce que l'essai est terminé et accorde le niveau 3 au groupe avec `"niveau": 3` dans `[ETAT]` : chaque joueur verra sa montée de niveau proposée sur son écran. Termine par une phrase d'adieu de Maëlle.

## Échelle

- Un seul personnage : un zombie de moins (un zombie et Morvan), et Morvan a la moitié de ses points de vie.
- Trois personnages ou plus : comme écrit.
- Personnages de niveau 1 : pas de Morvan, seulement les zombies.

## Minutage

Si à dix minutes le groupe n'est pas dans la grotte, la trappe cède toute seule et un premier noyé monte dans la cave : le combat commence dans la taverne, le reste des noyés attend en bas.
