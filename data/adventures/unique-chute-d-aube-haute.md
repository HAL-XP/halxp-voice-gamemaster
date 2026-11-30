# La Chute d'Aube-Haute

Aventure originale en une soirée de deux heures et demie à trois heures, pour 3 à 5 personnages de niveau 10 à 12 ; consignes d'échelle en bas. Ton : une ville volante qui tombe, une course contre la montre sur plusieurs fronts à la fois, deux génies que les hommes ont enchaînés, et une décision que personne d'autre que les héros ne peut prendre. Créatures : SRD 5.2 uniquement, avec leur fiche du bestiaire entre parenthèses.

## L'essentiel pour le MJ

**Aube-Haute** est une ville de pierre blanche qui flotte à trois mille mètres au-dessus de la plaine de Méridor : six mille habitants, des jardins en terrasses, des tours, des quais où s'amarrent les nefs volantes et où l'on attelle les rocs. Juste en dessous, au bord de la plaine, il y a **Sablonne**, une grande ville de quarante mille âmes.

Il y a trois cents ans, l'archimage **Orsolde** a bâti Aube-Haute en enchaînant deux génies. La **djinn Ysmé** tient la ville en l'air de son souffle, dans la **Carène**, la grande salle creusée sous la ville ; quatre chaînes de cristal la retiennent, fixées en haut aux quatre **Clous du Ciel**, d'énormes pieux de bronze plantés aux quatre coins de la ville (Levant, Couchant, Nord, Midi). L'**éfrit Khaldrem** chauffait les fours, les bains et les lampes de la ville, enchaîné dans la **Fournaise**, à côté d'elle. Le pacte gravé par Orsolde dit « trois cents ans et un jour » : il finit demain à l'aube. Cette nuit, la ville fête ses trois cents ans, et la Régente compte renouveler le pacte au lever du soleil avec l'**Anneau du Pacte**, au doigt du dernier descendant d'Orsolde. Personne n'a jamais demandé son avis à Ysmé.

La vérité : il y a un mois, le jeune **Sévérin d'Orsolde**, ce dernier descendant, est descendu seul dans la Fournaise. Il trouvait le pacte injuste. Khaldrem lui a promis que, libre, il délivrerait aussi Ysmé « en douceur », sans que la ville tombe. Sévérin a dit les mots qui défont la chaîne. L'éfrit est parti, et la ville a eu froid pendant un mois ; on a dit que la Fournaise était « en panne ». Khaldrem est revenu cette nuit avec ses serviteurs du plan du Feu. Il ne veut pas libérer Ysmé : il veut se venger du sang d'Orsolde en faisant tomber la ville sur Sablonne, et mettre la djinn, sa vieille ennemie, épuisée par la chute, en bouteille dans sa **flasque de fer** (fiche « Iron Flask »). Pour cela, ses salamandres font fondre les Clous du Ciel un par un.

Ce que les héros ne savent pas encore : il n'y a pas de bonne solution toute faite. Renouveler le pacte sauve la ville et condamne Ysmé à trois siècles de plus. La libérer sans rien lui offrir, c'est laisser la ville tomber. Entre les deux, il y a une djinn à qui l'on peut parler.

## Personnages non joueurs

