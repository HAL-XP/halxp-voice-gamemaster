# Les Quatre Cloches de Cimeclaire

Aventure originale en une soirée d'environ deux heures, pour 3 à 5 personnages de niveau 6 à 8 ; consignes d'échelle en bas. Ton : une enquête dans un monastère de montagne coupé du monde par la tempête, un monstre caché parmi les moines, un final dans le vent, au-dessus du vide. Créatures : SRD 5.2 uniquement, avec leur fiche du bestiaire entre parenthèses.

## L'essentiel pour le MJ

Le monastère de Cimeclaire est perché tout en haut de l'Aiguille, au-dessus de la vallée de Valcombe. Un pont de pierre, le **Pont du Ciel**, le relie à un second piton, le **Rocher des Cloches**, où pendent quatre cloches de bronze sous des arches de pierre. Depuis quatre cents ans, sur ce rocher, dort **le Dormeur**, un très vieux vent des cimes. Tant qu'il dort, la vallée a des étés doux et des hivers sages. Chaque matin à l'aube, les moines sonnent les quatre cloches dans l'ordre de leur chant, et le Dormeur se rendort.

Depuis neuf jours, les cloches se taisent. Le Dormeur s'agite, et la vallée est battue de tempêtes : grêle, avalanches, toits arrachés. La Mère abbesse a envoyé le petit novice Pio chercher de l'aide en bas.

La vérité : il y a trois mois, un **oni**, un ogre-mage bleu à cornes qui change de forme à volonté, est monté au monastère. Il a enfermé le cellérier, **frère Bastien**, et il a pris son visage. Depuis, un par un, il a fait disparaître quatre autres moines (« partis en pèlerinage », dit-il) : ils sont tous enfermés dans la glacière, sous le monastère, endormis par le froid, vivants. L'oni les garde pour le grand festin qu'il se promet. Il y a neuf jours, il a volé le battant de la cloche du Nord et l'a caché dans la crypte de la fondatrice, où personne ne va. Sans lui, on ne peut pas sonner le chant, et le Dormeur se réveille.

Ce qu'il veut : cette nuit, au lever de la pleine lune, le Dormeur sera tout à fait réveillé. L'oni ira sur le Rocher des Cloches avec sa **gourde de fer**, et il y enfermera le Dormeur. Maître d'un vent pareil, il tiendra toute la vallée : moutons, récoltes, et enfants, en tribut.

## Personnages non joueurs

