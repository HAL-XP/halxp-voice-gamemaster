# Le Phare de Brumesel (Pathfinder)

Aventure originale en une séance d'environ une heure, pour 3 à 5 personnages de niveau 1 (consignes pour les niveaux 2 et 3 en bas). Règles : Pathfinder 2e Remaster. Créatures : le bestiaire Pathfinder de la table (noms à mettre dans `fiche`), et deux profils propres à l'aventure, donnés plus bas (Ysolde et ses naufrageurs), bâtis avec les tables de création de créatures du GM Core.

## L'essentiel pour le MJ

Brumesel est un village de pêcheurs au pied d'une falaise. Depuis trois nuits, le phare est éteint et une brume épaisse ne se lève plus. Deux barques se sont brisées sur les récifs. Personne n'ose monter : on entend une cloche sonner seule là-haut.

La vérité : le gardien, **Gwenaël**, est mort il y a trois nuits. Il a surpris des naufrageurs menés par **Ysolde**, la patronne de la taverne, qui éteignaient le feu du phare pour faire s'échouer un navire marchand, le Héron Gris, attendu cette nuit. Ysolde l'a poussé du haut de la galerie. Son corps est tombé dans la grotte sous le phare. Son serment de garder la lumière le retient : il est devenu un fantôme, et c'est sa colère qui épaissit la brume et réveille les noyés de la crique. Il ne trouvera le repos que si le feu est rallumé et si son meurtre est connu.

Ce soir, à la marée haute, le Héron Gris arrive. Si le phare reste éteint, il se brisera sur les récifs.

## Personnages non joueurs

- **Maëlle**, la jeune maire. Directe, épuisée, parle vite. Tic : un « Écoutez. » quand elle s'impatiente, rarement. Elle engage les personnages : trente pièces d'or chacun pour rallumer le phare avant la marée. Elle ignore tout du complot.
- **Corentin**, quatorze ans, l'apprenti du gardien. Terrifié, il a vu des lanternes dans la crique la nuit du drame. Il a la clé du phare. Il bégaie quand il ment.
- **Ysolde**, patronne de la taverne du Fanal. Chaleureuse, généreuse en cidre, toujours un mot gentil. Tic : elle appelle chacun « mon cœur ». Elle offre la tournée et pose beaucoup de questions. C'est elle la meneuse des naufrageurs.
- **Gwenaël**, le gardien, devenu fantôme. Voix lente et grave, perdue. Il répète « La lumière… il faut la lumière. »

## Lieux (identifiants pour `lieu`)

`village`, `taverne`, `sentier`, `phare_bas`, `phare_haut`, `grotte`

## Scène 1 — Le village sous la brume (8 minutes)

Lieu `village`, ambiance `village_nuit`, musique `mystere`.
Ouverture : les personnages arrivent par la route du nord à la tombée du jour. Brume, cris de mouettes invisibles, la cloche du phare qui sonne là-haut sans personne pour la tirer. Maëlle les attend devant la halle aux poissons. Elle propose le contrat et la récompense.
Indices disponibles : les deux barques échouées portent des marques d'amarres coupées net (Chercher, test de Perception DD 15 ; ou Se souvenir avec Connaissance de la navigation, DD 15). Les villageois disent que le gardien « ne répondait plus » et que Corentin, son apprenti, se cache à la taverne.

## Scène 2 — La taverne du Fanal (10 minutes)

Lieu `taverne`, ambiance `taverne`, musique `mystere`.
Ysolde accueille chaleureusement, offre le cidre et cherche à savoir ce que le groupe sait. Corentin est caché dans la réserve.
- Faire parler Corentin : Diplomatie (Faire bonne impression ou Demander) ou Intimidation (Contraindre), DD 15. -2 de circonstance si Ysolde est à portée de voix. Il avoue les lanternes dans la crique et donne la clé.
- Percer Ysolde : Deviner les intentions, test de Perception contre son DD de Supercherie (19). On remarque du sel et de la suie fraîche sur ses manches, et qu'elle sait que le gardien est mort avant qu'on le lui dise.
- Si le groupe se méfie ouvertement d'elle, Ysolde envoie deux de ses naufrageurs suivre le groupe sur le sentier.

## Scène 3 — Le sentier de la falaise (10 minutes, premier combat)