- **Dame Ombeline Vantaire**, Régente d'Aube-Haute, soixante ans, très grande, une couronne de tresses argentées. Voix de juge, phrases courtes. Tic : « L'Aube ne tombe pas. » Elle veut sauver sa ville, quoi qu'il en coûte, et elle coupera la parole à quiconque parle de « libérer » la djinn. Elle n'est pas méchante : elle a six mille vies sur les épaules. À son côté se tient son **gardien de bouclier** (fiche « Shield Guardian »), lié à l'amulette qu'elle porte.
- **Sévérin d'Orsolde**, dix-neuf ans, pâle, les doigts tachés d'encre, des brûlures fraîches sur les deux mains. Tic : il fait tourner sa chevalière. Il porte l'**Anneau du Pacte** au bout d'une chaîne, sous sa chemise. Il a honte, il a peur, et il croit toujours qu'Ysmé mérite d'être libre. Un **mage** (fiche « Mage ») qui se bat mal et parle bien.
- **Maître Ivoir**, l'archimage de la ville, très vieux, aveugle, des étoiles qui dérivent dans ses yeux blancs. Tic : il donne toujours l'altitude, « à trois mille mètres, mes amis... ». Il connaît les cercles de téléportation de la ville et les Clous par cœur. Un **archimage** (fiche « Archmage ») fatigué : il tient seul, de toute sa magie, la pente de la ville pour qu'elle ne chavire pas, et il ne peut rien faire d'autre.
- **Pernelle Grand-Aile**, la maîtresse des rocs, une naine carrée aux bras couverts de cicatrices de serres, une voix à couvrir une tempête. Tic : « Doucement, ma grande, doucement. » Elle veut sauver **Brise-Nuée**, son roc, que le harnais en feu rend fou.
- **Maître Anselme**, le chef du Chœur de l'Aube, et ses **douze enfants choristes**, qui devaient chanter au lever du soleil. Ils sont à bord de la nef **l'Hirondelle** quand tout commence. Des gens du peuple (fiche « Commoner »).
- **Ysmé**, la djinn, grande, bleue comme un ciel d'orage, des cheveux qui flottent dans un vent qu'on ne sent pas. Voix comme du vent dans un orgue, calme et amère. Tic : elle compte, « trois cents ans, quatre mois et onze jours ». Elle veut être libre, et qu'un Orsolde lui demande pardon en la regardant en face. Une **djinn** (fiche « Djinni »).
- **Khaldrem**, l'éfrit, rouge et bronze, une barbe de fumée, des bagues à tous les doigts, des manières de marchand. Tic : « Marché conclu ? » Il veut la vengeance et la flasque pleine. Il rit beaucoup, il ne ment presque jamais, il tourne les mots. Un **éfrit** (fiche « Efreeti »).

## Lieux (identifiants pour `lieu`)

`quais_d_aube_haute`, `hotel_de_la_prevote`, `clou_du_ciel`, `carene_d_aube_haute`

Le `hotel_de_la_prevote` est ici le cabinet de la Régente, au palais d'Aube-Haute ; la maquette, c'est celle de la ville, et le gardien de bouclier est le sien. Au début de la scène 2, écris `[CARTE] {"objets": [{"nom": "registre des feux", "retire": true}, {"nom": "porte du réduit", "etat": "ouverte"}, {"nom": "lit de camp", "retire": true}]}` : il n'y a personne d'enfermé ici.

Le `clou_du_ciel` sert pour les trois Clous de la scène 3 : ils ont été bâtis sur le même plan. Seuls changent les gens et ce qui brûle.

## L'altitude (le compte à rebours)

Tiens le compte toi-même et dis-le souvent, par la voix de Maître Ivoir ou par ce que voient les personnages (les nuages qui passent au-dessus, les toits de Sablonne qui grandissent).

- Au début de l'aventure : **3 000 mètres**.
- Chaque Clou qui fond : la ville tombe de **500 mètres** d'un coup (`tonnerre`, la ville penche, tout ce qui n'est pas attaché glisse), et la pente augmente.
- Pendant le final, la ville descend de **100 mètres par round et par Clou perdu**.
- À **500 mètres**, on voit les gens de Sablonne courir dans les rues. À **0**, c'est l'écrasement. Ne laisse pas la ville s'écraser sur Sablonne par malchance : voir la fin.

## Scène 1 — Le Quai des Nefs (30 minutes, combat et sauvetage)

Lieu `quais_d_aube_haute`, ambiance `ville_fete` puis `vent_altitude`, musique `fete_ville` puis `combat`.

Ouverture : les personnages sont invités d'honneur de la fête des trois cents ans (des héros de leur renommée, la Régente tient à les avoir). Il est une heure du matin. Sur l'esplanade du Quai des Nefs, des lampions, des beignets, des feux d'artifice ; au bout de la grande jetée, la nef **l'Hirondelle** attend le Chœur de l'Aube, déjà à bord, pour le grand vol de l'aube autour de la ville. À droite de la jetée, sur son perchoir de pierre, **Brise-Nuée**, le roc de Pernelle, attelé pour tirer la nef.

Puis, à l'est, le **Clou du Levant** s'embrase comme une torche (`tonnerre`). Un grand craquement passe sous les pieds. La ville tombe de cinq cents mètres d'un coup : estomac dans la gorge, lampions qui s'envolent, cris. Elle penche vers le sud, et ne se redresse qu'à moitié. **Altitude : 2 500 mètres.**

