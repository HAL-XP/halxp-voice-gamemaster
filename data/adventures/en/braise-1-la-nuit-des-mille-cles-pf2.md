# The Ember Beneath, Chapter 1: The Night of a Thousand Keys (Pathfinder)

First chapter of an original campaign, played here with the Pathfinder 2e Remaster rules (the Pathfinder chapters cover levels 1 to 3 for now). One to two sessions of an hour and a half, for 3 to 5 level 1 characters (scaling at the bottom, for 2 to 5 characters, and for a table that starts at level 2). Rules: Pathfinder 2e Remaster. Creatures: the table's Pathfinder bestiary (names to put in `fiche`, written here as the English name followed by the level), and stat blocks specific to this chapter, given below (Grisaille's men and the traps), built with the creature and hazard creation tables of GM Core.

## The party's level (read this first)

This chapter opens the campaign: the characters are new, level 1. At launch, look at how many characters are present and set each fight with the GM Core encounter budget and the "Difficulty scaling" section. A creature's XP by its level relative to the party: -4: 10 XP, -3: 15, -2: 20, -1: 30, same level: 40, +1: 60, +2: 80, +3: 120. For four characters: trivial 40, low 60, moderate 80, severe 120, extreme 160; add 20 XP to the moderate budget for each extra character (10 to trivial, 15 to low, 30 to severe), and subtract them for each missing character. No creature above party level +3. If the table starts higher, change nothing in the story, only adjust the fights. Each character starts the session with 1 Hero Point.

## The campaign in four sentences (GM secret)

A thousand years ago, Ardéon the Smith, god of fire and craft, burned out from giving too much; his last **Ember** sleeps beneath Clavière, the City of a Thousand Locks, behind a door with seven locks whose keys the city has kept without remembering why. For sixty years, the **Chancery of Keys** has secretly drunk the Ember's heat through brass pipes, the **Breath**, and sold it to the rich of the Hill. A street girl, **Escarbille**, whom the posters call the **Soot Hand**, is stealing the keys one by one: every night she dreams of an old chained giant who is cold, and she wants to free him. The Chancellor, **Ottilie Verrouard**, secretly lets her, because she wants the Ember for herself; her clerk, Lambert Grisaille, does the dirty work.

## The essence of the chapter for the GM

Tone of the campaign: cloak-and-dagger adventure, streets full of people, rooftops, automatons, humor, and a mystery scratching under the cobblestones. This is a family table: fright yes, horror no.

Tonight is the **Night of a Thousand Keys**, Clavière's great festival. The **Iron Key** of the Locksmiths' Guild is paraded through the streets; at midnight, during the **Dark Minute**, the whole city puts out its lights and locks its doors while singing a nursery rhyme. The Guild, short of hands, hires the characters to escort the key and guard the vault room tonight.

What will happen, whether the players like it or not:
- Escarbille steals the Iron Key during the Dark Minute, coming up through a Breath grate in the floor of the vault room. She hurts no one.
- **Lambert Grisaille**, the Chancery's clerk, has been ordered to bury the affair fast. During the procession, his homunculus, **Mister Button**, slipped a soot-blackened glove into a character's bag; Grisaille arrives with the Watch three minutes after the theft, "by chance," and has the party arrested.
- In the cells, Grisaille sends some of his men, disguised as guards, to "transfer" the prisoners before dawn: in plain words, to make them disappear. The characters must escape, and they get out over the rooftops.
- On the roofs, Escarbille comes to see them: she is sorry they are being blamed in her place. She does not tell everything, but she gives the lead for the next chapter.

Clues are not handed out freely: each is found by a player action (Seek, Recall Knowledge, Sense Motive…) and gives only one piece. No one says "Breath," "Ember," or "Ardéon" in this chapter, except Brother Cendrin at the very end, and even then only halfway.

## Non-player characters

