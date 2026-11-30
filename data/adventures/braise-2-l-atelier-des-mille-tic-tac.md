# La Braise d'En-Dessous, chapitre 2 : L'Atelier des Mille Tic-Tac

Suite de : `braise-1-la-nuit-des-mille-cles`

Deuxième chapitre de la campagne de la Braise, à jouer après « La Nuit des Mille Clés ». Une à deux séances d'une heure et demie, pour 3 à 5 personnages de niveau 2 (échelle en bas). Créatures : SRD 5.2 uniquement, avec leur fiche du bestiaire entre parenthèses.

## Le niveau du groupe (à lire avant tout)

Écrit pour quatre personnages de niveau 2. Au lancement, regarde le niveau le plus haut des fiches et le nombre de personnages présents, et règle chaque combat avec le barème d'équilibrage et la section « Échelle de difficulté ». Ne dis pas aux joueurs que tu ajustes.

## La campagne en quatre phrases (secret du MJ)

Sous Clavière dort la dernière **braise** d'Ardéon le Forgeron, derrière la **Porte des Sept** ; la Chancellerie en boit la chaleur en secret par les conduits du **Souffle**. **Escarbille**, la voleuse que les affiches appellent la Main de Suie, vole les sept clés pour délivrer « un vieux qui a froid » dont elle rêve chaque nuit ; elle est elle-même, sans le savoir encore, une étincelle de ce dieu. La Chancelière **Ottilie Verrouard** veut la braise pour elle et la laisse faire ; son greffier **Lambert Grisaille** a fait accuser le groupe du premier vol et essaie maintenant de prendre les clés avant la voleuse, pour les remettre à sa maîtresse. Le groupe, recherché, doit prouver son innocence.

## Ce qui s'est passé avant

Lis le journal de la campagne s'il existe : il dit comment le groupe est sorti du cachot, si un faux garde a parlé, ce qu'ils ont dit à Escarbille et s'ils ont gardé l'ordre de transfert au paraphe de Grisaille. Ne contredis jamais ce que les joueurs ont vécu. Si rien n'est connu (partie neuve) : le groupe s'est évadé par les toits avec Pipette, Escarbille leur a donné rendez-vous « au Carillon, pour l'airain », et ils ont dormi à la Chapelle Froide. Des affiches avec leurs visages couvrent la ville.

## L'essentiel du chapitre pour le MJ

Le groupe a un jour d'avance, pas plus. La **Clé d'Airain** appartient à la Guilde des Horlogers ; c'est la doyenne, **Dame Philomène Rouage**, quatre-vingts ans, qui la garde, cachée dans le cœur de la **Grande Horloge** du Carillon, l'horloge qui sonne les heures de toute la ville. Le cœur ne s'ouvre que si l'on met les aiguilles « à l'heure où la ville se tait » : minuit, l'heure de la Minute Noire. Dans son atelier, Dame Rouage garde aussi une **fausse clé** dans un coffre piégé, pour les voleurs.

Ce soir, trois partis veulent la clé :
- **Escarbille** viendra par le cadran, de l'extérieur, juste avant minuit.
- Les hommes de **Grisaille** forceront l'atelier au onzième coup de onze heures, avec **Monsieur Bouton**, pour prendre la clé avant la voleuse.
- Le groupe, qui peut gagner la confiance de Dame Rouage, ou pas.

C'est le cœur du chapitre : les joueurs choisissent vraiment ce qu'ils font de la Clé d'Airain. La rendre à Dame Rouage, la garder, la donner à Escarbille : tout est jouable, le chapitre 3 marche dans tous les cas. Rappelle-toi la règle de la campagne : plus tard, une clé tournée dans la Porte des Sept n'en ressort plus ; ce soir, personne ne sait encore où est cette porte.