Dans le même souffle, trois choses arrivent à la fois :
- **Le roc.** Le harnais de Brise-Nuée, une chaîne enduite de poix, a pris feu. Le roc, fou de douleur, frappe tout ce qui bouge (fiche « Roc »). Pernelle crie qu'on ne le tue pas. Le calmer : d'abord couper ou éteindre la **chaîne du roc** (une action à côté de lui, Athlétisme difficulté 16, ou un sort de froid ou d'eau ; `[CARTE] {"objets": [{"nom": "chaîne du roc", "etat": "coupée"}]}`), puis une action et un test de Dressage difficulté 18 (avantage si Pernelle est à côté). Un roc calmé quitte le combat. Il obéit alors à Pernelle, et il peut rattraper la nef si elle tombe.
- **Les salamandres.** Deux **salamandres** (fiche « Salamander ») sortent de sous la jetée en grimpant, des lances de feu à la main. Elles sont là pour brûler les trois amarres de l'Hirondelle. Chacune passe son action à mettre le feu à une amarre si personne ne l'en empêche. `[CARTE] {"objets": [{"nom": "amarre de proue", "etat": "coupée"}]}` (et de même pour l'**amarre du milieu** et l'**amarre de poupe**).
- **La nef.** Dès que la troisième amarre lâche, l'Hirondelle glisse et tombe, avec les enfants dedans. Une amarre se renoue d'une action (Athlétisme difficulté 15). Les enfants passent par la **passerelle de l'Hirondelle** ; un personnage en fait passer deux par action, ou tous d'un coup avec une bonne idée (un sort, Pernelle qui crie, une échelle de corde). Maître Anselme compte ses enfants à voix haute.

Vise un combat Modéré : le roc et les deux salamandres. Dès que le roc est calmé, il devient Faible.

- **La boule de lest** (objet « boule de lest », genre rocher roulant, que tu déclenches toi-même). Au troisième round, la ville penche encore d'un coup : la grosse boule de bronze qui sert de lest à la grue de l'esplanade arrache ses cales et dévale la jetée, droit vers le bout. Déclenche-la avec `"etat": "déclenché"`.
- **Si la nef tombe** : elle ne tombe pas comme une pierre, ses ailes de toile la font tourner en vrille. Pendant trois rounds, on peut encore la sauver : Brise-Nuée calmé la saisit dans ses serres et la ramène ; un sort de Feuille morte sauve cinq enfants ; Télékinésie ne tient pas vingt tonnes, mais tire un enfant par action. Qui saute après elle tombe : envoie `{"nom": X, "chute": ...}` seulement s'il touche quelque chose. Personne ne doit mourir ici par malchance : au pire, la nef s'accroche à une gouttière de la Carène, trois cents mètres plus bas, et devient un sauvetage pour plus tard.
- **Qui tombe du quai** tombe dans le ciel : il a trois kilomètres devant lui, et l'on tombe de cent cinquante mètres par round, soit une quinzaine de rounds avant le sol. Un personnage qui vole remonte ; sinon, Brise-Nuée, une nef ou un sort le rattrape. Si rien ne le rattrape avant le sol, c'est une chute de vingt dés six : ne l'impose que si la table l'a vraiment cherché.

À la fin, Pernelle remercie à sa façon (« Elle vous doit la vie. Moi aussi, mais elle d'abord. ») et prête Brise-Nuée, qui vole à cent vingt pieds et porte trois personnes. Un garde du palais arrive en courant : la Régente veut les héros, tout de suite.

## Scène 2 — Le cabinet de la Régente (20 minutes, conseil et révélations)

Lieu `hotel_de_la_prevote`, ambiance `chancellerie`, musique `mystere`.

Le cabinet de la Régente, au palais : un parquet sombre qui penche, la maquette de la ville sur sa table ronde, des chandelles qui coulent de travers. Dame Ombeline est debout, Maître Ivoir assis, les mains levées, de la sueur au front : c'est lui qui tient la pente. Sévérin est dans un coin, les mains bandées.

Ce que la Régente dit tout de suite : Orsolde, la djinn, l'éfrit, les quatre Clous, le pacte qui finit à l'aube. « Un génie s'est échappé il y a un mois. Je l'ai caché pour ne pas affoler la ville. J'ai eu tort. » Maître Ivoir a vu, par Scrutation, trois groupes de salamandres aux trois autres Clous. « Encore trois Clous, et l'Aube tombe sur Sablonne. » Elle veut que les héros sauvent les Clous, puis qu'ils protègent la Carène jusqu'à l'aube, où Sévérin passera l'Anneau du Pacte et dira les mots.

Laisse parler les personnages. Ce que chacun sait :
- **Maître Ivoir** : chaque Clou a un verrou à trois leviers, le **Soleil**, la **Lune** et l'**Étoile**, qui referme sa mâchoire sur la chaîne. L'ordre est écrit en vers sur le socle de chaque Clou ; il le récite si on le lui demande : « Le Soleil se couche, la Lune se lève, l'Étoile se couche. » (Le Soleil baissé, la Lune levée, l'Étoile baissée.) Il connaît les cercles de téléportation gravés au pied de chaque Clou : il peut y envoyer un groupe, une seule fois, s'il lâche la pente une minute (la ville penche d'un coup, tout glisse). « Je suis vieux. Choisissez bien. »
- **Sévérin** : il avoue tout si on le presse (Perspicacité difficulté 15 pour voir qu'il cache quelque chose ; Intimidation ou Persuasion difficulté 14 pour qu'il parle ; Zone de vérité suffit). Ses brûlures viennent de la chaîne de l'éfrit. Il sait que Khaldrem a une flasque de fer, et qu'il a dit : « Quand la dernière chaîne tiendra encore, et pas une de plus, elle ne pourra plus me dire non. » Il croit encore qu'Ysmé souffre, et il a raison.
- **Dame Ombeline** : si l'on parle de libérer la djinn, elle répond « L'Aube ne tombe pas » et donne les chiffres : six mille personnes ici, quarante mille dessous. Persuasion difficulté 18 pour qu'elle accepte d'écouter Ysmé avant de décider (avantage si l'on a sauvé les enfants de l'Hirondelle). Elle ne cède pas sur l'Anneau : Sévérin le garde.
- **La maquette** : on y voit les quatre Clous, la Carène dessous, et un petit escalier qui descend du palais à la Carène, « l'escalier de la Régente ».

