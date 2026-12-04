# Les Trois Vagues, chapitre 1 : Les Cendres de la Baie

Suite de : `phare-de-brumesel`, `essai-la-cave-du-fanal`

Premier chapitre d'une campagne originale, à jouer après « Le Phare de Brumesel ». Une à deux séances d'une heure et demie, pour 2 à 5 personnages de niveau 2 ou 3 (échelle en bas). Créatures : SRD 5.2 uniquement, avec leur fiche du bestiaire entre parenthèses.

## La campagne en trois phrases (secret du MJ)

Le **Cercle des Trois Vagues** est une confrérie de naufrageurs devenue un culte : ses meneurs croient qu'une chose dort sous la côte, la **Dormeuse des Brisants**, et qu'on la réveille en lui donnant des navires, des feux éteints et des noyés marqués de son signe. Ysolde, à Brumesel, n'était qu'une de ses mains, celle qui éteignait un phare. Le long de la côte, d'autres mains éteignent d'autres feux, et chaque chapitre en démasque une, jusqu'à celui qui tient le Cercle depuis Port-Lumineux.

## Ce qui s'est passé à Brumesel

Le groupe peut arriver ici après « Le Phare de Brumesel » ou après « La Cave du Fanal » (les noyés de Morvan sous la taverne, même village, même sceau dans le coffre). Lis le journal de la campagne s'il existe : il dit si le phare a été rallumé, si Ysolde est morte, prisonnière ou en fuite, et si Gwenaël a trouvé le repos. Ne contredis jamais ce que les joueurs ont vécu. Si rien n'est connu (partie neuve), prends ceci : le phare brûle de nouveau, Ysolde a fui en barque, Corentin garde le feu.

## L'essentiel du chapitre pour le MJ

Ton de la campagne, demandé par la table : un peu plus de mystère qu'au Phare de Brumesel. Les indices listés dans les scènes ne se donnent pas d'office : chacun se trouve par un geste des joueurs (fouille, question, observation) et ne livre qu'un morceau de la vérité. Personne ne prononce « Cercle des Trois Vagues » ni « Dormeuse » avant que les joueurs aient recoupé au moins deux indices. Sans excès : une piste claire par scène, jamais d'impasse.

Dans les caisses d'Ysolde, il y avait des lettres au sceau de trois vagues. L'une d'elles dit : « Le veilleur de la Baie brûle ce que la mer rend. Qu'il continue jusqu'à la lune noire. Le rite se fera aux pierres. » La Baie, c'est **Baie-Sacrée**, un hameau de pêcheurs à une journée de marche au sud.

La vérité : depuis trois lunes, la mer rend à Baie-Sacrée des noyés marqués au bras de trois vagues tracées au couteau, des marins donnés à la Dormeuse par le Cercle. Le vieux **Tanguy**, que le hameau appelle le veilleur, les brûle la nuit sur la grève. Il n'est pas du Cercle : un inconnu encapuchonné le paie vingt pièces d'or par lune et lui a juré que les corps portaient une fièvre. Il a fini par comprendre et il a peur. Ce soir, c'est la lune noire : aux ruines du vieux temple, sur le promontoire, une **officiante** du Cercle et ses fidèles viennent appeler la Dormeuse sur le dernier noyé. Si le rite s'achève, les morts de la baie se relèvent.

## Personnages non joueurs

- **Maëlle**, maire de Brumesel (déjà connue). « Écoutez. » Elle confie les lettres au groupe et paie : quarante pièces d'or chacun pour savoir qui est ce veilleur et ce qu'il brûle.
- **Corentin** (déjà connu), s'il est en vie et libre. Il donne au groupe la **Carte du gardien** et reste à son phare.
- **Tanguy**, le veilleur, soixante-dix ans, pêcheur. Voix râpeuse, phrases courtes, ne regarde pas les gens en face. Tic : il compte tout (« trois lunes, onze corps »). Il ment mal et finit toujours par dire la vérité à qui lui parle sans le menacer. Type de pion « vieil homme ».
- **Soazig**, douze ans, petite-fille de Tanguy. Vive, moqueuse, sait tout ce qui se passe sur la grève. C'est elle qui a vu « les gens aux capuches » monter aux pierres. Type de pion « enfant ».
- **Le colporteur**, sur la route : **Jos**, la quarantaine, boiteux, bavard, trop aimable. C'est un coursier du Cercle. Il porte dans sa charrette, sous des casseroles, une petite lanterne de cuivre scellée à la cire noire, qu'il doit remettre « aux pierres ». Type de pion « marchand ».
- **L'officiante**, Dame **Enora**. Voix douce, presque tendre, parle de la mer comme d'une mère. Elle ne crie jamais. Type de pion « fanatique femme ».