Lieu `sentier`, ambiance `mer_tempete`, musique `tension` puis `combat`.
Montée dans la brume, vent, ressac en contrebas. À mi-chemin, des noyés sortent de la crique, attirés par la colère du gardien : des **zombies** en vêtements de marins, de l'eau coulant de leur bouche (`cri_monstre`).
- Créatures : `fiche` « Zombi traînard » (Zombie Shambler, niveau -1), un par personnage. Pour quatre personnages de niveau 1, c'est un combat modéré (4 × 20 PX = 80).
- Terrain : sentier large de trois mètres, falaise d'un côté. Une créature Poussée par-dessus le bord, ou qui rate de 10 ou plus un test d'Acrobatie pour Garder l'équilibre au bord (DD 15), tombe de six mètres sur les galets : 10 dégâts contondants (la moitié de la chute en pieds), et elle est À terre. Elle peut Se raccrocher (réaction) pour éviter la chute.
- Si Ysolde a envoyé ses hommes : deux **naufrageurs** (profil plus bas) arrivent par derrière au deuxième round, et prennent la fuite si un seul tombe. Combat alors sévère : ne les envoie que si le groupe est en forme.
Sur un zombie : une plaque de cuivre du Héron Blanc, un navire perdu ici il y a deux ans. Les naufrages ne datent pas d'hier.

## Scène 4 — Le phare (12 minutes)

Lieux `phare_bas` puis `phare_haut`, ambiance `phare_interieur`, musique `mystere`.
La porte s'ouvre avec la clé (`porte_grince`), se Force (Athlétisme DD 15) ou se Crochète (Larcin DD 15, outils de voleur). Rez-de-chaussée : la chambre du gardien, saccagée. Son journal, dernière page : « Encore des lanternes dans la crique. Ce soir je descends voir. Si c'est elle, je le dirai à Maëlle. »
L'escalier (`pas_escalier`). En haut, la lanterne : la grande lampe est intacte, mais le réservoir d'huile a été vidé et le mécanisme de la lentille est bloqué par une barre de fer.
- Débloquer le mécanisme : Forcer (Athlétisme DD 15) ou Désamorcer un mécanisme (Larcin DD 15). Un échec critique pince la main : 1d6 dégâts contondants.
- L'huile : il en reste un tonneau dans la grotte, sous le phare. Une trappe dans le sol du rez-de-chaussée y mène.
Le fantôme de Gwenaël apparaît ici (`tonnerre`), d'abord hostile et confus. Il ne combat pas si on lui parle : Diplomatie DD 16 (Faire bonne impression en une action d'exploration), ou réussite automatique si on lui montre son journal ou qu'on promet de rallumer le feu. Calmé, il dit : « Elle m'a poussé. En bas. Ils sont en bas. » S'il n'est pas calmé, il fait une Frappe (`fiche` « Fantôme de villageois », Ghost Commoner) puis disparaît dans le sol vers la grotte, et il sera présent au final comme troisième camp hostile à tous ; il ne compte pas dans le budget, joue-le comme un danger qui frappe une fois par round le plus proche.

## Scène 5 — La grotte des naufrageurs (15 minutes, final)

