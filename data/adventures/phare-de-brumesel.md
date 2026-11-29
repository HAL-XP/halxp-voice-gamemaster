# Le Phare de Brumesel

Aventure originale en une séance d'environ une heure, pour 3 à 5 personnages. Écrite pour le niveau 1 à 3 ; consignes d'échelle en bas. Créatures : SRD 5.2 uniquement, profils complets donnés dans la section « Profils des créatures ».

## L'essentiel pour le MJ

Brumesel est un village de pêcheurs au pied d'une falaise. Depuis trois nuits, le phare est éteint et une brume épaisse ne se lève plus. Deux barques se sont brisées sur les récifs. Personne n'ose monter : on entend une cloche sonner seule là-haut.

La vérité : le gardien, **Gwenaël**, est mort il y a trois nuits. Il a surpris des naufrageurs menés par **Ysolde**, la patronne de la taverne, qui éteignaient le feu du phare pour faire s'échouer un navire marchand, le Héron Gris, attendu cette nuit. Ysolde l'a poussé du haut de la galerie. Son corps est tombé dans la grotte sous le phare. Son serment de garder la lumière le retient : il est devenu un spectre, et c'est sa colère qui épaissit la brume et réveille les noyés de la crique. Il ne trouvera le repos que si le feu est rallumé et si son meurtre est connu.

Ce soir, à la marée haute, le Héron Gris arrive. Si le phare reste éteint, il se brisera sur les récifs.

## Personnages non joueurs

- **Maëlle**, la jeune maire. Directe, épuisée, parle vite. Tic : un « Écoutez. » quand elle s'impatiente, rarement. Elle engage les personnages : trente pièces d'or chacun pour rallumer le phare avant la marée. Elle ignore tout du complot.
- **Corentin**, quatorze ans, apprenti du gardien. Nerveux, bégaie quand il ment. Il a vu des lanternes dans la crique la nuit du drame et a fui. Il a la clé de la porte du phare. Il a peur d'Ysolde.
- **Ysolde**, patronne de la taverne du Fanal. Chaleureuse, voix basse, appelle tout le monde « mon cœur ». Elle veut que personne ne monte avant demain. Elle ment bien. Si elle est démasquée, elle fuit vers la grotte où attendent ses hommes.
- **Gwenaël**, le gardien mort. Voix lente, lointaine, phrases courtes. Il répète « La lumière. Il faut la lumière. » Il ne sait pas tout de suite qu'il est mort.
- **Le Gardien** : nom à utiliser pour sa forme de spectre en colère, quand il n'est pas encore reconnu.

## Lieux (identifiants pour `lieu`)

`village`, `taverne`, `sentier`, `phare_bas`, `phare_haut`, `grotte`

## Scène 1 — Le village sous la brume (8 minutes)

Lieu `village`, ambiance `village_nuit`, musique `mystere`.

Ouverture : les personnages arrivent au crépuscule. Brume froide, odeur de varech, la cloche de brume sonne seule au loin (`cloche`). Maëlle les attend sur le quai avec une lanterne. Elle expose le problème, l'urgence du Héron Gris, et sa proposition.

Indices disponibles : les deux barques échouées portent des marques d'amarres coupées net (Investigation, difficulté 12). Les villageois disent que le gardien « ne répondait plus » et que Corentin, son apprenti, se cache à la taverne.

## Scène 2 — La taverne du Fanal (10 minutes)

Lieu `taverne`, ambiance `taverne`, musique `mystere`.

Ysolde sert, souriante, et décourage l'ascension : « Demain, mon cœur, avec le jour. » Corentin est dans un coin, la clé du phare autour du cou.

- Faire parler Corentin : Persuasion ou Intimidation, difficulté 12. Désavantage si Ysolde est à portée de voix. Il avoue les lanternes dans la crique et donne la clé.
- Percer Ysolde : Perspicacité, difficulté 15. On remarque du sel et de la suie fraîche sur ses manches, et qu'elle sait que le gardien est mort avant qu'on le lui dise.
- Si les personnages l'accusent ici sans preuve, elle rit, les villageois la défendent. Elle enverra deux hommes les suivre sur le sentier.

## Scène 3 — Le sentier de la falaise (10 minutes, premier combat)

Lieu `sentier`, ambiance `mer_tempete`, musique `tension` puis `combat`.

Montée dans la brume, vent, ressac en contrebas. À mi-chemin, des noyés sortent de la crique, attirés par la colère du gardien : **zombies** en vêtements de marins, de l'eau coulant de leur bouche (`cri_monstre`).

- Nombre : un zombie par personnage, moins un. Voir l'échelle.
- Terrain : sentier large de trois mètres, falaise d'un côté. Une créature poussée ou qui rate de cinq ou plus un jet pour rester debout près du bord tombe de six mètres sur les galets : deux dés six de dégâts contondants, et elle est À terre.
- Si Ysolde a envoyé ses hommes : deux **bandits** arrivent par derrière au deuxième round, et prennent la fuite si un seul tombe.