## Lieux (identifiants pour `lieu`)

`village`, `taverne` (Brumesel, déjà connus), `route_cotiere`, `baie_sacree`, `maisons_baie` (l'intérieur des trois maisons de la grève : on y entre par leurs portes ; les soixante pièces d'or de Tanguy sont sous son lit), `ruines_temple`, `crique_promontoire`

## La carte du monde et le voyage

Le groupe part de Brumesel avec une carte, puis en gagne une autre (écris leur nom exact) :

- **Carte du gardien** : donnée par Corentin ou trouvée dans la chambre de Gwenaël. Elle montre Brumesel, Baie-Sacrée, Port-Lumineux et les routes de la côte entre eux.
- **Carte des feux morts** : sur Dame Enora, à la fin. Un cuir huilé où chaque phare de la côte est marqué d'une croix quand il est « à éteindre ». Elle montre la Roche-aux-Épaves et la Pointe-Blanche. Elle ment sur un point, voir la liste des cartes.

Le voyage de Brumesel à Baie-Sacrée dure un jour : `[MONDE] {"voyage": {"vers": "Baie-Sacrée"}}` au départ, la scène 2 en chemin, `[MONDE] {"jour": 1}` à l'arrivée.

## Scène 1 — Le lendemain (10 minutes)

Lieu `taverne`, ambiance `taverne`, musique `mystere`.

Le matin d'après. La brume s'est levée, la taverne du Fanal n'a plus de patronne et c'est Maëlle qui sert le pain. Elle pose les lettres sur la table, fait lire celle de la Baie, et demande au groupe d'y aller : elle ne peut pas quitter le village, et elle ne sait plus à qui se fier ici.

- Les lettres, lues avec soin (Investigation, difficulté 12) : trois écritures différentes, un même sceau. Le Cercle n'est pas une bande, c'est une chaîne. Une des lettres parle de « celui de Port-Lumineux qui tient la bourse ».
- Corentin, ou à défaut le coffre du gardien, donne la Carte du gardien : `[MONDE] {"carte": "Carte du gardien"}`, puis `[MONDE] {"montre": true}` pour la regarder ensemble.
- Achats possibles avant de partir (vivres, corde, huile) : annonce les prix, tiens les bourses.

## Scène 2 — La route de la côte (15 minutes)

Lieu `route_cotiere`, ambiance `mer_tempete`, musique `mystere`.

Lande, ajoncs, vent, la mer en contrebas. À la mi-journée, une charrette à bras est renversée en travers du chemin, une roue brisée, des casseroles partout. Jos le colporteur demande de l'aide en riant de sa malchance.

- L'aider à redresser la charrette (Force, difficulté 12, ou une bonne idée) le rend bavard : il va « aux pierres de la Baie, livrer une bricole ». Il se reprend aussitôt.
- Perspicacité, difficulté 13 : il surveille un coin précis de sa charrette. Perception, difficulté 13 : sous les casseroles, une lueur bleue filtre d'un chiffon.
- La lanterne scellée : froide, la flamme est bleue et ne chauffe pas. Arcanes, difficulté 13 : ce n'est pas un feu, c'est une lueur de noyé, de celles qui égarent les navires. Elle sert au rite de ce soir.
- Jos n'est pas un combattant (**roturier**, fiche « Commoner », type de pion « marchand »). Démasqué, il supplie, puis vend ce qu'il sait : le rite est pour cette nuit, aux pierres, et « la Dame » n'aime pas attendre. Menacé de mort, il tente de fuir vers la falaise.
- Trois issues à garder en tête pour la scène 5 : la lanterne est prise (le rite est plus faible), Jos arrive aux pierres avec elle (le rite est entier), ou Jos, relâché et bien traité, prévient le groupe au dernier moment d'un piège.

Ne mets pas de combat ici, sauf si les joueurs le cherchent.

## Scène 3 — Baie-Sacrée (15 minutes)

Lieu `baie_sacree`, ambiance `village_nuit`, musique `mystere`.

Arrivée en fin d'après-midi : `[MONDE] {"jour": 1}` puis la carte du lieu. Quatre maisons de pierre, des barques tirées sur les galets, des filets, et sur la grève un grand rond de cendres noires. L'air sent le sel brûlé. Les pêcheurs rentrent chez eux en voyant des étrangers.