- **Master Bastien Crochetout**, gnome, grand master of the Locksmiths. Talks very fast, tests every lock he passes, even other people's. Tic: "Hm-hm, pretty, pretty." He wants an escort for his key and, after the theft, the culprit's head. He pays ten gold pieces each for the night. Token type « artisan ».
- **Captain Mathurine Tourneclé**, of the Lock Watch. Four-word sentences, bone-dry humor. Tic: jingles her key ring before every order. She arrests the party because the evidence is there, but she thinks it is all going too fast. She does not fight the party: no stat block needed. Token type « capitaine femme ».
- **Lambert Grisaille**, clerk of the Chancery. Soft, stuffy voice, apologizes for everything. Tic: "Sorry, so sorry," with a sniff. He wants the case closed before noon tomorrow. He does not fight in this chapter; his Deception DC is 17 (Sense Motive is rolled against it). Token type « erudit ».
- **Mister Button**, a little winged thing of grey leather, two mother-of-pearl buttons for eyes, the size of a cat. He does not speak, he squeaks. He obeys someone not yet seen (Ottilie: only a mage can make a homunculus, and it shares everything it sees with its master). `fiche` "Homunculus" (level 0); in this chapter he spies and flees, he does not fight.
- **Escarbille**, the thief (the name means a cinder that flies from the fire). Sixteen, red hair that smokes a little in the cold air, hands always warm. Quick, cheeky voice, laughs at everything. Tic: blows on her fingers when she is nervous, and a thread of smoke comes out. She wants the key, and no harm to anyone. She never strikes and never lets herself be caught: treat her as a scene, not a fight. Her Stealth DC is 18, and fire does not frighten her. Token type « voleuse ».
- **Pipette**, eleven, boss of the Lamplighters (the children who light the street lamps). Street slang, nerve, runny nose. Tic: "Don't worry, I know a way through." She loves Escarbille like a big sister and will not betray her, but she hates injustice. Token type « fillette ».
- **Gaspard the Tomcat**, half-orc, roofer. Drawling voice, yawns, sleeps on the roofs. Tic: "Mmmh... over the top is shorter." He accepts payment in pies. Token type « artisan ».
- **Brother Cendrin**, old priest of the Cold Chapel, half-deaf, sings off-key, answers beside the point and then says something very true. Appears only at the end. Token type « pretre ».
- **The locksmith journeymen Odon and Gisèle**, two Guild guards, brave and not very bright, who stand watch with the party. During fights, they look after the crowd and Crochetout: they do not count toward the budget and do not strike in the players' place. Token types « garde » and « garde femme ».

## Places (identifiers for `lieu`)

`maison_des_cles`, `place_des_lanternes`, `cachot_du_guet`, `toits_de_claviere`, `rues_de_claviere`

## The city map

The party starts at the House of Keys with the **Plan of Clavière** (a festival map sold for a copper on Lantern Square, which Crochetout hands them with a wink: "So you don't get lost"): `[MONDE] {"carte": "Plan de Clavière"}` at the start of scene 1. It shows the quarters and gates of the city. At the end of the chapter, Pipette chalks the **Lamplighters' Plan** for them (the paths over the roofs and the shortcuts): `[MONDE] {"carte": "Plan des Allumeurs"}`.

## Scene 1 — The House of Keys (15 minutes)

Place `maison_des_cles`, ambiance `ville_fete`, music `fete_ville`.

Late on an autumn afternoon. Outside, the whole city is getting the festival ready: garlands of little tin keys, paper lanterns, the smell of roasting chestnuts. The **House of Keys** is a great hall of red stone, full of locks mounted on the walls like paintings. Master Crochetout greets the characters while running from one to the next.