Sur un zombie : une plaque de cuivre du Héron Blanc, un navire perdu ici il y a deux ans. Les naufrages ne datent pas d'hier.

## Scène 4 — Le phare (12 minutes)

Lieu `phare_bas` puis `phare_haut`, ambiance `phare_interieur`, musique `mystere`.

La porte s'ouvre avec la clé (`porte_grince`) ou se force (Force, difficulté 15). Rez-de-chaussée : la chambre du gardien, saccagée. Son journal, dernière page : « Encore des lanternes dans la crique. Ce soir je descends voir. Si c'est elle, je le dirai à Maëlle. »

L'escalier (`pas_escalier`). En haut, la lanterne : la grande lampe est intacte, mais le réservoir d'huile a été vidé et le mécanisme de la lentille est bloqué par une barre de fer.

- Débloquer le mécanisme : Force difficulté 13, ou outils de voleur difficulté 12.
- Trouver de l'huile : il en reste des tonneaux dans la grotte, par la trappe du rez-de-chaussée.
- Sur la galerie : la rambarde est brisée vers l'extérieur, un lambeau de châle de laine verte y est accroché. Ysolde porte un châle vert.

Le spectre de Gwenaël apparaît ici (`tonnerre`), d'abord hostile et confus. Il ne combat pas si on lui parle : Persuasion difficulté 13, ou avantage automatique si on lui montre son journal ou qu'on promet de rallumer le feu. Calmé, il dit : « Elle m'a poussé. En bas. Ils sont en bas. » S'il n'est pas calmé, il attaque une fois puis disparaît dans le sol vers la grotte, et il sera présent au final comme troisième camp hostile à tous.

## Scène 5 — La grotte des naufrageurs (15 minutes, final)

Lieu `grotte`, ambiance `grotte_marine`, musique `tension` puis `boss`.

Par la trappe, un escalier taillé dans la roche descend à une grotte marine : barque amarrée, caisses pillées, tonneaux d'huile, et le corps du gardien sur les galets. Ysolde y est avec ses hommes, lanternes prêtes pour guider le Héron Gris sur les récifs. La marée monte.

- Ennemis : Ysolde est une **capitaine bandit**. Avec elle, un **bandit** par personnage, moins un. Voir l'échelle.
- Elle propose d'abord un marché : une part du butin contre leur silence. Si on refuse, combat.
- La marée : à la fin du troisième round, l'eau couvre le sol, terrain difficile pour tous. À la fin du sixième round, la sortie par la mer est noyée.
- Si Gwenaël a été calmé : au deuxième round il apparaît derrière Ysolde. Ses hommes doivent réussir un jet de Sagesse difficulté 12 ou sont Effrayés pendant une minute. Il n'attaque qu'elle.
- Ysolde fuit en barque si elle tombe sous la moitié de ses points de vie. Elle peut être capturée.

Rallumer le phare : il faut monter un tonneau d'huile (une action pour le prendre, Force difficulté 10 pour courir avec) et allumer la lampe (`feu`). Si personne ne le fait avant la fin du huitième round de la scène, on entend le Héron Gris racler les récifs : le navire est perdu, mais l'équipage peut encore être secouru.

## Fin (5 minutes)

Musique `triste` puis `victoire`.

Si le feu brûle : le faisceau perce la brume, qui se lève. Le Héron Gris passe au large. Gwenaël regarde la lumière, dit « C'est bien. Elle tourne. », et s'efface.

Récompenses : trente pièces d'or chacun de Maëlle. Si Ysolde est livrée vivante, Maëlle ajoute la lanterne du gardien : une lanterne à capote qui, allumée, donne l'avantage aux jets de sauvegarde contre l'état Effrayé à qui la porte. Corentin devient le nouveau gardien.

Accroche pour une campagne : dans les caisses d'Ysolde, des lettres signées d'un sceau à trois vagues commandent d'autres naufrages le long de la côte.

## Échelle de difficulté

- **Niveau 1** : comme écrit. Si le groupe compte trois personnages ou moins, retire un zombie et un bandit.
- **Niveau 2 ou 3** : ajoute un zombie sur le sentier ; dans la grotte, ajoute un bandit, et l'un des hommes d'Ysolde est un **malfrat** (profil « Tough » du SRD 5.2).
- **Niveau 4 ou plus** : remplace les zombies par des **goules** en même nombre ; Ysolde est accompagnée de deux malfrats en plus des bandits, et le spectre non calmé reste et combat.
- Si un combat tourne mal par malchance : adoucis tes dés derrière l'écran, fais fuir des ennemis démoralisés, ou fais intervenir la marée.

## Minutage

Si à quarante minutes le groupe n'est pas entré dans le phare, Corentin vient les chercher en courant : « La cloche s'est arrêtée. Le navire. On voit ses feux. »