Le gardien de bouclier ne bouge pas, sauf si l'on menace la Régente ou si l'on essaie d'arracher l'Anneau à Sévérin : alors il s'interpose (retire la statue et pose son pion).

## Scène 3 — Les trois Clous (50 minutes, trois fronts à la fois)

Lieu `clou_du_ciel`, ambiance `vent_altitude`, musique `urgence`.

Les trois Clous qui restent sont à plus d'un kilomètre l'un de l'autre. On ne peut pas être partout : c'est le cœur de la scène. Laisse les joueurs choisir : se séparer, aller vite de l'un à l'autre, ou en sacrifier un. Ce qu'ils ont pour aller vite : le cercle de Maître Ivoir (une fois), Brise-Nuée (un Clou à l'autre en deux rounds), leurs propres sorts (Vol : un Clou à l'autre en cinq rounds ; Porte dimensionnelle ne va pas assez loin ; Cercle de téléportation demande une minute, avec les cercles de la ville ; Téléportation, s'ils l'ont, est parfaite).

**Comment jouer trois fronts sur une seule carte.** Joue un front trois rounds, puis coupe : « Pendant ce temps, au Clou du Nord... », remets la carte en place pour l'autre Clou et joue trois rounds là-bas. Pour remettre la carte d'un Clou encore debout : `[CARTE] {"objets": [{"nom": "levier du Soleil", "etat": "levé"}, {"nom": "levier de la Lune", "etat": "levé"}, {"nom": "levier de l'Étoile", "etat": "levé"}, {"nom": "dalle du contrepoids", "etat": "armé"}, {"nom": "marche du Gardien", "etat": "armé"}, {"nom": "feu des jardins", "etat": "éteint"}, {"nom": "feu de la tonnelle", "etat": "éteint"}]}` (puis allume les feux si c'est le Couchant). Les pièges qu'on a trouvés sur un Clou, on sait où ils sont sur les autres : ils sont bâtis pareil. Chaque Clou a son compte de rounds avant de fondre ; tiens-les tous. Si toute la table est au même endroit, les autres Clous fondent tout seuls à leur heure.

**Sur chaque Clou.** Une terrasse ronde au bord de la ville, le Clou de bronze haut comme une tour au milieu de son estrade, sa chaîne de cristal qui plonge dans le **puits de la chaîne** jusqu'à la Carène, et trois leviers autour de l'estrade. Pour sauver un Clou : chasser ses ennemis, puis refermer sa mâchoire avec les trois leviers (objets « levier du Soleil », « levier de la Lune », « levier de l'Étoile » ; la « mâchoire de la chaîne » suit d'elle-même la bonne combinaison). Mâchoire fermée, le Clou ne peut plus fondre : la chaîne tient. Une mauvaise combinaison ne fait rien de mal, sinon perdre du temps. Si les personnages n'ont pas l'ordre : le socle porte le vers gravé, Investigation difficulté 15 sous la suie, ou Arcanes difficulté 18 pour le comprendre au bruit du mécanisme.

Les gardiens d'Orsolde protègent encore chaque Clou contre les voleurs, et ni Khaldrem ni ses salamandres ne les déclenchent (le feu ne leur fait rien) :
- **La dalle du contrepoids** (objet « dalle du contrepoids », genre rocher roulant). Sur la terrasse, au sud-ouest de l'estrade, une dalle libère le grand contrepoids de bronze du Clou, qui dévale la terrasse d'ouest en est, le long de la balustrade. Indices : une rainure usée dans les dalles, droite comme un rail ; la dalle elle-même, plus propre que les autres ; et sur le socle, « Qui vient voler le Clou repartira sans jambes. » Quand un Clou fond, tu peux aussi le déclencher toi-même (`"etat": "déclenché"`).
- **La marche du Gardien** (objet « marche du Gardien », genre statue de feu ; sa source est la statue du génie de bronze, dans le jardin du nord-est). Une dalle devant ce jardin fait souffler à la statue un cône de feu sur qui y pose le pied. Indices : la dalle est noircie, la statue a la bouche ouverte, et les dalles devant elle sont fondues en éventail. Les salamandres s'y promènent sans rien sentir : c'est un bon indice aussi.

Les trois fronts (en rounds à partir du moment où la scène commence) :

- **Le Clou du Couchant, dans les Jardins Suspendus. Il fond au round 6.** Les grands arbres de la terrasse brûlent : `[CARTE] {"objets": [{"nom": "feu des jardins", "etat": "allumé"}, {"nom": "feu de la tonnelle", "etat": "allumé"}]}` (sur les deux autres Clous, ils restent éteints). Deux **salamandres** (fiche « Salamander ») et un **élémentaire de feu** (fiche « Fire Elemental ») chauffent le bronze à blanc ; l'élémentaire met le feu aux arbres pour couper le chemin. Une famille de jardiniers est coincée derrière les flammes, dans le jardin du nord-est : on peut les sauver ou passer. Vise un combat Modéré pour deux personnages.
- **Le Clou du Nord, sur la terrasse de l'Observatoire. Il fond au round 9.** Personne ne se bat ici au début : Khaldrem y a mis un **traqueur invisible** (fiche « Invisible Stalker ») qui protège une seule salamandre, et c'est assez. Le traqueur attaque d'abord qui touche un levier. Si Sévérin est venu avec les héros, Khaldrem apparaît un instant dans une colonne de fumée au-dessus du Clou, juste pour lui parler : « Tu voulais la libérer, petit. Je tiens parole : elle sera libre de tomber. Marché conclu ? » et il disparaît (Forme gazeuse, Invisibilité). Vise un combat Faible pour deux personnages.
- **Le Clou du Midi, au-dessus des Bas-Quartiers. Il fond au round 5.** Le plus urgent et le plus cruel : la terrasse est pleine de gens des Bas-Quartiers venus là parce que c'est « le plus solide ». Trois **salamandres** (fiche « Salamander ») chauffent le Clou au milieu de la foule. Ici, les sorts de zone brûlent aussi les gens. La foule bloque les chemins (terrain difficile) tant que personne ne la fait partir (Persuasion ou Intimidation difficulté 15, une action, une fois par round ; trois réussites et la terrasse est vide). Vise un combat Modéré pour deux personnages.

Quand un Clou fond : son bronze coule comme du miel, la chaîne claque dans le puits avec un bruit de cloche brisée (`verre_brise`), et la ville tombe de cinq cents mètres. Tous ceux qui sont sur une terrasse font un jet de sauvegarde de Dextérité difficulté 16 ou tombent À terre et glissent de deux cases vers le bord.

**Ce que la magie ne règle pas.** Un Mur de force ne tient pas une ville ; il protège la foule du Midi ou il enferme une salamandre. Feuille morte, Vol, les nefs, les rocs sauvent des gens, pas des Clous. Un Cercle de téléportation peut faire partir des centaines de gens, une minute après l'autre : c'est une excellente idée, et il faut quelqu'un pour le tenir pendant que les autres se battent. Bannissement sur une salamandre ou sur l'élémentaire marche très bien.

À la fin de la scène, compte les Clous perdus (le Levant compte) et dis l'altitude. Puis le dernier bruit : sous la ville, dans la Carène, un long cri de vent. Ysmé sent ses chaînes lâcher. Et Khaldrem est déjà en bas.

## Scène 4 — La Carène (40 minutes, final)

Lieu `carene_d_aube_haute`, ambiance `carene`, musique `boss`.

On descend à la Carène par l'escalier de la Régente, ou par un puits de chaîne (une chute de quarante mètres le long du cristal pour qui ne vole pas ; envoie `{"nom": X, "chute": 40}` si quelqu'un lâche). La Carène : une immense salle voûtée taillée dans le roc sous la ville, comme une cathédrale à l'envers. Son sol est percé de grands trous ronds, les **œils de la carène**, par où l'on voit la plaine et les lumières de Sablonne, très loin en bas, et le vent monte par là en hurlant. Au milieu, dans un cercle de runes, Ysmé, prise dans une colonne d'orage, tenue par ce qui lui reste de chaînes (objets « chaîne du Levant », « chaîne du Couchant », « chaîne du Nord », « chaîne du Midi » : mets « coupée » celles des Clous perdus). À l'ouest, la Fournaise, un four de laiton grand comme une maison, froid et fendu.

Khaldrem est là, dans sa vraie forme, la flasque de fer à la main, avec ses serviteurs. Il salue. « Vous êtes venus voir le marché ? »

- Ennemis : **Khaldrem** (fiche « Efreeti ») et trois **salamandres** (fiche « Salamander »), plus celles qui ont survécu aux Clous. C'est entre Modéré et Élevé ; Ysmé et le vide font le reste. Chaque Clou sauvé le rend plus facile (voir plus bas).
- **La grille de l'escalier.** Khaldrem la referme derrière les premiers arrivés pour séparer le groupe : `[CARTE] {"objets": [{"nom": "levier de la grille", "etat": "levé", "qui": "Khaldrem"}]}`. Le levier est à l'intérieur ; de l'escalier, on la soulève avec Athlétisme difficulté 20 ou on la fait sauter.
- **La flasque.** Khaldrem veut mettre Ysmé en bouteille. Tant qu'au moins une chaîne la tient, elle ne peut pas lui résister : si, à la fin d'un round, Khaldrem a la flasque en main à moins de dix-huit mètres d'Ysmé et que deux chaînes au plus la tiennent encore, il l'enferme. S'il en reste trois ou quatre, il doit d'abord en briser une lui-même, d'une action, au pied de la chaîne. Pour l'empêcher : lui faire lâcher la flasque (le pousser, l'agripper, ou trente dégâts d'un coup), la lui prendre, ou l'enfermer, lui. **Les personnages peuvent se servir de la flasque** : contre Khaldrem, jet de sauvegarde de Sagesse difficulté 17, avec avantage (Résistance à la magie). C'est la seule façon de s'en débarrasser pour de bon : tué, il se reforme dans trois jours sur le plan du Feu. Bannissement le renvoie aussi chez lui.
- **Ysmé**, prise dans ses chaînes, n'est d'aucun côté. À l'initiative 20, elle lance un Éclair d'orage sur la créature la plus proche du cercle, qui qu'elle soit. Si quelqu'un lui parle au lieu de la frapper (« Comment t'appelles-tu ? », « Qu'est-ce que tu veux ? »), elle répond, et elle tire sur Khaldrem plutôt que sur lui au round suivant.
- **Les œils de la carène** sont le vide. Qui y est poussé tombe dans le ciel (voir la scène 1). Khaldrem adore y jeter les gens : il a une Force de géant.
- **Le cabinet d'Orsolde.** Derrière une porte secrète du mur est (objet « porte du cabinet d'Orsolde » : Perception difficulté 18 à trois mètres, ou Ysmé la montre du menton), un petit cabinet où le pacte est gravé en entier sur un lutrin de pierre. La dernière ligne, que la Régente n'a jamais lue : « Si un jour le génie consent, qu'on lui demande ; ce qu'il donne de plein gré tient mieux que ce qu'on prend. » `[CARTE] {"objets": [{"nom": "lutrin du pacte", "etat": "ouvert"}]}`.
- La ville descend pendant le combat (cent mètres par round et par Clou perdu) : dis-le au début de chaque round.