- He explains the job: escort the Iron Key during the procession, from the House of Keys to Lantern Square and back, then guard the vault room until dawn with Odon and Gisèle.
- First he wants to see whether they have "the fingers and the head": this is the **trial of the three-lever chest**, in the Trial Workshop. A locked chest, three levers on the wall (iron, bronze, copper), and an engraved plate: "Iron rises when bronze sleeps. Copper sleeps when iron rises. The chest opens for whoever lets sleep what must sleep."
  - At the start, iron and bronze are down, copper is up. The solution: raise the **iron**, lower the **copper**, and leave the **bronze** alone, it is already asleep ("let sleep what must sleep"). The chest then opens by itself: the table follows the levers. You only change the lever that was touched, with `qui`: `[CARTE] {"objets": [{"nom": "levier de fer", "etat": "levé", "qui": "<the character>"}]}`. A stuck player can Recall Knowledge (Crafting or Society, DC 13): Crochetout whispers "Hm-hm. The bronze, now, it's asleep."
  - Waking the bronze (raising its lever) drops the **trial net** on whoever raised it (the ceiling trap, right in front of the levers; stat block below): the table plays it. If a player fumbles some other way, you can also set it off yourself, `[CARTE] {"objets": [{"nom": "filet de l'épreuve", "etat": "déclenché", "qui": "<the character>"}]}`. Crochetout bursts out laughing: "Failed! But hired anyway, we're short of people." The clue for anyone who looks: Seek, Perception check DC 14, or automatic success for anyone who says they look up: a rope net rolled up in the beams, right above the levers.
  - The chest can also be picked: Pick a Lock, Thievery DC 15, thieves' toolkit, two successes (a poor lock); a critical failure breaks a pick. Crochetout applauds even louder.
  - In the chest: a purse of twenty gold pieces (an advance on the pay) and a **minor healing potion** (it restores 1d8 Hit Points): "Festival nights, people get knocked about."
- The vault room, at the back, behind a heavy door: the **Iron Key** rests in a glass case, on the joined hands of a statue of the first master locksmith. Crochetout shows off the Guild's defenses, proud as a rooster: the floor is made of flagstones; those carved with a little key are safe, the others set off **poisoned darts** that shoot from the walls (stat block below). He also shows a brass grate in the floor that breathes warm air: "The Hill's warmth. The whole quarter has it. Too narrow for a cat."
- Clue, for anyone who touches the grate or crouches by it (Seek, Perception check DC 15; or Recall Knowledge with Crafting, DC 15): the grate is warm, its screws gleam as if they had been undone and done up again recently, and it is stamped with a little silver key, the Chancery's seal (Society DC 13 to recognize the seal).

## Scene 2 — The procession (20 minutes, first fight)

Place `place_des_lanternes`, ambiance `ville_fete`, music `fete_ville` then `combat`.

Night falls, a hundred street lamps light up (the Lamplighters shin up the posts with their poles), the crowd is enormous. The Iron Key, in its glass reliquary, is carried on a red cushion by Crochetout, surrounded by the party, Odon, and Gisèle. Behind them walks the pride of the clockmakers: **the Iron Knight**, a parade automaton in armor that salutes the crowd by raising its wooden sword.

- What can be noticed during the march (each player picks an exploration activity; one check each):
  - Seek, Perception DC 14: on a roof, a girl with red hair smoking in the cold air watches the key. When she sees she has been seen, she waves and vanishes behind a chimney.
  - **Mister Button** slips toward the party's bags: he rolls a Stealth check (+5, with a +2 circumstance bonus from the crowd) against each character's Perception DC; a character who said they were watching the bags Seeks instead (Perception DC 17). Whoever spots him sees a little grey winged thing hidden under a passer-by's coat, which darts toward the bags and then flies off. If no one sees it, this is when Mister Button slips the glove into a bag (pick the table's most "suspicious-looking" character, with humor).
  - Sense Motive, Perception DC 13: a sad little man in a clerk's coat follows the procession without ever looking at the key; he watches the Iron Knight and his pocket watch.
