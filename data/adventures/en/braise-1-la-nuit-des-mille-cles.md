# The Ember Beneath, Chapter 1: The Night of a Thousand Keys

First chapter of an original campaign in four tiers, from level 1 to level 20. One to two sessions of an hour and a half, for 3 to 5 characters of level 1 (scaling at the bottom). Creatures: SRD 5.2 only, with their stat block between parentheses.

## The party's level (read this first)

This chapter opens the campaign: the characters are new, level 1. At launch, look at how many characters are present and set each fight with the encounter-building rules and the "Difficulty scaling" section. If the table starts higher, change nothing in the story, only adjust the fights.

## The campaign in four sentences (GM secret)

A thousand years ago, Ardéon the Smith, god of fire and craft, burned out from giving too much; his last **Ember** sleeps beneath Clavière, the City of a Thousand Locks, behind a door with seven locks whose keys the city has kept without remembering why. For sixty years, the **Chancery of Keys** has secretly drunk the Ember's heat through brass pipes, the **Breath**, and sold it to the rich of the Hill. A street girl, **Escarbille**, whom the posters call the **Soot Hand**, is stealing the keys one by one: every night she dreams of an old chained giant who is cold, and she wants to free him. The Chancellor, **Ottilie Verrouard**, secretly lets her, because she wants the Ember for herself; her clerk, Lambert Grisaille, does the dirty work.

## The essence of the chapter for the GM

Tone of the campaign: cloak-and-dagger adventure, streets full of people, rooftops, automatons, humor, and a mystery scratching under the cobblestones. This is a family table: fright yes, horror no.

Tonight is the **Night of a Thousand Keys**, Clavière's great festival. The **Iron Key** of the Locksmiths' Guild is paraded through the streets; at midnight, during the **Dark Minute**, the whole city puts out its lights and locks its doors while singing a nursery rhyme. The Guild, short of hands, hires the characters to escort the key and guard the vault room tonight.

What will happen, whether the players like it or not:
- Escarbille steals the Iron Key during the Dark Minute, coming up through a Breath grate in the floor of the vault room. She hurts no one.
- **Lambert Grisaille**, the Chancery's clerk, has been ordered to bury the affair fast. During the procession, his homunculus, **Mister Button**, slipped a soot-blackened glove into a character's bag; Grisaille arrives with the Watch three minutes after the theft, "by chance," and has the party arrested.
- In the cells, Grisaille sends two of his men, disguised as guards, to "transfer" the prisoners before dawn: in plain words, to make them disappear. The characters must escape, and they get out over the rooftops.
- On the roofs, Escarbille comes to see them: she is sorry they are being blamed in her place. She does not tell everything, but she gives the lead for the next chapter.

Clues are not handed out freely: each is found by a player action and gives only one piece. No one says "Breath," "Ember," or "Ardéon" in this chapter, except Brother Cendrin at the very end, and even then only halfway.

## Non-player characters

- **Master Bastien Crochetout**, gnome, grand master of the Locksmiths. Talks very fast, tests every lock he passes, even other people's. Tic: "Hm-hm, pretty, pretty." He wants an escort for his key and, after the theft, the culprit's head. He pays ten gold pieces each for the night. Token type « artisan ».
- **Captain Mathurine Tourneclé**, of the Lock Watch. Four-word sentences, bone-dry humor. Tic: jingles her key ring before every order. She arrests the party because the evidence is there, but she thinks it is all going too fast. Stat block **guard captain** ("Guard Captain"); she does not fight the party. Token type « capitaine femme ».
- **Lambert Grisaille**, clerk of the Chancery. Soft, stuffy voice, apologizes for everything. Tic: "Sorry, so sorry," with a sniff. He wants the case closed before noon tomorrow. Stat block **spy** ("Spy"). Token type « erudit ».
- **Mister Button**, a little winged thing of grey leather, two mother-of-pearl buttons for eyes, the size of a cat. He does not speak, he squeaks. He obeys someone not yet seen (Ottilie: only a mage can make a homunculus). Stat block **homunculus** ("Homunculus").
- **Escarbille**, the thief (the name means a cinder that flies from the fire). Sixteen, red hair that smokes a little in the cold air, hands always warm. Quick, cheeky voice, laughs at everything. Tic: blows on her fingers when she is nervous, and a thread of smoke comes out. She wants the key, and no harm to anyone. Stat block **spy** ("Spy"), but she does not strike; she resists fire. Token type « voleuse ».
- **Pipette**, eleven, boss of the Lamplighters (the children who light the street lamps). Street slang, nerve, runny nose. Tic: "Don't worry, I know a way through." She loves Escarbille like a big sister and will not betray her, but she hates injustice. Token type « fillette ».
- **Gaspard the Tomcat**, half-orc, roofer. Drawling voice, yawns, sleeps on the roofs. Tic: "Mmmh... over the top is shorter." He accepts payment in pies. Token type « artisan ».
- **Brother Cendrin**, old priest of the Cold Chapel, half-deaf, sings off-key, answers beside the point and then says something very true. Appears only at the end. Token type « pretre ».
- **The locksmith journeymen Odon and Gisèle**, two Guild guards, brave and not very bright, who stand watch with the party. Stat block **guard** ("Guard"). Token types « garde » and « garde femme ».

