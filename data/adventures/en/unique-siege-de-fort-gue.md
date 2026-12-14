# The Siege of Fordkeep

Original adventure for one evening of two and a half to three hours, for 3 to 5 characters of level 7 to 8; scaling instructions at the bottom. Tone: an epic siege, a small castle and a stone bridge to hold for one night and one dawn against a horde, night missions to choose from, an enemy general one can talk to, and a decision the queen herself will have to honor. Creatures: SRD 5.2 only, with their bestiary stat block in parentheses.

## The essentials for the GM

**Fordkeep** is a small castle of grey stone on the north bank of the **Sauvelle**, at the bottom of the Royal Vale. It guards the only stone bridge of the lower river: four lanes wide, a **barbican** with two round towers at the south end, a **portcullis** at the north end. Whoever holds the bridge holds the road to Highwall. The castellan, **Dame Bérangère of Fordkeep**, has only twenty-four soldiers, four veterans and a bell.

For ten days a horde has been coming down from **the Dry Lands** through the Bounds Pass: **the Horde of Ashes**. Four hundred hobgoblins, bugbears, ogres, a hill giant and a wyvern. But behind the warriors roll wagons: the old, the little ones, the sick, the cooking pots. The Horde is not an army of conquest, it is a people in flight. Their valleys, at the foot of **the Ashen Heights**, have grown too hot: the springs boil, the ground smokes, the herds die of thirst. Something very old is turning over under the mountain (it is Ardéon, the Dormant of fire, but nobody here knows that).

The Horde has two heads:
- **General Ashka Red-Hand** wants land and water before winter, not a slaughter. She knows the queen's army arrives in two days, and that a pitched battle would kill her people.
- **Grumak**, the hill giant, war-chief of the ogres and the bugbears, wants plunder, fire, and Ashka's place. He has tamed the wyvern with sides of beef. For him, burning Fordkeep is proof that he is right.

Tonight Grumak has forced Ashka's hand: the Horde attacks. The heroes arrive at Fordkeep in the afternoon, sent by the Seneschal of Highwall with a letter from the queen. The royal army is two days away. The reinforcements of Baron Hugues de Griffemont, promised for yesterday, are "delayed". They must hold for one night and one dawn.

The heart of the adventure is the night (scene 2): the heroes choose one mission out of three, and what they do not do weighs on the dawn. And at the end, a decision: drive the Horde back to its burning valleys, or offer it the empty lands of Corbelle in the queen's name. Push toward no choice.

## Non-player characters