**Chaque Clou sauvé compte.** Pour chaque Clou sauvé, Ysmé, mieux tenue, est moins folle : elle ne tire qu'un round sur deux. Pour chaque Clou perdu, Khaldrem est plus près de son but. Si les trois Clous ont été sauvés, Khaldrem doit briser deux chaînes lui-même : c'est très long, et les héros ont le temps.

## La décision (pendant ou après le combat)

Quand Khaldrem est enfermé, chassé ou en fuite, il reste Ysmé, ses dernières chaînes, l'Anneau du Pacte, et la ville qui descend. La Régente arrive par l'escalier, avec Sévérin. C'est aux personnages de décider. Ne les pousse vers aucun choix : donne la parole à chacun, et laisse Ysmé parler. Elle dit ce qu'elle veut, sans détour.

- **Renouveler le pacte.** Sévérin passe l'Anneau et dit les mots. Les chaînes se reforment, la ville remonte, la fête reprendra demain. Ysmé ne dit qu'une chose : « Vous aussi, vous aurez des enfants. Ils me devront tout. » Trois cents ans de plus.
- **La libérer.** Briser l'Anneau (trente dégâts d'un coup, ou Sévérin y renonce à voix haute), ou casser les dernières chaînes. Libre, Ysmé fait ce que lui dicte sa confiance. Compte ce qui suit :
  - quelqu'un l'a protégée de la flasque ;
  - un Orsolde (Sévérin ou la Régente, qui est sa cousine) lui a demandé pardon en face, sincèrement ;
  - on lui a parlé comme à une personne, on a lu la dernière ligne du pacte, ou on lui a offert quelque chose qu'elle veut vraiment.
  - **Deux sur trois** : elle pose la ville, très doucement, sur la plaine vide à l'ouest de Sablonne. Aube-Haute ne vole plus, mais personne n'est mort. C'est l'atterrissage le plus doux de l'histoire.
  - **Trois sur trois** : elle propose un marché libre. Elle tiendra la ville en l'air un an et un jour, et encore l'année suivante si on le lui demande poliment, chaque année, à la fête ; en échange, les Jardins Suspendus du Couchant seront à elle, et personne n'y entrera sans y être invité. Et à celui qui l'a libérée, elle accorde un souhait (elle connaît Souhait, elle le lance pour lui, avec les règles du sort).
  - **Une sur trois ou aucune** : elle s'envole, libre, sans un regard. La ville tombe. Elle ne s'écrase pas sur Sablonne : au dernier moment, Ysmé la pousse d'un souffle vers la plaine vide, parce qu'elle n'en veut pas aux gens d'en bas. Il reste la descente : il faut faire partir la ville en quelques minutes (les cercles de Maître Ivoir, les nefs, les rocs, les sorts des héros) et la ville se brise sur la plaine. Fais-en une course, pas un massacre.