Indices de ce chapitre, un morceau chacun : le gant vient de la Chancellerie ; Monsieur Bouton appartient à quelqu'un de la Colline ; la Grande Horloge tourne grâce à une chaleur qui monte d'en dessous, par un conduit au sceau de la Chancellerie ; Escarbille rêve d'un vieux géant enchaîné.

## Personnages non joueurs

- **Dame Philomène Rouage**, maîtresse horlogère, quatre-vingts ans, petite, voûtée, lunettes à trois verres. Parle en mesure, avec des pauses. Tic : compte « tic... tac... » entre deux phrases. Elle ne fait confiance à personne, encore moins à des visages d'affiche, mais elle aime qu'on respecte le travail bien fait. Elle veut qu'on ne touche pas à ses horloges. Type de pion « vieille femme ».
- **Pipette**, onze ans, cheffe des Allumeurs (déjà connue). « T'inquiète, j'connais un passage. » Elle aide le groupe, mais si on veut faire du mal à Escarbille, elle se fâche et s'en va. Type de pion « fillette ».
- **Frère Cendrin**, prêtre de la Chapelle Froide (déjà connu). Répond à côté, puis dit une chose juste. Type de pion « pretre ».
- **Gaspard le Matou**, couvreur (déjà connu). « Mmmh... par en haut, c'est plus court. » Une tourte par personne transportée. Type de pion « artisan ».
- **Escarbille**, la voleuse (déjà connue). Gouailleuse, rieuse, souffle sur ses doigts quand elle a peur. Ce soir, elle est plus grave : elle a rêvé que le vieux pleurait. Profil **espionne** (fiche « Spy »), elle ne frappe pas, elle résiste au feu. Type de pion « voleuse ».
- **Lambert Grisaille**, greffier de la Chancellerie (déjà connu). « Navré, navré. » Il ne vient pas en personne ce soir ; il attend dans un fiacre au bas du Carillon (scène 5). Profil **espion** (fiche « Spy »). Type de pion « erudit ».
- **Monsieur Bouton**, l'homoncule aux yeux de nacre (déjà connu). Il couine. Profil **homoncule** (fiche « Homunculus »).
- **Brosse**, le chef des hommes de main de Grisaille ce soir : un colosse chauve qui parle de lui au pluriel (« On est pas content »). Profil **malfrat** (fiche « Tough »). Type de pion « homme de main ».

## Lieux (identifiants pour `lieu`)

`chapelle_froide`, `atelier_horloger`, `grande_horloge`, `toits_de_claviere` (déjà connu), `rues_de_claviere` (les ruelles sous les toits)

## La carte de la ville

Si le groupe n'est pas déjà à la Chapelle Froide sur la carte du monde (partie neuve) : `[MONDE] {"lieu": "La Chapelle Froide"}` avant tout. Le groupe a le **Plan de Clavière** et le **Plan des Allumeurs**. S'il ne les a plus (partie neuve) : `[MONDE] {"carte": "Plan de Clavière"}`, `[MONDE] {"carte": "Plan des Allumeurs"}`. Le Carillon est à une heure à pied de la Chapelle Froide en temps normal, deux heures en se cachant : `[MONDE] {"voyage": {"vers": "Le Carillon"}}` au départ de la scène 2.

## Scène 1 — La Chapelle Froide (15 minutes)

Lieu `chapelle_froide`, ambiance `chapelle_froide`, musique `braise_theme`.

Le matin. La chapelle est grande, haute, glaciale : des bancs de pierre, une statue de forgeron géant sans tête, les mains tendues ouvertes, un autel en forme d'enclume, et sur l'autel une lampe de cuivre où brûle une flamme grosse comme un pouce. Une vingtaine d'Allumeurs dorment en tas sous des couvertures. Frère Cendrin fait chauffer une soupe aux navets et chante faux.

