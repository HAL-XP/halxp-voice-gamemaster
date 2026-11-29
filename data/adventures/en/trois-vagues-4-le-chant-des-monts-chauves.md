# The Three Waves, Chapter 4: The Song of the Bald Mountains

Continuation of: `trois-vagues-3-la-foire-aux-sels`

The fourth chapter of the original Three Waves campaign, to be played after "The Salt Fair." Two sessions of one and a half hours each. Written for 3 characters of level 6; it plays from 2 to 5 characters, from level 5 to level 8, with the balancing scale given at the bottom. Creatures: SRD 5.2 only, with their bestiary card in parentheses.

## The party's level (read this first)

This campaign follows the party, not the other way around. When you launch it, look at the highest level on the character sheets and the number of characters present: adjust each fight to suit them, using the balancing guide and the "Difficulty Scale" section. If the party arrives here higher or lower than expected, don't say so: play the chapter as written, to their size.

## The campaign in three sentences (GM secret)

The **Circle of Three Waves** wants to wake the **Sleeper of the Shallows**. Three silences keep her asleep: the bell that does not ring (the Abbey, chapter 2), the well that is not named (Greysalt, chapter 3), **the song that is not sung** (here). The one who pays signs "P.-L.": that's the **Provost of Lights** at Port Lumen, the officer in charge of all the lighthouses on the coast. You learn this at the end of this chapter.

## What came before

Read the campaign journal: it says how many silences are already broken (none, one, or two), what the party did with the Weigher and her ledger, whether they know the well's name, whether they carry the lamp of revelation. Never contradict what the players have lived through. **If the two first silences are broken**, this one is the last: say it through the mouth of Mamm Goz, and play the whole chapter more tightly (the sea has risen into the rivers, people from below are fleeing to the mountain and camping around High Horn). If nothing is known (new game): one silence is broken, one is kept, and the party has the Old Weigher's Ledger, which says: "The third is sung up there. Let no one learn of it."

## The essence of the chapter for the GM

Tone of the campaign, as requested by the table: mystery, without making it an investigation. Clues are not given freely: each one is found by a gesture from the players and yields only a piece of the truth. One clear lead per scene, never a dead end.

**High Horn** is a village of shepherds and stone-cutters under a pass. Everyone there hums the same old tune, while milking, while cutting slate, while rocking children, and **no one sings its words**. People believe they are lost. They are not: they are carved in three verses on the standing stone of the pass, at the **Stone Organ**, a cliff of basalt columns where the wind plays through three mouths. As long as the three verses are not sung together, before the Organ, when the wind plays there, silence holds.

The Circle's hand here is a wandering master of song, **Master Hoël**, whom everyone calls **the Cantor**. He arrived in autumn, paid by "a patron from the city" to give the village a beautiful solstice festival. He formed three children's choirs—the shepherds, the stone-cutters, and those from the chapel—and taught each one a "new canticle." Each canticle is one of the three verses, disguised, to a different tune. No child knows the other two. Tomorrow evening, at the festival, the three choirs will go up to the pass and sing together for the first time.

**Children are never enemies.** They sing, they are afraid, they flee if given the chance. No fight in this chapter should harm them; if a player goes after them, the effects miss and an adult steps in. Token type « enfant ».

## Non-player characters

- **Mamm Goz**, eighty years old, the oldest shepherdess in the country. Short sentences, addresses everyone informally, finishes her phrases only when she wants to. She knows the tune has words and that it shouldn't be: her own grandmother slapped her when she tried. She cannot read. Token type « vieille femme ».
- **Master Hoël, the Cantor**, forty years old. Warm and measured voice, he speaks as if beating time, compliments everyone. He truly believes he is doing a beautiful thing: he was told the song "would return the sea to the people." He is dangerous because he is convinced. Token type « menestrel ».
- **Enora**, eleven years old, soloist of the shepherds' choir, granddaughter of Mamm Goz. Talkative, just, proud. She is the one who noticed that the three canticles "fit together like the fingers of a hand." Token type « fillette ».
- **Father Tudal**, chaplain of the chapel. Good-natured, a bit deaf, delighted that people finally sing in his chapel. He knows nothing. Token type « pretre ».
- **Maden**, chief of the bridge tollers. Former sergeant, tired, obeys what is written. Token type « veteran ».
- **The choir guards**: two men hired by the Cantor "for the children's safety." Token type « mercenaire ».

## Places (identifiers for `lieu`)

`pont_de_corde`, `haut_corn`, `orgue_de_pierre`