- On Lantern Square, in front of the bandstand, the Iron Knight stops, turns its head, and strikes. Someone has pulled the pin that held it in check. Initiative: a Perception check for everyone.
  - Creatures: `fiche` "Animated Armor" (level 2), in its **weak** version: it is a parade automaton, not war armor. Monster Core weak adjustment: AC 15, Fort +8, Ref +1, Will +2, Perception +4, HP 10; Strikes at -2 and damage at -2 (its parade sword, weighted with iron, counts as its glaive: +8, 1d8+2 slashing, reach 10 feet; gauntlet +7, 1d6+2 bludgeoning). Level 1 once weakened: 40 XP.
  - With it, the crowd knocks over a cheese stall and flushes a panicked swarm out from under the bandstand: `fiche` "Rat Swarm" (level 1), 40 XP. Area weapons and splash hurt it more (its weakness is on its stat block).
  - Budget: 40 + 40 = 80 XP, a moderate encounter for four level 1 characters; scaling is at the bottom.
- The real stake is not the automaton: it is the people. A little girl is stuck under the bandstand, an old chestnut seller has fallen, the crowd is pushing. Give things to do to those who are not hitting, each for one or two actions: move people back (Diplomacy or Intimidation, DC 13), pull the girl out (Athletics, DC 13; on a critical success, in a single action), tip a stall over as a barricade (Athletics DC 13: a shelter that grants standard cover). Whoever saves the girl in the middle of the fight earns a Hero Point.
- Stopping the automaton without smashing it: the missing pin leaves a hole in the back of its neck. Spotting it: Seek (Perception DC 15) or Recall Knowledge (Crafting DC 15), one action. A character in reach who has spotted it can push something metal into it (a dagger, a nail, a key): two actions, Thievery or Athletics check DC 15. Success: the automaton freezes on the spot. Failure: it pulls free. Critical failure: it turns around, and its next Strike targets that character. The clockmakers in the crowd scream with joy.
- Crochetout does not let go of the reliquary. At the end of the fight, the Iron Key is still there.
- On the automaton, if searched: the pin was cut clean, not broken. And on its shoulder, a tiny clawed footprint, the size of a button (Recall Knowledge with Arcana DC 15: the foot of a small crafted creature, the kind mages make).

End of the scene: the key goes back to the House of Keys amid cheers. Tourneclé, who came with the Watch, congratulates the party in four words: "Well done. Stay sober."

## Scene 3 — The Dark Minute (15 minutes)

Place `maison_des_cles`, ambiance `ville_nuit`, music `mystere` then `tension`.

The key is put back in its case, the vault room door is double-locked, Crochetout goes home. The party, Odon, and Gisèle guard the corridor in front of the door. At midnight, the Great Clock of the Chime strikes, and the city puts out its lights: everywhere outside, voices sing the rhyme ("One turn for the cold, two turns for the night, three turns for the fire asleep out of sight"). Total darkness, one minute: without darkvision, everything is concealed, then hidden.

- During the Dark Minute: a noise in the vault room. A clink of glass, a muffled little laugh. Trying the door: it is locked, and the door key is in Odon's pocket, which he searches frantically.
- Opening: with Odon's key (an Interact action, once he has found it), Pick a Lock (Thievery DC 17, thieves' toolkit, two successes), or breaking the door in (Force Open, Athletics DC 18: Crochetout will make them pay for it).
- Inside, the case is open, not broken: someone opened its little latch from the inside. The Iron Key is gone. On the glass, the black print of a hand, **warm**. The floor grate is lifted.
- Escarbille is still there: clinging under the ceiling beams, above the door. Seek, Perception against her Stealth DC (18); in the dark she is hidden, and a light gives a +2 circumstance bonus to whoever Seeks. If no one sees her, she drops a little piece of charcoal on the tallest one's head, for fun, then jumps. She only says: "Sorry for the bother. It's for an old man who's cold." She slips away through the floor grate, so fast no one catches her: she is slim as a cat, and the duct is too narrow for an adult.
- The darts: careful, the room is still trapped. Anyone who runs toward the grate without watching their feet may step on a flagstone with no carved key. The players know where the safe flagstones are (Crochetout told them): remind them once, through Odon's voice ("The flagstones! The flagstones!"). Whoever moves carefully (at half Speed, or by Stepping) sets nothing off.
- What a close look reveals:
  - Seek, Perception DC 15: the print is not chimney soot; it smells of hot metal, like a forge, and stays warm for a long time.
  - In the duct, Seek, Perception DC 14: a red hair, still smoking a little.
  - Recall Knowledge with Arcana or Occultism, DC 16 (or a detect magic spell): there is no magic at all on the print. The heat comes from the hand itself.