- Le **gant** du sac, examiné (Investigation, difficulté 12) : dans la doublure, cousue de fil d'argent, une petite clé, la livrée des gens de la Chancellerie, et deux lettres brodées : « L. G. ». Avec le paraphe de l'ordre de transfert (s'ils l'ont), c'est une piste nette vers Lambert Grisaille. Ce n'est pas encore une preuve qu'un juge acceptera.
- **Frère Cendrin** et la légende, si on lui montre l'empreinte tiède ou qu'on l'interroge sur la chapelle (Religion ou Histoire, difficulté 10, ou simplement l'écouter jusqu'au bout, ce qui prend du temps) : « C'était la maison du Forgeron. Ardéon. Il a donné son feu aux hommes, tout, tout, jusqu'à s'éteindre. Les premiers serruriers ont porté ici quelque chose de chaud... je ne sais plus quoi. On l'a enfermé. Pour le garder. » Il chante la comptine de la Minute Noire, et s'arrête sur « le feu qui dort sous le lit » : « Drôle d'idée, de mettre un feu sous un lit. » Il ne sait rien de plus. Pas encore.
- **Pipette** sait où la Guilde des Horlogers garde sa clé, par les Allumeurs du Carillon : « La vieille Rouage, elle la garde dans son horloge qui sait l'heure de tout. » Elle sait aussi que le Carillon est bouclé par le Guet depuis ce matin, à cause d'eux.
- **Monsieur Bouton** espionne. Perception, difficulté 14, ou Perception passive : un œil de nacre au carreau cassé d'un vitrail. Découvert, il s'envole. On peut le poursuivre une minute dans la chapelle (Athlétisme ou Acrobaties, difficulté 12, deux fois de suite, ou un sort, un filet, une couverture lancée). Attrapé, il mord (il peut empoisonner), couine, se débat ; il porte un minuscule collier d'argent marqué d'une clé. Arcanes, difficulté 12 : c'est un **homoncule**, une créature qu'un magicien fabrique avec son propre sang ; il sent ce que sent son maître et le maître sent ce qu'il voit. Un homoncule tué fond en une flaque de glu grise ; son maître le sent. Ne le dis pas, mais à partir de là, Ottilie sait que le groupe est malin.
- Préparatifs : les Allumeurs peuvent acheter pour le groupe ce qu'il faut (une corde, des outils, des manteaux, des blouses), à prix de rue. Annonce les prix, tiens les bourses.

## Scène 2 — Entrer au Carillon (15 minutes)

Lieu `toits_de_claviere` si l'on passe par les toits, `rues_de_claviere` par le passage des perches (ses échelles et sa gouttière mènent aux toits), sinon narration ; ambiance `ville_nuit`, musique `cambriolage`.

Le soir. Le Carillon est un quartier de tours à horloge, de cadrans éclairés, de ruelles en escalier où l'on entend partout, très fort, le tic-tac de mille mécanismes. Le Guet a mis des barrages à chaque entrée, avec les affiches du groupe. Trois façons d'y entrer, toutes bonnes :

- **Déguisés** : la nuit, la Guilde des Horlogers envoie ses graisseurs huiler les horloges des rues. Pipette vole des blouses grises et des burettes d'huile. Au barrage : Tromperie, difficulté 12 (avantage si l'un d'eux s'y connaît en outils ou fait semblant de graisser le barrage même).
- **Par les toits**, avec Gaspard le Matou : deux tourtes par personne, payées d'avance. Athlétisme ou Acrobaties, difficulté 10, pour suivre Gaspard ; un raté coûte un dé six de dégâts et une tuile qui tombe dans la rue (Discrétion de groupe, difficulté 11, pour que personne en bas ne lève la tête).
- **Par le passage des perches**, avec les Allumeurs : les échelles, les gouttières et les arrière-cours que les enfants utilisent pour allumer les réverbères. Discrétion de groupe, difficulté 11. Raté : un chien aboie, une fenêtre s'ouvre, et une vieille dame jette ses épluchures sur le groupe en criant au voleur ; il faut courir.

