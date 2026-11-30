# La Braise d'En-Dessous, chapitre 3 : Sous les Cheminées

Suite de : `braise-2-l-atelier-des-mille-tic-tac`

Troisième chapitre de la campagne de la Braise, à jouer après « L'Atelier des Mille Tic-Tac ». Deux séances d'une heure et demie, pour 3 à 5 personnages de niveau 3 (échelle en bas). Créatures : SRD 5.2 uniquement, avec leur fiche du bestiaire entre parenthèses.

## Le niveau du groupe (à lire avant tout)

Écrit pour quatre personnages de niveau 3. Au lancement, regarde le niveau le plus haut des fiches et le nombre de personnages présents, et règle chaque combat avec le barème d'équilibrage et la section « Échelle de difficulté ».

## La campagne en quatre phrases (secret du MJ)

Sous Clavière dort la dernière **braise** d'Ardéon le Forgeron, derrière la **Porte des Sept** ; la Chancellerie en boit la chaleur en secret par les conduits du **Souffle** et la vend aux riches de la Colline. **Escarbille**, la voleuse, vole les sept clés pour délivrer le dieu enchaîné dont elle rêve ; elle est, et elle va l'apprendre ici, une étincelle de ce dieu, sortie de la braise le jour où la Chancellerie a percé un nouveau conduit. La Chancelière **Ottilie Verrouard** veut la braise pour elle et la laisse faire ; son greffier **Lambert Grisaille** a fait accuser le groupe et chasse les clés pour elle. Ce chapitre est celui de la vérité : où va la chaleur, et qui est Escarbille.

## Ce qui s'est passé avant

Lis le journal de la campagne : il dit qui a la **Clé d'Airain** (Dame Rouage, le groupe, ou Escarbille), si Grisaille a perdu son sac et sa lettre signée « O. », si Monsieur Bouton est mort ou en vie. Ne contredis jamais ce que les joueurs ont vécu. Si rien n'est connu : Escarbille a la Clé d'Airain, que le groupe lui a laissée ; le groupe a lu la lettre « Les clés avant la voleuse. Ensuite, la porte. O. »

## L'essentiel du chapitre pour le MJ

Les **Cheminées** sont le quartier des forges. Depuis un an, leurs feux ne prennent plus : le charbon brûle mal, le fer ne rougit pas. La raison : les vieilles forges des **Compagnons du Feu** ont été bâties il y a mille ans au-dessus de la chaleur qui montait de la braise, et la Chancellerie l'a détournée vers la Colline par les conduits du Souffle. La doyenne des Compagnons, **Mère Tison**, porte la **Clé de Cuivre** au cou, sans savoir ce qu'elle ouvre.

Ce que le chapitre révèle, dans l'ordre, chaque morceau gagné par un geste des joueurs :
1. Sous la grande forge, une trappe au sceau de la Chancellerie mène aux **Conduits du Souffle** : des tuyaux de laiton qui tirent la chaleur d'en dessous.
2. Dans les conduits, **Martel**, un azer, garde depuis mille ans « le chemin du Maître ». Il dit ce qu'il y a au bout : le Maître, Ardéon, qui dort et bat de moins en moins fort. Il ne savait pas qu'on le volait.
3. Dans la **salle des vannes**, le groupe peut rendre la chaleur aux forges, ou au Maître, ou la laisser à la Colline : un vrai choix, qui compte au chapitre 4.
4. Dans le **four abandonné** où elle vit, Escarbille et Mère Tison disent ensemble la vérité : Mère Tison a trouvé Escarbille bébé, il y a seize ans, toute chaude dans les cendres de ce four, la nuit où la Chancellerie a percé un nouveau conduit. Frère Cendrin, ou un jet de Religion, rappelle le serment des fondateurs : « Gardez-la jusqu'à ce qu'une étincelle revienne la chercher. » Escarbille est cette étincelle.

Puis les hommes de Grisaille, qui ont suivi le groupe, attaquent le four.

## Personnages non joueurs