- Soazig aborde le groupe la première, par curiosité. Bien traitée, elle dit tout ce qu'elle a vu : son grand-père qui brûle « les marqués », l'homme à capuche qui vient payer, et, ce matin, des gens qui montaient des fagots aux pierres.
- Le rond de cendres (Investigation, difficulté 12) : des os, une boucle de ceinture de marin, et un lambeau de peau tannée par le feu où l'on devine trois traits ondulés.
- Tanguy nie d'abord. Lui montrer la lettre, lui parler de Soazig, ou réussir Persuasion difficulté 12 le fait céder. Il compte : trois lunes, onze corps, soixante pièces d'or qu'il n'a pas dépensées. Il montre le douzième noyé, qu'il n'a pas eu le cœur de brûler : il est sous une bâche, dans sa barque. Il a la marque au bras.
- Pendant qu'ils parlent, à la nuit tombante : un feu s'allume là-haut, aux pierres. Et le douzième noyé n'est plus sous la bâche. Les traces vont vers le promontoire.

Tanguy peut guider le groupe par le sentier des chèvres (avantage à la Discrétion pour approcher). Il ne se bat pas.

## Scène 4 — Les pierres du promontoire (25 minutes, combat final)

Lieu `ruines_temple`, ambiance `mer_tempete`, musique `tension` puis `boss`.

Un mur rond à demi écroulé, et dedans un cercle de pierres levées, une pierre d'autel dressée au centre, gravée de trois vagues, un brasier à son pied. Dame Enora chante à voix basse devant la pierre ; le douzième noyé est couché à ses pieds. Ses fidèles tiennent le cercle. On entre par la brèche du sud. À l'est, derrière le mur, le bord de la falaise. Dans le mur, au nord-ouest, une porte de pierre scellée laisse filtrer une lueur : elle ne s'ouvre qu'avec l'anneau d'Enora (scène 5).