Un raté ne bloque jamais : il coûte du temps (les hommes de Grisaille seront déjà dans l'atelier à l'arrivée) ou du bruit (le Guet monte un barrage de plus, et la sortie sera plus dure).

## Scène 3 — L'atelier de Dame Rouage (30 minutes, combat)

Lieu `atelier_horloger`, ambiance `atelier_horloges`, musique `mystere`, puis `combat` à l'arrivée des hommes de Grisaille.

L'atelier est au pied de la Grande Horloge, accolé à sa tour : une grande salle basse pleine d'horloges de toutes les tailles, des centaines, qui battent toutes un peu décalées. Des établis couverts de rouages, un mur entier de coucous, un épais **tapis** rouge à l'entrée, un coffre-fort ventru, une statue d'automate en bronze au pied de l'escalier de la tour, et une **grille** qui ferme cet escalier. Dame Rouage ouvre un judas de cuivre dans sa porte et dit : « Tic... tac... On ne reçoit pas. Surtout pas des visages d'affiche. »

**Gagner sa confiance.** Elle ne croit pas aux discours. Elle croit au travail.
- Elle passe par une trappe de la porte un coucou cassé : « Réparez. Tic... tac... Après, on verra. » Outils de bricoleur ou d'horloger (difficulté 12), ou Intelligence (difficulté 14), ou une idée qui l'amuse (un mage qui le fait chanter avec un sort mineur, un barde qui imite le coucou si bien qu'elle rit) : elle ouvre.
- Lui montrer l'empreinte tiède ou le cheveu roux : elle pâlit. « Suie d'en dessous. Ma grande horloge en crache, parfois. Je n'aime pas ça. » Avantage pour la suite.
- Lui parler de Grisaille et de la Chancellerie : elle n'aime pas la Chancellerie, qui lui fait payer la chaleur qui fait tourner sa Grande Horloge. Persuasion, difficulté 13.
- Si elle a confiance : elle dit où est la vraie clé (dans le cœur de la Grande Horloge, en haut de la tour), montre la fausse clé du coffre (« pour les voleurs »), et explique ses défenses, toutes. Elle ouvre la grille de l'escalier avec un levier caché sous son établi.

**Les défenses de l'atelier** (Dame Rouage les a faites elle-même ; si elle a confiance, elle les dit ; sinon, les joueurs doivent les repérer) :
- **Le tapis du seuil** : il faut s'essuyer les pieds. Vraiment. C'est un **tapis étouffeur** (fiche « Animated Rug of Smothering ») qui ne bouge pas tant qu'on s'essuie les pieds en entrant ; il s'enroule autour de qui entre sans le faire. L'indice : le panneau brodé au-dessus de la porte, « ESSUYEZ VOS PIEDS. ON VOUS REGARDE. », et le tapis qui frémit (Perception, difficulté 12).
- **Le mur des coucous** : une dalle devant l'escalier fait « tic » sous le pied. C'est la plaque des **fléchettes empoisonnées** : les coucous crachent des fléchettes au lieu de chanter. L'indice : une seule dalle qui fait un petit bruit, et des trous minuscules dans le bec de chaque coucou (Perception, difficulté 15 ; ou Dame Rouage : « Pas la dalle qui fait tic. »). Boucher les becs avec de la cire ou du tissu les fait taire.
- **Le Veilleur de Bronze** : la statue d'automate au pied de l'escalier, la bouche ouverte en rond. Devant le coffre-fort, une plaque de pression : c'est une **statue de feu**. Qui marche dessus reçoit un souffle de flammes. L'indice : le sol noirci en éventail devant la statue, et, de près, un minuscule glyphe gravé sur la poitrine du Veilleur (Perception, difficulté 10 à côté de la statue ; Arcanes, difficulté 15, pour lire « feu » ; gratter le glyphe désarme le piège).
- **Le coffre-fort** : sa serrure cache une **aiguille empoisonnée**, qui pique qui l'ouvre sans la clé que Dame Rouage porte à son cou. Dedans, la **fausse Clé d'Airain**, très belle, et un carnet. L'indice : un minuscule trou brillant dans la serrure (Perception, difficulté 15).
- **Les aiguilles** : accrochées au mur, deux grandes aiguilles d'horloge en acier, longues comme des épées. Ce sont des **épées volantes animées** (fiche « Animated Flying Sword »), qui défendent l'atelier quand Dame Rouage frappe trois coups sur son établi.

**Le carnet du coffre** (si on le lit, avec ou sans permission) : les comptes de la Grande Horloge. Elle tourne grâce à une chaleur qui monte par un conduit de laiton, au sceau d'une petite clé d'argent, et la Chancellerie facture cette chaleur « cent pièces d'or l'hiver ». En marge, de la main de Dame Rouage : « D'où vient-elle ? Ils ne veulent pas dire. Elle baisse chaque hiver. »

**Le onzième coup.** À onze heures, la Grande Horloge sonne. Au onzième coup, la porte vole en éclats (ou, si elle est ouverte, s'ouvre en grand) : les hommes de Grisaille. **Brosse**, un **malfrat** (fiche « Tough »), un deuxième **malfrat**, et un **éclaireur** (fiche « Scout ») qui reste à la porte avec son arc. **Monsieur Bouton** vole au-dessus d'eux, s'il est encore en vie. Ils veulent la clé et filent vers le coffre-fort.

- Si Dame Rouage a confiance dans le groupe, elle frappe trois coups : les deux épées volantes et le tapis n'attaquent que les hommes de Grisaille (le tapis attrape celui qui ne s'essuie pas les pieds : Brosse, évidemment). Les pièges jouent pour tout le monde : c'est le moment pour les joueurs malins de faire marcher les voyous sur la dalle qui fait tic ou sur la plaque du Veilleur.
- Si elle n'a pas confiance (le groupe est entré de force, ou en se cachant) : les gardiens attaquent tout le monde, et c'est un combat à trois camps. Elle se cache sous son établi et crie des insultes d'horlogère (« Bande de pendules ! »).
- Les hommes de Grisaille, s'ils prennent la fausse clé, filent aussitôt dehors en criant victoire. C'est une bonne issue pour le groupe : Grisaille croira avoir gagné, et la vraie clé est toujours là-haut.
- Ils fuient si Brosse tombe. Brosse, capturé, boude (« On dira rien ») puis dit tout pour une tourte (Persuasion, difficulté 10, avec la tourte) : « Le greffier paie. Il attend en bas dans le fiacre. Il dit que la dame de la Colline sera contente. »

## Scène 4 — Le cœur de la Grande Horloge (25 minutes)

Lieu `grande_horloge`, ambiance `atelier_horloges`, musique `tension`, puis `escarbille` pour la rencontre.

En haut de l'escalier de la tour : la salle des rouages, derrière l'immense cadran de verre de la Grande Horloge. Des roues dentées grandes comme des charrettes tournent lentement, un balancier de fer gros comme un tronc passe et repasse au milieu de la salle, et le cadran, qui fait tout un mur, laisse voir la ville éteinte et l'envers des deux aiguilles. Au centre des rouages, le **cœur de l'horloge** : un coffre de cuivre rond, sans serrure, avec un petit cadran à lui, et deux aiguilles qu'on peut tourner à la main.

**L'escalier piégé.** Si les hommes de Grisaille ont fui par le haut (parce qu'ils n'ont pas eu la clé, et que l'éclaireur est monté voir), ils ont piégé l'escalier derrière eux : deux étais neufs plantés sous une voûte fendue, et un fil tendu entre eux, à la cheville. C'est un **plafond piégé**. L'indice : les clous neufs des étais, qui brillent, et le fil (Perception, difficulté 11). On le coupe ou on l'enjambe une fois qu'on l'a vu. Dans ce cas seulement, pose le piège sur la carte au début de la scène : `[CARTE] {"objets": [{"nom": "étais de la voûte", "genre": "plafond piégé", "case": [3, 12], "trouver": {"comp": "Perception", "dd": 11}, "note": "deux étais neufs et un fil à la cheville, posés par les voyous"}]}`. Si les voyous n'ont pas fui par là, il n'y a pas de piège et tu ne poses rien.

