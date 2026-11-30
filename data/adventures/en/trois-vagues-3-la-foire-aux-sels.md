# The Three Waves, Chapter 3: The Salt Fair

Sequel to: `trois-vagues-2-le-silence-de-l-abbaye`

Third chapter of the original Three Waves campaign, to play after "The Abbey's Silence." Two sessions of about an hour and a half each. Written for 3 characters level 5; plays with 2 to 5 characters, levels 4 to 7, with the balancing rules given below. Creatures: SRD 5.2 only, with their bestiary entry in parentheses.

## Party Level (read this first)

This campaign follows your party, not the other way around. When you launch, look at the highest level on the character sheets and the number of characters present: adjust each fight to them, using the balancing scale and the "Difficulty Scale" section. If the party arrives here lower or higher than expected, don't say so: play the chapter as it is, at their size.

## The Campaign in Three Sentences (GM secret)

The **Circle of Three Waves** wants to wake the **Sleeper of the Shoals**. Three silences keep her asleep: the bell that does not ring (the Abbey, chapter 2), **the well that is not named** (here), the song that is not sung (later, in the mountains). Whoever pays for all this lives at Port Lumen, and already has someone in place.

## What Came Before

Read the campaign journal: it tells whether the Drowned Bell rang three times (the first silence is then broken, and the nights are bad all along the coast: begin with a new coming from the sea, a lighthouse that went dark by itself, a boat that returned with no one), what the party did with the bell, whether Théau followed them, whether they carry the Scroll of the Three Silences, the lantern of revealing, and a copper ring with three waves. Never contradict what the players have experienced. If nothing is known (new campaign): the bell went silent, the party has the scroll and lantern, and knows from Anselme's registers that the Circle sends wax "to the well," at the end of the salt road.

## The Chapter at a Glance for the GM

Tone of the campaign, as the table requested: mystery, without turning it into an investigation. Clues are not given freely: each is found by a player action and reveals only a piece of the truth. One clear lead per scene, never a dead end.

**Greysalt** is a town on stilts in the middle of The Grey Marshes. Once a year **the Salt Fair** is held there, where people from all the land come to buy. At the center of the square is a brine well older than the town. It has a name, and custom says no one speaks it: people say "the Old One," "the one in the middle," children learn a counting rhyme where one word is missing. People believe it is a salt maker's superstition. It is the second silence: as long as the name is not spoken **by many voices at once**, it holds.

The Circle's hand here is the fair's weights mistress, **Lady Riwanon**, everyone calls her **the Weigher**. For three years she has lent to the salt makers and bought their debts: almost the whole town owes her money. Tonight, the fair's last night, she auctions the last lot, which she has had entered herself. The crier will announce it, and the custom of auctions says the crowd repeats the name of each lot at each bid. This lot is the well. Under its name.

**The well's name is "Ouvelen."** Never write it in the narrative before a character finds it (see scene 2), and after that, as little as possible. **Table rule**: from the moment the players know it, if one of them writes or speaks it in a message during scene 4, that counts as one more voice (the rite advances one step, one time only). Tell them without reproach, in one sentence: the well has heard. Warn them once, when they learn the name: "It is better not to repeat that name."

Beneath the square, the well opens into a salt cavern. The Weigher will be there during the auction, with her men, to receive what rises.

## Non-Player Characters

- **Nolwenn**, sixteen years old, salt maker. Talks fast, in bursts, laughs to hide her fear. Her father owes forty gold pieces to the Weigher and has not come back from the dikes in three days. She knows the dikes, the galleries, and the rhyme. Token type « pecheuse ».
- **Gweltaz**, the old weigher, seventy-five years old, retired to Heron Isle. Slow voice, long pauses, he weighs his words as he weighed the salt. He gave up his post when Riwanon arrived. He knows the name and will not speak it: he will write it, if you are worthy. Token type « ancien ».
- **Lady Riwanon, the Weigher**, fifty years old. Even voice, polite, never hurried; she calls each by what they owe. She hates no one: she keeps accounts. She knows who the party is and will offer them a price first. Token type « marchande ».
- **Master Corentin the Crier** (nothing to do with the apprentice from Mistsalt: do not confuse them, always call him "the crier"). Stentorian voice, good-natured, he knows nothing: he reads what is written. Token type « saltimbanque ».
- **The Weigher's men**: former tax collectors. Few words. Token type « homme de main ».

## Places (identifiers for `lieu`)

`chaussee_noyee`, `foire_aux_sels`, `galeries_de_sel`, `puits_sans_nom`