- Approcher sans être vu : Discrétion de groupe, difficulté 12. Réussi, le groupe agit avant tout le monde au premier round.
- Enora parle avant de frapper : elle propose aux personnages de « regarder la mer s'ouvrir ». Elle sait ce qui est arrivé à Brumesel et les nomme « ceux qui ont rallumé ».
- Ennemis : Dame Enora est une **fanatique** (fiche « Cultist Fanatic »). Avec elle, un **cultiste** (fiche « Cultist ») par personnage. Vise un combat Modéré avec le barème d'équilibrage ; l'échelle est en bas.
- Le rite : à la fin du deuxième round, si Enora est encore debout et libre de chanter, le noyé de l'autel se relève : un **zombie** (fiche « Zombie ») qui obéit à Enora. À la fin du quatrième round, un deuxième sort de l'eau au pied de la falaise et arrive au round suivant. Si la lanterne bleue n'est pas arrivée aux pierres, seul le premier se relève.
- Interrompre le rite : faire taire Enora (la mettre à terre, l'empoigner, lui ôter la voix), renverser le brasier (une action, Force difficulté 12 ; le feu se répand sur deux cases autour, un dé six de dégâts de feu à qui s'y trouve), ou briser la lanterne bleue si elle est là (une attaque, classe d'armure 12, 5 points de vie).
- Terrain : les pierres levées donnent un abri ; le mur s'escalade (Athlétisme, difficulté 12) ; une créature poussée par-dessus le bord, hors du mur à l'est, tombe de neuf mètres sur les rochers (trois dés six, À terre).
- Les cultistes fuient quand Enora tombe. Enora ne fuit pas : à dix points de vie ou moins, elle recule vers le bord et se jette à la mer en souriant, sauf si on la retient (elle peut être capturée).

Sur Enora : la **Carte des feux morts** (`[MONDE] {"carte": "Carte des feux morts"}`), une bourse de trente pièces d'or, et un anneau de cuivre vert-de-grisé gravé de trois vagues, qui ouvre des portes plus loin dans la campagne. Au pied de l'autel, sous une dalle descellée, de vieilles offrandes d'avant le Cercle : une **potion de soins** dans une fiole de corne, et une perle de la valeur de cent pièces d'or. L'anneau d'Enora est la clé de la porte scellée : il tiédit quand on l'en approche (scène 5).

## Scène 5 — Derrière la porte scellée (15 à 20 minutes, facultative)

Lieu `crique_promontoire`, ambiance `mer_tempete`, musique `mystere`, puis `combat` si les noyés se lèvent.

La porte n'a pas de serrure : un creux rond où l'anneau s'enfonce et tourne. Rien d'autre ne l'ouvre, ni crochet ni force. Ouverte (`[CARTE] {"objets": [{"nom": "porte scellée", "etat": "ouverte"}]}`), elle donne sur un escalier taillé dans la falaise, raide et mouillé, qui descend dans le noir vers le ressac. En bas, une crique cachée sous le promontoire : une plage de sable gris, un bassin d'eau de mer ouvert sur le large, un îlot de roche, et sous l'eau, tout près de l'îlot, une lueur bleue qui bat lentement. Ce qu'on entendait derrière la porte, c'est elle, et ce qui respire avec elle.

- Les respirations : des noyés marqués du signe des trois vagues, couchés dans le bassin, qui se soulèvent et retombent avec la houle. Ce sont des **zombies** (fiche « Zombie »), un pour deux personnages, arrondi au-dessus. Ils dorment tant que personne n'entre dans l'eau, ne touche la lueur ou ne fait de bruit sur la plage (Discrétion de groupe, difficulté 10). Réveillés, ils sortent de l'eau ensemble. Combat Facile : c'est la fin d'une longue nuit, ne l'alourdis pas.
- La lueur : un globe de verre scellé à la cire noire, posé au fond, à deux mètres. Plonger le chercher demande Athlétisme difficulté 12 ; le briser, une attaque (classe d'armure 12, 5 points de vie). Sorti de l'eau ou brisé, il s'éteint, et les noyés retombent pour de bon : c'est la façon douce de finir le combat. C'est la même lumière que celle de la lanterne de Jos.
- L'indice, au fond de la crique, sous le surplomb : une caisse de **cierges de cire noire à mèche bleue** (allumé, l'un d'eux donne la même flamme bleue qui ne chauffe pas). Sur le couvercle, une marque brûlée au fer, une bouche barrée d'un trait (Histoire ou Religion difficulté 12 : le signe de l'**Abbaye du Silence**, dont les moines font vœu de ne pas parler). Au fond de la caisse, une ardoise de moine, à la craie : « Pour les pierres. La suite à la lune pleine, par le gué. — A. » Le groupe ne sait pas encore qui est A. ; c'est frère Anselme, au chapitre suivant.
- Fouiller les rochers du sud : un vieux coffre de naufrage à demi enfoui, vingt-cinq pièces d'or anciennes et une fiole d'antitoxine (`[CARTE] {"objets": [{"nom": "coffre du naufrage", "cache": false}]}`).
- Si l'on ne descend pas : la porte se referme seule quand on retire l'anneau, et la lueur continue de battre. Rien ne presse ; les noyés n'en sortent pas.

## Fin du chapitre (10 minutes)

Musique `triste` puis `victoire`.

Le brasier s'éteint, la mer se calme. Tanguy met le douzième noyé en terre, cette fois, avec une pierre et un nom s'il en a un. Il rend ses soixante pièces d'or au groupe ou les jette à la mer, selon ce qu'on lui dit.

Ce que le groupe doit avoir compris : le Cercle est une chaîne ; la côte n'en est que le bout. Au dos de la Carte des feux morts, des comptes : l'argent du Cercle ne vient pas de la mer, il descend des terres, par l'**Abbaye du Silence** et, plus loin encore, par des lieux que la carte ne montre pas (une mine, une foire, un col). Les phares ne sont que des verrous : ce qu'on cherche à ouvrir est à l'intérieur du pays. Si Enora est prisonnière, elle ne trahit personne mais dit une chose vraie : « Vous regardez la mer. Tout le monde regarde la mer. La source est en amont. »

Récompenses : les quarante pièces d'or de Maëlle au retour, le butin des pierres. Accorde le niveau suivant au groupe (`niveau`) à la fin de ce chapitre.

La suite de la campagne quitte la côte (décision de la table) : chaque chapitre suivant se joue dans un autre pays, forêt, marais, mine, montagne, ville, avec sa propre carte de région. Termine la séance sur le départ vers l'intérieur des terres : l'Abbaye du Silence est la première étape, à deux jours de route, et la Carte du gardien y mène. Laisse les joueurs regarder la carte du monde et dire comment ils partent.

## Échelle de difficulté

- **Deux personnages, ou niveau 2** : un seul cultiste par personnage, et le deuxième zombie ne vient pas.
- **Niveau 3, quatre personnages** : comme écrit.
- **Niveau 4 ou plus, ou cinq personnages** : ajoute un cultiste, et le premier noyé qui se relève est une **goule** (fiche « Ghoul »).
- Si le combat tourne mal par malchance : les cultistes hésitent quand un des leurs tombe, la marée éteint le brasier, ou Tanguy arrive avec les pêcheurs et des gaffes.

## Minutage

Si à une heure de jeu le groupe n'est pas monté aux pierres, Soazig arrive en courant : « Grand-père est monté tout seul. Ils chantent. »

## Pièges (la table les tient)

- `ruines_temple` : l'**aiguille des offrandes**, sur le coffret caché sous la dalle de l'autel. Indice : une tache brune séchée sur le fermoir. Un personnage qui l'examine (Sagesse (Perception) DD 15) la trouve ; Escamotage DD 15 la désarme.