**Les dangers de la salle.**
- Le **balancier** : à la fin de chaque round, il balaie les cases de son passage (voir la carte). Qui s'y trouve fait un jet de sauvegarde de Dextérité difficulté 12 ; raté, un dé six de dégâts contondants et il est poussé de trois mètres. On peut s'en servir contre quelqu'un, ou s'y accrocher pour traverser (Athlétisme, difficulté 12).
- Les **grandes roues** : terrain difficile ; une créature poussée dedans est coincée (Athlétisme, difficulté 12, pour se dégager).
- Le **cadran** : on peut l'ouvrir (une vitre à charnière, côté droit) et sortir sur les aiguilles, à quarante mètres au-dessus de la place. Les aiguilles sont larges comme une poutre (Acrobaties, difficulté 10 pour y marcher).

**L'énigme du cœur.** Le petit cadran du coffre porte une gravure : « Je m'ouvre à l'heure où la ville se tait. » Minuit, l'heure de la Minute Noire, quand la ville éteint ses lumières. Mettre les deux aiguilles sur douze : le cœur s'ouvre (`[CARTE] {"objets": [{"nom": "cœur de l'horloge", "etat": "ouvert"}]}`). Une mauvaise heure fait sonner un coup de cloche assourdissant dans toute la tour (jet de sauvegarde de Constitution difficulté 10, ou Assourdi une minute) et prévient tout le Carillon. Dame Rouage, si elle est là et qu'elle a confiance, donne un indice : « Tic... tac... L'heure du silence. »