- **Une autre idée des joueurs.** Entrave planaire ne tient la djinn qu'un jour : cela laisse le temps de poser la ville, ou de négocier. Un Souhait, si quelqu'un l'a d'une autre source, peut poser la ville en douceur. Récompense ce qui est généreux et bien trouvé.

Si Ombeline a été convaincue d'écouter Ysmé (scène 2), elle se tait et laisse faire. Sinon, elle ordonne à Sévérin de passer l'Anneau, et il se tourne vers les héros : à eux de trancher.

## Fin (10 minutes)

Musique `victoire`, ou `triste` puis `victoire` selon le choix.

À l'aube, le Chœur de l'Aube chante quand même. Sur la jetée penchée, en haut d'une ville qui vole encore, ou au milieu d'une plaine de blé où une ville vient de se poser, les douze enfants chantent, et Maître Anselme pleure en battant la mesure. Pernelle fait faire à Brise-Nuée un grand tour au-dessus de tout le monde.

Récompenses : la Régente paie cinq mille pièces d'or à chacun (`argent`), quel que soit le choix. Maître Ivoir donne à celui qui a le plus couru une **paire d'ailes de vol** (fiche « Wings of Flying »). La **flasque de fer** (fiche « Iron Flask ») revient aux héros, avec ou sans Khaldrem dedans ; s'il y est, il propose un marché toutes les nuits. Si Ysmé est partie libre et contente, elle laisse un **anneau de convocation de djinn** (fiche « Ring of Djinni Summoning ») : c'est elle qui viendra. Deux **potions de soins supérieurs** (fiche « Potion of Healing », la version supérieure : 8d4 + 8) du palais. Inscris tout avec `butin`.