- **Mère Tison**, naine, doyenne des Compagnons du Feu. Grosse voix, rire énorme, bras comme des jambons, tablier brûlé. Tic : appelle tout le monde « mon p'tit charbon ». Elle veut que ses forges reprennent. Elle a élevé Escarbille en cachette et la protège comme une ourse. Type de pion « forgeronne ».
- **Martel**, azer, gardien des Conduits. Un nain de bronze aux cheveux et à la barbe de flammes, marteau en main. Voix de cloche fêlée, parle de lui à la troisième personne, très vieux, très littéral. Tic : frappe son marteau sur sa paume avant chaque réponse. Il veut servir le Maître et ne sait pas qu'on le vole. Profil **azer sentinelle** (fiche « Azer Sentinel »).
- **Escarbille**, la voleuse (déjà connue). Ici, chez elle, elle est moins gouailleuse et plus jeune : elle range ses dessins quand on entre, elle a honte de son hamac. Profil **espionne** (fiche « Spy »), elle ne frappe pas, elle résiste au feu. Type de pion « voleuse ».
- **Pipette**, cheffe des Allumeurs (déjà connue). Elle sait où vit Escarbille. Elle ne le dira qu'à des gens qui ont prouvé qu'ils ne lui veulent pas de mal. Type de pion « fillette ».
- **Frère Cendrin**, prêtre de la Chapelle Froide (déjà connu). Il peut venir au four avec le groupe, ou recevoir l'histoire après. Profil **prêtre acolyte** (fiche « Priest Acolyte »). Type de pion « pretre ».
- **Les Compagnons** : **Jacquot**, grand roux timide, et **Berthe**, petite femme aux bras couverts de brûlures anciennes, qui rit pour un rien. Types de pion « forgeron » et « artisane ».
- **Brosse**, chef des hommes de main de Grisaille (déjà connu, s'il est libre ; sinon, sa sœur **Brossette**, qui parle aussi au pluriel). Profil **malfrat** (fiche « Tough »). Type de pion « homme de main ».

## Lieux (identifiants pour `lieu`)

`forge_des_compagnons`, `conduits_du_souffle`, `four_abandonne`, `chapelle_froide` (déjà connu)

## La carte de la ville

Si le groupe n'est pas déjà à la Chapelle Froide sur la carte du monde (partie neuve) : `[MONDE] {"lieu": "La Chapelle Froide"}` avant tout. Les Cheminées sont à côté de la Chapelle Froide, un quart d'heure à pied : `[MONDE] {"voyage": {"vers": "Les Cheminées"}}`. À la fin du chapitre, Martel ou le carnet des conduits donne au groupe le **Plan du Souffle**, gravé sur une plaque de laiton : `[MONDE] {"carte": "Plan du Souffle"}`. Il montre les conduits, la Chancellerie, et une salle ronde sous la Colline marquée seulement d'un cercle de sept points.

## Scène 1 — La forge des Compagnons (25 minutes, combat)

Lieu `forge_des_compagnons`, ambiance `forge`, musique `cheminees` puis `combat`.

Une forge immense, une ancienne halle de pierre noire : six foyers, des enclumes, des soufflets de cuir grands comme des vaches, des outils pendus partout, une grande cuve de trempe vide et sèche. Tout est froid. Une vingtaine de Compagnons sont assis à ne rien faire. Mère Tison tape sur une enclume avec rage, et le fer ne rougit pas.

- Elle reconnaît les visages de l'affiche et éclate de rire : « Vous ? Voleurs de clés ? Mon p'tit charbon, t'as pas des mains de voleur, t'as des mains de marmiton. » Elle ne croit pas le Guet, par principe. Mais elle ne parle pas de sa clé à des inconnus.
- Ses problèmes : les feux qui ne prennent plus, et, depuis trois nuits, quelque chose qui **mange les outils**. On retrouve le matin des marteaux rongés, des tenailles en poussière de rouille. Elle paie vingt pièces d'or à qui l'en débarrasse.
- Si on lui parle d'une fille aux cheveux roux (Perspicacité, difficulté 13) : elle se ferme, ses yeux se mouillent, elle change de sujet en criant sur Jacquot.

**La nuit des outils.** Si le groupe veille dans la forge (ou à la tombée de la nuit, de toute façon) : par une grille du sol, sous le plus grand foyer, montent deux **oxydeurs** (fiche « Rust Monster »), attirés par le fer, et une demi-douzaine de **scarabées de feu géants** (fiche « Giant Fire Beetle »), attirés par la chaleur qui suinte de la grille. Combat Facile mais drôle : les oxydeurs ne veulent pas tuer, ils veulent manger, et ils rongent les armes et les armures de métal non magiques. Dis-le dès que le premier coup d'antenne touche une épée : les joueurs vont changer de tactique, et c'est le but.
- Des façons malines de s'en débarrasser : leur jeter un tas de clous ou de vieux fers (ils s'arrêtent pour manger, une action chacun), les attirer dans la cuve de trempe sèche et la refermer avec la grille, les chasser à coups de bâton et de tablier de cuir.
- Les Compagnons aident en criant et en tapant sur des casseroles (une fois par round, un oxydeur doit choisir une autre cible).