**Escarbille.** Elle arrive par le cadran, de l'extérieur, en marchant sur la grande aiguille, à minuit moins cinq. Elle voit le groupe et soupire : « Évidemment. Vous êtes partout, vous. » Elle ne se bat pas. Ce qui se passe dépend des joueurs :
- Si elle a la clé avant eux, elle reste sur l'aiguille, hors de portée, et parle.
- Si eux l'ont, elle s'assoit sur une roue dentée, les pieds dans le vide, et parle.
- Elle montre un dessin, au charbon, sur un papier chiffonné : un géant immense, couché sous la terre, enchaîné de sept chaînes, une petite flamme dans la poitrine. « Je le vois toutes les nuits. Il dit : J'ai froid. Ils me boivent. Viens me chercher, petite flamme. » Elle a les larmes aux yeux et elle se mouche bruyamment pour cacher ça.
- Elle demande la clé, gentiment. Elle ne ment pas : elle ne sait pas ce qui arrivera quand elle aura toutes les clés.
- Ce qu'elle dit si on lui parle bien (Persuasion ou Perspicacité, difficulté 12) : « Regardez où va la chaleur. Elle descend pas. Elle monte. Sous les Cheminées, il y a des tuyaux qui la volent. »

Les choix des joueurs, tous jouables :
- **Lui donner la clé** : elle la prend, très émue, leur souffle sur les mains (une chaleur douce qui reste toute la nuit) et s'en va par les aiguilles. Dame Rouage, si elle l'apprend, est furieuse, puis, après un long « tic... tac... », dit : « Elle a pleuré. Les voleurs ne pleurent pas. »
- **La garder ou la rendre à Dame Rouage** : Escarbille hoche la tête. « D'accord. Alors je reviendrai. Pas contre vous. » Elle s'en va.
- **L'attraper** : elle est glissante (Athlétisme contre son Acrobaties +4 pour l'empoigner). Prise, elle ne se débat pas. Liée, elle chauffe ses liens jusqu'à ce qu'ils brûlent, une heure plus tard, et s'en va en laissant un mot gentil. Remise au Guet, elle s'évade de sa cellule avant l'aube, et la serrure est encore tiède. On ne la retient pas : ne le dis pas, montre-le.