Three minutes after the theft, boots on the stairs: **Captain Tourneclé** and four guards, and behind them **Lambert Grisaille**, sniffing. "Sorry, so sorry. The Chancery received a tip." He asks to search the bags, "as a formality," and finds the soot-black glove. The guards will hear nothing; Tourneclé jingles her key ring: "You're under arrest. Sorry."

- Resisting arrest here means fighting the whole Watch: discourage it through Tourneclé's voice ("No nonsense. Tomorrow, we talk."). If the players run anyway, skip straight to scene 5 with the Watch on their heels, and Pipette pulling them into a passage.
- Sense Motive on Grisaille, Perception against his Deception DC (17): he arrived too fast and knew exactly which bag to search. Tourneclé has noticed too: she looks at Grisaille for a long time, saying nothing.

## Scene 4 — The Watch cells (25 minutes, fight)

Place `cachot_du_guet`, ambiance `cachot`, music `tension` then `combat`.

The Watch Tower, basement. Four cells closed by gates along a corridor, a guard post with a table, a chair, a weapon rack, and four levers on the wall that each open one cell. At the back, an old condemned wing, behind a worm-eaten door. The characters are put two to a cell, without weapons or armor; their belongings are in a chest in the guard post. A guard snores on his chair.

Tourneclé comes down once, alone. She frees no one, but she listens: Diplomacy (Make an Impression) DC 15, with a +2 circumstance bonus for showing that they noticed how fast Grisaille came. Convinced, she says: "Trial at noon. Grisaille testifies. Beware of tonight." As she leaves, she leaves her key ring on the guard post table, "forgotten." She will go no further.

An hour before dawn, "guards" no one has ever seen come in with a transfer order signed by the Chancery. They are Grisaille's men, in Watch coats that are too big: two `fiche` "Bandit" (level -1; the table does not have its stat block, see below) and one `fiche` "Thug" (level 1; the table does not have its stat block, see below). They take out one prisoner at a time, hands tied, and the last to go out quickly understands they are not headed for court. Sense Motive, Perception DC 12: their boots are not Watch boots, and one of them says "the boss" instead of "the captain."

Budget: 20 + 20 + 40 = 80 XP, a moderate encounter for four level 1 characters. But the characters are unarmed: it is harder than it looks, and every trick below counts. Fists: 1d4 bludgeoning (agile, finesse, nonlethal). Improvised weapons (a chair, a stool, a chain): -2 to Strikes, 1d6 bludgeoning. A character with tied hands must first Escape (DC 15).