**La trappe.** Sous le grand foyer, la grille d'où sont montées les bêtes donne sur un puits rond où l'air est tiède. Au fond, une **trappe de fer** neuve, verrouillée d'un gros cadenas au sceau de la petite clé d'argent : la Chancellerie. Mère Tison n'a jamais vu cette trappe ; elle devient rouge de colère.
- Le cadenas cache une **aiguille empoisonnée**. L'indice : un trou minuscule et brillant dans le cadenas, à côté du trou de la clé (Perception, difficulté 15) ; et Mère Tison, qui connaît les cadenas, dit : « La Chancellerie, elle met toujours une dent dans ses serrures. »
- Ouvrir : outils de voleur, difficulté 13 ; ou Mère Tison qui tape dessus (Force, difficulté 15, elle a avantage, et la forge entière applaudit).
- Derrière : une échelle de fer descend dans la chaleur. Mère Tison veut venir. Elle est **vétérane** (fiche « Warrior Veteran ») si elle se bat ; elle ne se bat que pour protéger quelqu'un. Laisse les joueurs décider s'ils l'emmènent ; sinon, elle les attend avec une soupe.

## Scène 2 — Les Conduits du Souffle (30 minutes)

Lieu `conduits_du_souffle`, ambiance `conduits`, musique `tension`.

En dessous, il fait chaud comme dans un four à pain. Des tuyaux de laiton gros comme des tonneaux courent le long de galeries de pierre ancienne, très ancienne, bien plus que la ville : les murs sont sculptés de marteaux, d'enclumes et de flammes. Des passerelles de fer franchissent des puits d'où monte un souffle brûlant. Les tuyaux sont tous marqués de la petite clé d'argent, et d'une plaque : « SOUFFLE — PROPRIÉTÉ DE LA CHANCELLERIE ». Ils sifflent, cognent, gargouillent.

Ce que la galerie apprend à qui regarde :
- Les sculptures (Histoire ou Religion, difficulté 12) : la même histoire, de mur en mur : un géant barbu qui donne du feu aux hommes, s'éteint, et de petits personnages qui emportent une flamme sous terre et ferment sept portes. Le géant a les mains ouvertes, comme la statue de la Chapelle Froide.
- Les tuyaux (Investigation, difficulté 11) : la chaleur coule dans un seul sens : d'en dessous, vers le haut, vers la Colline. Les plus vieux portent une date : soixante ans. Les plus neufs : seize ans.

**Les dangers de la galerie** (voir la carte) :
- **La passerelle trouée** : sur la passerelle du grand puits, une section de plancher n'a pas de rivets ; c'est un couvercle qui bascule, et dessous, trois mètres plus bas, des pieux de fer : une **fosse à pieux** posée par la Chancellerie pour arrêter les curieux. L'indice : les plaques sans rivets, et le squelette d'un rat géant embroché qu'on devine en se penchant (Investigation, difficulté 15 ; ou un joueur qui demande à regarder les rivets, ou qui jette une pierre devant lui).
- **La vieille voûte** : dans la galerie effondrée de l'ouest (raccourci vers le four abandonné), deux étais neufs tiennent une voûte fendue, et un fil tendu entre eux, à la cheville : un **plafond piégé**. L'indice : des gravats frais, les clous neufs, le fil qui brille à la lumière d'une torche (Perception, difficulté 11).
- **La bouche de vapeur** : un tuyau fendu crache un jet de vapeur brûlante toutes les deux minutes (au début de chaque deuxième round, en combat). Qui est devant fait un jet de sauvegarde de Constitution difficulté 11 ou prend un dé six de dégâts de feu. On voit le jet venir : le tuyau siffle de plus en plus fort.