Lieu `grotte`, ambiance `grotte_marine`, musique `tension` puis `boss`.
Par la trappe, un escalier taillé dans la roche descend à une grotte marine : barque amarrée, caisses pillées, tonneaux d'huile, et le corps du gardien sur les galets. Ysolde y est avec ses hommes, lanternes prêtes pour guider le Héron Gris sur les récifs. La marée monte.
- Ennemis : **Ysolde** (profil plus bas, niveau 2) et des **naufrageurs** (niveau 0) : un par personnage, moins deux (au moins un). Pour quatre personnages de niveau 1 : Ysolde et deux naufrageurs, 60 + 30 + 30 = 120 PX, un combat sévère, le sommet de l'aventure.
- Elle propose d'abord un marché : une part du butin contre leur silence. Si on refuse, combat.
- La marée : à la fin du troisième round, l'eau couvre le sol, terrain difficile pour tous. À la fin du sixième round, la sortie par la mer est noyée.
- Si Gwenaël a été calmé : au deuxième round il apparaît derrière Ysolde. Ses hommes font un jet de Volonté DD 16 : échec, effrayé 1 ; échec critique, effrayé 2 et en fuite pendant 1 round. Il n'attaque qu'elle (une Frappe par round, celle de sa fiche).
- Ysolde fuit en barque si elle tombe sous la moitié de ses points de vie. Elle peut être capturée (une créature à 0 PV d'une attaque non létale tombe inconsciente).

## Profils des créatures (Pathfinder, bâtis avec les tables du GM Core)

**Naufrageur** (créature 0, humain, taille moyenne). Perception +6. Compétences : Athlétisme +5, Discrétion +5, Connaissance de la navigation +3. FOR +3, DEX +2, CON +2, INT +0, SAG +0, CHA +0. CA 15 ; Vigueur +6, Réflexes +6, Volonté +3 ; PV 15. Vitesse 7,5 m.
- Corps à corps (1 action) : coutelas +6 (polyvalent P), dégâts 1d6+2 tranchants.
- Distance (1 action) : arbalète +5 (facteur de portée 36 m, rechargement 1), dégâts 1d8 perforants.
- Coup bas (1 action) : il Frappe une cible prise au dépourvu ; sur une réussite, +1d4 dégâts de précision.
- Pour `fiche`, écris « Naufrageur » : la table n'a pas son bloc, sers-toi de celui-ci.

**Ysolde, meneuse des naufrageurs** (créature 2, humaine, taille moyenne). Perception +8. Compétences : Supercherie +9 (DD de Supercherie 19), Diplomatie +8, Intimidation +7, Acrobatie +8, Connaissance de la navigation +7. FOR +2, DEX +4, CON +1, INT +1, SAG +2, CHA +3. CA 18 ; Vigueur +7, Réflexes +11, Volonté +8 ; PV 32. Vitesse 7,5 m.
- Corps à corps (1 action) : rapière +11 (mortel d8, désarmer, finesse), dégâts 1d6+4 perforants.
- Distance (1 action) : dague +11 (agile, lancer 3 m, polyvalent T), dégâts 1d4+4 perforants.
- « Mon cœur… » (1 action, une fois par combat) : elle Feinte (Supercherie +9 contre le DD de Perception d'une cible à son contact) ; réussite : la cible est prise au dépourvu contre sa prochaine Frappe avant la fin de son prochain tour.
- Riposte de lanterne (réaction, une fois par combat) : quand une créature la rate au corps à corps, elle lui jette sa lanterne au visage : jet de Réflexes DD 18 ; échec, ébloui pendant 1 round ; échec critique, 1d6 dégâts de feu persistants en plus.
- Pour `fiche`, écris « Ysolde » : la table n'a pas son bloc, sers-toi de celui-ci.

## Fin (5 minutes)

Le feu rallumé, la lumière perce la brume ; au large, le Héron Gris vire de bord. Si le meurtre de Gwenaël est connu, son fantôme s'apaise et s'efface, et la cloche se tait.
Récompenses : trente pièces d'or chacun de Maëlle. Si Ysolde est livrée vivante, Maëlle ajoute la lanterne du gardien : une lanterne à capote qui, allumée, donne un bonus de statut de +1 aux jets de sauvegarde contre la peur à qui la porte. Corentin devient le nouveau gardien. Donne un point d'héroïsme à qui a pris un vrai risque pour sauver le navire ou Corentin.
Accroche pour une campagne : dans les caisses d'Ysolde, des lettres signées d'un sceau à trois vagues commandent d'autres naufrages le long de la côte.

## Échelle de difficulté

- **Niveau 1** : comme écrit. Trois personnages : trois zombies sur le sentier (60 PX, faible), Ysolde et un naufrageur dans la grotte (90 PX, sévère pour trois). Cinq : cinq zombies (100 PX, modéré pour cinq), Ysolde et trois naufrageurs (150 PX, sévère pour cinq).
- **Niveau 2** : les zombies deviennent des « Zombi pestiféré » (Plague Zombie, niveau 1), un par personnage moins un ; dans la grotte, Ysolde et un naufrageur par personnage (chacun 20 PX à ce niveau).
- **Niveau 3** : sur le sentier, deux « Zombi pestiféré » et un « Zombi colosse » (Zombie Brute, niveau 2) ; Ysolde gagne 10 PV et +1 à ses Frappes, ses jets et sa CA, et elle a un naufrageur par personnage.
- Si un combat tourne mal par malchance : adoucis tes dés derrière l'écran, fais fuir des ennemis démoralisés, ou fais intervenir la marée. N'oublie pas que les personnages ont leurs points d'héroïsme.

## Minutage

Village 8 min, taverne 10, sentier 10, phare 12, grotte 15, fin 5 : environ une heure.
