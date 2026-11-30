# The Ember Beneath, Chapter 8: The Root Labyrinth

Sequel to: `braise-7-la-cour-d-automne`

Fourth chapter of the second tier of the Ember campaign, "The Walking Forest," to play after "The Autumn Court." Two sessions of an hour and a half, for 3 to 5 characters of level 8 (scaling at the bottom). Creatures: SRD 5.2 only, with their stat block between parentheses.

## The party's level (read this first)

Written for four characters of level 8. At the start, look at the highest level on the sheets and the number of characters present, and tune each fight with the encounter-building budget and the "Difficulty scaling" section. The chapter has a gentle half (the trial of heart) and a hard half (the labyrinth and the fight against the hag and her dragon): let the characters rest between the two.

## The campaign in four sentences (GM secret)

Under Clavière sleeps the last **Ember** of Ardéon the Smith, behind the **Door of Seven**; the wooden lock opens with the **Sap Key**, which grew in the roots of the **Heartwood**, at the centre of the **Walking Forest**. **Escarbille**, the god's spark, is held at the Autumn Court by **Queen Amber**, who agreed to judge her freedom and the fate of the Key in three trials: cunning has been played, heart and courage remain. The **Grey Count**, who is in truth **Dame Lichen**, a green hag, wants the Key to stop the forest forever and make it her garden; her adopted son, **Sinople**, a young green dragon, helps her. Meanwhile the **Highcut Company**, lumberjacks paid by the Chancellor Ottilie Verrouard, is reaching the Heartwood from the other side, with axes and pitch.

## What happened before

Read the campaign journal. It says **the result of the trial of cunning** (won or lost), how the duel with Sir Bramble went (and whether the party has his favour), who still owes the Court something, whether the party saw the Count with Sinople at the Black Wood, and whether the Queen was told. Never contradict what the players lived through.

If nothing is known: the trial of cunning was won, the duel lost with dignity, nobody owes anything, Escarbille said through the stone that the Count talks with a dragon, but nobody saw it with their own eyes.

**What you must keep up to date**: the count of the trials. At the end of this chapter, the journal must say, word for word: "Épreuve de la ruse : gagnée/perdue. Épreuve du cœur : gagnée/perdue. Épreuve du courage : gagnée/perdue." (Trials of cunning, heart, courage: won/lost.) Chapter 9 depends on it.

## The essentials of the chapter for the GM

Two trials, and a mask that falls.

- **The trial of heart**: the **Old Walker**, the oldest tree in the forest, the one who leads the march, sleeps standing in a clearing and no longer remembers why it walks. If it forgets everything, the forest will stop anywhere and die there. It must be given back its memory, piece by piece. The last piece, the most important, is **the Smith's laughter**. Escarbille, who comes with the party to this trial, laughs like him without knowing it. The truth it recovers: it is walking toward the god's body, in the Ashen Heights, to give him back his ashes.
- **The trial of courage**: walk to the Heartwood through the **Root Labyrinth**, a maze under the earth closed by four gates of living roots. The lever puzzle forces the party through the chamber of Ardéon's statue, an old bronze statue the founders set there to guard the key, which breathes fire. The trial is won if the party reaches the end and stands before the Heartwood.
- **The mask that falls**: at the end of the labyrinth, the Grey Count is waiting, having taken a witch's shortcut. He drops his illusion: **Dame Lichen**. She calls **Sinople**, who bursts through the earth ceiling. She wants the party to open the way to the Heartwood for her; she does not need them to survive. Sinople flees when Bloodied, and Lichen with him. They come back in chapter 10.

Courage counts even if the fight goes badly: a party that stands firm before the hag and her dragon, and is still standing before the Heartwood after they flee, has won. A party that turns back through the labyrinth and gives up has lost this trial (and that is their right).

## Non-player characters