- **Pio**, onze ans, novice. Bavard, il compte ses pas pour ne pas regarder le vide. Il connaît par cœur le chant de l'aube, celui qui dit l'ordre des cloches. Il veut qu'on retrouve frère Côme, qui lui apprend à lire.
- **Mère Aurore**, l'abbesse, très vieille, presque aveugle, l'oreille très fine. Voix douce et ferme ; elle compte ses mots. Tic : « Écoutez le vent. » Elle soupçonne que quelque chose ne va pas dans sa maison, sans savoir quoi. Elle garde le **cierge de l'aube**.
- **Frère Bastien**, le cellérier : c'est l'oni. Grand, rond, les joues rouges, un rire qui fait trembler les bols. Tic : « Mangez, mangez, mes amis ! » Il sert tout le monde deux fois et ne mange jamais (« j'ai goûté en cuisine »). Il porte à la ceinture les clés du cellier et de la glacière. Il veut retarder les visiteurs, les éloigner de la crypte et de la glacière, et faire accuser Dame Isaure. C'est un **oni** (fiche « Oni »).
- **Dame Isaure de Vauclair**, chevalière en pèlerinage, tresse grise, regard dur. Tic : « Nous verrons. » Elle descend chaque nuit au bas de l'escalier de la crypte prier pour son frère, moine ici, mort l'an dernier, enterré derrière la porte de fer qu'on ne lui ouvre plus depuis trois mois, et elle ne veut pas qu'on le sache. Une **chevalière** (fiche « Knight ») qui peut devenir une alliée.
- **Maître Fulbert Grêlon**, savant des orages, nerveux, couvert de carnets, un cerf-volant sur le dos et un baromètre autour du cou. Tic : « Fascinant ! » Il veut mesurer le Dormeur, et il pose trop de questions sur les cloches : un parfait suspect, mais innocent. Il a lu dans un vieux traité qu'« un démon des montagnes peut boire un vent dans une gourde de fer, la nuit de la pleine lune, s'il est éveillé ».
- **Brindille**, la grosse chienne du monastère (fiche « Mastiff »). Douce avec tout le monde, sauf avec frère Bastien, qu'elle ne quitte pas des yeux en grondant.
- **Les frères enfermés** : le vrai frère Bastien (maigre, barbu, trois mois de glacière), frère Côme, sœur Agathe, frère Lucas, frère Mathurin. Ils sont des gens du peuple (fiche « Commoner ») et ne se battent pas.

## Lieux (identifiants pour `lieu`)

`pont_de_corde`, `monastere_cimeclaire`, `crypte_cimeclaire`, `pont_du_ciel`

Le `pont_de_corde` est ici le pont des moines, sur le chemin de Cimeclaire ; la cabane est leur refuge de passage, vide. Au début de la scène 1, écris `[CARTE] {"objets": [{"nom": "coffre du péage", "retire": true}, {"nom": "barrière du péage", "retire": true}, {"nom": "feu des péagers", "etat": "éteint"}]}` : il n'y a ni péagers, ni péage.

## Scène 1 — Le pont des moines (20 minutes, combat ou ruse)

Lieu `pont_de_corde`, ambiance `montagne_vent`, musique `tension` puis `combat`.

Ouverture : le conseil de Valcombe paie cent cinquante pièces d'or par personne pour que les cloches sonnent de nouveau. Pio guide les personnages depuis l'aube ; il tire derrière lui Caillou, le mulet chargé de provisions. Au milieu de l'après-midi, sous une neige qui tombe de travers, ils arrivent au pont de corde, au-dessus d'une gorge sans fond. Sur le toit de la cabane, de l'autre côté, deux grandes formes grises aux ailes de cuir : des **vouivres** (fiche « Wyvern »), chassées des sommets par la tempête, qui se sont fait un nid du refuge. Pio : « Elles n'étaient jamais descendues si bas. »

- **Passer en douce** : la neige cache bien. Jet de groupe de Discrétion difficulté 15. Sur le pont qui bouge, courir demande Acrobaties difficulté 10, sinon À terre.
- **Les détourner** : la viande séchée du mulet, lancée loin dans la gorge ou sur le sentier du nord-est, les attire (Dressage difficulté 15, ou un sort bien trouvé). Pio pleure un peu pour Caillou si on propose le mulet : on peut le sauver avec une bonne idée.
- **Leur faire peur** : du feu, un grand bruit : Intimidation difficulté 16, avantage avec un sort de feu ou de tonnerre. Elles s'envolent, mais reviendront.
- **Se battre** : vise un combat Modéré. Les vouivres attaquent de préférence qui est sur le pont. Le vent fait claquer le pont : toutes les règles du pont et des cordes de la carte s'appliquent. Ne tue personne avec la gorge : qui tombe se rattrape aux cordes (jet de sauvegarde de Dextérité difficulté 13) ou est repêché, en mauvais état, sur une corniche à dix mètres sous le pont.

## Scène 2 — Cimeclaire (35 minutes, enquête)

Lieu `monastere_cimeclaire`, ambiance `monastere`, musique `chant_des_moines`.

Le monastère : une cour de dalles sous la neige, un grand mât au milieu où claquent des rubans de prière, le cellier au nord sous son toit et son arche, la cellule de la Mère au nord-ouest, la chapelle au nord-est, le dortoir des hôtes au sud-ouest, le réfectoire au sud-est, et au fond du réfectoire, à l'est, la porte du Pont du Ciel, d'où l'on voit, à travers la neige, le Rocher des Cloches et ses quatre arches. Le vent hurle par moments, puis se tait d'un coup, comme une respiration.

Mère Aurore reçoit les personnages sous le porche de la chapelle. Elle raconte : les cloches muettes, le battant volé, quatre frères partis « en pèlerinage » sans dire au revoir, ce qui ne leur ressemble pas. Elle demande qu'on trouve le battant. Frère Bastien arrive en riant, offre de la soupe, et prend tout en main : il loge les personnages au dortoir, propose de les guider partout, sauf « en bas, c'est humide, rien à voir ».

Le soir tombe vite. Laisse les personnages parler à qui ils veulent, une ou deux répliques par personne. Ce que chacun sait :
- **Pio** : le chant de l'aube, qu'il chante si on le lui demande, en comptant sur ses doigts : « Le Nord le berce, l'Est le borde, le Sud lui chante, et l'Ouest l'endort. » Il a vu deux frère Bastien la même nuit : un dans la cour, un à la fenêtre du cellier. On lui a dit qu'il avait rêvé.
- **Dame Isaure** : sèche, elle se méfie des étrangers. Si on la surprend la nuit dans l'escalier de la crypte, elle avoue qu'elle vient prier pour son frère devant la porte de fer, que Bastien garde fermée « à cause de la glace » (Perspicacité difficulté 12 : elle dit vrai). Elle a vu, une nuit, une brume froide glisser sous la porte de la crypte « comme si elle savait où elle allait ».
- **Maître Fulbert** : il parle du Dormeur, et de son traité sur les gourdes de fer, avec un enthousiasme déplacé. Frère Bastien tente de le faire accuser : « Il pose bien des questions, ce savant. » Si on l'interroge sérieusement, il prête ses notes : le Dormeur se réveillera tout à fait au lever de la lune, cette nuit.
- **Mère Aurore** : elle a entendu, la nuit, un pas trop lourd dans la cour, « le pas d'un homme qui porterait un autre homme sur le dos ».

Indices pour démasquer frère Bastien :
- **Brindille** gronde contre lui et lui seul (Dressage difficulté 10 pour comprendre que ce n'est pas un hasard).
- **Le registre du cellier**, dans le cellier (porte verrouillée, la clé est à la ceinture de Bastien ; outils de voleur difficulté 15, ou Force difficulté 17). Investigation difficulté 14 : il y a trois mois, l'écriture change d'un coup. Et depuis, on monte de la vallée des quartiers de viande entiers, alors que les moines ne mangent que de la soupe. `[CARTE] {"objets": [{"nom": "registre du cellier", "etat": "ouvert"}]}`.
- **Les traces dans la neige**, de la porte du cellier à la porte du Pont du Ciel : des pas d'homme, mais enfoncés comme ceux d'un géant (Survie difficulté 13).
- **Il ne mange jamais**, et il ne vient jamais aux offices (Perspicacité difficulté 14 en l'observant au souper).
- **Le Miroir de l'Aube**, dans la chapelle : un grand miroir de bronze poli. À la lumière du cierge de l'aube, il montre les choses telles qu'elles sont. Mère Aurore prête le cierge à qui lui dit franchement ce qu'il soupçonne. Qui y fait refléter frère Bastien voit un géant bleu, cornu, aux crocs blancs. `[CARTE] {"objets": [{"nom": "cierge de l'aube", "etat": "allumée"}]}`.
- **Le Sens divin** d'un paladin, ou un sort de détection, le désigne comme fiélon.

**Si on démasque Bastien avant la nuit**, il éclate de rire, grandit, bleuit, cornes et crocs (`cri_monstre`), lance Ténèbres sur la cour et s'enfuit en brume vers le Pont du Ciel. Passe à la scène 4 tout de suite, sans les gargouilles, ou avec elles si le soir est déjà là. Il ne se bat pas au monastère : il a son rendez-vous avec la lune.

## Scène 3 — La glacière et la crypte (25 minutes)

Lieu `crypte_cimeclaire`, ambiance `crypte_glacee`, musique `mystere`.

L'escalier de la crypte, au fond du cellier, descend dans le froid (`pas_escalier`). En bas, l'escalier finit sur la porte de fer de la glacière. Derrière, une seule grande salle voûtée prise par le givre : à l'ouest la glacière, au sud les tombeaux des moines, au nord-est la crypte de la fondatrice. Il fait noir.

**La glacière.** Porte verrouillée : la clé de Bastien, outils de voleur difficulté 16, ou Force difficulté 18 (`porte_grince`). `[CARTE] {"objets": [{"nom": "porte de la glacière", "etat": "ouverte"}]}`. Dedans, des blocs de glace taillés, des quartiers de viande pendus, et, couchés sur la paille sous le givre, les cinq moines. Ils respirent à peine. Les réchauffer (un feu, une couverture et un tour de soin, ou n'importe quel sort qui soigne) les réveille. Le vrai frère Bastien, maigre, barbu, dit d'une voix cassée : « Il a pris ma figure. Il a pris le battant. Il l'a mis chez la Mère. » « La Mère », c'est la fondatrice, dans la crypte.

**La crypte de la fondatrice.** Une salle basse, des tombeaux de moines alignés, et au nord-est, dans une niche, sur une estrade, la statue de **Mère Sigrune**, la fondatrice, qui tient une lampe de pierre devant elle. Au pied de l'estrade, à droite de la statue, le **reliquaire de la fondatrice**, un coffre de bois noir. C'est là que l'oni a caché le battant, en passant sous forme de brume.

- **La lampe de la fondatrice** (objet « dalle de la lampe », genre statue de feu ; sa source est la statue). Une dalle devant la statue souffle le feu de la lampe en cône sur qui y pose le pied. La brume de l'oni ne l'a pas fait jouer.
- Indices : sur le socle, l'épitaphe : « Marche dans mes pas, et ma lampe t'éclaire. Marche à côté, et ma lampe te brûle. » Dans le sol, une ligne de pas gravés dans la pierre monte du sud en arc, par la droite, jusqu'au reliquaire : qui les suit ne marche pas sur la dalle. Des traces de brûlé, anciennes, en éventail devant la statue. Et sur la lampe, un tout petit glyphe (la table sait le faire trouver et lire).
- **Dans le reliquaire** : le **battant de la cloche du Nord**, une masse de bronze de la taille d'un enfant (lourd : qui le porte a sa vitesse réduite de trois mètres), et un **anneau de feuille morte** que Mère Sigrune portait (fiche « Ring of Feather Falling »). `[CARTE] {"objets": [{"nom": "reliquaire de la fondatrice", "etat": "ouvert"}]}`.
- Si Dame Isaure est avec eux, elle connaît l'épitaphe par cœur, mais pas son sens.

## Les gargouilles (au moment qui t'arrange, 15 minutes, combat)

Lieu `monastere_cimeclaire`, ambiance `tempete_montagne`, musique `combat`.

À la tombée de la nuit, quand les personnages remontent de la crypte ou sortent dans la cour, le Dormeur prend une grande inspiration, la neige tourne en spirale au-dessus du monastère (`tonnerre`), et les gargouilles des gouttières s'arrachent des toits. Quatre **gargouilles** (fiche « Gargoyle »), une à chaque coin de la cour. Vise un combat Faible : elles sont là pour faire monter la pression, pas pour tuer.

- Les moines courent se mettre à l'abri dans la chapelle. Dame Isaure se bat, si on l'a laissée libre de le faire.
- Pendant ce temps, frère Bastien, dans la confusion, se change en brume et file vers le Pont du Ciel, sa gourde de fer à la ceinture. Un personnage qui le surveille le voit partir (Perception difficulté 15).

## Scène 4 — Le Pont du Ciel (30 minutes, final)

Lieu `pont_du_ciel`, ambiance `tempete_montagne`, musique `boss`.

Le Pont du Ciel : une arche de pierre large de trois mètres, longue de quinze, bordée d'un simple rebord bas, au-dessus de deux cents mètres de vide. De l'autre côté, le Rocher des Cloches : un plateau de pierre rond sous quatre arches, une cloche à chacune, au nord, à l'est, au sud et à l'ouest, une corde pendue à chaque cloche ; une cinquième, fendue et muette, gît au sud-ouest. Au centre, sur le berceau de pierre, la neige tourne sur elle-même, de plus en plus vite : c'est le Dormeur qui se réveille. La pleine lune se lève derrière.

L'oni est sur le rocher, dans sa vraie forme, la gourde de fer débouchée levée vers le berceau. Il ricane : « Trop tard, mes amis. Mangez, mangez ! »

- Ennemis : **l'oni** (fiche « Oni ») et **le Dormeur**, un **élémentaire de l'air** (fiche « Air Elemental ») qui n'est d'aucun côté : à son tour, il frappe ce qui est le plus près du berceau. Vise un combat Élevé, qu'on peut adoucir en sonnant les cloches.
- **La gourde.** Si, à la fin du troisième round, l'oni tient toujours sa gourde débouchée à moins de neuf mètres du berceau, le Dormeur y est aspiré et en ressort aux ordres de l'oni : il frappe alors les personnages. Pour l'en empêcher : faire lâcher la gourde à l'oni (le pousser, l'agripper, ou un coup qui lui fait au moins vingt dégâts d'un coup : il la laisse tomber), ou frapper la gourde elle-même (classe d'armure 19, 20 points de vie), ou endormir le Dormeur avant.
- **Les cloches.** Il faut d'abord remettre le battant dans la cloche du Nord : une action et un test de Force (Athlétisme) difficulté 13, dans le vent. Ensuite, chaque cloche se sonne d'une action en tirant sa corde, dans l'ordre du chant de Pio : Nord, Est, Sud, Ouest. Les cordes restent en place sur la carte : fais entendre chaque cloche (`cloche`) et tiens le compte toi-même.
  - **Une cloche juste** : le Dormeur ralentit. Il perd une de ses deux attaques par cloche juste sonnée, et son Tourbillon ne se recharge plus. À la quatrième, il pousse un long soupir et se rendort : la neige retombe, le vent se tait, il quitte le combat. Une fois rendormi, l'oni ne peut plus l'aspirer.
  - **Une cloche fausse** (hors de l'ordre) : elle sonne aigre, le Dormeur se cabre, son Tourbillon se recharge aussitôt, et il faut reprendre au Nord.
  - L'oni lance Ténèbres sur la cloche qu'on approche, Sommeil ou Charme-personne sur qui tient une corde, et se change en Pio ou en Dame Isaure pour semer le doute.
- **Les rafales.** Au début de chaque round, à l'initiative 20, chaque créature sur le pont ou au bord du rocher fait un jet de sauvegarde de Force difficulté 13, ou elle est poussée de trois mètres dans le sens du vent (celui que tu choisis). Qui passe le bord se rattrape avec un jet de sauvegarde de Dextérité difficulté 13 et reste pendu, puis remonte avec Athlétisme difficulté 13. Raté : personne ne meurt en tombant ici, une bourrasque du Dormeur le rejette sur le rocher, quatre dés six de dégâts contondants, et À terre. Celui qui porte l'anneau de Mère Sigrune ne tombe pas, il flotte.
- **Dame Isaure**, si elle vient : elle tient le pont et frappe l'oni. **Pio**, si on l'a laissé venir, connaît le chant et le crie à tue-tête depuis la terrasse.
- L'oni se régénère de dix points de vie à chaque tour : il faut le frapper fort et ensemble. S'il tombe sous le quart de ses points de vie et que le Dormeur s'est rendormi, il tente de fuir en brume vers les sommets. Laisse-le partir ou non, selon la table.

## Fin (5 minutes)

Musique `chant_des_moines` puis `victoire`.

À l'aube, toute la communauté monte sur le Rocher des Cloches, le vrai frère Bastien en tête, une couverture sur les épaules. Les quatre cloches sonnent le chant, dans l'ordre, et le jour se lève sur une vallée blanche et calme. Pio sonne la cloche de l'Ouest, celle qui endort, et il ne compte pas ses pas.

Récompenses : le conseil de Valcombe paie les cent cinquante pièces d'or promises à chacun (`argent`). Mère Aurore laisse l'**anneau de feuille morte** à qui l'a trouvé, et donne au groupe la **cape de protection** de la fondatrice (fiche « Cloak of Protection »), et deux **potions de soins** (fiche « Potion of Healing »). Si la gourde de fer est restée entière, Maître Fulbert la rachète deux cent cinquante pièces d'or « pour la science ». Inscris tout avec `butin`.

Accroche pour la suite : dans la gourde de fer, quand on la secoue, on entend un tout petit vent qui siffle un air. Ce n'est pas le Dormeur. C'est un autre vent, qu'on avait déjà enfermé là, ailleurs, il y a longtemps.

## Échelle de difficulté

Règle-toi sur le niveau le plus haut des fiches et sur le nombre de personnages présents.

- **Niveau 6** : au pont des moines, une seule vouivre, et un **griffon** (fiche « Griffon ») qui tourne sans approcher. Au final, l'oni n'a que 100 points de vie, et le Dormeur n'est aspiré qu'à la fin du quatrième round.
- **Niveau 7** : comme écrit.
- **Niveau 8** : au final, deux des gargouilles survivent sur les arches du Rocher des Cloches et attaquent ceux qui tirent les cordes (ou deux nouvelles, si toutes sont tombées). Le Dormeur a son Tourbillon rechargé au premier round.
- **Deux personnages** : une seule vouivre ; deux gargouilles ; au final, Dame Isaure vient d'office, et le battant est déjà dans la cloche du Nord (le vrai frère Bastien a tenu à l'y remettre lui-même).
- **Cinq personnages** : une gargouille de plus, et l'oni a toujours 10 points de vie de plus à chaque régénération (vingt au lieu de dix) tant que le Dormeur est éveillé.
- Si le combat tourne mal par malchance : la cloche du Nord sonne toute seule dans une rafale, un moine libéré tire une corde depuis la terrasse, ou Brindille saute à la gorge de l'oni et le fait trébucher.

## Minutage

Si à quarante minutes le groupe n'a pas encore atteint le monastère, une rafale déchire les nuages et montre le chemin : Pio connaît un raccourci qui évite le pont. Si à une heure et quart personne n'est descendu à la crypte, Dame Isaure vient trouver les personnages : « Il y a une brume qui descend chez la Mère. Je veux que vous voyiez. » Si à une heure et demie l'oni n'est pas démasqué, les gargouilles se lèvent, et il file vers le Pont du Ciel : le final commence.