**Les petits feux.** Là où les tuyaux fuient, la chaleur de la braise fait naître des créatures de flamme : deux **méphites magmatiques** (fiche « Magma Mephit ») qui se moquent du groupe en se lançant des boules de lave, et un **magmin** (fiche « Magmin ») qui s'amuse à mettre le feu aux sacs. Ils sont farceurs avant d'être méchants : on peut les distraire (une torche, un morceau de charbon offert, une blague : Persuasion, difficulté 12), ou les combattre. Attention : méphites et magmin explosent en mourant. Si on les épargne, ils disent en ricanant : « Le gros barbu, en bas, il dort de moins en moins fort. On mange ce qui fuit. Miam. »

**Martel.** À l'est de la caverne, dans le passage étroit qui descend à la **salle des vannes**, entre le gros tuyau et la roche, un azer monte la garde, immobile, comme une statue de bronze, la barbe en flammes. Il frappe son marteau sur sa paume : « Martel garde le chemin du Maître. Qui va là ? »
- Il laisse passer ceux qui font le salut du Forgeron : la main sur le cœur, puis tendue ouverte, en disant « Feu donné ». Frère Cendrin l'a peut-être appris au groupe ; Mère Tison le fait sans y penser, par habitude de Compagnon ; une statue de la Chapelle Froide le fait aussi (un joueur qui s'en souvient mérite qu'on le lui dise).
- Sinon : Persuasion, difficulté 14, ou Religion, difficulté 12, pour reconnaître en lui un serviteur d'un dieu du feu et lui parler en conséquence. Celui qui porte une clé volée de la Porte (Fer, Airain) a avantage : Martel la sent.
- S'il n'est pas convaincu, ou si on l'attaque, il se bat, avec les méphites s'ils sont encore là. Il s'arrête dès qu'on fait le salut, même en plein combat.
- Ce qu'il dit, une fois en confiance, en frappant sa paume avant chaque phrase : « Martel garde le chemin du Maître depuis mille hivers. Le Maître dort. En bas. Derrière la porte aux sept serrures. » « Depuis soixante hivers, des hommes ont mis des tuyaux. Martel a cru qu'ils lui donnaient chaud. » « Martel compte. Le Maître bat moins fort. Chaque hiver. » Si on lui explique que les tuyaux boivent la chaleur au lieu d'en donner : il se tait très longtemps. Puis il dit : « Martel est un imbécile. » Ses flammes baissent. Il faut le consoler, et c'est une belle scène.
- Martel ne quitte jamais son poste. Mais il sait : « Une petite flamme passe ici, la nuit. Elle sent le Maître. Martel la laisse passer. Elle dort dans le vieux four, au bout de la galerie qui tombe. »

**La salle des vannes.** Au sud-est de la caverne : quatre grandes vannes à levier alignées contre la roche ; le grand cadran de pression, dont l'aiguille tremble, est à l'autre bout, au sud-ouest, sous le puits. Chaque levier porte un signe :
- **la petite clé d'argent** : la Colline. Levée (ouverte).
- **la roue dentée** : le Carillon et la Grande Horloge. Levée (ouverte).
- **le marteau** : les Cheminées et leurs forges. Baissée (fermée).
- **la flamme dans une main** : le **Retour**, vers le Maître. Baissée (fermée), et cadenassée d'un gros cadenas rouillé.