- **The Old Walker**, the oldest tree in the forest: an immense oak whose bark forms a face if you look closely. A voice so slow that one sentence takes a minute; every word is a creak. Tic: repeats the last word said to it, as if tasting it. It wants to remember why it walks. Stat block **treant** (stat block "Treant"); it does not fight in this chapter. Token type « inconnu ».
- **Escarbille**, the spark (already known). She has come for the trial of heart, happy to be outside, worried about going back. She has paled a little. Stat block **spy** (stat block "Spy"); she does not strike, she does not fear fire. Token type « voleuse ».
- **Sir Bramble**, the Queen's champion (already known). He escorts Escarbille, bows before every sentence, and keeps his distance with elegance. Stat block **gladiator** (stat block "Gladiator"). Token type « chevalier ».
- **Frostthread**, the Queen's herald (already known). He escorts too, gets bored, counts the birds out loud. Stat block **sprite** (stat block "Sprite"). Token type « inconnu ».
- **The Grey Count** / **Dame Lichen**: as the count, a deep warm voice, gallant; unmasked, an old woman with skin green as moss, hair of grey lichen, fingers too long, a voice of creaking dead leaves, and a hiccupping laugh. Tic: adjusts the "flower" in her buttonhole, which is a grey mushroom. She wants to stop the forest forever. Stat block **green hag** (stat block "Green Hag"). Token types « noble », then « sorciere ».
- **Sinople**, young green dragon. Long, slender, bottle-green scales, a crest of leaves, very gentle yellow eyes. Velvet voice, vain, a liar, hungrier for compliments than for gold. Tic: asks "How do I look?" in the middle of a threatening sentence. He wants the key, "a treasure that grows," and for his mummy to be proud. Stat block **young green dragon** (stat block "Young Green Dragon").

## Places (identifiers for `lieu`)

`chene_qui_dort`, `labyrinthe_des_racines`

## The world map

If the party is not already at the Autumn Court on the world map (new game): `[MONDE] {"lieu": "La Cour d'Automne"}` first. The party has the **Map of Seasons**, and perhaps the Count's Map. If it no longer has the first (new game): `[MONDE] {"carte": "Carte des Saisons"}`. The Old Walker's clearing is half a day from the Court: `[MONDE] {"voyage": {"vers": "La Clairière du Vieux Marcheur"}}`. The Labyrinth opens under the roots, an hour from there: `[MONDE] {"voyage": {"vers": "Le Labyrinthe des Racines"}}`. Between the two trials, the night passes: `[MONDE] {"jour": 1}`. Outside, tonight, the forest crossed hills of red stone, and the air smells of sulphur: the Ashen Heights are only three or four nights away.

The **Count's Map**, if the party has it, shows a shortcut through the Black Wood to the Heartwood. It exists: that is the way the Count goes. But it crosses Sinople's lair. A party that takes it instead of the labyrinth meets the dragon alone, among his dead trees, without the hag: a Hard fight, and the trial of courage does not count (it is not the path the Queen asked for). Warn them with a shiver: the trees of the Black Wood are clawed up to six metres high.

## Scene 1 — The Old Walker's Clearing (30 minutes)

Place `chene_qui_dort`, ambiance `foret_jour`, music `foret_theme`, then `braise_theme` when it remembers.

A peaceful clearing, in the morning. Flowers, moss, a few stumps. In the centre, an oak so tall that its crown closes off the whole sky; its roots spread across the moss like feet with enormous toes. When the wind parts the leaves, you see a face in the bark, eyes closed.

Escarbille, Sir Bramble and Frostthread come with the party. Escarbille runs everywhere, touches everything, sniffs the flowers; Bramble follows three steps behind her, sorry to have to watch her; Frostthread counts the birds.

**The Old Walker barely wakes.** Speak to it (anything, politely): the eyes in the bark half open, and a voice rises, slow, a minute per sentence: "Who... walks... there?" It repeats the last word said to it. It no longer knows why it walks, or where it comes from. It is afraid, in its tree way. Each piece of memory given back wakes it a little more.