## The World Map and the Journey

This chapter has its own land, **The Grey Marshes**. The party enters at the Landing, at the end of the salt road. The Scroll of the Three Silences counted two days from Stonebridge: it has taken three, the road is flooded. Two maps are found here (write their exact names):

- **The Salt Maker's Map**: traced by Nolwenn if the party helps her. It shows the Landing, Greysalt, The Saltworks, and Heron Isle.
- **The Old Weigher's Ledger**: given by Gweltaz at the end, or found at his place. It shows the Chapel of the Drowned, the Ferry, and the road to the Bald Mountains. It is mistaken on one point; see the maps list.

The journey from the Landing to Greysalt takes a day: `[MONDE] {"voyage": {"vers": "Sel-Gris"}}` at departure, scene 1 on the way, `[MONDE] {"jour": 1}` at arrival.

## Scene 1 — The Drowned Causeway (20 minutes, opening fight)

Place `chaussee_noyee`, mood `silence`, music `mystere` then `combat`.

Dusk over the marsh. The old stone road sinks into water in places. In the middle, a gap: only half the causeway remains, and a plank thrown across. Two torches burn on either side, planted by no one knows whom. A salt cart is stopped before the gap, with no beast and no one.

- Lights dance on the water, to the north, then the south: **will-o'-wisps** (stat block "Will-o'-Wisp"), one per two characters, rounded up. They show at first only as distant lanterns that call. With them, in the mud at the foot of the gap, two **giant toads** (stat block "Giant Toad"). Aim for a Weak fight.
- The will-o'-wisps seek to draw a character off the causeway, into the water. Wisdom (Insight) DC 13 to understand these lights are held by no hand. They flee when one is destroyed.
- What is wrong, to find by a player action: the sign at the roadside bore a name, scraped away by knife, and not long ago (Investigation DC 12: the blade was a salt maker's knife). The cart's shafts are intact: the beast was unhitched, not torn free.
- On the dead tree's island (go by raft, swim, or see something glinting with Perception DC 13): a sack. Inside, a debt note with a balance seal, torn in two: "Forty gold pieces, owed to Lady Riwanon." Show the sack when a character reaches it: `[CARTE] {"objets": [{"nom": "sac du saunier", "cache": false}]}`.
- After the fight, **Nolwenn** comes out of the reeds, pole in hand. She planted the torches: she has been looking for her father three days. The sack is hers. If the party helps her or returns it, she traces The Salt Maker's Map: `[MONDE] {"carte": "Carte de la saunière"}`, and leads them to Greysalt by the safe dikes.

## Scene 2 — The Salt Fair (40 minutes, investigation)

Place `foire_aux_sels`, mood `village_nuit`, music `mystere`.

Arrival at night: `[MONDE] {"jour": 1}` then the location map. A floor over the water, lanterns, bundles of salt tied with rope, a crowd buying, weighing, arguing. In the middle of the square, a round well. People walk around it without thinking. Under the awning of the weights house, a woman writes in a register.

The last auction will be called at midnight. Let the players go where they wish. Four clues can be earned; three are enough to understand what will happen and where to go down.

- **The rhyme.** Children jump rope near the well: "One for the salt, two for the wind, three for… " and they jump a beat in silence, "four for those inside." Asking for the missing word makes the children run. Nolwenn, pressed gently: "We do not say it. We never have. My grandmother said if everyone said it at once, it would answer."
- **The rim.** An inscription has been hammered there for centuries. To the eye, nothing legible. The light of the **lantern of revealing**, or a rubbing with charcoal on cloth (Investigation DC 14), makes seven letters stand out. It is the name. Give it to the players then, one time only, with the warning of the table rule.
- **The debt register** (under the awning; the Weigher does not let it out of her sight: needs a distraction, at night, or Sleight of Hand DC 14). Almost all the salt makers are in it. On the last page, in different ink: "Last lot, valued at one sou: the square's well, under its name." And in the locked chest, a letter with the seal of three waves: "The bell is lost or guarded, it matters little. Make them say the name. I will pay the whole town's debts if they serve this. — P.-L."
- **Gweltaz**, on Heron Isle (an hour by boat with Nolwenn; or he has come to the fair, sitting alone on the west quay, if time is short). He does not speak the name. He says: "A well that is not named is a well asleep. I held the balance forty years so no one here would have reason to cry out." If the party proves to him what Riwanon is preparing, he reveals the rest: the weights house cellar opens to the old salt galleries, and the galleries to the well chamber; and there below is a winch that lowers a stone onto the well, "for when the sea rose."
- **The Weigher herself** receives the party without trouble. She knows where it comes from. She offers a price: five hundred gold pieces, and the cancellation of Nolwenn's father's debts, if the party leaves tonight. She does not lie on one point: she will pay. Insight DC 13: she looks at the well each time she says "tonight."
- **Nolwenn's father**: he is in the weights house cellar, with three other salt makers who had refused to cry out. One more reason to go down.

The cellar trapdoor is under a mat, at the threshold of the weights house: when a character finds it (Gweltaz points it out, or Investigation DC 13), `[CARTE] {"objets": [{"nom": "trappe de la cave", "cache": false}]}`.

**Stopping the auction from above** is possible and counts for scene 4: publicly return the salt makers' debt notes (the chest), persuade the crier not to read the last lot (Persuasion DC 15, or show him the letter), or silence the square another way. Each successful means removes **one** of the three calls in scene 4. The crowd is too large to stop entirely: at least one will always remain.

## Scene 3 — The Salt Galleries (25 minutes, maze)

Place `galeries_de_sel`, mood `grotte_marine`, music `tension`.

Beneath the cellar, corridors carved in salt, a man's width wide, turning and crossing each other. It is dark. Players move their own tokens and see only what their light has touched: **never describe the map to them**, say only what they see from where they are, and let them get lost a little.

- Time counts: announce, when they enter, that you hear the crier starting the lots above. About every ten moves the group makes, give the time by a sound: applause, a bell, "going once!" If they dawdle really (more than twenty minutes of play), scene 4 begins with one call already cried.
- The **salt gallery grate** blocks the path to the back. It opens only by the **rusted lever**, at the end of a dead end: when a character presses it down, write both together, `[CARTE] {"objets": [{"nom": "levier rouillé", "etat": "baissé"}, {"nom": "grille des galeries", "etat": "ouverte"}]}`, and make the grate grind far off.
- Two smugglers' traps, kept by the table: the **hollow slab** (a hidden pit in a corridor; the salt sounds hollow there) and the **props of room 2** (a tripwire that brings the salt ceiling down; it glints in the light). Describe the clue when a character passes close; the table asks for the rolls.
- In one of the chambers, the four locked salt makers, including Nolwenn's father, **Erwan**. Freed, they go up on their own, and if they reach the square before midnight, they remove one call from scene 4 (the salt makers believe them).
- In another chamber, two of the Weigher's men play dice by a brazier: two **thugs** (stat block "Tough"). They surrender if surprised two to one.
- The chests at dead ends: in one, old bronze weights and thirty gold pieces; in the other, locked (DC 13), a **pearl of power** (stat block "Pearl of Power") rolled in oilcloth.
- The back of the galleries opens into the well chamber: `[CARTE] {"lieu": "puits_sans_nom"}`.

## Scene 4 — The Well Without a Name (30 minutes, final fight)

Place `puits_sans_nom`, mood `grotte_marine`, music `tension` then `boss`.

A chamber of white salt, pillars thick as towers, and at the center a basin of black brine under the round light from the well above. The rope and bucket hang down. You hear the square, far up: a voice announcing, a crowd answering. The Weigher sits on a salt block, her register on her lap. Her men hold the winch.

- Approaching unseen: group Stealth DC 13. Success, the party acts before everyone on the first round.
- The Weigher speaks first: she restates her offer, higher, and adds something true. "You think I want something to wake. I want to be paid. The one who pays wants the waking. Ask yourselves what he owes, and to whom."
- Enemies: Lady Riwanon has at her side her **captain** (stat block "Guard Captain"), and one **thug** (stat block "Tough") per character. She herself does not fight (a **noble**, stat block "Noble"): she falls back toward the north gallery. Aim for a Moderate fight at first, becoming Hard when the Brine rises; the scale is below.
- **The calls.** Above, the crier puts the well to auction, and the crowd calls its name. At the end of the second round, then the fourth, then the sixth, a call comes down through the well (less those the party removed in scenes 2 and 3: remove the last one first). With each call:
  - **first call**: the brine overflows. All squares within three meters of the rim become difficult terrain, and every creature there makes a Strength saving throw DC 12 or falls Prone.
  - **second call**: **the Brine** rises from the basin, a black and glistening mass (a **black pudding**, stat block "Black Pudding"). It obeys no one and takes what is closest to the basin.
  - **third call**: the name has been spoken by a whole crowd. The silence is broken: the brine becomes clear as sea water, and something, far away, answers for the second time. The fight continues, but the chapter ends in a loss to record (see the end).
- Silencing the well, from simplest to most certain: lower the **stone** with the **winch** (two actions, or one alone with a Strength DC 13 check; the Weigher's men defend it): `[CARTE] {"objets": [{"nom": "treuil de la dalle", "etat": "baissé"}]}`, and no more voices descend; a Silence spell at the rope's foot smothers one call while it lasts; shouting louder than the crowd does nothing.
- The Brine returns to the basin as soon as the well is closed, or at the end of the round after the last possible call.
- Terrain: pillars block entirely; the rim is difficult terrain; the basin is one and a half meters deep; the ladder climbs to a ledge; the salt ramp is difficult terrain; the brazier can be overturned.
- Thugs surrender when the captain falls. The Weigher never fights: captured, she gives up her register and says what she knows (see the end). If she escapes by the north gallery, she leaves the register.

## End of Chapter (15 minutes)

Music `triste` then `victoire`.

**If the name has not been cried three times.** The brine stills. Above, the fair ends in confusion, and at dawn Gweltaz takes the balance "until someone younger is found." The salt makers burn their debt notes on the square, without a sound: they have understood something.

**If the name has been cried three times.** The second silence is broken. The well now gives sea water, thirty miles from the coast. Gweltaz says only: "One remains. That one is not kept by a stone." In the rest of the campaign, the sea rises through the land through wells and rivers, and people know it.

**The choice that matters.** What to do with the Weigher? She believes nothing and can tell all: given to the salt makers, she risks her life; left free for her register, she vanishes and will reappear; taken with you, she is a useful and dangerous prisoner. And what of the name, now that the players know it? Note their choices in the journal: the campaign will remember.

What the party should understand: the three silences are three ways of staying silent, and the Circle breaks them each time **through the mouths of the land's people**, never by its own hand. Whoever pays signs "P.-L.": someone from Port Lumen, and from Riwanon's register, they owe them more money than they own. The third silence, "the song that is not sung," is in the Bald Mountains, to the northeast: Gweltaz gives the **Old Weigher's Ledger**: `[MONDE] {"carte": "Registre du vieux peseur"}`.

Rewards: the salt makers pool together, sixty gold pieces per character. Gweltaz gives what the old weighers kept for dry years: an **decanter of endless water** (stat block "Decanter of Endless Water"). From the captain: a purse of fifty gold pieces and the chest key. In the salt makers' chest, at the back of the west gallery (show when found): old offerings, two **potions of healing**, and an amber necklace worth one hundred fifty gold pieces. Grant the party the next level (`niveau`) at the end of this chapter.

End the session on departure: the road to the Bald Mountains leaves the Chapel of the Drowned. Let the players look at the world map and say how they leave. Nolwenn does not follow them: she has a father to bring home. She gives them her pole.

## Difficulty Scale

Adjust to the highest level on the character sheets and the number of characters present. "Per character" counts those who play tonight.

- **Level 4**: on the causeway, only one will-o'-wisp and the two giant toads. In the well chamber, the captain is a **bandit captain** (stat block "Bandit Captain") and the Brine an **ochre jelly** (stat block "Ochre Jelly").
- **Level 5**: as written.
- **Level 6**: on the causeway, one will-o'-wisp per character. In the well chamber, one more thug, and two men posted on the ledge with crossbows (two **scouts**, stat block "Scout").
- **Level 7 or more**: as at Level 6, and what rises from the basin is a **water elemental** (stat block "Water Elemental") made of brine.
- **Two characters**: only one thug total with the captain, and the first call does not come down until the end of the third round.
- **Five characters**: one more thug, and the Brine rises with the first call.
- If the fight goes badly by bad luck: Erwan and the freed salt makers arrive by the north gallery with salt shovels, one thug drops his weapon seeing the Brine, or the stone, eaten away, falls of itself onto the well.

## Timing

First session: scenes 1 and 2; stop when the cellar trapdoor opens. Second session: scenes 3 and 4. If after forty minutes of scene 2 the party has not found the trapdoor, Nolwenn runs back: she saw the Weigher go down there, "and they shut it behind her."

## Traps (kept by the table)

- `galeries_de_sel`: the **hollow slab** (hidden pit) and the **props of room 2** (collapsing roof), see the galleries scene.
- `puits_sans_nom`: the **gallery sump**, a spiked pit under a salt crust in front of the salt-workers' chest. Clue: footprints that all walk around it.
