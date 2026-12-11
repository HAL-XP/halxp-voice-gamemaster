# Le Marché de la Lune Creuse (Pathfinder)

Aventure originale en une soirée d'environ deux heures, pour 3 à 5 personnages de niveau 4 (consignes pour les niveaux 3 et 5 en bas). Règles : Pathfinder 2e Remaster. Ton : un conte de fées malicieux, beaucoup de discussions et de marchandage, un cambriolage possible, un seul vrai combat. Créatures : le bestiaire Pathfinder de la table (noms à mettre dans `fiche`), et trois profils propres à l'aventure, donnés plus bas (Tante Ortie, la mimique de la réserve et le Tas d'Orties), bâtis avec les tables de création de créatures du GM Core.

## L'essentiel pour le MJ

Chardonnet est un village de bergers au pied du Mont-Creux, une colline percée d'une vieille carrière de nains abandonnée. Une fois par mois, la nuit de la lune creuse (la nouvelle lune), de minuit au chant du coq, le **Marché** s'ouvre sous la colline : un marché de gobelins et de fées où tout s'achète, même ce qui n'est pas une chose. Un rire, une ombre, un nom, un souvenir, un rêve.

Depuis une semaine, six enfants de Chardonnet dorment et ne se réveillent plus. Ils respirent, ils sourient, mais rien ne les tire du sommeil. La guérisseuse du village, **Mère Brunehaut**, aurait su quoi faire, mais elle a perdu la mémoire : depuis la dernière lune creuse, elle ne se souvient de rien, parfois même plus de son nom.

La vérité : la marchande de bonbons au miel qui passe au village les jours de foire, la gentille **mère Ortie**, est une guenaude, **Tante Ortie**. Elle a vendu aux enfants des bonbons au « miel de lune » qui endorment, et pendant leur sommeil elle a mis leurs rêves en bocaux. Un rêve d'enfant se vend très cher au Marché. Il y a un mois, Brunehaut a reconnu le miel et l'a suivie jusque sous la colline ; Ortie lui a proposé un marché, « un remède pour tes genoux contre un petit souvenir que tu ne regretteras pas », et lui a pris toute sa mémoire. Elle a revendu le flacon de souvenirs à **Grignote**, la reine des marchands, avec une condition : ne jamais le vendre à quelqu'un de Chardonnet.

Cette nuit, c'est la lune creuse. Ortie a confié les six bocaux à la **grande criée**, la vente aux enchères de la fin de la nuit, pour un acheteur qui paiera cher. Si les bocaux sont vendus, les enfants dormiront jusqu'à ce que l'acheteur oublie leurs rêves, c'est-à-dire des années. Si on ouvre les bocaux sous le ciel, les rêves rentrent chez eux comme des papillons de nuit, et les enfants se réveillent.

**La Paix du Marché**, quatre règles que tout le monde respecte sous la colline :
1. Pas de sang sous la colline. À l'entrée, on noue un ruban rouge autour de chaque arme. Qui le dénoue pour frapper, ou frappe sans arme, est jeté dehors par les gardiens du Marché.
2. Parole donnée, parole tenue. Un marché conclu ici est conclu pour de bon.
3. Rien de volé ne se vend. Ce qui est prouvé volé ne peut pas être vendu, et le voleur doit réparation au Marché.
4. Au chant du coq, la porte se ferme. Qui est encore dedans y reste jusqu'à la lune creuse suivante, à tenir un étal.

## Personnages non joueurs

- **Liette**, douze ans, petite-fille de Brunehaut. Taches de son, bottes trop grandes, langue bien pendue. Tic : un « Bon. » sec quand elle a décidé quelque chose. Son petit frère **Mathis**, sept ans, est l'un des dormeurs. Elle connaît le chemin de la carrière et suivra les personnages même si on le lui interdit.
- **Mère Brunehaut**, la guérisseuse, soixante-dix ans. Douce, perdue, elle fredonne une berceuse sans fin. Par moments, elle dit : « La porte qui écoute… il faut lui dire vrai. »
- **La mère Ortie**, au village : une petite vieille ronde au panier de bonbons, voix de miel. Tic : « mon tout petit ». Au Marché, elle se cache sous les traits de **la Marchande de rêves**, une vieille gobeline voûtée sous un capuchon. Sa vraie forme : une grande femme à la peau verte et aux cheveux d'orties, aux ongles noirs. C'est une guenaude (profil « Tante Ortie » plus bas). Elle sait imiter les voix à la perfection. Elle veut vendre les bocaux et ne jamais être reconnue.
- **Grignote**, la reine des marchands (`fiche` « Chantre de guerre gobelin » (Goblin War Chanter, niveau 1)). Une gobeline minuscule, un monocle au bout d'une chaînette, une couronne de capsules. Voix aiguë, rire de charnière rouillée. Tic : elle compte tout sur ses doigts, « un, deux, et trois qui fait cher ». Elle adore marchander, ne triche jamais sur un marché conclu, et tient à la Paix plus qu'à tout.
- **Bourru**, le portier, un ogre (`fiche` « Guerrier ogre » (Ogre Warrior, niveau 3)) en gilet de velours, d'une politesse exquise. Tic : « s'il vous plaît » à chaque phrase. C'est lui qui noue les rubans.
- **Les gardiens du Marché** : des gobelours (`fiche` « Gobelours rôdeur » (Bugbear Prowler, niveau 2)) en tablier rouge. Le plus connu, **Gros-Pouce**, tient le jeu des trois gobelets.
- **Le Marchand de noms**, un kobold sous un chapeau trop grand (`fiche` « Guerrier kobold » (Kobold Warrior, niveau -1)). Il vend des noms : « Un nom de héros, trois pièces d'argent ! Un nom de dragon, c'est plus cher. »
- **Brin, Pistil et Mouron**, trois lutins lumineux (`fiche` « Lutin lumineux » (Sprite, niveau -1)) enfermés dans une cage, vendus comme lanternes à l'étal « Plumes et Lucioles ».

## Lieux (identifiants pour `lieu`)

`taverne`, `marche_lune_creuse`, `reserve_de_grignote`

La `taverne` est ici **l'auberge du Chardon**, la grande salle commune de Chardonnet. N'en dis pas le nom de la carte. La trappe de la cave et la vieille carte clouée n'y servent pas.

## Scène 1 — L'auberge du Chardon (20 minutes)

Lieu `taverne`, ambiance `village_soir`, musique `berceuse`.

Ouverture : les personnages arrivent à Chardonnet au soir, la veille de la lune creuse. On a couché les six enfants endormis dans la grande salle de l'auberge, sur les bancs et la longue table, sous des couvertures, pour que Brunehaut puisse veiller sur eux ; mais Brunehaut, près de la cheminée, fredonne sans savoir pourquoi. Les parents se relaient. Liette arrête les personnages à la porte : « Vous avez des épées. Bon. Vous allez m'aider. » Pose les pions de Liette, de Brunehaut et de quelques enfants (type « enfant »), couchés.

Liette leur montre ce qu'elle a trouvé dans le tablier de sa grand-mère : une pièce de cuivre trouée, frappée d'une lune noire. La pièce du Marché. Le village n'en parle qu'à voix basse : « on n'y va pas ».

Indices disponibles :
- Sur l'oreiller de chaque enfant, une odeur sucrée, et sur leurs lèvres un peu de miel collant (Chercher, test de Perception DD 15). Dans leurs poches, des papiers de bonbon frappés de la même lune noire (Chercher, DD 15).
- Examiner un dormeur : Se souvenir avec Arcanes, Occultisme ou Médecine, DD 19. Réussite : on ne lui a rien fait de mal au corps ; on lui a pris quelque chose, comme une chandelle à qui on a pris sa flamme. Son rêve. Réussite critique : en plus, le rêve est enfermé quelque part, intact, et il rentrera tout seul s'il est libéré sous le ciel.
- La mère Ortie est dans la salle, à la table des dés, avec son panier. Elle offre « un remède » aux parents, une cuillère de miel pour une pièce d'argent. Qui y goûte fait une sauvegarde de Vigueur DD 19 : réussite, il bâille, rien de plus ; échec, il s'endort une minute (inconscient, réveillé par un dégât ou si quelqu'un le secoue, une action Interagir). La percer : en Cherchant, Perception DD 20, on voit qu'elle ne regarde jamais les enfants dans les yeux et qu'elle pose sans arrêt la main sur son panier, où l'on voit dépasser un bocal vide. Deviner les intentions contre son DD de Supercherie (25) : réussite, on sent qu'elle ment sur son miel.
- Brunehaut, si on lui parle doucement : « La porte qui écoute… il faut lui dire vrai. Et on ne frappe pas, sous la colline. Jamais. »

Si on accuse Ortie ici, les parents la défendent : elle vient ici depuis des années. Si on la menace, elle s'excuse, recule dans le couloir et disparaît (elle lance invisibilité, sans laisser de traces). De toute façon, elle quitte l'auberge avant minuit, « pour aller chez sa sœur ».

Dès qu'ils partent pour la carrière, Liette les guide par un sentier de chèvres. Si on lui demande de rester, elle dit « Bon. » et les suit de loin ; un personnage s'en rend compte avec un test de Perception DD 15.

## Scène 2 — La porte qui écoute (10 minutes)

Lieu `marche_lune_creuse`, ambiance `marche_gobelin`, musique `marche_feerique`.

Au fond de la carrière, dans la roche, une oreille de pierre haute comme deux hommes. Quand on s'approche, une voix grave dit : « Un secret vrai pour entrer. » Chacun doit chuchoter à l'Oreille un vrai secret de son personnage : demande-le à chaque joueur, c'est un beau moment de jeu, et ne le répète pas aux autres s'il ne veut pas. Un mensonge, et l'Oreille éternue (`tonnerre`) : le menteur est soufflé trois mètres en arrière, À terre, et peut réessayer avec un vrai secret. Un secret qui touche la table mérite un point d'héroïsme.

Derrière, Bourru, l'ogre portier, noue un ruban rouge autour de chaque arme, « s'il vous plaît », et explique la Paix du Marché en quatre règles. Il le répète gentiment à qui refuse : sans ruban, pas d'arme. Dénouer un ruban coûte une action Interagir.

Puis le Marché : une immense salle de carrière, éclairée de lanternes et de champignons qui luisent, pleine d'étals, de cris, de rires bizarres, de gobelins, de kobolds, de fées et de choses qu'on ne sait pas nommer.

## Scène 3 — Le Marché (40 minutes)

Lieu `marche_lune_creuse`, ambiance `marche_gobelin`, musique `marche_feerique`.

Laisse les joueurs flâner, marchander, se disperser. Quelques étals, à décrire en une phrase chacun : la météo en bouteille (un orage pour dix pièces d'or), le Marchand de noms, une gobeline qui vend des ombres d'occasion, un rire de géant en conserve, et le jeu des trois gobelets de Gros-Pouce (on mise, test de Perception ou de Larcin DD 19 ; il triche un peu, mais un marché est un marché).

**L'étal des rêves.** La Marchande de rêves, voûtée sous son capuchon, vend des « bouffées de rêve » à une pièce d'argent : on soulève le couvercle d'un bocal le temps d'une inspiration, et l'on vit un instant le rêve d'un autre. Les six grands bocaux qui brillent comme des lucioles sont derrière elle, étiquetés « Lot pour la grande criée », pas à vendre. Qui respire un rêve d'enfant reconnaît, s'il est passé à l'auberge, l'enfant qui le rêve. Le rêve de Mathis : une vache qui vole et qui le prend sur son dos. Liette, si elle est là, éclate en larmes en le reconnaissant. La Marchande dit que les enfants lui ont « vendu » leurs rêves contre des bonbons : « Un marché est un marché, mon tout petit. » C'est elle qui dit « mon tout petit » : test de Perception DD 15 pour faire le lien avec la mère Ortie (réussite automatique pour le joueur qui le remarque lui-même).

**Plumes et Lucioles.** Une cage de fer où trois petites lumières se cognent aux barreaux : trois lutins lumineux, vendus comme lanternes, quinze pièces d'or la cage. Les acheter et les libérer, c'est s'en faire des amis : minuscules et vifs, ils peuvent se faufiler partout (Discrétion +6), éteindre leur lumière, voler les bocaux, ou lire le cœur de la Marchande et dire tout haut ce qu'elle est (« Elle n'est pas gobeline. Elle sent l'ortie et le mensonge. »). Ouvrir la cage sans payer (Crocheter une serrure, Larcin DD 19, outils de voleur ; sans être vu : Discrétion DD 19) est un vol : si on est pris, les gardiens s'en mêlent. Quand la cage est ouverte : `[CARTE] {"objets": [{"nom": "cage des lucioles", "etat": "brisée"}]}`.

**L'étal de Grignote, Au Bon Débarras.** Sur l'étagère du haut, un flacon bleu : « Souvenirs d'une herbière, soixante-dix ans, très bon état ». Grignote ne le vendra jamais à Liette ni à personne de Chardonnet : c'est la condition de la vente, et parole donnée, parole tenue. Mais les personnages ne sont pas de Chardonnet. Son prix, « quelque chose qui vous manquera » ; marchande, elle adore ça :
- cent pièces d'or ; marchander, c'est Demander (Diplomatie DD 20) : réussite critique, cinquante ; réussite, soixante ; échec, toujours cent ; échec critique, cent vingt « pour l'insulte » ;
- un objet magique ;
- le rire d'un personnage, qu'il ne retrouvera qu'à la prochaine pleine lune (il pourra sourire, pas rire : un joli défi de jeu) ;
- ou gagner contre elle au Pire Marché : chacun à son tour propose un échange plus absurde que l'autre, et le premier qui hésite a perdu. Fais-le jouer en vrai, à voix haute, et si le joueur y met du cœur, un test de Supercherie, Diplomatie ou Représentation DD 20 tranche (+2 de circonstance pour une vraie trouvaille).

**Ce que montre le flacon.** Qui le débouche et en respire une bouffée vit le dernier souvenir de Brunehaut : la Marchande de rêves enlève son visage de gobeline, et c'est la mère Ortie, puis une femme verte aux cheveux d'orties, qui verse des rêves d'enfants en bocaux comme des papillons de nuit, et qui dit à Brunehaut : « Tu ne te souviendras ni de moi, ni de mes bocaux, ma vieille. » Le flacon n'est pas vidé par une bouffée : il ne rend sa mémoire qu'à Brunehaut, si elle le boit.

**Faire juger la Marchande.** La règle trois : rien de volé ne se vend. Si l'on porte l'affaire devant Grignote :
- avec le flacon, elle le respire elle-même, pâlit sous son vert, et tranche : « Un souvenir ne ment jamais. » Les six bocaux sont déclarés volés, retirés de la criée, et la Marchande n'est plus sous la Paix du Marché ;
- sans le flacon, il faut la convaincre : Diplomatie (Faire bonne impression) DD 20, avec un bonus de circonstance de +2 si l'on a au moins deux autres preuves (le rêve de Mathis reconnu, les papiers de bonbon à la lune noire, le témoignage des lutins, le « mon tout petit »). Échec critique : vexée, Grignote n'écoutera plus l'affaire sans le flacon.

Dans les deux cas, passe à la scène 5. Ortie ne se laisse pas prendre.

**Se battre ici.** Frapper la Marchande tant qu'elle est sous la Paix, c'est rompre la Paix : Bourru et les gardiens séparent tout le monde, et jettent dehors celui qui a frappé. Ils ne cherchent pas à tuer : ils Saisissent et portent (Athlétisme +7 des gobelours ; S'échapper contre leur DD de 17). Ce n'est pas un combat à compter : c'est une expulsion. Tant qu'Ortie est sous la Paix, elle ne frappe pas non plus.

## Scène 4 — La réserve de Grignote (20 minutes, si l'on choisit de voler)

Lieu `reserve_de_grignote`, ambiance `cave_silence`, musique `tension`.

Avant la criée, les lots attendent dans la réserve, sous l'étal de Grignote, par une trappe derrière son comptoir. Il faut l'occuper (un personnage qui marchande longtemps, quelqu'un qui Fait diversion) et s'y glisser sans être vu : Éviter d'être repéré, test de Discrétion DD 15 (le DD de Perception de Grignote) pour chacun ; avec un lutin qui l'éblouit de ses lumières, un seul test pour tout le groupe, par le plus discret. Quand on ouvre la trappe : `[CARTE] {"objets": [{"nom": "trappe de la réserve", "etat": "ouverte"}]}`. En bas, une échelle, une cave basse, un couloir, puis la chambre forte. C'est Grignote qui a piégé sa réserve contre ses propres commis : ses indices sont faits pour eux. Les trois pièges sont des dangers simples (de 4 à 6 PX chacun pour le groupe, si tu les comptes) ; qui a vu leurs indices les repère sans test.

- **La fosse du couloir** (objet « fosse du couloir », genre fosse à pieux). Indices : dans la poussière, toutes les traces de petits pieds longent le mur du nord, sur une seule file, et personne ne marche au milieu ; et à la craie, un dessin de trou plein de pointes, avec, en grosses lettres de gobelin, « PAS LÀ, IDIOT ». Profil du danger plus bas.
- **La dalle qui chante** (objet « dalle qui chante », genre fléchettes empoisonnées). Indices : une dalle propre et brillante au milieu d'un sol sale, parce que personne ne marche dessus ; des petits trous dans les murs, bourrés de vieilles toiles d'araignée ; une fléchette plantée dans une poutre. Elle est au milieu du seuil de la chambre forte, large de trois cases : une fois vue, on passe à côté, ou on la bloque avec une pointe de fer (Désamorcer un dispositif).
- **Le coffre de Grignote** (objet « coffre de Grignote », verrouillé, avec sur la même case « aiguille du coffre », genre aiguille empoisonnée). Indice : une tête de mort souriante peinte sur la serrure, et dessous « Bisou piquant ». La clé est à la ceinture de Grignote. Dedans, sa caisse : cent quatre-vingts pièces d'or et des pierres fines. Le prendre serait un vol au Marché, avec ses suites. C'est une tentation, pas un but.
- **Le vieux coffre ventru**, dans un coin : c'est le chien de garde de Grignote, une **mimique** (profil « Mimique » plus bas). Quand quelqu'un le touche, retire l'objet et pose le pion de la mimique sur sa case : `[CARTE] {"objets": [{"nom": "vieux coffre ventru", "retire": true}]}`. Mimique de niveau 5 pour quatre personnages de niveau 4 : 60 PX, un combat faible. Une friandise (un bonbon au miel de lune la fait dormir aussi !) ou de la viande la calme : test de Nature DD 20 pour l'amadouer comme une bête.
- **La caisse des consignes**, sous une bâche : les six bocaux de rêves, bien rangés dans la paille, avec les autres lots de la criée (un orage en bouteille, un éternuement de géant). `[CARTE] {"objets": [{"nom": "caisse des consignes", "etat": "ouverte"}]}`.

On ressort par l'échelle, ou par le **boyau des contrebandiers**, qui part vers le sud au pied de l'échelle et remonte en rampant jusqu'au Puits de Lune. Ortie compte ses bocaux juste avant la criée : quand ils manquent, elle comprend tout de suite. Passe à la scène 5.

## Scène 5 — La grande criée et le Puits de Lune (25 minutes, final)

Lieu `marche_lune_creuse`, ambiance `marche_gobelin`, musique `enchere` puis `boss`.

**La criée.** Grignote monte sur l'estrade et frappe un gong. Lot un, un orage en bouteille ; lot deux, une ombre de chat, à peine portée ; lot trois, l'éternuement d'un géant… Joue deux ou trois lots pour rire. Au premier rang, un grand acheteur maigre en manteau noir, dont on ne voit jamais le visage, attend le lot sept, les six bocaux. Si personne n'a rien fait, la vente commence à dix pièces d'or le bocal et monte vite ; les personnages peuvent en racheter un ou deux, pas les six : l'acheteur en noir paie tout ce qu'il faut. Tout ce qu'on fait pendant la criée (une fausse enchère, un lutin qui souffle les bougies, le flacon qu'on brandit) peut encore tout changer.

**Ortie démasquée.** Quand la Marchande est jugée, ou quand elle voit ses bocaux disparaître, elle se redresse, et son capuchon tombe : la guenaude, la peau verte, les cheveux d'orties (`cri_monstre`). Elle n'est plus sous la Paix, et elle ne la respecte plus : elle saisit les bocaux qu'elle peut (ou court après ceux qui les ont) et file vers la seule sortie qu'elle connaît sans l'Oreille, le **Puits de Lune**, un vieux puits de carrière ouvert sur le ciel. Pose les pions. Se souvenir sur elle : Occultisme DD 22 ; réussite, on sait qu'elle craint le fer froid.

- Ennemis : **Tante Ortie** (profil « Tante Ortie » plus bas, niveau 6) et ses deux loups noirs, qui l'attendaient dans le puits : `fiche` « Warg » (Warg, niveau 2). Pour quatre personnages de niveau 4 : 80 + 20 + 20 = 120 PX, un combat sévère, le sommet de l'aventure. Les wargs mordent et font tomber ; ne joue pas Engloutir. L'échelle est en bas.
- Elle joue de ses tours : elle devient invisible, imite la voix de Liette qui appelle au secours dans un coin, ou celle de Grignote qui ordonne aux gardiens d'arrêter les personnages (Deviner les intentions, test de Perception DD 20, pour entendre que c'est faux).
- Une fois Ortie jugée, la Paix ne la protège plus, mais elle protège toujours les autres : les gardiens se mettent du côté des personnages et lui barrent les allées. Les rubans rouges peuvent être dénoués contre elle sans rompre la Paix.
- **Le but, c'est le ciel.** Dans le Puits de Lune, sur le carré de ciel ouvert (zone « Puits de Lune »), on ouvre un bocal avec une action Interagir : un grand papillon de nuit lumineux s'envole par le puits vers le village (`sort_magie`). Le panier d'Ortie : `[CARTE] {"objets": [{"nom": "panier de bocaux", "cache": false}]}` ; le lui arracher, c'est la Désarmer : test d'Athlétisme contre son DD de Réflexes (22). Réussite critique : on a le panier ; réussite : il lui échappe et tombe à ses pieds.
- À chaque rêve qui s'envole, Ortie hurle : -2 de circonstance à sa prochaine Frappe ou au DD de son prochain sort.
- Si elle tombe sous la moitié de ses points de vie, elle tente de fuir, invisible, par le puits. Si on la retient, les gardiens l'emportent : Grignote la condamne à cent lunes creuses de travail à l'étal du Marché, à recoudre les ombres d'occasion.

Si la criée se finit sans que personne ait rien tenté, l'acheteur en noir emporte les bocaux par une porte qu'on n'avait pas vue, et elle se referme. Ne finis pas là : Liette se jette à sa poursuite, l'acheteur pose le panier pour l'écarter, et Ortie, qui n'a pas encore été payée, se jette sur le panier. Fais commencer le combat là.

**Le chant du coq.** Il approche : à la fin du dixième round du combat, ou quand tu le décides, on l'entend au loin (`cloche`) et la porte de l'Oreille commence à se refermer. Il faut sortir, par l'Oreille ou par le puits.

## Profils des créatures et des pièges (Pathfinder, bâtis avec les tables du GM Core)

**Tante Ortie, guenaude des orties** (créature 6, guenaude, taille moyenne). Perception +14 ; vision dans le noir. Compétences : Supercherie +15 (DD de Supercherie 25), Discrétion +14, Athlétisme +14, Acrobatie +12, Occultisme +13, Nature +13, Diplomatie +12. FOR +5, DEX +3, CON +3, INT +2, SAG +3, CHA +4. CA 23 ; Vigueur +15, Réflexes +12, Volonté +14 ; PV 95 ; faiblesse au fer froid 5. Vitesse 7,5 m.
- Corps à corps (1 action) : griffe +16 (agile, magique), dégâts 2d6+5 tranchants plus 1d4 poison (piqûres d'orties).
- Sorts occultes innés, DD 24 : invisibilité (rang 2, à volonté, sur elle seule ; elle redevient visible si elle fait une action hostile).
- Changer de forme (1 action) : elle prend l'apparence d'une vieille femme ou d'une vieille gobeline de taille moyenne ou petite ; +4 de circonstance en Supercherie pour passer pour elle.
- Voix volées (1 action, auditif, illusion) : elle fait entendre, d'un point à 9 m, une voix qu'elle a déjà entendue. Deviner les intentions, test de Perception DD 20, pour l'entendre fausse.
- Fouet d'orties (2 actions) : cône de 4,5 m, 5d6 dégâts de poison, sauvegarde basique de Réflexes DD 23 ; sur un échec, la cible est aussi maladroite 1 jusqu'à la fin de son prochain tour (ça démange). Elle ne peut plus s'en servir pendant 1d4 rounds.
- Berceuse de miel (2 actions, auditif, mental, sommeil, une fois par combat) : explosion de 3 m à 9 m au plus, Volonté DD 23. Réussite : rien. Échec : inconscient (endormi) jusqu'à la fin de son prochain tour. Échec critique : inconscient une minute. Un dégât ou un allié qui le secoue (une action Interagir) le réveille.
- Pour `fiche`, écris « Tante Ortie » : la table n'a pas son bloc, sers-toi de celui-ci.

**Mimique** (créature 5, aberration, taille moyenne). Perception +12 ; vision dans le noir. Compétences : Athlétisme +14, Supercherie +12. FOR +5, DEX +1, CON +4, INT -2, SAG +2, CHA +0. CA 22 ; Vigueur +15, Réflexes +9, Volonté +12 ; PV 78. Vitesse 3 m.
- Imiter un objet (1 action) : elle semble un vieux coffre ; pour la démasquer avant de la toucher, Chercher, test de Perception contre son DD de Supercherie (22).
- Corps à corps (1 action) : pseudopode +15 (allonge 3 m), dégâts 2d8+6 contondants plus Collante.
- Collante : une créature qu'elle touche, ou qui la touche à mains nues, est agrippée ; une arme qui la touche reste collée. S'échapper ou décoller l'arme : Athlétisme DD 22.
- Un bonbon au miel de lune qu'elle avale l'endort une minute (inconsciente).
- Pour `fiche`, écris « Mimique » : la table n'a pas son bloc, sers-toi de celui-ci.

**Le Tas d'Orties** (créature 4, plante, grande taille ; seulement au niveau 5). Perception +10 ; perception du mouvement 9 m (imprécise). Compétences : Athlétisme +12, Discrétion +9. FOR +4, DEX +0, CON +4, INT -4, SAG +2, CHA -4. CA 19 ; Vigueur +14, Réflexes +8, Volonté +10 ; PV 70 ; faiblesse au feu 5. Vitesse 6 m.
- Corps à corps (1 action) : liane +14 (allonge 3 m), dégâts 2d8+4 contondants plus Saisir.
- Étreinte d'orties : une créature qu'il tient agrippée subit 1d6 dégâts de poison au début de chacun de ses tours.
- Pour `fiche`, écris « Tas d'Orties » : la table n'a pas son bloc, sers-toi de celui-ci.

**Fosse du couloir** (danger 2, mécanique, piège). Discrétion DD 18 (repérée sans test avec les indices). Désamorcer un dispositif : Larcin DD 16 pour coincer le couvercle avec une pointe de fer ; ou longer le mur du nord. Chute (réaction) : quand une créature marche au milieu du couloir, le couvercle bascule ; Réflexes DD 18 pour Se raccrocher au bord ; sinon elle tombe de 3 m sur les pieux : 5 dégâts contondants et 2d6 perforants, À terre au fond. Remonter : Escalader, Athlétisme DD 15.

**Dalle qui chante** (danger 3, mécanique, piège). Discrétion DD 20 (repérée sans test avec les indices). Désamorcer un dispositif : Larcin DD 18 (une pointe de fer sous la dalle) ; ou passer à côté. Fléchettes (réaction) : quand on marche dessus, la dalle siffle et des fléchettes jaillissent : Frappe +13 contre chaque créature sur la dalle ou à côté, 1d6 perforants plus suc de pavot (Vigueur DD 19 ; échec, ralenti 1 pendant une minute ; échec critique, inconscient une minute, réveillé par un dégât ou une secousse).

**Aiguille du coffre** (danger 2, mécanique, piège). Discrétion DD 18 (la tête de mort peinte la signale). Désamorcer un dispositif : Larcin DD 18. La serrure : Crocheter une serrure, Larcin DD 20, deux réussites ; ou la clé de Grignote. Bisou piquant (réaction) : quand on force ou crochète la serrure sans avoir désamorcé l'aiguille, Frappe +12, 1 dégât perforant plus poison (Vigueur DD 18 ; échec, 1d6 poison et maladroit 1 pendant une heure).

## Fin (5 minutes)

Musique `berceuse` puis `victoire`.

À l'aube, à l'auberge du Chardon, les enfants dont le rêve est rentré se réveillent en riant, et racontent tous une vache qui vole. Si le flacon de souvenirs a été rapporté, Brunehaut le boit : elle cligne des yeux, regarde Liette et dit « Tu as grandi, toi. » Puis elle se lève et prépare le thé de réveil pour les dormeurs qui restent, s'il y en a : ils se réveilleront au soir.

Récompenses : le village se cotise, trente pièces d'or par personnage (`argent`). Brunehaut donne à chacun une **potion de soins inférieure** (objet de niveau 3, rend 2d8+5 PV). Si les lutins ont été libérés, ils reviennent la nuit suivante et laissent sur l'appui de la fenêtre une **cape d'ailes de papillon** (objet de niveau 3 : bonus d'objet de +1 aux tests de Discrétion). Si la Paix a été respectée jusqu'au bout, Grignote fait porter par Bourru, « s'il vous plaît », un petit **sac à malices** (objet de niveau 4 : une fois par jour, en y plongeant la main, deux actions, on en tire une petite bête qui obéit une minute, comme le sort convocation d'animal au rang 1) : « Pour les clients honnêtes. C'est rare, et donc c'est cher. » Inscris tout avec `butin`. Donne un point d'héroïsme à qui a pris un vrai risque pour un enfant ou pour Liette.

Accroche pour la suite : l'acheteur en noir est reparti les mains vides. Sur le sol, à sa place, une plume noire très longue, et une étiquette de bocal vierge : « Lot pour la prochaine lune ».

## Échelle de difficulté

Règle-toi sur le niveau le plus haut des fiches et sur le nombre de personnages présents.

- **Niveau 4** : comme écrit. Trois personnages : Ortie et un warg (100 PX, sévère pour trois) ; la mimique avec l'ajustement faible du GM Core (-2 à la CA, aux jets, aux DD et aux dégâts, -15 PV : 40 PX, faible pour trois). Cinq : Ortie et trois wargs (140 PX, sévère pour cinq) ; la mimique avec l'ajustement d'élite (+2 partout, +20 PV : 80 PX, entre faible et modéré pour cinq).
- **Niveau 3** : Ortie avec l'ajustement faible (-2 à la CA, aux jets, aux DD et aux dégâts, -20 PV ; niveau 5, 80 PX) et un seul warg (30 PX) : 110 PX, sévère. La mimique avec l'ajustement faible (niveau 4, 60 PX, faible). Deux commis gobelins (`fiche` « Guerrier gobelin » (Goblin Warrior, niveau -1)) jouent aux osselets près de la caisse : ils donnent l'alerte plutôt que de se battre.
- **Niveau 5** : au final, ajoute le **Tas d'Orties**, la bête d'Ortie, un amas de ronces et d'orties qui marche (profil plus bas), qui sort du puits au deuxième round : Ortie 60, deux wargs 15 + 15, le Tas 30, soit 120 PX, sévère. La mimique de la réserve est accompagnée d'une deuxième (40 + 40 = 80 PX, modéré), ou une seule avec l'ajustement d'élite (60 PX, faible).
- **Deux personnages** : un seul warg, et Ortie a l'ajustement faible.
- Si le combat tourne mal par malchance : Bourru arrive, « s'il vous plaît », et assoit un warg sous lui ; un lutin éblouit Ortie (couleurs étourdissantes, elle est éblouie un round) ; ou un rêve libéré éclate en lumière et l'aveugle un round. N'oublie pas que les personnages ont leurs points d'héroïsme.

## Minutage

Si à une heure le groupe n'a ni le flacon, ni les bocaux, ni de plan, Grignote frappe le gong : la criée commence. Si à une heure et demie le combat n'a pas commencé, Ortie voit Liette s'approcher de ses bocaux, et la Marchande perd patience : elle attrape la fillette et court vers le puits.