## Places (identifiers for `lieu`)

`maison_des_cles`, `place_des_lanternes`, `cachot_du_guet`, `toits_de_claviere`, `rues_de_claviere`

## The city map

The party starts at the House of Keys with the **Plan of Clavière** (a festival map sold for a copper on Lantern Square, which Crochetout hands them with a wink: "So you don't get lost"): `[MONDE] {"carte": "Plan de Clavière"}` at the start of scene 1. It shows the quarters and gates of the city. At the end of the chapter, Pipette chalks the **Lamplighters' Plan** for them (the paths over the roofs and the shortcuts): `[MONDE] {"carte": "Plan des Allumeurs"}`.

## Scene 1 — The House of Keys (15 minutes)

Place `maison_des_cles`, ambiance `ville_fete`, music `fete_ville`.

Late on an autumn afternoon. Outside, the whole city is getting the festival ready: garlands of little tin keys, paper lanterns, the smell of roasting chestnuts. The **House of Keys** is a great hall of red stone, full of locks mounted on the walls like paintings. Master Crochetout greets the characters while running from one to the next.

- He explains the job: escort the Iron Key during the procession, from the House of Keys to Lantern Square and back, then guard the vault room until dawn with Odon and Gisèle.
- First he wants to see whether they have "the fingers and the head": this is the **trial of the three-lever chest**, in the Trial Workshop. A locked chest, three levers on the wall (iron, bronze, copper), and an engraved plate: "Iron rises when bronze sleeps. Copper sleeps when iron rises. The chest opens for whoever lets sleep what must sleep."
  - At the start, iron and bronze are down, copper is up. The solution: raise the **iron**, lower the **copper**, and leave the **bronze** alone, it is already asleep ("let sleep what must sleep"). The chest then opens by itself: the table follows the levers. You only change the lever that was touched, with `qui`: `[CARTE] {"objets": [{"nom": "levier de fer", "etat": "levé", "qui": "<the character>"}]}`.
  - Waking the bronze (raising its lever) drops a **falling net** on whoever raised it (the ceiling trap, right in front of the levers): the table plays it. If a player fumbles some other way, you can also set it off yourself, `[CARTE] {"objets": [{"nom": "filet de l'épreuve", "etat": "déclenché", "qui": "<the character>"}]}`. Crochetout bursts out laughing: "Failed! But hired anyway, we're short of people." The clue for anyone who looks (Perception, DC 11, or simply looking up): a rope net rolled up in the beams, right above the levers.
  - The chest can also be picked (Thieves' Tools, DC 13): Crochetout applauds even louder.
  - In the chest: a purse of twenty gold pieces (an advance on the pay) and a **potion of healing** (stat block "Potion of Healing"): "Festival nights, people get knocked about."
- The vault room, at the back, behind a heavy door: the **Iron Key** rests in a glass case, on the joined hands of a statue of the first master locksmith. Crochetout shows off the Guild's defenses, proud as a rooster: the floor is made of flagstones; those carved with a little key are safe, the others set off **poisoned darts** that shoot from the walls. He also shows a brass grate in the floor that breathes warm air: "The Hill's warmth. The whole quarter has it. Too narrow for a cat."
- Clue, for anyone who touches the grate or crouches by it (Investigation, DC 12): the grate is warm, its screws gleam as if they had been undone and done up again recently, and it is stamped with a little silver key, the Chancery's seal.

## Scene 2 — The procession (20 minutes, first fight)

Place `place_des_lanternes`, ambiance `ville_fete`, music `fete_ville` then `combat`.

Night falls, a hundred street lamps light up (the Lamplighters shin up the posts with their poles), the crowd is enormous. The Iron Key, in its glass reliquary, is carried on a red cushion by Crochetout, surrounded by the party, Odon, and Gisèle. Behind them walks the pride of the clockmakers: **the Iron Knight**, a parade automaton in armor that salutes the crowd by raising its wooden sword.

- What can be noticed during the march (one roll each, the players choose):
  - Perception, DC 13: on a roof, a girl with red hair smoking in the cold air watches the key. When she sees she has been seen, she waves and vanishes behind a chimney.
  - Perception, DC 15 (or passive Perception 15): a little grey winged thing hides under a passer-by's coat, then darts toward the party's bags. If no one sees it, this is when **Mister Button** slips the glove into a bag (pick the table's most "suspicious-looking" character, with humor).
  - Insight, DC 12: a sad little man in a clerk's coat follows the procession without ever looking at the key; he watches the Iron Knight and his pocket watch.
- On Lantern Square, in front of the bandstand, the Iron Knight stops, turns its head, and strikes. Someone has pulled the pin that held it in check. It is an **animated armor** (stat block "Animated Armor"). With it, the crowd knocks over a cheese stall and flushes a panicked **swarm of rats** (stat block "Swarm of Rats") out from under the bandstand. A Moderate fight for four level 1 characters; scaling is at the bottom.
- The real stake is not the automaton: it is the people. A little girl is stuck under the bandstand, an old chestnut seller has fallen, the crowd is pushing. Give things to do to those who are not hitting: move people back (Persuasion or Intimidation, DC 10), pull the girl out (Athletics, DC 10), tip a stall over as a barricade.
- Stopping the automaton without smashing it: the missing pin leaves a hole in the back of its neck. A character who has noticed it (Investigation, DC 13, as an action within reach) and pushes something metal into it (a dagger, a nail, a key) freezes it on the spot. The clockmakers in the crowd scream with joy.
- Crochetout does not let go of the reliquary. At the end of the fight, the Iron Key is still there.
- On the automaton, if searched: the pin was cut clean, not broken. And on its shoulder, a tiny clawed footprint, the size of a button.

End of the scene: the key goes back to the House of Keys amid cheers. Tourneclé, who came with the Watch, congratulates the party in four words: "Well done. Stay sober."

## Scene 3 — The Dark Minute (15 minutes)

Place `maison_des_cles`, ambiance `ville_nuit`, music `mystere` then `tension`.

The key is put back in its case, the vault room door is double-locked, Crochetout goes home. The party, Odon, and Gisèle guard the corridor in front of the door. At midnight, the Great Clock of the Chime strikes, and the city puts out its lights: everywhere outside, voices sing the rhyme ("One turn for the cold, two turns for the night, three turns for the fire asleep out of sight"). Total darkness, one minute.

- During the Dark Minute: a noise in the vault room. A clink of glass, a muffled little laugh. Trying the door: it is locked, and the door key is in Odon's pocket, which he searches frantically.
- Opening: with Odon's key (an action, once he has found it), picking the lock (Thieves' Tools, DC 15), or breaking it in (Strength, DC 17: Crochetout will make them pay for it).
- Inside, the case is open, not broken: someone opened its little latch from the inside. The Iron Key is gone. On the glass, the black print of a hand, **warm**. The floor grate is lifted.
- Escarbille is still there: clinging under the ceiling beams, above the door. Perception, DC 14, to see her. If no one does, she drops a little piece of charcoal on the tallest one's head, for fun, then jumps. She only says: "Sorry for the bother. It's for an old man who's cold." She slips away through the floor grate, so fast no one catches her: she is slim as a cat, and the duct is too narrow for an adult.
- The darts: careful, the room is still trapped. Anyone who runs toward the grate without watching their feet may step on a flagstone with no carved key. The players know where the safe flagstones are (Crochetout told them): remind them once, through Odon's voice ("The flagstones! The flagstones!").
- What a close look reveals:
  - Investigation, DC 12: the print is not chimney soot; it smells of hot metal, like a forge, and stays warm for a long time.
  - In the duct, Perception, DC 12: a red hair, still smoking a little.
  - Arcana, DC 14: there is no magic at all on the print. The heat comes from the hand itself.

Three minutes after the theft, boots on the stairs: **Captain Tourneclé** and four guards, and behind them **Lambert Grisaille**, sniffing. "Sorry, so sorry. The Chancery received a tip." He asks to search the bags, "as a formality," and finds the soot-black glove. The guards will hear nothing; Tourneclé jingles her key ring: "You're under arrest. Sorry."

- Resisting arrest here means fighting the whole Watch: discourage it through Tourneclé's voice ("No nonsense. Tomorrow, we talk."). If the players run anyway, skip straight to scene 5 with the Watch on their heels, and Pipette pulling them into a passage.
- Insight, DC 12, on Grisaille: he arrived too fast and knew exactly which bag to search. Tourneclé has noticed too: she looks at Grisaille for a long time, saying nothing.

## Scene 4 — The Watch cells (25 minutes, fight)

Place `cachot_du_guet`, ambiance `cachot`, music `tension` then `combat`.

The Watch Tower, basement. Four cells closed by gates along a corridor, a guard post with a table, a chair, a weapon rack, and four levers on the wall that each open one cell. At the back, an old condemned wing, behind a worm-eaten door. The characters are put two to a cell, without weapons; their belongings are in a chest in the guard post. A guard snores on his chair.

Tourneclé comes down once, alone. She frees no one, but she listens (Persuasion, DC 12, or showing that they noticed how fast Grisaille came: Advantage). Convinced, she says: "Trial at noon. Grisaille testifies. Beware of tonight." As she leaves, she leaves her key ring on the guard post table, "forgotten." She will go no further.

An hour before dawn, two "guards" no one has ever seen come in with a transfer order signed by the Chancery. They are Grisaille's men: two **bandits** (stat block "Bandit") and a **tough** (stat block "Tough") in Watch coats that are too big. They take out one prisoner at a time, hands tied, and the last to go out quickly understands they are not headed for court. Insight, DC 10: their boots are not Watch boots, and one of them says "the boss" instead of "the captain."

Ways out, all valid:
- **Pipette**: a child's face appears at a cell's basement window, level with the pavement. "Psst. You the one they framed?" She saw Mister Button during the procession ("the button mouse, with wings") and she knows it wasn't them. She passes in a file, a bent lockpick, or makes noise to draw the guard at the right moment. Persuasion, DC 10, or a good joke: she does more.
- **Tourneclé's key ring**, on the guard post's table, across the guard hall: getting it to the bars takes a trick (a mage hand, Pipette sliding it over, a guard lured near the gate and then Sleight of Hand DC 13).
- **The levers**: each lever opens a cell, but the labels have worn away. A chalk mark under each lever, left by the guards: I, II, III, IIII. The cells are marked above their gates in locksmith's numerals: one stroke, two strokes, three strokes, four strokes. Lever IIII opens the four-stroke cell... except that lever III is broken and opens **every gate at once** (including the one of the drunk in the next cell, who takes the chance to sing). A character who gets out and pulls levers at random has a one-in-four chance of freeing everyone in one go.
- **Fighting**: against the fake guards, in the guard hall, bare-handed or with whatever comes to hand (a chair, a stool, a chain: improvised weapons). The belongings are in the **guard post chest**, locked (the key is on Tourneclé's ring; picking it, Thieves' Tools DC 12; forcing it, Strength DC 14).
- **The old wing**: behind the worm-eaten door at the back (Strength, DC 10 to open it), an abandoned cell and a **coal chute** that climbs up to the courtyard, where a ladder leads to the roofs. But in front of the chute there is a **hidden pit**: the old oubliette, covered by a lid of flagstones that tips over. The clue, for anyone who looks (Investigation, DC 15): a perfect square of flagstones cleaner than the rest, and a cold draft coming out of it. Pipette, if she is there, warns: "Don't walk in the middle, that's Fat Louis's hole." An iron spike wedged under the lid (or a chair leg) keeps it from tipping.

The fake guards flee if the tough goes down. A captured fake guard, once reassured (Intimidation or Persuasion, DC 12), only says he was paid by "a little man who sniffs," and was told to "lose the prisoners in the Rift."

## Scene 5 — The rooftops of Clavière (20 minutes, chase)

Place `toits_de_claviere`, ambiance `toits_vent`, music `poursuite`, then `mystere` for the meeting.

Through the coal chute, the courtyard, the ladder: the roofs. Dawn is not here yet, the city sleeps, a thousand chimneys smoke. Behind, the Watch bell rings the alarm. Pipette whistles: "Follow me. Over the top is shorter." She leads them toward the **Tomcat's chimney**, where Gaspard the Tomcat sleeps in a nest of blankets, and from there toward the Chimneys.

Under the roofs, the place `rues_de_claviere` shows the same houses from below: the two alleys, the inn yard, and the Watch's little courtyard at the foot of the ladder. The map's passages link the two places, and the players take them from their screens: the yard ladder, the inn's drainpipe (Athletics, DC 10, a failure falls), the jump into an alley (a nine-metre fall). Whoever falls or climbs down ends up in the street, alone if need be: a Watch patrol with a lantern passes there, and a bandit cutting through below may wait for the party.

The chase: three passages, one per chase round or at the table's pace. The tough from scene 4, if he fled, and two of Grisaille's **bandits** (stat block "Bandit") run behind with crossbows; they shoot but do not jump as well.
- **The plank**: a plank laid between two roofs over a six-meter alley. Acrobatics, DC 10, to run across; on a failure, you drop onto the roof of a lean-to three meters below (1d6 bludgeoning damage) and climb back up.
- **The pigeon-loft roof**: new tiles, of a different color, on a stretch of roof where no pigeon lands. It is a **hidden pit**: an old skylight blocked with a tarred tarp, which gives way under the weight and drops you into an attic three meters below. The clue: tiles that don't match the rest, and pigeons that avoid it (Perception, DC 12, or a player who asks why all the pigeons are elsewhere). Gaspard, if he is awake, says so with a yawn.
- **The Tomcat's nets**: between two chimneys, the roofers stretch pigeon nets. Gaspard has strung one across the path, with a tripwire, to catch pie thieves: a **falling net**. Clue: a thin wire stretched at ankle height between two chimneys, and feathers caught in a net rolled up above (Perception, DC 11). Better still: a clever character can lead the pursuers under it. The first bandit to cross it is Restrained.

The fight is not required: the pursuers give up as soon as two of them are down or Restrained, or as soon as the party reaches the Tomcat's chimney, where Gaspard gets up, cracking his knuckles ("Mmmh. No running on my roof.").

The meeting: when all is calm, a figure sits on the top of a chimney, knees under her chin, red hair smoking in the cold of dawn. **Escarbille.** Pipette leaps into her arms. Escarbille talks to the party, awkward, with humor:
- She apologizes: she is not the one who put the glove in the bag. "Me, I steal keys. I don't frame people. That's not clean."
- She has seen **Mister Button** and knows where he goes home: "The button mouse, it sleeps up on the Hill. With people who are warm in winter."
- She does not say why she steals. If pressed: "There's an old man who's cold. That's all I can say. You wouldn't believe me."
- She does not give back the Iron Key, nor show it. She does not fight: if attacked or grabbed, she blows on her fingers, a puff of hot smoke blinds everyone for a second, and she is gone.
- Before leaving, she gives the lead: "Tomorrow night, it's the bronze. At the Chime. If you want to catch me, come. But watch who's following you."
- Insight, DC 12: she is afraid, and not of the Watch.

## End of the chapter (10 minutes)

Place `toits_de_claviere`, music `triste` then `victoire`.

Pipette leads everyone, over the roofs then down a lamplighter's ladder, to the **Cold Chapel**, at the edge of the Chimneys: an empty old temple, a giant headless statue of a smith, and a little flame in a copper lamp that **Brother Cendrin** tends while singing off-key. The Lamplighters sleep there under blankets. Cendrin welcomes the party without asking questions ("Fire given, fire given, come in, it's less cold with more of us"), and when shown the warm print or the red hair, he only says: "Well now. It's been a long time since I saw anything so warm." That is all for tonight.

In the morning, posters all over the city: the party's faces, badly drawn (have fun: one has an enormous nose, another looks like a sheep), under the words "WANTED — THIEVES OF THE IRON KEY — 50 gold pieces."

Pipette draws the **Lamplighters' Plan** in charcoal on a board: `[MONDE] {"carte": "Plan des Allumeurs"}`, then `[MONDE] {"montre": true}` to look at it together.

What the party should have understood: they were framed on purpose, by someone at the Chancery; the thief is no ordinary villain; the next key targeted is the clockmakers', "the bronze," at the Chime, tomorrow night.

Rewards: the twenty gold pieces from the trial, the potion of healing; on the fake guards, fifteen gold pieces and the transfer order signed with an initial shaped like a little key (Grisaille's initial: evidence, to keep). Grant level 2 to the party (`niveau`) at the end of this chapter.

## Difficulty scaling

- **Three characters or fewer**: on the Square, no swarm of rats; in the cells, one bandit fewer; on the roofs, a single pursuer.
- **Four level 1 characters**: as written.
- **Five characters, or level 2**: on the Square, two swarms of rats; in the cells, one more tough; on the roofs, three bandits.
- If a fight goes badly through bad luck: the automaton gets stuck on a step of the bandstand and the crowd topples it, or Tourneclé and her guards arrive. In the cells, Pipette opens the gate, or the drunk in the next cell throws himself on a fake guard, singing.

## Timing

If after an hour of play the party is not yet in the cells, shorten the Dark Minute: the theft happens as soon as they are in front of the door. If in the cells the players have no idea after ten minutes, Pipette appears at the basement window.