**The pieces of memory**, each found by a gesture:
- **The old leaves**: at the foot of its western roots, a heap of very old grey leaves, older than all the others. Smelling them, crumpling them, studying them (Nature DC 15): they smell of **ash**, not autumn. Showing them to it: "Ash... We were... born... of ash."
- **The hammer notch**: in its bark, on the west side, an old notch at a man's height, shaped like a hammer. Touching it, examining it (History or Religion DC 14): it is the sign of Ardéon the Smith, the same as on the walls of the Breath Ducts, under Clavière. Telling it Ardéon's name: "Ardéon... The... Master."
- **The nest of singing birds**: on a low branch, to the right, a nest where birds sing a tune the characters know: **the Dark Minute rhyme** of Clavière ("One turn for the cold, two turns for the night..."). Perception DC 12 to recognise the tune; you must climb to hear it well (Athletics DC 12). Singing the rhyme to the Old Walker: "The fire... asleep... The fire... asleep." It remembers that the fire sleeps, somewhere, far behind.
- **The salute**: making the Smith's salute before it, hand on heart then held out open, "Fire given": its roots quiver. "Fire... given... It was... given... to us."
- **The laughter**: this is the last piece, and the true one. It searches for something, and says so, painfully: "There was... a sound... a great sound... warm... when he... worked." Let the players search (an anvil? a hammer? a fire?). The answer: the Smith's **laughter**. What works:
  - **Escarbille laughs.** At some moment, any moment (a character's clumsiness, a joke, Frostthread falling off a branch while counting), she bursts out laughing, her big street-girl laugh. The Old Walker stops moving. The whole clearing falls silent. And it says, faster than anything it has said so far: "The Master... laughed... like that." If the players make nobody laugh, let it happen on its own: Escarbille laughs at Frostthread.
  - Without Escarbille (if the Queen did not let her come, or if she was kept away), a very good joke from a character (Performance DC 17), or a character who laughs like a giant smith, with all their heart (Performance DC 15, with Advantage if they made the salute first), work too.

**What it says, when it remembers everything** (slowly, one sentence a minute; summarise for the table, but make the slowness felt):
- "We were born from the ashes of the Master, who gave his fire to all, and who laughed."
- "The wind carried us far from him. Since then, we walk. We are bringing him back his ashes. To the south. To the black mountains. Where he fell."
- It looks at Escarbille (its bark eyes open wide): "You... smell... like him. You are... a little... of him." Escarbille says nothing, clenches her fists, and cries a little. Sir Bramble takes off his helm.
- It breaks off a small branch of its own wood and holds it out to the party: the **Old Walker's sprig**. In the labyrinth, it turns gently toward the right way, like a compass needle (Advantage on rolls to find the way, and a free hint for the gate puzzle, see scene 2).

**The result**, to note in the journal:
- **Épreuve du cœur : gagnée** (Trial of heart: won) if the Old Walker remembers why it walks (at least three pieces are needed, including the laughter).
- **Épreuve du cœur : perdue** (lost) if the party gets bored, rough-handles it (strikes it, burns it, shouts at it) or gives up. It falls back asleep, and that night the forest walks at random: outside, in the morning, it has gone in a circle, and the Ashen Heights are as far as yesterday.

**Escarbille goes back.** At the end of the trial, Sir Bramble, very embarrassed, escorts her back to the Court. She shakes everyone's hand, very hard. "See you tomorrow. Watch out in the holes. You don't owe me anything, all right? Well, you do. A bit." She walks off, looking back three times.

## Scene 2 — The Root Labyrinth (45 minutes)

Place `labyrinthe_des_racines`, ambiance `labyrinthe_racines`, music `tension`, then `combat` if the beasts attack.

The next day. Under the roots of a dead tree, a hole opens, and inside it a corridor of packed earth, lit by amber-coloured mushrooms. The walls are roots, as thick as trunks. You can hear the earth breathing. Frostthread leads them there and stops at the entrance: "Courage is your job. Me, I count pebbles." He waits for them there.

**The gate puzzle.** Four **gates of living roots** (A, B, C, D) close the way. Four root **levers** control them. At the entrance, a big carved root bears a sentence in the old script of the fey (Nature or Arcana DC 14 to read it; the Old Walker's sprig, if they have it, turns toward it and makes it glow: Advantage): "Holly closes behind. Ash reopens. Fire shows the way out."

What each lever does (do not say it all at once: let them try, and describe what they see and hear). You only change the lever that is pulled down, with `qui`; the table opens and closes the gates itself:
- the **entrance lever** opens **gate A** (`[CARTE] {"objets": [{"nom": "levier de l'entrée", "etat": "baissé", "qui": "<the character>"}]}`), which leads to the root chamber;
- in the root chamber, the **holly lever** opens **gate B** (to the north) and **closes gate A** behind the party (`[CARTE] {"objets": [{"nom": "levier du houx", "etat": "baissé", "qui": "<the character>"}]}`). The sound of the gate closing behind them is a fine shiver of a moment;
- also in the root chamber, the **ash lever** opens **gate C** (to the south, the beasts' chamber) and **reopens gate A**: it is the emergency exit, and the way back for anyone who gives up;
- in the statue chamber, to the north, the **fire lever** opens **gate D** (to the east), which leads to the exit corridor.

So you only reach the Heartwood by passing through the statue chamber. You can also cut through a gate (Armor Class 15, 40 hit points, resistance to Piercing damage, vulnerability to Fire damage): it is slow, noisy (the beasts of the south chamber come), and the forest does not like it (the Old Walker, far off, groans; Frostthread will tell the Queen). It does not cancel the trial, but the Queen will know.

**The dangers, chamber by chamber** (see the map):
- **The root chamber** (the centre): on the right, a wild rose bush with thorns as long as fingers grows in the roots. When you step on its big smooth root, it spits its thorns: **poisoned darts** (`racine du rosier`). The clue: in the roots opposite, dozens of thorns stuck in like darts in a target, and one root smoother than the others at the foot of the rose bush, worn by feet (Perception DC 15). Cutting the bush, or plugging its buds with earth, wax or cloth, stops it.
- **The statue chamber** (to the north, beyond gate B): a bronze statue of a bearded smith, half swallowed by roots, hands open. On a worn plaque at its feet, almost erased: "To keep it until the spark comes." In front of it, a pressure plate: this is a **fire-casting statue** (`dalle devant la statue`). The clue: the earth scorched in a fan shape before it, charred roots, and up close, a tiny glyph in the palm of its right hand (Perception DC 10 next to the statue; Arcana DC 15 to read "fire"; scraping it off with a blade as an action disarms the trap). The **fire lever** is right next to the statue: you can reach it without stepping on the plate, if you are careful. A character who makes the Smith's salute before the statue disarms nothing, but feels a gentle warmth on their face, like a hand on the cheek: let the shiver land.
- **The beasts' chamber** (to the south, beyond gate C): a low chamber, holes in the ground, bones, a heap of rotting plants. The earth ceiling sags in the middle, held up by two new props and a wire stretched between them: a **collapsing roof** (`étais de la chambre des bêtes`). Who put new props here? The Count, who knows the labyrinth, to discourage the curious. The clue: the new props, the wire glinting in the mushroom light (Perception DC 11). Three **gricks** (stat block "Grick") live in the holes, and the heap of plants is a sleeping **shambling mound** (stat block "Shambling Mound"). They wake at the slightest noise in the chamber, or if someone cuts a gate. This chamber is not on the way: it is the way back, and a treasure hiding place. At the back, under the bones, what remains of a fey hunter of old: a **periapt of proof against poison** (stat block "Periapt of Proof against Poison"), a **potion of heroism** (stat block "Potion of Heroism") and a dented hunting horn. The periapt will be very useful against Sinople's breath: let the players who search be rewarded.
- **The east corridor** (beyond gate D): it climbs gently toward the surface, daylight at the end. In the middle, a thick mat of moss: a **spiked pit** (`mousse du couloir de l'est`), an old fey hunting pit. The clue: the moss is too thick, and not a single mushroom grows on it, while there are mushrooms everywhere else (Investigation DC 15). The Old Walker's sprig turns away from it.

**Finding the way, resting.** The party can take a Short Rest in the root chamber, once the rose bush is calmed. A Long Rest is not possible here: the earth moves at night when the forest walks, and the gates creak.

## Scene 3 — Dame Lichen and Sinople (35 minutes, final fight)

Place `labyrinthe_des_racines` (zones `couloir de l'est` and `sortie vers le Cœur`), ambiance `labyrinthe_racines`, music `boss`.

At the end of the east corridor, where daylight falls through a hole in the root ceiling, and where you can already see, outside, the immense bark of the Heartwood, the **Grey Count** waits, leaning on his cane, flower in his buttonhole. He came by a shortcut only witches know. He stands just behind the moss-covered spiked pit, and he smiles.

- He talks first, pleasantly: "Bravo. Truly. I could never have opened those gates myself: the statue doesn't like me. You've done the work." He offers a bargain: "Go back to the Court. Tell the Queen you failed. I'll take care of the Key. And of the little one." Insight DC 12: he has no intention of letting them go back.
- He takes a step toward them, to lure them onto the moss: a player who rushes in falls into the spiked pit, and the Count laughs, hiccupping. That is when the illusion cracks.
- **The mask falls**: his skin turns green, his hair becomes grey lichen, his fingers lengthen, the flower in his buttonhole is just a grey mushroom. **Dame Lichen**. The voice changes: creaking dead leaves. "Darling! Mummy needs you!"
- **Sinople** bursts through the root ceiling above the exit, in a rain of earth and leaves, and lands in the corridor, head low, very gentle yellow eyes. "Hello. How do I look?"

**The fight.** **Dame Lichen** (stat block "Green Hag") and **Sinople** (stat block "Young Green Dragon"). With them, two **awakened trees** (stat block "Awakened Tree") that the hag kept "still" among the corridor's roots, and wakes with a snap of her fingers. A fight between Moderate and Hard for four level 8 characters; the scaling is at the bottom.
- The terrain: the east corridor is three or four squares wide; the dragon fits, but tightly: he cannot fly in the corridor, only out through the hole in the ceiling, to the outside. The hole lets in daylight; outside, the Heartwood's roots.
- Lichen fights from afar, with illusions and spells: she hides behind the dragon, turns invisible, conjures false corridors. A character who has seen through her once (Investigation against her illusion) is no longer fooled.
- Sinople breathes his poison whenever he can (the periapt from the beasts' chamber protects whoever wears it), and between blows, he asks for compliments. **A well-placed compliment** (Persuasion DC 18; or a real player find, which deserves Advantage) makes him lose his next turn admiring himself in the reflection of a blade or a pool of sap. An insult about his looks sends him into a rage (he targets the insulter, with Advantage, but forgets his mother).
- **What makes them flee**: when Sinople is Bloodied (half his hit points), he cries: "Mummy, he scratched me!", flies off through the hole in the ceiling, and Lichen leaps onto his back cackling: "Keep your key. For now." If Lichen falls first, Sinople snatches her in his claws and flees with her. Do not let them die here: they return in chapter 10 (if by luck Lichen dies anyway, Sinople will return alone in chapter 10, mad with grief and rage).
- **The fey**: if the Queen was told in chapter 7 that the Count talks with a dragon, Fauve and Mordoré, the centaurs of the guard, arrive from outside on the third round, and shoot at Sinople from the Heartwood's roots. If the party has **Sir Bramble's favour**, they can call him (by raising the ribbon): Bramble arrives on the fourth round and fights three rounds at their side.

**The result**, to note in the journal:
- **Épreuve du courage : gagnée** (Trial of courage: won) if, at the end, the party stands before the Heartwood (zone `sortie vers le Cœur`, and outside, at the foot of the bark), whether or not Lichen and Sinople fled.
- **Épreuve du courage : perdue** (lost) if the party turns back through the labyrinth and returns to the Court without going to the end. A tactical retreat during the fight does not count as giving up, if they come back.

## End of the chapter (15 minutes)

Place `labyrinthe_des_racines` then `cour_d_automne`, ambiance `foret_jour`, music `foret_theme`, then `victoire`.

The party comes out into the daylight, at the foot of the **Heartwood**: a hollow oak so big you could fit a village in its trunk. Its roots do not open; inside, you hear a slow, warm beat, like that of the Door of Seven, in Clavière. You do not go in: the Queen has not judged yet.

But far off, on the other side of the Heartwood, grey smoke rises, and you hear, very faintly, axe blows. Perception DC 12: many axes, and wagons. The **Highcut Company** has arrived by the other road.

The **sending stone** grows warm: "There are axes. Lots. At the edge of the heart. I'm scared for the trees."

Frostthread, who was waiting at the labyrinth's entrance, has already darted off to warn the Queen. That same evening, at the Court, Queen Amber listens to the party's account (and to what they saw of the Count: he is banished from the Court forever, with one word from the Queen). She counts the trials before the whole Court. She announces her judgement for the next day, at the Heartwood, "before it, so that it hears." But everyone knows that tomorrow there will be axes at the Heartwood.

**The count of the trials**, which the Queen says aloud and the journal must keep word for word:
- "Épreuve de la ruse : gagnée/perdue. Épreuve du cœur : gagnée/perdue. Épreuve du courage : gagnée/perdue."
- Three won: she will grant Escarbille's freedom and the Sap Key. Two: one of the two, the players' choice (ask them now, and note their choice). One or none: nothing, and she says so sadly; chapter 9 will open another way.

What the party should have understood: the forest walks toward Ardéon's body, in the Ashen Heights, to give him back his ashes; Escarbille is "a little of him"; the Grey Count was Dame Lichen, and Sinople is her son; they will come back; the Highcut Company is at the Heartwood with its axes and its pitch.

Rewards: the Old Walker's sprig (a precious keepsake, which always turns south); what was found in the beasts' chamber; on the path of Lichen's flight, fallen from her belt, a purse of toad leather with three hundred old gold pieces and a small **bronze key twisted like a root**: it is the key to Sinople's chest, in the Still Garden (chapter 10); the party does not yet know what it opens. Grant level 9 to the party (`niveau`) at the end of this chapter.

## Difficulty scaling

- **Three characters or fewer**: in the beasts' chamber, two gricks and no shambling mound; in the final fight, no awakened trees, and Sinople flees as soon as he has lost a third of his hit points.
- **Four characters of level 8**: as written.
- **Five characters, or level 9**: a fourth grick; in the final fight, three awakened trees, and Lichen has one more **shambling mound** that she wakes on the second round.
- If the final fight goes badly through bad luck: the centaurs arrive earlier, Sir Bramble arrives even without the ribbon, or the Old Walker, far off, starts walking, and the corridor floor shakes so hard that Sinople takes fright and flies off.

## Pacing

If after an hour of play the trial of heart is not over, Escarbille laughs on her own (Frostthread falls off his branch), and the Old Walker remembers. If the party bogs down in front of the gate puzzle, the Old Walker's sprig points to the right lever; without the sprig, Frostthread, bored at the entrance, shouts from afar: "Holly closes! Everybody knows that!"