- **Dame Bérangère of Fordkeep**, the castellan, fifty, square-built, grey hair cut short, a white scar on her chin, a mail shirt over a woollen dress. Deep, steady voice that never rises. Tic: "We hold." She wants to keep her bridge and bring her soldiers home alive; she does not like hobgoblins (her father died fighting a band of them, thirty years ago), but she is fair. A **Guard Captain** (stat block "Guard Captain").
- **The garrison**: twenty-four **guards** (stat block "Guard") and four **veterans** (stat block "Warrior Veteran"), among them old **Sergeant Mauclerc**, who chews tobacco and counts everything out loud. They are not on the map: they hold the battlements, shoot, and die off screen. Keep their number (see the siege count).
- **Master Fulbert Grêlon**, the storm scholar of Clearpeak, nervous, covered in notebooks, a barometer around his neck, a kite on his back and mud up to his knees. Tic: "Fascinating!" He has been stuck at Fordkeep for a week: he is measuring the tide that climbs the Sauvelle further than ever, up to the bridge, fifteen leagues from the sea. He wants to understand, and he has a theory: "the balance of the Dormants". In the east, something hot is waking and pushing people out; in the west, something cold answers through the sea. He has worked out the hour of the **tidal bore** (a great tide wave that runs up the river): tomorrow, a quarter past six, right at dawn. He does not fight.
- **Ludovin Clairsoufflé**, a glass merchant from Meltbrow, round, red-faced, smoked-glass spectacles on his forehead, two oxen and a wagon of bottles packed in straw. Tic: he taps his crates while counting. He crossed the Dry Lands just ahead of the Horde and is camped at the Alder Ford, upstream, because the bridge is closed. He saw the valleys smoking with his own eyes. A **commoner** (stat block "Commoner").
- **General Ashka Red-Hand**, a hobgoblin, tall, lean, rust-coloured skin, her right hand dyed red to the wrist (the mark of her people's chiefs), dull plate armor and a cloak made of twenty banners sewn together. Hoarse voice, short sentences, perfect Common. Tic: "How much water?" (she thinks in water, in days and in mouths). She wants a land for her people before winter, and she despises Grumak without being able to do without him: half the Horde follows him. A **Hobgoblin Captain** (stat block "Hobgoblin Captain").
- **Grumak**, a hill giant, four meters of lard and muscle, armor made of barn doors nailed together, a whole oak for a club, a necklace of stolen chapel bells that jingle when he walks. A huge voice, pleased with itself. Tic: he laughs before every sentence, "Ho!". He wants plunder, to burn the fort, and Ashka's cloak. He is not stupid when it comes to hurting people. A **Hill Giant** (stat block "Hill Giant"), tougher than usual: 150 hit points, armor class 15.
- **Skygnaw**, Grumak's wyvern, grey and green, one torn wing, an iron ring around its neck. It obeys only meat and Grumak. A **Wyvern** (stat block "Wyvern").

## Places (identifiers for `lieu`)

`fort_gue`, `camp_des_bucherons`, `gue_du_bois`

The `fort_gue` is Fordkeep itself: the courtyard to the north, the curtain wall and its wall-walk above the river, the bridge gate under the portcullis, the bridge, the barbican at the south end, and the south bank, the muddy fields where the Horde attacks. The bridge portcullis is open at the start. The barbican gate is only two squares wide, between its two piers.

The `camp_des_bucherons` is here the Horde's camp, on the south bank, half a league from the bridge: an old camp of the Highcut Company, who came to cut wood for the queen and ran off three days ago. The Horde took it as it was. The big striped tent is Grumak's; the pile of logs is the trees felled for the **great ram**; the pitch barrels are the loggers' pitch, which Grumak wants to throw burning onto the fort. The loggers' animal pits are still there, and the Horde does not know about them. Ashka's tents and the families' are further off, beyond the map. Do not say the map's name. At the start of scene 2, if they go there, write `[CARTE] {"objets": [{"nom": "coffre de Brunehaut", "retire": true}, {"nom": "aiguille du coffre de Brunehaut", "retire": true}, {"nom": "cage du chien clignotant", "retire": true}, {"nom": "filet à fées (ouest)", "retire": true}, {"nom": "filet à fées (est)", "retire": true}]}`: none of that is here.

The `gue_du_bois` is here the Alder Ford, two leagues upstream of the bridge: a causeway of flat stones across the Sauvelle, in the woods. The crate by the road (object "caisse de cierges") is here a crate of Ludovin's glassware, full of bottles in straw. The river, wide and shallow here, flows from north to south on the map; the west road comes from the Horde's bank.

## The siege count (the night and the garrison)

Keep two counts yourself and say them often, through Sergeant Mauclerc's voice or Dame Bérangère's.

**The hour.** Scene 1 begins at sunset, at seven in the evening. The night lasts from nine o'clock to five in the morning: a mission of scene 2 takes the whole night, or half of it if the group splits (see scene 2). Dawn, and the assault, at six. Fulbert's tidal bore at a quarter past six, during the final. The queen's army: the day after tomorrow. Say the hour at each change of scene, and ring the `cloche` at each hour of the night.

**The garrison.** Twenty-four guards at the start (the four veterans and Dame Bérangère count apart, and fall only if you decide so). What brings it down is written in each scene. At the final:
- **Sixteen or more**: the crossbows of the wall-walk shoot every round (see scene 4), and Dame Bérangère comes down to fight on the bridge.
- **Eight to fifteen**: the crossbows shoot every other round; Dame Bérangère holds the bridge gate.
- **Fewer than eight**: nobody shoots; Dame Bérangère and the veterans hold the courtyard, and that is all.

## Scene 1 — The first assault (35 minutes, fight)

Place `fort_gue`, ambiance `village_soir` then `bataille_geants`, music `tension` then `guerre_geants`.

On the world map, before anything else: `[MONDE] {"lieu": "Fort-Gué"}`, and the **Map of the Royal Vale** if the party does not already have it (a huntsman's map on fine parchment, nailed to the guard hall's wall, which Dame Bérangère lets them take): `[MONDE] {"carte": "Carte du Val-Royal"}`.

Opening: Seneschal Gautier de Merle hired the characters at Highwall three days ago. He gave them a **letter from the queen** to carry to Fordkeep, and he pays them five hundred gold pieces each to "hold the bridge with Dame Bérangère until the army arrives". The letter, sealed with the queen's great grey wax, says in three lines of Queen Ermengarde's shaky hand: "Those who carry this speak for me at Fordkeep. What they promise, I will keep. Hold the bridge. E." (The queen is old, and she has learned to trust quickly.)

The characters reach the castle courtyard in mid-afternoon. Dame Bérangère reads the letter twice, folds it, and says: "We hold." She sums things up while walking, without stopping:
- The Horde is camped on the south bank, half a league off. It has a ram, ladders, ogres, "a giant, and some filth that flies".
- A messenger of the Baron of Griffemont came by yesterday: the baron's men are "delayed at the crossing of the Vionne, in flood". Dame Bérangère adds, without expression: "It has not rained for twelve days." The messenger wore a grey glove embroidered with a claw. That is all anyone will learn.
- Master Fulbert runs from one crenel to the next with a graduated staff planted in the mud. He tells the heroes, if they listen, about the tide that climbs up to here, and about tomorrow morning's tidal bore. If he has already met the heroes at Clearpeak, he hugs them: "Fascinating! You again!"

At sunset, a horn sounds on the south bank (`cor_chasse`). The Horde's drums begin. The garrison runs to the battlements. Dame Bérangère sends the heroes to the **barbican**, at the south end of the bridge: "That is where they strike first. If it falls, we fight on the bridge."

Omen (if the table plays with the Dormants): the Sauvelle, under the bridge, steams gently in the cold evening. Fulbert dips a finger in it: "Lukewarm. In winter. And salty. Both at once. Fascinating." `[EVEIL] {"presage": "La Sauvelle fume, tiède et salée à la fois, sous le pont de Fort-Gué"}`

**The assault.** It is still light enough to see. On the muddy fields of the south bank, the Horde advances behind its mantlets. What attacks the barbican:
- **The ladders.** Two siege ladders rise against the barbican towers, west and east. Four **hobgoblins** (stat block "Hobgoblin Warrior") climb each one, led on each side by a **bugbear stalker** (stat block "Bugbear Stalker"). A hobgoblin who climbs takes one round to reach the top of the tower, and on the next round it jumps down into the barbican passage, behind the gate (place its token). To topple a ladder: an action at its foot, on the south bank (Athletics DC 14), or from the top of the tower (a character climbs up by the inner stair: the player walks their token onto the tower's squares, where they have half cover behind the battlements and see the whole south bank; from there, Athletics DC 12). Those on it fall (two six-sided dice of bludgeoning damage, Prone). `[CARTE] {"objets": [{"nom": "échelle d'assaut de l'ouest", "etat": "à terre"}]}` (and the same for the east). Fire burns a ladder in one round.
- **The ram.** The **Horde's ram**, an iron-shod trunk under a roof of wet hides, stands on the south bank road, in front of the barbican (it is painted on the map: it does not move there, tell its advance). It rolls toward the gate, pushed by three **ogres** (stat block "Ogre") and led by a **hobgoblin captain** (stat block "Hobgoblin Captain"), Captain **Vrask**, who bellows the cadence. It takes two rounds to reach the gate (`coup` at each step of the ogres). After that, each round in which at least two ogres push it, it strikes the gate (`coup`, `bouclier`). At the third blow, the gate gives way: `[CARTE] {"objets": [{"nom": "porte de la barbacane", "etat": "brisée"}]}`. The hide roof does not burn easily: it takes pitch, oil, or a fire spell of level 3 or higher. Burned or broken (the trunk has 60 hit points, armor class 15), the ram is done; cover it with its wreckage: `[CARTE] {"objets": [{"nom": "bélier de la Horde", "retire": true}, {"nom": "débris du bélier", "genre": "caisse", "etat": "brisée", "case": [11, 13], "taille": [2, 2], "echelle": 1.4}]}`.
- **The second wave.** At the start of the third round, four more hobgoblins and two **bugbears** (stat block "Bugbear Warrior") come out from the mantlets and run for the gate (`cor_chasse`).

Aim for a Moderate fight. The garrison deals with the rest of the Horde, off the map: volleys of arrows fall everywhere without aiming at anyone (describe them, do not roll them).

- **A sortie.** Open the barbican gate to go and burn the ram: the most heroic and most dangerous idea. `[CARTE] {"objets": [{"nom": "porte de la barbacane", "etat": "ouverte"}]}`. A character can fetch a **pitch barrel** from the courtyard (object "tonneaux de poix", to the north: too far during the fight, except with Fly, Dimension Door or a fast horse); simpler, Dame Bérangère had two carried into the barbican passage before the assault, if someone thinks to ask her.
- **Captain Vrask.** His aura makes his allies dangerous around him: bringing him down breaks the momentum of the assault. If he falls, the hobgoblins still standing step back and fight while retreating.
- When the ram is destroyed and the captain down, or after six rounds, the Horde sounds the retreat (`cor_chasse`, three times). The ogres go back dragging their dead.

Count: if the barbican gate gave way, the garrison loses four guards; if a hobgoblin reached the bridge beyond the barbican, two more. If the ram was not destroyed, the ogres leave it in front of the barbican, under the arrows: they will come back to push it at dawn.

At nightfall, Dame Bérangère gathers the heroes in the guard hall, around a lantern and a map scratched into the table with a knife.

## Scene 2 — The night of three roads (45 minutes, your choice)

Place `fort_gue`, ambiance `silence`, music `mystere`. Then the place of the chosen mission (written at the start of each).

In the guard hall, Dame Bérangère puts three things on the table, and says she has men for only one of them, and barely. Tonight the heroes have time for only one mission with the whole group. They can split up to do two: each then takes only half the night, but each half of the group faces half of the planned enemies (rounded up), and nobody comes to help. The characters can take a short rest during the night, whatever the mission. No long rest: nobody sleeps during a siege.

What each one says:
- **Dame Bérangère**: "Their camp. Their pitch, their great ram, their ladders. If that burns, the dawn will be gentler."
- **Sergeant Mauclerc**: a scout saw bugbears and wolves going up the south bank, upstream. "The Alder Ford. If they cross, they fall on our backs at dawn. Through the water gate, I'd wager."
- **Master Fulbert**, in a low voice: he questioned a young wounded hobgoblin taken prisoner during the assault. "They are not coming for us. They are fleeing. Their springs boil. The General did not want to attack. Someone should talk to her. Under a white flag. And with that letter."

What the heroes do not do weighs on the dawn (see scene 3). If nobody goes to the ford, Dame Bérangère sends two veterans and six guards: only four guards come back (the garrison loses two guards, and the veterans come back wounded), and only one stalker is stopped.

### First road: the sortie to the camp

Place `camp_des_bucherons`, ambiance `camp_bucherons`, music `marche_nocturne` then `combat`.

They cross the Sauvelle by boat through the water gate, go up the south bank in the dark, and enter the camp by the western edge. The camp is half asleep: fires, hoarse songs, drums falling silent one by one. The Horde has set on watch six **hobgoblins** (stat block "Hobgoblin Warrior"), two sniffing **worgs** (stat block "Worg"), and a **hobgoblin captain** (stat block "Hobgoblin Captain") by the command table. Two **ogres** (stat block "Ogre") snore at Gros-Fût's bed.

- **Quietly**: a group Stealth check DC 14 to get to the pitch wagons; the worgs have a keen nose (if they are within six squares, DC 17). A Silence spell, an Invisibility, a Pass without Trace change everything.
- **What to burn**: the pitch barrels (objects "tonneau de poix", "tonneau de poix de l'est", "tonneau de poix du sud"; a pierced and burning barrel covers two squares with fire: `[CARTE] {"objets": [{"nom": "tonneau de poix", "etat": "brisé"}]}`), and the stacked logs of the great ram (an action with fire and pitch, or a fire spell; they burn after two rounds). Both is a full success; one of the two is a half.
- **The animal pits** of the loggers are still there, hidden under branches (Investigation DC 15, or a white rag tied to the next tree, the loggers' sign, which the Horde does not know). One can lure an ogre into one: a fine idea.
- **If the alarm sounds** (`cor_chasse`): aim for a Low fight, against the watch, the worgs, the captain and the two ogres who wake up on the second round. On the fifth round, Skygnaw the wyvern lands on Grumak's tent (`rugissement_dragon`): it is time to leave. Grumak himself does not come out of his tent; he can be heard laughing: "Ho! Burn, burn! At dawn, I'm the one who burns!"
- In Grumak's tent, if they go in: a heap of plunder from the villages of the Bounds Pass (two hundred silver pieces, cauldrons, a chapel bell) and a big leather sack closed with a chain: his treasure, and he sleeps next to it.

### Second road: the Alder Ford

Place `gue_du_bois`, ambiance `foret_nuit`, music `tension` then `combat`.

Two leagues of woods in the night, along the north bank. At the ford, Ludovin Clairsoufflé's wagon, his oxen, and the merchant himself, sitting on a crate of bottles, a crossbow he cannot hold on his knees. He has seen yellow eyes on the other side of the river, and he did not dare to sleep. He describes the smoking valleys at the foot of the Ashen Heights, "like a pot someone forgot to take off the fire".

An hour later, they cross: four **bugbear stalkers** (stat block "Bugbear Stalker"), four **bugbears** (stat block "Bugbear Warrior"), four **worgs** (stat block "Worg") and an **ogre** (stat block "Ogre") carrying axes and a rolled rope ladder. They come along the west road and cross the causeway.

- Aim for a Moderate fight. The heroes have time to prepare: hide under the old oak, behind the stump, on the southern islet; stretch a rope across the causeway; ready a spell. Ludovin's crate makes good cover; if he sees it broken, he weeps. He does not fight, but he throws empty bottles with surprising accuracy.
- The causeway is narrow: on both sides, the water is waist-deep (difficult terrain). The bugbears like to grab someone and drag them into the water.
- A stalker who sees the fight going badly runs off downstream to finish the mission alone. Let the table catch it or not: if it escapes, it counts as a stalker at the winch, at dawn.
- On the ogre: a coil of rope, two axes, and a charcoal drawing on a hide: the fort, the water gate, and a cross on the portcullis winch. The plan is clear: get in by the water, jam the portcullis open, open the bridge gate to the rest of the Horde.

If the heroes bring Ludovin and his oxen back to the fort, he offers the group the best he has (see the end).

### Third road: the parley

Place `camp_des_bucherons`, ambiance `camp_bucherons`, music `mystere`.

They go out under a white flag, in the middle of the night, through the barbican. A hobgoblin sentry shouts, then falls silent. Half an hour later, the heroes are led, without their weapons if they accept (Ashka does not insist about spells: "I trust you for one hour."), to the Horde's campfire. Ashka waits for them standing, two guards behind her. Further off, near the stacked logs, Grumak sits on the ground, which still puts him at the height of a standing man, and listens while gnawing a beef bone.

What Ashka says straight away: her people, the boiling springs, the dead herds, the thirsty children. "We do not want your castle. We want water. How much water do you have?" She knows the queen's army is two days away. She knows Grumak will attack at dawn, with or without her, and that half the Horde will follow him.

Do not make a single Persuasion roll. Count what the heroes bring her:
- **The truth**, without threats: the queen's army, the number of soldiers, what will happen in two days (Insight DC 13 on her side: she knows when she is lied to).
- **Something concrete**: a land, water, the queen's word with the letter (Ashka has her scribe read it to her twice). The empty lands around Corbelle Keep, two days from here, are the best example; Dame Bérangère knows them, Fulbert too.
- **Respect**: listening to her story, asking her full name, not threatening her in front of Grumak. Fulbert, if he came, confirms in a passionate tone that the Ashen Heights are getting hotter, and Ashka looks at him with interest for the first time.
- **A gesture**: healing the camp's sick children (there are a dozen, burning with fever after days without clean water; one healing spell per group of four, or Lesser Restoration, or Purify Food and Drink on their barrels).

Result:
- **Two out of four**: she cannot stop Grumak, but she will not follow him. "When he is on your bridge, I will sound my horn. What is left of the Horde will do as I say." In the final, she turns on him (see scene 4).
- **Three or four out of four**: in addition, she holds back her own hobgoblins at dawn (the dawn assault loses its hobgoblins), and she tells the heroes what Grumak is preparing: the bugbears at the Alder Ford, the portcullis winch, the wyvern. The heroes still have time to warn Dame Bérangère: the winch will be guarded (see scene 3).
- **Fewer than two**: she sends them back politely. Grumak stands up, and laughs: "Ho! At dawn, little ones."

Grumak may try to break the truce: if he hears talk of peace too long, he stands up and walks toward the heroes. Ashka steps in his way, her hand on her sword: "Not under my flag." He backs off, this time. The heroes have seen what they will have to beat.

## Scene 3 — The dawn assault (30 minutes, fight)

Place `fort_gue`, ambiance `bataille_geants`, music `guerre_geants`.

Six o'clock. A grey mist rises from the lukewarm river. Then the drums, all together, and a huge laugh on the south bank: "Ho!" Grumak is there, standing in the middle of the fields, out of crossbow range, a heap of rocks and carcasses at his feet.

Before starting, reset the map: the barbican gate closed if it held (or broken if it gave way in scene 1), the two ladders in place, the portcullis open. If the ram was not destroyed in scene 1, it is still in front of the barbican: have two ogres push it. If it was destroyed but the logs of the great ram did not burn tonight, the Horde has built a new one: take the wreckage away and put the ram back, `[CARTE] {"objets": [{"nom": "débris du bélier", "retire": true}, {"nom": "bélier de la Horde", "genre": "charrette", "case": [11, 13], "taille": [2, 2], "peint": true}]}`, and have two ogres push it.

The heroes take up positions where they like: barbican, bridge, bridge gate, wall-walk. Dame Bérangère holds the bridge gate with two veterans. What attacks, all at the same time:

- **The hobgoblins**: a **hobgoblin captain** (stat block "Hobgoblin Captain") and eight **hobgoblins** (stat block "Hobgoblin Warrior"), by the ladders and by the barbican gate, like last night. If Ashka holds them back (three out of four at the parley), they do not come: remove them, and the Horde has only Grumak's people.
- **Skygnaw, the wyvern** (stat block "Wyvern"), dives at the wall-walk from the first round (`rugissement_dragon`): it attacks whoever shoots at it, or whoever is alone on the battlements, then climbs back to thirty meters. It likes to seize a soldier in its claws and drop him into the river. When it falls below half its hit points, it flees to the south bank: it will come back in the final with what it has left. If it dies here, all the better.
- **The winch.** On the second round, two **bugbear stalkers** (stat block "Bugbear Stalker") and two **worgs** (stat block "Worg") come out of the water through the water gate, behind the fort, and run to the **portcullis winch** to break it with the portcullis open: once broken, the bridge gate can no longer be closed. They need two rounds at the winch, undisturbed. If the heroes stopped the bugbears at the ford, only one stalker comes, and only if it escaped; if Bérangère sent her veterans there, a single stalker. If Ashka told of the winch, two guards wait for them: they hold one round longer.
- **The pitch.** If the camp's pitch did not burn tonight, Grumak's archers shoot fire arrows: on the third round, the guard hall catches fire (`feu`). It takes two guards and half the night to put out: the garrison loses two more guards, and the smoke hampers the wall-walk (reduced visibility, disadvantage on shots from the east) until the end of the siege.
- **Grumak's rocks.** Once per round, on initiative 10, Grumak throws a rock or a cow carcass (his ranged attack, the one on his stat block) at whatever annoys him most: a hero on the wall-walk, the barbican, or the wyvern if it gets in his way. He is too far to be hit in melee; one can shoot at him, and every point of damage dealt to him now counts in the final.

Aim for a fight between Moderate and High, depending on the night: with all of this, it is High; each successful mission removes a piece of it. Grumak does not count in the fight: he is one more danger, not an enemy who can be beaten here.

- **The portcullis.** It closes with an action at the winch (`porte_grince`): `[CARTE] {"objets": [{"nom": "herse du pont", "etat": "fermée"}]}`. Closed, it cuts the bridge off from the fort: whoever is to the south is alone on the other side. When the winch is broken, the portcullis stays where it is; dropping it by hand takes Athletics DC 18, or three people and an action each, or a blow dealing twenty damage to the chain.
- **The oil cauldron**, near the bridge gate, pours through the murder hole onto the gate passage: an action, and each creature in the bridge gate passage makes a Dexterity saving throw DC 13, four six-sided dice of fire damage, half on a success. Once only.
- **The crossbow rack**, in the courtyard: whoever wants a heavy crossbow takes one.
- **The alarm bell**, in front of the guard hall: ring it (`cloche`) to call the guards of the wall-walk to a point of the courtyard. They hold an enemy for one round.

The assault stops when the hobgoblins and bugbears are down or fleeing, and the wyvern has gone. Count: if the barbican fell during the dawn, the garrison loses four guards; if an enemy got past the bridge gate, four more.

Then Grumak has had enough. He throws his last rock, picks up his club, waves to his ogres. The bells of his necklace jingle. He walks toward the bridge.

## Scene 4 — The bridge (35 minutes, final)

Place `fort_gue`, ambiance `bataille_geants`, music `boss`.

The day rises behind Grumak. He comes across the south bank, then into the barbican (if need be, he tears the gate off with one shoulder: `[CARTE] {"objets": [{"nom": "porte de la barbacane", "etat": "brisée"}]}`), then onto the bridge, with his people. He wants to get through the bridge gate and burn the courtyard. He laughs: "Ho! Little bridge, little castle, little people!"

- Enemies: **Grumak** (stat block "Hill Giant", 150 hit points, armor class 15, minus what was dealt to him at dawn), three **ogres** (stat block "Ogre"), four **bugbears** (stat block "Bugbear Warrior"), and **Skygnaw** (stat block "Wyvern") if it survived, with the hit points it has left. Aim for a High fight.
- **Ashka.** If the parley worked (two out of four or more), on the second round a deep horn sounds on the south bank (`cor_chasse`). Ashka comes running across the fields with six **hobgoblins** (stat block "Hobgoblin Warrior"): she falls on the bugbears and on the southernmost ogre, at Grumak's back. Grumak howls with rage, and spends a round turning toward her. Ashka and her people fight for real: play them yourself, without letting them win in the heroes' place. She does not attack Grumak herself: "It is your bridge. It is yours to hold." Without a parley, Ashka watches from the south bank, on her horse, and does not move.
- **The garrison.** Depending on its count (see the siege count), the crossbows of the wall-walk shoot on initiative 0: a volley on one enemy of the heroes' choice, who takes two ten-sided dice of piercing damage (no roll). Dame Bérangère fights on the bridge or holds the gate: she lets no one through while she stands.
- **The bridge.** Four squares wide, no parapet on the water side. The river is deep and fast: whoever falls in swims (Athletics DC 13), otherwise the current carries them three squares east (`eclaboussure`). Grumak loves to sweep the bridge with his club: whoever is prone at the edge of the bridge can slide into the water.
- **Fulbert's tidal bore.** At a quarter past six, at the start of the fourth round, Fulbert shouts from the wall-walk: "Now! Now! Fascinating!" A great tide wave runs up the Sauvelle from east to west, as tall as a man, dirty, salty, and passes under the bridge with a sound of thunder (`tonnerre`, `eclaboussure`). Each creature on the bridge, or within one square of the edge, makes a Strength saving throw DC 13 or falls Prone; those already in the water are carried six squares west and rolled over (two six-sided dice of bludgeoning damage). If the heroes know the hour (they listened to Fulbert), they can prepare the moment: push Grumak to the edge of the bridge just before, for example. A giant prone at the edge of the bridge, shoved (Athletics against him, with advantage during the bore), falls into the Sauvelle: the wave carries him off, he comes out a hundred meters further on the south bank, dazed, and does not come back before the end of the fight. That is a victory that counts.
- **The portcullis.** If it is closed and the winch intact, Grumak does not get through without lifting it (an action, he manages on the first try). Meanwhile, he is in the passage: the oil cauldron awaits him, if it has not been used.

Grumak fights until he drops below a quarter of his hit points. Then he throws his club into the river, shouts something in Giant, and flees toward the Dry Lands with what is left of his people. The ogres follow him. The wyvern, without him, flies off toward the mountains. Let the table chase him or not; if he falls for good, the bells of his necklace roll across the bridge.

## The decision (after the fight)

When Grumak is down or fleeing, the Horde stops on the south bank, within bowshot. Ashka (whether she fought with the heroes or only watched) steps alone onto the bridge, unarmed, her red hand raised. Dame Bérangère, next to the heroes, grips her sword. Fulbert, out of breath, holds his notebooks against his chest.

The heroes have the queen's letter: "What they promise, I will keep." It is theirs to decide. Push toward no choice: give each of them the floor, and let Ashka and Dame Bérangère speak.

- **Send them back.** The Horde goes back toward the Dry Lands, toward valleys that smoke. Ashka does not beg. "How much water, out there? None. We will come back, or we will die. Perhaps both." The queen's army arrives the day after tomorrow and pushes the Horde back to the Bounds Pass.
- **Offer them the lands of Corbelle.** The empty lands around Corbelle Keep, abandoned since the Night of the Crows, eighty years ago: fallow fields, cold springs, stone to build with. Ashka asks the price. The heroes set it: a tribute, hands for the harvests, warriors for the queen, the promise never to cross the Sauvelle in arms again, or something else. Dame Bérangère says what she thinks, bluntly: "My father's father fought them. And now I'll have neighbors with horns." Then: "We'll hold." The millers of Sauvelle Meadow, next to Corbelle, will not like it: say so. If the table played "The Watchers of Corbelle", the keep is at peace; otherwise, Ashka hears about its ghosts, and shrugs: "The dead do not drink."
- **Another idea.** Water and grain for the winter, and passage to another land; keeping hostages; asking the queen's opinion first (Ashka waits two days, below the bridge, without moving: she keeps her word); sending people to see what is heating up under the Ashen Heights. Reward what is generous and well thought out.

Whatever they choose, Grumak, fled or dead, no longer counts: the Horde follows Ashka.

## End (10 minutes)

Music `triste` then `victoire`.

Around nine o'clock, when it is all over, banners appear on the south-eastern hill: a silver claw on a grey field. The Baron of Griffemont's men arrive at a trot, clean, fresh, just in time to be late. Their captain salutes Dame Bérangère: "My lord regrets. The Vionne was in flood." Dame Bérangère looks at the dry road, and says: "Of course." Say no more. Nothing proves anything.

In the courtyard, they count the living. Sergeant Mauclerc counts out loud, and stops when he is done. Fulbert writes in his notebook, very fast: "One pushes, the other answers. Fire drives, the sea guards. Balance." He wants to go and see the Ashen Heights, "one day, with sturdy people".

Rewards: the five hundred gold pieces promised by the Seneschal to each, and five hundred more from the queen's hand, which will come with the army (`argent`). Dame Bérangère gives whoever held the bridge her grandfather's sword, a **Giant Slayer** (stat block "Giant Slayer"): "It was waiting for that one." In Grumak's leather sack, if he fell or if his camp was searched: four hundred gold pieces of plunder and **Gauntlets of Ogre Power** (stat block "Gauntlets of Ogre Power"). Ludovin Clairsoufflé, if he was saved at the ford, gives two **Potions of Healing** (stat block "Potion of Healing") in vials blown by himself, "the finest in Meltbrow". If Ashka receives Corbelle, she gives the heroes one of two **Sending Stones** (stat block "Sending Stones"): "If your queen needs us, speak. If we need water, I will speak." Record everything with `butin`.

Omen (if the table plays with the Dormants): the tidal bore does not quite go back down. In the evening, the water under the bridge is still salty, and gulls wheel above Fordkeep, fifteen leagues from the sea. `[EVEIL] {"presage": "Des mouettes au-dessus de Fort-Gué, et la Sauvelle reste salée"}`

Hook for what comes next: two days later, the army arrives, and with it a messenger from the Seneschal: Queen Ermengarde wants to see at Highwall those who gave her word. At court, the Baron of Griffemont is not there, and everyone notices. In the corridors, old folk whisper that the Sauvelle has never risen so high since the Crown of the Waterline was buried with Aubry the First, in the Crypt of Kings, and that "whoever wears it holds the river's level". On the Seneschal's board, in the castle bailey, new contracts are nailed up, and one of them asks for sturdy people to cross the Bounds Pass and go see, in the Lands, what is heating up under the Ashen Heights.

## Difficulty scaling

Go by the highest level on the cards and by the number of characters present. Benchmarks for four characters: level 7, Low 3,000 XP, Moderate 5,200, High 6,800; level 8, Low 4,000, Moderate 6,800, High 8,400. A hobgoblin is worth 100, a hobgoblin captain 700, a bugbear 200, a bugbear stalker 700, a worg 100, an ogre 450, Grumak 1,800 (closer to 2,500 with his 150 hit points and his armor), the wyvern 2,300. The first assault comes to 5,050 in all (Moderate at level 7); the sortie to the camp 2,400 (Low), the ford 4,450 (Moderate); the dawn 6,300 if no mission succeeded (High), around 4,500 after one successful mission; the final 6,950 with the wyvern unhurt (High).

- **Level 7**: as written.
- **Level 8**: at the first assault, a fourth ogre at the ram and one more bugbear on each ladder. At the ford, a fifth stalker and two more worgs. At dawn, a second hobgoblin captain on the ladders. In the final, two more ogres (five), Grumak has 180 hit points, and the wyvern comes back with all its hit points, whatever happened to it at dawn (it gorged itself on meat during the night).
- **Three characters**: at the first assault, only one ladder (the west one) and two ogres at the ram. At the ford, two stalkers and two bugbears. At dawn, the wyvern flees as soon as it has lost a quarter of its hit points. In the final, only two ogres, and Dame Bérangère fights on the bridge whatever the garrison count.
- **Two characters**: as for three, and in addition Captain Vrask does not come to the first assault, the dawn hobgoblins are four, and Ashka comes to the final even if the parley failed (she saw Grumak burn one of her own tents).
- **Five characters**: at the first assault, one more hobgoblin captain to the east. At the ford, two more worgs. In the final, one more ogre and two more bugbears.
- **If things go badly by bad luck**: Sergeant Mauclerc's veterans charge out of the bridge gate yelling and hold a square next to the hero who falls; Fulbert lets loose his kite loaded with firework powder into the wyvern's eyes; or the tidal bore arrives one round early (Fulbert was off by a quarter of an hour, and he is delighted).

## When a spell jumps a scene

At these levels, the characters have spells up to level 4: do not cancel them, give them another problem. What comes up often:
- **Fly, Dimension Door**: reaching the camp by air, dropping pitch on the ram, getting behind Grumak: very good. The wyvern flies faster than anyone and loves things that fly.
- **Fireball, Wall of Fire**: the ram, the pitch, the logs burn, and so do the hobgoblins. That is what they are for. At the parley, a fireball under a white flag means war to the end: Ashka will not forget it.
- **Banishment, Polymorph** on Grumak or the wyvern: it works, with their saving throw. A Grumak turned into a toad is the end of a fight; the ogres flee howling, and the heroes only have to decide for the Horde.
- **Stone Shape**: remaking the barbican gate, walling up the water gate, raising a crenel. Excellent: the garrison does not lose the guards of that gate.
- **Control Water**: making the ford impassable, or raising the Sauvelle under the bridge. It works; at the ford, the bugbears walk upriver to find another crossing, and arrive at dawn exhausted (one stalker at the winch instead of two).
- **Tongues, Detect Thoughts, Zone of Truth** at the parley: Ashka speaks Common, and she does not lie. She feels her thoughts being read (Wisdom, the spell's DC): if she notices, the respect is gone.
- **Sending**: the queen, the Seneschal or the army answer in twenty-five words; the army cannot go any faster. The Baron of Griffemont does not answer.
- **Scrying, Clairvoyance** on the camp: they see everything, the pitch, the logs, the families behind, the sick children. It is the best way to understand that the Horde is a people.

## Timing

If at forty minutes the first assault is not over, Captain Vrask falls to a veteran's bolt and the Horde sounds the retreat. If at an hour and a half the night is not over, dawn breaks earlier than expected: the Horde's drums tear the heroes away from their mission, and they ride back to the fort at a gallop. If at two hours and a quarter the dawn assault is not over, Grumak loses patience, calls back his people and marches on the bridge himself: the final begins. If at two hours forty-five Grumak still stands, the tidal bore arrives (Fulbert was wrong, or the day broke earlier), and Ashka, on her own initiative, sounds her horn.