Accroche pour la suite : il y a d'autres villes volantes, et Orsolde n'a pas bâti que celle-là. Dans le cabinet, sous le lutrin, une carte montre quatre autres villes, et quatre autres génies. Sur l'une d'elles, quelqu'un a écrit, d'une autre main : « Celle-ci, je l'ai déjà libérée. K. »

## Échelle de difficulté

Règle-toi sur le niveau le plus haut des fiches et sur le nombre de personnages présents. Repères pour quatre personnages de niveau 11 : combat Faible 7 600 PX, Modéré 11 600, Élevé 16 400. Le roc vaut 7 200, une salamandre 1 800, l'élémentaire de feu 1 800, le traqueur invisible 2 300, Khaldrem 7 200.

- **Niveau 10** : au Quai, une seule salamandre. Au final, Khaldrem n'a que deux salamandres avec lui, et il lui faut une chaîne de moins pour enfermer Ysmé (il doit en briser une de plus).
- **Niveau 11** : comme écrit.
- **Niveau 12** : au Quai, un **élémentaire de feu** de plus, qui met le feu à l'esplanade. Au Midi, une quatrième salamandre. Au final, Khaldrem a aussi un élémentaire de feu, et il lance Mur de feu dès le premier round pour couper la salle en deux.
- **Trois personnages** : une seule salamandre au Quai, une de moins à chaque Clou, et Maître Ivoir peut ouvrir son cercle deux fois. Au final, Pernelle et Brise-Nuée descendent par un œil de la carène et se battent avec eux.
- **Cinq personnages** : une salamandre de plus au Quai et au final ; le Clou du Nord a deux traqueurs invisibles.
- **Si tout tourne mal** par malchance : le gardien de bouclier de la Régente descend se battre ; Sévérin se jette sur Khaldrem et lui fait lâcher la flasque ; ou Ysmé, d'un coup de vent, rejette sur le sol de la Carène celui qui allait tomber.