Le cadran de pression dit l'essentiel (Investigation, difficulté 10, ou Martel qui l'explique) : on ne peut pas tout ouvrir, la pression monterait et les tuyaux sauteraient. Deux vannes ouvertes au plus. Les joueurs choisissent, et c'est un vrai choix :
- Fermer la Colline et ouvrir les Cheminées : cette nuit, les forges reprennent, toute la Colline grelotte, et la Chancellerie sait que quelqu'un est descendu.
- Ouvrir le Retour (briser le cadenas : Force, difficulté 13, ou Martel d'un coup de marteau, avec plaisir) : la chaleur redescend vers le Maître. On sent toute la salle frémir, comme un soupir. Ailleurs en ville, Escarbille s'arrête net et pose la main sur son cœur.
- Tout laisser comme c'est : personne ne saura rien, et le Maître continuera de refroidir.
- Note bien ce qu'ils font dans le journal : le chapitre 4 en tient compte.

Martel donne au groupe la **plaque des conduits**, une plaque de laiton gravée prise sur un tuyau de la Chancellerie : c'est le **Plan du Souffle** (`[MONDE] {"carte": "Plan du Souffle"}`).

## Scène 3 — Le four abandonné (35 minutes, combat final)

Lieu `four_abandonne`, ambiance `four_abandonne`, musique `escarbille`, puis `combat`.

Au bout de la galerie effondrée, une échelle remonte dans les ruines d'une ancienne poterie des Cheminées : un grand four en briques, rond, voûté, crevé sur un côté, et autour une cour en ruine, des étagères de pots cassés, un toit à moitié parti qui laisse voir les étoiles. Il y fait chaud. Dans le four : un hamac, une couverture, une boîte de fer, et sur toutes les briques, au charbon, des dizaines de dessins du même géant couché, enchaîné de sept chaînes, avec une petite flamme dans la poitrine.

Si Pipette mène le groupe ici par la surface (parce qu'ils ont gagné sa confiance), ils arrivent par la cour ; par la galerie, ils arrivent par le trou du four.

- **La boîte de fer**, au fond du four, sous le hamac : c'est le trésor d'Escarbille. Elle est fermée par une petite serrure à trois molettes qu'elle a faite elle-même, avec des signes de métal : fer, airain, cuivre, argent, bois, cendre. La combinaison est dessinée sur le mur, au-dessus du hamac, au milieu des géants : trois petites clés dessinées dans l'ordre où elle les a volées ou veut les voler (fer, airain, cuivre). Investigation, difficulté 12, ou un joueur qui regarde les dessins de près. Dans la boîte : la **Clé de Fer** (et la Clé d'Airain si elle l'a), un caillou rouge qui ressemble à une braise et qui est juste un caillou, une poupée de chiffon brûlée, et un bonnet d'enfant tout petit, roussi.
- Escarbille a protégé son nid sans méchanceté : entre le trou du four et le hamac, un fil à la cheville lâche un **filet piégé** sur l'intrus. L'indice : un fil de cuivre tendu bas, et un filet de pêcheur à oiseaux roulé dans la voûte (Perception, difficulté 11). Pipette, si elle est là, rigole : « Fais gaffe au filet. Elle l'a mis pour moi, une fois que j'avais mangé ses tartines. »

**Escarbille rentre.** Elle trouve le groupe chez elle. Si quelqu'un tient sa boîte, elle s'arrête net. Elle ne se bat pas : « C'est à moi. Enfin. C'est pas à moi. Mais c'est moi qui le garde. »
- Si **Mère Tison** est là (elle a suivi, ou elle est venue avec le groupe) : elle se met à pleurer, et c'est elle qui dit la vérité. « Il y a seize ans. Dans ce four-là. On avait entendu un grand coup sous la terre, la nuit où ils ont percé leur tuyau. Le matin, dans les cendres, il y avait un bébé. Tout chaud. Comme un pain. On l'a appelée Escarbille, parce qu'elle était sortie du feu. » Escarbille ne savait pas. Laisse un silence.
- Si Mère Tison n'est pas là : le bonnet roussi dans la boîte et la date sur les tuyaux neufs (seize ans) suffisent à des joueurs attentifs. Escarbille dit seulement qu'on l'a trouvée « dans un four » et qu'on ne lui a jamais dit lequel.
- **Le serment** : Frère Cendrin, s'il est là, ou un personnage qui réussit Religion difficulté 13, se rappelle la fin de la vieille prière des fondateurs que Cendrin récite à moitié depuis toujours : « Gardez-la jusqu'à ce qu'une étincelle revienne la chercher. » Escarbille est l'étincelle.
- **La main** : si on la touche, sa main est chaude comme une pierre de foyer, et on sent un battement très lent, qui n'est pas le sien.
- Ce qu'elle veut, maintenant qu'elle sait : « Alors c'est mon vieux. C'est pour ça qu'il m'appelle. » Elle veut toujours ouvrir la porte, plus que jamais. Elle demande au groupe de l'aider, pas de la suivre : « J'ai besoin de quelqu'un qui reste debout si je tombe. »

**L'attaque.** Pendant qu'on parle, **Monsieur Bouton** (ou un autre, s'il est mort : un pigeon de la Chancellerie au collier d'argent) a suivi le groupe. Les hommes de Grisaille entourent la cour : **Brosse** (ou Brossette), **malfrat** (fiche « Tough »), et trois autres **malfrats**, deux **éclaireurs** (fiche « Scout ») sur le toit à moitié écroulé, et deux **bandits** (fiche « Bandit ») qui jettent des torches sur les étagères de pots pour enfumer le four. Ils veulent la boîte, et la fille.
- Le feu : à partir du deuxième round, les étagères brûlent (cases marquées sur la carte) ; qui y entre ou y finit son tour prend un dé six de dégâts de feu. La fumée gêne la vue dans la cour (zone légèrement obscurcie).
- **Escarbille** ne frappe toujours pas, mais elle agit : une fois par round, elle marche dans le feu en riant pour en sortir quelqu'un, ou elle souffle une bouffée de fumée chaude sur un ennemi, qui a désavantage à sa prochaine attaque. Si Pipette est là, Escarbille la protège d'abord.
- Le toit à moitié écroulé : les éclaireurs y sont à couvert ; on y monte par les étagères (Athlétisme, difficulté 12), ou on fait tomber un pan entier sur eux (une action, Force difficulté 14 en tapant sur la poutre maîtresse ; un dé six de dégâts contondants à qui est dessus, et il tombe).
- Les voyous fuient si Brosse et deux autres malfrats tombent. Un prisonnier parle facilement maintenant que les choses tournent mal (Intimidation ou Persuasion, difficulté 10) : « Le greffier va au Conseil des Clés dans trois jours, avec des preuves contre vous. Et la Chancellerie garde la dernière clé dans une cage, en bas, devant une porte. »

## Fin du chapitre (10 minutes)

Lieu `four_abandonne` ou `forge_des_compagnons`, musique `braise_theme` puis `victoire`.

Les voyous en fuite ou ficelés, le feu éteint (Escarbille l'éteint en posant les mains dessus, ce qui la fait tousser et rire). Si la vanne des Cheminées a été ouverte, on entend au loin les Compagnons hurler de joie : les forges reprennent, toute la nuit le quartier résonne de marteaux.

**La Clé de Cuivre.** Mère Tison la décroche de son cou. « J'ai jamais su ce qu'elle ouvrait. Si c'est pour que le vieux d'en bas ait moins froid, il peut bien l'avoir. » À qui la donne-t-elle ? Aux personnages ou à Escarbille : c'est aux joueurs de le lui demander, et à elle de choisir selon ce qu'ils ont fait de la Clé d'Airain. Si le groupe veut la garder, elle la leur donne : « Vous, au moins, vous ne la vendrez pas. »

Ce que le groupe doit avoir compris : la Chancellerie vole la chaleur d'un dieu endormi sous la ville ; Escarbille est une étincelle de ce dieu ; la quatrième clé est à la Chancellerie, dans une cage devant la porte ; dans trois jours, au **Conseil des Clés**, Grisaille va accuser le groupe en public, avec ses fausses preuves. Il faut des vraies preuves, et il n'y en a qu'à la Chancellerie.

Récompenses : les vingt pièces d'or de Mère Tison pour les oxydeurs ; un **anneau de chaleur** (fiche « Ring of Warmth ») qu'elle a forgé jadis et jamais porté (« Il fait trop chaud chez moi, d'habitude ») ; Martel, si on l'a consolé, donne son vieux marteau de rechange, une **arme +1** (fiche « Weapon, +1, +2, or +3 ») : un marteau de guerre ou un marteau léger, au choix ; sur les voyous, trente pièces d'or. Accorde le niveau 4 au groupe (`niveau`) à la fin de ce chapitre.

## Échelle de difficulté

- **Trois personnages ou moins** : un seul oxydeur dans la forge ; dans les conduits, un seul méphite ; au four, un malfrat et un éclaireur de moins.
- **Quatre personnages de niveau 3** : comme écrit.
- **Cinq personnages, ou niveau 4** : un troisième oxydeur ; un deuxième magmin dans les conduits ; au four, Brosse est accompagné d'un **espion** (fiche « Spy ») au lieu d'un éclaireur, qui vise Escarbille.
- Si un combat tourne mal par malchance : les Compagnons arrivent avec des marteaux, Mère Tison en tête ; ou Martel, qui a quitté son poste pour la première fois en mille ans, surgit du trou du four, la barbe en feu.

## Minutage

Si à une heure de jeu le groupe n'est pas descendu dans les conduits, les oxydeurs remontent en plein jour et Mère Tison, folle de rage, ouvre la trappe elle-même. S'ils traînent dans les conduits, Martel les envoie au four : « La petite flamme a peur, ce soir. Martel l'a sentie. »