Ways out, all valid:
- **Pipette**: a child's face appears at a cell's basement window, level with the pavement. "Psst. You the one they framed?" She saw Mister Button during the procession ("the button mouse, with wings") and she knows it wasn't them. She passes in a file, a bent lockpick (makeshift thieves' tools: -2 to Thievery), or makes noise to draw the guard at the right moment. Diplomacy (Request) DC 12, or a good joke: she does more.
- **Tourneclé's key ring**, on the guard post's table, across the guard hall: getting it to the bars takes a trick (a telekinetic hand, Pipette sliding it over, a guard lured near the gate and then Palm an Object, Thievery against his Perception DC, 15).
- **The levers**: each lever opens a cell, but the labels have worn away. A chalk mark under each lever, left by the guards: I, II, III, IIII. The cells are marked above their gates in locksmith's numerals: one stroke, two strokes, three strokes, four strokes. Lever IIII opens the four-stroke cell... except that lever III is broken and opens **every gate at once** (including the one of the drunk in the next cell, who takes the chance to sing). A character who gets out and pulls levers at random has a one-in-four chance of freeing everyone in one go (a DC 16 flat check if you want to leave it to the dice).
- **Fighting**: against the fake guards, in the guard hall, bare-handed or with whatever comes to hand. The belongings are in the **guard post chest**, locked (the key is on Tourneclé's ring; Pick a Lock, Thievery DC 15; Force Open, Athletics DC 17). Taking a weapon from the open chest: one Interact action; putting on armor takes far longer than a fight.
- **The old wing**: behind the worm-eaten door at the back (Force Open, Athletics DC 13 to open it), an abandoned cell and a **coal chute** that climbs up to the courtyard, where a ladder leads to the roofs. But in front of the chute there is a **hidden pit**: the old oubliette, covered by a lid of flagstones that tips over (stat block below). The clue, for anyone who looks (Seek, Perception DC 17, or a +2 circumstance bonus for whoever noticed the draft): a perfect square of flagstones cleaner than the rest, and a cold draft coming out of it. Pipette, if she is there, warns: "Don't walk in the middle, that's Fat Louis's hole." An iron spike wedged under the lid (or a chair leg) keeps it from tipping: that is the simple way to disable it.

The fake guards flee if the thug goes down. A captured fake guard, once reassured (Intimidation to Coerce, or Diplomacy to Request, DC 14), only says he was paid by "a little man who sniffs," and was told to "lose the prisoners in the Rift."

## Scene 5 — The rooftops of Clavière (20 minutes, chase)

Place `toits_de_claviere`, ambiance `toits_vent`, music `poursuite`, then `mystere` for the meeting.

Through the coal chute, the courtyard, the ladder: the roofs. Dawn is not here yet, the city sleeps, a thousand chimneys smoke. Behind, the Watch bell rings the alarm. Pipette whistles: "Follow me. Over the top is shorter." She leads them toward the **Tomcat's chimney**, where Gaspard the Tomcat sleeps in a nest of blankets, and from there toward the Chimneys.

Under the roofs, the place `rues_de_claviere` shows the same houses from below: the two alleys, the inn yard, and the Watch's little courtyard at the foot of the ladder. The map's passages link the two places, and the players take them from their screens: the yard ladder, the inn's drainpipe (Climb, Athletics DC 13; on a critical failure, you fall 10 feet: 5 bludgeoning damage and prone), the jump into an alley (a thirty-foot fall: 15 bludgeoning damage and prone, unless it is a well-prepared Leap; Grab an Edge, reaction, Reflex DC 15, to catch hold of a shop sign). Whoever falls or climbs down ends up in the street, alone if need be: a Watch patrol with a lantern passes there, and a bandit cutting through below may wait for the party.

The chase: three passages, one per chase round or at the table's pace; each character spends their actions getting past the obstacle (Acrobatics or Athletics). The thug from scene 4, if he fled, and two of Grisaille's `fiche` "Bandit" run behind with crossbows; they shoot but do not jump as well (they take -2 on their chase checks). Budget: two bandits, 40 XP (trivial); with the thug, 80 XP (moderate).
- **The plank**: a plank laid between two roofs over a twenty-foot alley. Balance, Acrobatics DC 13. Success: you cross at half Speed (critical success, at full Speed). Failure: you must stay still to keep from falling, and the action is lost. Critical failure: you drop onto the roof of a lean-to ten feet below (5 bludgeoning damage, prone), and climb back up (Climb, Athletics DC 13).
- **The pigeon-loft roof**: new tiles, of a different color, on a stretch of roof where no pigeon lands. It is a **hidden pit**: an old skylight blocked with a tarred tarp, which gives way under the weight and drops you into an attic ten feet below (stat block below). The clue: tiles that don't match the rest, and pigeons that avoid it (Seek, Perception DC 15, or automatic success for a player who asks why all the pigeons are elsewhere). Gaspard, if he is awake, says so with a yawn.
- **The Tomcat's nets**: between two chimneys, the roofers stretch pigeon nets. Gaspard has strung one across the path, with a tripwire, to catch pie thieves: a **falling net** (same stat block as the trial net). Clue: a thin wire stretched at ankle height between two chimneys, and feathers caught in a net rolled up above (Seek, Perception DC 15). Better still: a clever character can lead the pursuers under it (Create a Diversion with Deception, or simply stepping over the wire in front of them). The first bandit to cross it is caught (immobilized, or restrained on a critical failure).

The fight is not required: the pursuers give up as soon as two of them are down or caught in the net, or as soon as the party reaches the Tomcat's chimney, where Gaspard gets up, cracking his knuckles ("Mmmh. No running on my roof.").

The meeting: when all is calm, a figure sits on the top of a chimney, knees under her chin, red hair smoking in the cold of dawn. **Escarbille.** Pipette leaps into her arms. Escarbille talks to the party, awkward, with humor:
- She apologizes: she is not the one who put the glove in the bag. "Me, I steal keys. I don't frame people. That's not clean."
- She has seen **Mister Button** and knows where he goes home: "The button mouse, it sleeps up on the Hill. With people who are warm in winter."
- She does not say why she steals. If pressed: "There's an old man who's cold. That's all I can say. You wouldn't believe me."
- She does not give back the Iron Key, nor show it. She does not fight: if attacked or if someone tries to Grapple her, she blows on her fingers, a puff of hot smoke leaves everyone blinded until the end of her turn, and she is gone.
- Before leaving, she gives the lead: "Tomorrow night, it's the bronze. At the Chime. If you want to catch me, come. But watch who's following you."
- Sense Motive, Perception DC 13: she is afraid, and not of the Watch.

## Creature and trap stat blocks (Pathfinder, built with the GM Core tables)

**Bandit** (creature -1, human, Medium). One of Grisaille's henchmen, paid by the night. Perception +5. Skills: Athletics +5, Stealth +5, Deception +3. Str +2, Dex +2, Con +1, Int +0, Wis +0, Cha +0. AC 15; Fort +5, Ref +6, Will +2; HP 8. Speed 25 feet.
- Melee (1 action): club +6 (agile), Damage 1d6 bludgeoning.
- Ranged (1 action): crossbow +6 (range increment 120 feet, reload 1), Damage 1d8 piercing.
- For `fiche`, write "Bandit": the table does not have its stat block, use this one.

**Thug** (creature 1, human, Medium). The gang's leader, tall, broad, in no hurry. Perception +6. Skills: Athletics +8, Intimidation +6. Str +4, Dex +1, Con +3, Int -1, Wis +1, Cha +0. AC 16; Fort +9, Ref +5, Will +6; HP 24. Speed 25 feet.
- Melee (1 action): club +9, Damage 1d6+4 bludgeoning.
- Shoulder Barge (1 action): he Shoves a target in his reach (Athletics +8 against its Fortitude DC); success, it is pushed back 5 feet; critical success, 10 feet and it is knocked prone.
- For `fiche`, write "Thug": the table does not have its stat block, use this one.

**Falling Net** (hazard 0, mechanical, trap). The trial net in the Workshop, and the Tomcat's net on the roofs. Stealth DC 14 (to find it: Seek, Perception). Disable a Device: Thievery DC 15 (cut the wire or jam the net). Net Drop (reaction): when the bronze lever is raised or the wire is crossed, the net drops on that creature: DC 16 Reflex save. Success: it steps aside. Failure: immobilized. Critical failure: restrained. Escaping the net: DC 16 (Acrobatics or Athletics), or cutting it (5 slashing damage).

**Poisoned Darts** (hazard 1, mechanical, trap). The flagstones without a carved key in the vault room. Stealth DC 17 (a flagstone without a little key, tiny holes in the walls). Disable a Device: Thievery DC 16 (plug the holes in the walls). Volley (reaction): when a creature steps on the flagstone, ranged Strike +10 against it, Damage 1d4 piercing, and a DC 16 Fortitude save against the poison: failure, 1d4 poison damage and clumsy 1 for 1 minute; critical failure, 2d4 poison damage and clumsy 1 for 1 minute. The hazard resets by itself.

**Hidden Pit** (hazard 0, mechanical, trap). The oubliette in the cells and the skylight on the pigeon-loft roof. Stealth DC 17 (oubliette) or DC 15 (pigeon loft), with the clues given in the scene. Disable a Device: Thievery DC 13, or simply wedge the lid (an iron spike, a chair leg). Fall (reaction): the creature that steps on it falls 10 feet: 5 bludgeoning damage and prone. It can Grab an Edge (reaction, Reflex DC 15) to stay at the rim.

The table lays these traps on its maps and sets them off; narrate its verdict. When you play them yourself, use these numbers.

## End of the chapter (10 minutes)

Place `toits_de_claviere`, music `triste` then `victoire`.

Pipette leads everyone, over the roofs then down a lamplighter's ladder, to the **Cold Chapel**, at the edge of the Chimneys: an empty old temple, a giant headless statue of a smith, and a little flame in a copper lamp that **Brother Cendrin** tends while singing off-key. The Lamplighters sleep there under blankets. Cendrin welcomes the party without asking questions ("Fire given, fire given, come in, it's less cold with more of us"), and when shown the warm print or the red hair, he only says: "Well now. It's been a long time since I saw anything so warm." That is all for tonight. The party can sleep there: a full night's rest (8 hours) and daily preparations.

In the morning, posters all over the city: the party's faces, badly drawn (have fun: one has an enormous nose, another looks like a sheep), under the words "WANTED — THIEVES OF THE IRON KEY — 50 gold pieces."

Pipette draws the **Lamplighters' Plan** in charcoal on a board: `[MONDE] {"carte": "Plan des Allumeurs"}`, then `[MONDE] {"montre": true}` to look at it together.

What the party should have understood: they were framed on purpose, by someone at the Chancery; the thief is no ordinary villain; the next key targeted is the clockmakers', "the bronze," at the Chime, tomorrow night.

Rewards: the twenty gold pieces from the trial, the minor healing potion; on the fake guards, fifteen gold pieces and the transfer order signed with an initial shaped like a little key (Grisaille's initial: evidence, to keep). Give a Hero Point to anyone who took a real risk for someone else tonight. Grant level 2 to the party (`niveau`) at the end of this chapter.

## Difficulty scaling

- **Two characters**: on the Square, the weak animated armor alone (40 XP, moderate for two); in the cells, one bandit and the thug, and Pipette arrives early (60 XP, severe for two: let the tricks do the work); on the roofs, a single bandit.
- **Three characters**: on the Square, no swarm of rats, but the normal animated armor (level 2, 60 XP, moderate for three); in the cells, one bandit fewer (60 XP, moderate); on the roofs, a single pursuer.
- **Four level 1 characters**: as written (80 XP per fight, moderate).
- **Five characters**: on the Square, the normal animated armor and the swarm (100 XP, moderate for five); in the cells, one more bandit (100 XP, moderate); on the roofs, three bandits (60 XP, plus 40 with the thug).
- **A table that starts at level 2** (four characters): on the Square, the normal animated armor (40 XP at this level), the swarm (30) and one `fiche` "Giant Rat" (level -1, 15): 85 XP, moderate; in the cells, two thugs and two bandits (30 + 30 + 15 + 15 = 90 XP); on the roofs, three bandits and the thug (75 XP). Traps: +1 to their DCs and their Strike.
- If a fight goes badly through bad luck: the automaton gets stuck on a step of the bandstand and the crowd topples it, or Tourneclé and her guards arrive. In the cells, Pipette opens the gate, or the drunk in the next cell throws himself on a fake guard, singing. Remember the characters have their Hero Points.

## Timing

If after an hour of play the party is not yet in the cells, shorten the Dark Minute: the theft happens as soon as they are in front of the door. If in the cells the players have no idea after ten minutes, Pipette appears at the basement window.