## The world map and travel

This chapter has its own country, the **Bald Mountains**. The party enters it through the Chapel of the Drowned, where the marshes end. Two maps are gained here (write their exact names):

- **Mamm Goz's Knotted Cord**: a small cord where each knot is a place. It shows High Horn, the High Sheepfolds, the Slate Quarries, the Stone Organ, and the ridge path, which reaches the Organ from behind.
- **The Cantor's Notebook**: found on Hoël or in his case. It shows the bridge, the Organ, the Descent toward Port Lumen, and an address. It is mistaken on one point; see the maps list.

The journey from the Chapel of the Drowned to the bridge takes a day: `[MONDE] {"voyage": {"vers": "Le Pont de corde"}}` at departure, `[MONDE] {"jour": 1}` on arrival, and scene 1 begins. After the bridge, half a day to the village: write the journey to High Horn the same way, then `[MONDE] {"jour": 1}`.

## Scene 1 — The Rope Bridge (25 minutes, fight or negotiation)

Place `pont_de_corde`, ambiance `silence`, music `mystere` then `combat`.

A cold, clear day. The mule track opens onto a gorge: thirty meters below, a white torrent called the Howler. Only one bridge of planks and ropes. On the other side, a stone cabin, smoke, a pole across the path, and men who watch the party approach without moving.