## Scène 5 — Le fiacre (10 minutes, facultative)

Lieu `toits_de_claviere` ou narration, ambiance `ville_nuit`, musique `poursuite`. La ruelle du fiacre peut se jouer sur `rues_de_claviere`, où l'on descend par l'échelle ou la gouttière.

Au bas de la tour, dans une ruelle, un fiacre noir attend, lanternes éteintes. Dedans, **Lambert Grisaille**, qui attend ses hommes. Si le groupe descend vite (ou si Brosse a parlé), il le voit. Grisaille, découvert, renifle : « Navré, navré », et le cocher fouette les chevaux.

- L'arrêter : sauter sur le fiacre (Athlétisme, difficulté 13), couper les traits, effrayer les chevaux. Grisaille n'est pas un combattant courageux : rattrapé, il lâche un sac et s'enfuit à pied dans les ruelles, où il connaît tous les passages. Ne le laisse pas capturer dans ce chapitre : il tombe au chapitre 4.
- Dans le sac, si on le prend : la fausse clé, si ses hommes l'ont eue ; une liste de trois noms (« Fer — fait. Airain — ce soir. Cuivre — la naine. »), et une lettre pliée, scellée d'une bague à clés d'argent, qui dit seulement : « Les clés avant la voleuse. Ensuite, la porte. O. » Personne ne sait encore qui est O. Les joueurs vont deviner : ne confirme rien.

## Fin du chapitre (10 minutes)

Musique `triste` puis `victoire`.

Au petit matin, Dame Rouage fait du chocolat chaud pour tout le monde dans l'atelier (même pour les horloges, dit-elle, qui ont eu peur). Selon ce qui s'est passé, elle a encore sa clé, ou elle l'a perdue et elle en parle comme d'une petite-fille partie.

Ce que le groupe doit avoir compris : Grisaille travaille pour quelqu'un dont le nom commence par O, sur la Colline ; Escarbille rêve d'un géant enchaîné qui a froid ; la chaleur qui fait tourner la ville monte d'en dessous par des conduits au sceau de la Chancellerie ; la prochaine clé, la Clé de Cuivre, est au cou d'une naine des Cheminées. La suite est sous les Cheminées.

Récompenses : Dame Rouage donne cinquante pièces d'or et ses vieux **chaussons d'araignée** (fiche « Slippers of Spider Climbing ») qu'elle mettait pour grimper dans ses horloges : « Pour les toits. Tic... tac... Ne les usez pas. » Dans la caisse de Brosse, vingt pièces d'or et une **potion d'escalade** (fiche « Potion of Climbing »). Accorde le niveau 3 au groupe (`niveau`) à la fin de ce chapitre.

## Échelle de difficulté

- **Trois personnages ou moins** : un seul malfrat avec l'éclaireur ; si les gardiens de l'atelier attaquent le groupe, une seule épée volante.
- **Quatre personnages de niveau 2** : comme écrit.
- **Cinq personnages, ou niveau 3** : ajoute un troisième **malfrat** et un deuxième **éclaireur**, et les voyous piègent l'escalier de la tour quoi qu'il arrive.
- Si un combat tourne mal par malchance : le tapis étouffeur attrape le plus gros des voyous, Dame Rouage lance une horloge sur la tête de Brosse, ou les Allumeurs entrent par la fenêtre en hurlant et en lançant des pétards.

## Minutage

Si à une heure de jeu le groupe n'est pas entré dans l'atelier, fais entrer les hommes de Grisaille en même temps que lui : la porte est déjà enfoncée quand il arrive, et Dame Rouage, cachée sous son établi, appelle à l'aide.