## Quand un sort fait sauter une scène

Ces personnages ont de vrais pouvoirs : ne les annule pas, rends-leur un autre problème. Ce qui revient souvent :
- **Scrutation, Communion, Contact avec un autre plan, Mythes et légendes** : réponds franchement, sur Khaldrem, la flasque, le pacte. Savoir ne fait pas remonter la ville : le temps passe quand même pendant le rituel (dix minutes, c'est un Clou).
- **Téléportation, Cercle de téléportation, Marche sur le vent** : ils vont vite, tant mieux, c'est fait pour ça ; ils ne vont pas partout à la fois. Six mille personnes ne passent pas par un cercle en une nuit, mais quelques centaines, oui : c'est un vrai choix.
- **Bannissement, Entrave planaire** sur un génie : ça marche, avec un jet de sauvegarde (Résistance à la magie : avantage). Banni pour une minute pleine, Khaldrem rentre sur le plan du Feu : bravo, il reste la djinn et la ville.
- **Mur de force, Télékinésie, Inversion de la gravité** : ils sauvent des gens, une nef, un groupe ; aucun ne tient une ville. Dis-le avec des chiffres (« la ville pèse plus qu'une montagne »).
- **Rappel à la vie, Résurrection** : si un enfant ou un personnage meurt quand même, laisse-les faire ; le pacte ne dit rien contre.
- **Contresort, Dissipation de la magie** sur les chaînes : elles sont plus anciennes que tout cela (sort de niveau 9). Dissiper une chaîne demande un test de caractéristique difficulté 19, et c'est libérer Ysmé un peu plus : à la table de voir si elle le veut.

## Minutage

Si à quarante minutes la scène 1 n'est pas finie, Brise-Nuée se calme tout seul en voyant Pernelle pleurer, et emporte les dernières salamandres dans le vide. Si à une heure et demie les Clous ne sont pas réglés, le Clou du Nord fond tout seul et Maître Ivoir envoie tout le monde à la Carène par son cercle. Si à deux heures et demie le combat n'est pas fini, la ville est à 500 mètres : Khaldrem, pressé, tente le tout pour le tout, et Ysmé, d'elle-même, se met à parler aux héros.