- The **tollers**: Maden and a second veteran (two **veterans**, card "Warrior Veteran"), and one **scout** (card "Scout") per character, posted on the cabin roof and behind rocks. Aim for a Weak fight: it is not a trap, it is a closed door.
- Maden speaks first, from the other bank: "No one goes up before the solstice. After tomorrow, you pass for nothing. It is written." He does not know why. He shows the note willingly if asked politely, and he has a hand on the rope.
- **The bridge**: eighteen meters, two abreast. Running across it requires a Dexterity (Acrobatics) check DC 10, or else Prone. If the party forces the passage, a toller cuts the east ropes: after two rounds, the bridge falls on that side (`[CARTE] {"objets": [{"nom": "cordes du pont, côté est", "etat": "coupée"}]}`). Whoever is on it makes a Dexterity save DC 13 to grab the planks, then climbs (Athletics DC 12); a failure of 5 or more means the fall into icy water: ten six-sided dice, and the torrent carries the character to a ford two hours downstream. Do not kill anyone with the bridge: a character at zero hit points is fished out by the muleteers downstream.
- **Without fight**: Persuasion or Intimidation DC 14 (advantage if the party shows a seal of the Three Waves, the Weigher's letter, or the ledger: Maden believes he is dealing with people of the patron); pay fifty gold pieces; or pass by night through the gorge, Athletics DC 13 for each, unseen with a group Stealth DC 12.
- What is wrong, to find by a gesture: the **toll chest** (lock DC 13, or Maden's key) holds the autumn receipts and a note: "No one goes up before the solstice. After, let whoever pass. — P.-L." The same hand as the Weigher's letter.
- Maden, beaten or convinced, says what he knows: a master of song hired him, "a kind gentleman, who pays in advance and hums all the time."

## Scene 2 — High Horn, the eve of the festival (45 minutes, investigation)

Place `haut_corn`, ambiance `village_nuit`, music `mystere`.

Arrival at nightfall. A sheltered hollow under the pass, a large fire, four long tables, lanterns, pine branches. The three choirs rehearse, each at its table, each its own canticle, in hushed voices. The old folk play knucklebones and hum the old tune without thinking. No one mistrusts anyone.

Let the players go where they wish. Five clues are earned; three are enough to understand what is being prepared and where.

- **The three canticles.** Listening to one choir reveals nothing: it is lovely. Listening to two choirs in turn, and succeeding at a Wisdom (Insight) or Charisma (Performance) check DC 13, makes you hear that the two tunes fit together. Enora says it without being asked if you speak to her kindly: "They go together. I tried it with my cousin from the quarries. Master Hoël said it was the surprise and not to spoil it."
- **The old tune.** Asking for the words makes the old folk laugh: "It has none." Mamm Goz does not laugh. Alone with you, she says: "It has words. We do not sing them. My grandmother said: the day we sing them before the Organ, it is the Organ that answers." If the party tells her what it has seen at the abbey or the well, she unties her belt: it is the knotted cord. `[MONDE] {"carte": "Corde à nœuds de Mamm Goz"}`. She shows the ridge path.
- **The Cantor's case.** Hoël never lets it out of his sight except to conduct. He sets it then under the chapel porch. Seeing it requires watching Hoël (Perception DC 12), taking it requires a distraction or Sleight of Hand DC 14: when a character finds it, `[CARTE] {"objets": [{"nom": "étui du Chantre", "cache": false}]}`. Lock DC 14. Inside: a sheet where the three canticles are written one under the other, and beneath them, in fainter ink, three verses in old speech; and a letter: "The well spoke or fell silent, little matter. You have your choir. Make it sing the evening of the solstice, when the wind turns. A carriage will await you at the pass. — P.-L., Provost's Hall."
- **The bellringer's cabin.** It is empty: the great horn of the shepherds has been brought to the pass "for the festival." Father Tudal explains, delighted, that the horn serves to cover the wind on stormy nights, "so we do not hear the Organ, it is an old custom." The iron bars at the foot of the mouths, the vanes, he has always seen them: "They are for closing when it blows too hard."
- **Hoël himself.** He receives the party with warmth, offers them a place at the table of elders, makes the children sing for him. He lies on nothing he believes. Insight DC 14: he never says "tomorrow," he says "when the wind turns." Confronted with the verses, he does not deny: "You are afraid of a song. Listen to it first."

**Preventing the festival from below** is possible and counts for scene 3. Each successful means removes **one** verse (remove the last first): convince the parents of a choir to keep their children (Persuasion DC 14, or make them hear the three verses together, in hushed tones, far from the pass: the fire drops all at once and everyone understands); get Enora to sing off-key on purpose (she will do it for her grandmother); unmask Hoël before the whole village with the letter. Hoël does not let himself be arrested at the village: he has two guards, the people love him, and he leaves for the pass with the children who remain. There will always be at least one choir left.

If the party has prevented nothing at forty minutes of play, the wind turns earlier than expected: you hear the Organ give its first note, very low, and Hoël makes the children stand. The whole village goes up to the pass with lanterns.

## Scene 3 — The Stone Organ (40 minutes, final fight)

Place `orgue_de_pierre`, ambiance `mer_tempete`, music `tension` then `boss`.

The journey from the village to the pass is written like the previous ones, to "The Stone Organ"; two hours of climbing, you do not advance the day. By the ridge path (the knotted cord), the party arrives before the procession and chooses where to position itself; by the trail, it arrives with them.

A cirque of basalt columns tall as towers. Among them, ogival niches. Three vigil lights burn before three of them: the mouths of the west, the middle, and the east. The wind enters and exits them in three deep notes. At the center, the standing stone. The children line up before the mouths, the shepherds to the west, the chapel in the middle, the stone-cutters to the east. Hoël climbs onto the stone's base, raises his hands. It is snowing.

- Approaching unseen: group Stealth DC 13. If successful, the party acts before everyone on the first round.
- Enemies: **Master Hoël** (a **fanatic**, card "Cultist Fanatic"), his two **choir guards** (two veterans, card "Warrior Veteran"), and, drawn by the song from the first round, one **harpy** (card "Harpy") per character, circling above the cirque. Aim for a Moderate fight to start, becoming Hard when the Breath rises; the scale is below.
- **The verses.** The children sing. At the end of the second round, then the fourth, then the sixth, one verse ends (minus those the party removed at scene 2: remove the last first). With each verse:
  - **first verse**: the blast. Every creature on the stones makes a Strength save DC 13 or is pushed three meters away from the Organ and falls Prone. Until the end of the fight, ranged attacks beyond nine meters have disadvantage, and bare flames go out (not the vigil lights, sheltered in the mouths).
  - **second verse**: **the Breath** comes from the three mouths and takes shape above the standing stone (an **air elemental**, card "Air Elemental"). It obeys no one. It takes first what makes the most noise: the harpies, then those who shout or cast spells aloud.
  - **third verse**: the song is sung. The silence is broken: the wind falls all at once, and in this stillness you hear, from very far away, from the west, something answer. The fight continues, but the chapter ends on a loss to bear (see the end).
- Silencing the Organ, from simplest to most certain:
  - **close one mouth**: lower its vane (one action and a Strength (Athletics) check DC 13, against the wind; the guards defend them). Write for example `[CARTE] {"objets": [{"nom": "vanne de l'ouest", "etat": "baissé"}]}`. Each mouth closed removes one verse; all three closed, the Organ falls silent, whatever is sung.
  - **blow the great horn**, on its stand near the entrance: one action, and a Constitution check DC 12. If successful, the horn covers the song until the beginning of the next round of the bellringer: the verse in progress is delayed one round. You can try again.
  - **take away a choir**: a character who spends his action speaking to the children at one mouth (Persuasion DC 12, automatic success for one whom Enora trusts, or if Mamm Goz is there) makes them run toward the trail. A choir gone removes one verse.
  - a Silence spell placed on a mouth silences it while it lasts. Making Hoël fall is not enough: the children know their canticle by heart and continue, eyes shut, as long as the wind plays.
- The harpies do not attack the children: they want the adult singers and those who fight. Their song does not mingle with that of the Organ. They flee as soon as the Breath rises against them or only one remains.
- The Breath returns to the mouths as soon as the Organ falls silent, or at the end of the round following the last possible verse.
- Terrain: the standing stone provides total cover; the steps are difficult terrain; the niches of the northwest and northeast are out of the wind (you are not pushed there); the snowfield is difficult terrain; the columns can be climbed (Athletics DC 15).
- The guards surrender when Hoël falls or when the Breath appears. Hoël himself does not surrender as long as a child sings; when the last one falls silent, he sits on the base and does not defend himself anymore.

## End of chapter (15 minutes)

Music `triste` then `victoire`.

**If the song was not sung to the end.** The wind falls to its three notes. The parents come back up for the children, without a word louder than the other. Mamm Goz has the three vanes lowered "until spring" and tells Enora: "You know it now. You will keep it like me: in your throat."

**If the song was sung.** The third silence is broken. The wind no longer plays in the Organ: there is no wind at all. If the three silences are broken, say it plainly through Mamm Goz's mouth: "There. She is awake. All that is left is to know who called her, and what he meant to tell her." If one or two still hold, the Sleeper stirs and does not rise: chapter 5 will say what that changes.

**The choice that counts.** What to do with Hoël? He believed he was doing good and he put children in front of that. The village would hang him; Father Tudal asks that he be left with him; taken away, he knows the house of the one who pays. And what about the words, which the players now have before their eyes? Note their choices in the journal: the campaign will remember.

What the party must have understood: "P.-L." is not a name, it is a title. The Cantor's notebook gives the address: `[MONDE] {"carte": "Carnet du Chantre"}`, "Provost's Hall, Lantern Quay," at Port Lumen. The **Provost of Lights** is the man who names the lighthouse keepers, pays their oil, and decides which fire burns. The lighthouse of Mistsalt, extinguished at the very beginning, was already him. And, according to the Weigher's ledger, he owes more money than he possesses: he is not buying a wake-up, he is paying a debt. To whom, chapter 5 will tell.

Rewards: the village pools together, eighty gold pieces per character, and Mamm Goz gives what the shepherds kept for hard winters: **Boots of the Winterlands** (card "Boots of the Winterlands"). In the bellringer's chest, at the bottom of the northeast niche (to show when found: `[CARTE] {"objets": [{"nom": "coffre du sonneur", "cache": false}]}`): a **Wind Fan** (card "Wind Fan"), two **Potions of Healing** (card "Potion of Healing") and a horn to drink from, ringed with silver, worth two hundred gold pieces. On Hoël: his notebook, one hundred twenty gold pieces in letters of exchange from Port Lumen, and a copper ring with three waves. Award the party the next level (`niveau`) at the end of this chapter.

End the session at the pass, in the morning. From there, you see the plain for the first time, and far off a city and the sea. On the road down, a carriage waits, lanterns lit, with no driver: the one that was to take the Cantor away. Let the players decide if they get in.

## Difficulty Scale

Adjust to the highest level on the character sheets and the number of characters present. "Per character" counts those who play tonight.

- **Level 5**: at the bridge, only one veteran (Maden) with the scouts. At the Organ, only one choir guard, and the Breath is wounded as soon as it appears: it has only half its hit points.
- **Level 6**: as written.
- **Level 7 or 8**: at the bridge, one more scout. At the Organ, Hoël is a **mage** (card "Mage") who sings his spells, and one more harpy circles the cirque. At level 8, a third choir guard.
- **Two characters**: only one choir guard, two harpies in total, and the first verse does not end until the end of the third round.
- **Five characters**: one more choir guard, and the Breath rises from the first verse.
- If the fight turns bad by chance: Mamm Goz arrives by the ridge path with the shepherds and takes away a choir; a guard drops his weapon seeing the Breath; or a rusted vane gives way and falls on its own.

## Timing

First session: scenes 1 and 2; stop when the procession leaves for the pass. Second session: scene 3 and the end. If the bridge takes more than thirty minutes, Maden lowers the pole himself: "Go on. I am not paid for this."
