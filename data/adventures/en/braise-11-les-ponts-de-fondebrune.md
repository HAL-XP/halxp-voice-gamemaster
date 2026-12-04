# The Ember Beneath, Chapter 11: The Bridges of Meltbrow

Sequel to: `braise-10-le-jardin-immobile`

First chapter of the third tier of the Ember campaign, "The Ashen Crown," to play after "The Still Garden." Two sessions of an hour and a half, for 3 to 5 characters of level 11 (scaling at the bottom). Creatures: SRD 5.2 only, with their stat block between parentheses.

## The party's level (read this first)

Written for four characters of level 11. At the start, look at the highest level on the sheets and the number of characters present, and tune each fight with the encounter-building budget and the "Difficulty scaling" section. The chapter has two fights and a contest; the contest is won as much by cunning, skill and words as by weapons.

## The campaign in four sentences (GM secret)

The last **Ember** of Ardéon the Smith sleeps under Clavière behind the **Door of Seven**; **Escarbille**, the god's spark, won the **Sap Key** but left half her light in the burning Heartwood, and only the **Ashen Crown**, the god's crown that fell with him into the Ashen Heights, can give it back. **Ignar the Brazier King**, king of the fire giants, has worn that crown for a hundred years in the crater where the god's skeleton lies, and he believes himself the god's heir. Chancellor **Ottilie Verrouard** sent **Counsellor Velours** to escort the party: in secret, he is to offer Ignar the Clavière Ember in exchange for the crown. This chapter is the way into the Ashen Heights: **Meltbrow**, the forge town, which pays tribute to Ignar and knows the road to the crater.

## What happened before

Read the campaign journal. It says:
- How much **light** Escarbille has left (the number of fire marks taken by the Heartwood, and the braziers relit in the Still Garden).
- Whether the party accepted **Velours's escort** at the end of chapter 10, and whether it distrusts him.
- Whether **Tiloup** followed the party out of the forest.
- Who holds the **Sap Key**: Escarbille or the party.
- Whether **Brunehaut** is an ally (she is in Clavière).

If nothing is known (new game): Escarbille has half her light, she is grey and lights nothing anymore; the party accepted Velours's escort without quite believing in it; Tiloup came along; Escarbille keeps the Sap Key in her shirt.

## The essentials of the chapter for the GM

The party climbs into the Ashen Heights and reaches Meltbrow. The chapter has four parts:

1. **The climb.** Two days of ash and glass behind Velours. The heat, the glass underfoot, and Escarbille getting her colours back as it gets hotter.
2. **The Glass Market.** Meltbrow, the forge town clinging to a lava flow. While the giants' tribute is being loaded, crates of slag burst open: salamanders and magmins in the market, glass stalls shattering, and a little glassblower to save.
3. **The Founders' Contest.** The road to the crater crosses the Glass Desert and the Monastery of Bellows, whose monks guide only the bearers of the **Founders' Seal**. The seal goes to the winner of the contest, held this very week: the making, the bridge race, the duel of honour.
4. **Brasillon.** Ignar's son comes for the tribute and the seal "for his father." He sees Escarbille, and he understands what she is. A fight on the bridges above the lava, or a duel before the fire.

## Non-player characters

- **Counsellor Velours**, envoy of the Chancery: a smooth man in his forties, pearl-grey coat (he keeps it on even in the heat, and he does not sweat), kid gloves, a ring of small silver keys. A soft, warm voice. Tic: pays a compliment before every piece of bad news. He wants the party to find the road to the crater; he pays, he opens doors, he knows too much. Stat block **mage** (stat block "Mage"); he does not fight in this chapter, except to save his own life. Token type « noble ».
- **Escarbille**: grey on arrival, she gets her colours back as it gets hotter (one more red lock in Meltbrow). Funny, curious about everything that burns, she never lies to the party. Stat block **spy** (stat block "Spy"), she does not strike; fire does not burn her. Token type « voleuse ».
- **Tiloup**, if he came: twelve, boastful, climbs everything, sees the town with round eyes. Tic: "I know, I know!" Token type « enfant ».
- **Dame Fonderelle Brasque**, dean of the Council of Master Founders: a two-hundred-year-old dwarf, small and square, smoked-glass spectacles pushed up on her forehead, hands covered in burn scars. A deep, slow voice. Tic: taps a glass with a fingernail and listens to see if it sings before she answers. She wants Meltbrow never to pay Ignar's tribute again. Token type « vieille femme ».
- **Torbe Martelnoir**, champion of the founders, the one you face in the duel of honour: a bald dwarf with a beard braided with copper wire, very polite, very upright. Tic: cracks walnuts in his fist as he talks. He wants an opponent who does not cheat. Stat block **gladiator** (stat block "Gladiator"). Token type « forgeron ».
- **Pépite**, nine, apprentice glassblower: an apron too big for her, red cheeks, a blowpipe taller than she is. Tic: names every glass object like a person ("That's Madam Carafe"). She wants to see a giant up close, and she is going to regret it. Token type « enfant ».
- **Brasillon**, Ignar's younger son, a fire giant: four metres tall, black iron armour, beard and hair in low flames, a laugh like a forge bellows. Young and proud, he wants to prove to his father that he deserves to wear the crown one day. Stat block **fire giant** (stat block "Fire Giant"). His hounds: **hell hounds** (stat block "Hell Hound").
- **Ruffin Clearsand**, tracker of the Glass Desert: a thin human with a charming smile, a canvas turban, black glass goggles, triple-soled boots. Tic: swears "on my reflection." Velours pays him in secret to lead the party where it must go in the next chapter. Here he introduces himself, friendly, and offers his services. Stat block **scout** (stat block "Scout"). Token type « voyageur ».

## Places (identifiers for `lieu`)

`marche_du_verre`, `ponts_de_fondebrune` (the climb is played in narration)

## The World Map

The party is arriving in a new region, the Ashen Heights. If the party is not already at the foot of the mountains on the world map: `[MONDE] {"lieu": "Le Pied des Hautes-Cendres"}` first. The climb: `[MONDE] {"jour": 1}` for each night on the road, then `[MONDE] {"voyage": {"vers": "Fondebrune"}}`. At the end of the chapter, Dame Fonderelle gives the **Map of the Ashen Heights**: `[MONDE] {"carte": "Carte des Hautes-Cendres"}`, then `[MONDE] {"montre": true}` to look at it together. It shows Meltbrow, the Glass Desert, the Monastery of Bellows, the City of the Azers under its volcano, another volcano marked with a claw, and in the centre, a great black circle: the Master's Crater.

## Scene 1 — The Climb (10 minutes)

Narration, ambiance `vent_altitude`, music `braise_theme`.

Two days of climbing on black ash, behind Velours's grey horse. Not a tree. Flows of cooled lava, wrinkled like skin; fields of black glass that glitter in the sun and crunch under boots; far off, smoke rising from the craters, and at night, red glows along the horizon.

**The laws of the Ashen Heights**, to be felt right away:
- **The heat.** A day without enough water: DC 12 Constitution saving throw; on a failure, one level of Exhaustion. Velours has planned waterskins for everyone (he has planned everything).
- **The glass.** Walking an hour on glass without thick soles costs 1d4 hit points. Velours has triple-leather soles for everyone (he really has planned everything; Insight, DC 13: he knew how many they would be).

**Escarbille** walks ahead, and as the hours pass her hair changes: a grey lock turns red again. She laughs: "It's hot. I like the hot. It's like the mountain knows me." At night she sleeps by the fire and talks in her sleep, very softly, in forge words: "Gently, the metal... you have to listen to it." In the morning she does not remember.

**Velours**, if questioned: he answers everything, politely, and nothing useful. He knows Meltbrow "by reputation." Insight, DC 16: he has been there before, and recently.

## Scene 2 — The Glass Market (30 minutes, first fight)

Place `marche_du_verre`, ambiance `forge`, music `fete_ville`, then `combat`.

Meltbrow clings to the flank of a lava flow, in terraces: houses of black stone with green copper roofs, chimneys everywhere, and between the terraces, at the bottom of a gorge, a **channel of living lava** that flows down slowly, red and heavy. Chain bridges span it. Here people live on the mountain's heat: iron is smelted, glass is blown, bread is baked in the rock.

The **Glass Market** is the town's great square, under an open iron hall: stalls of glass in every colour (carafes, beads, spectacles, stained glass, glass swords for festivals), glassblowers' furnaces roaring, and at the back, on a platform, the **Council of Master Founders** sitting in the open air. It is **tribute** day: every year the town delivers to Ignar seven wagons of iron ingots and slag, and this morning the tribute crates wait at the edge of the square, sealed with black wax.

**Dame Fonderelle** receives the party (Velours wrote ahead: she was expecting them, and she does not like it). She taps a glass, listens, and says: "The crater? We don't go there. We send iron there." If the party mentions the Ashen Crown and Escarbille, she looks at the girl a long time, then: "That, little one, is an ember that walks." She explains the road:
- The Master's Crater is in the heart of the Ashen Heights, beyond the **Glass Desert**. Nobody crosses the desert without a guide from the **Monastery of Bellows**.
- The monks guide only those who bear the **Founders' Seal**, a plate of glass in which a small flame burns and never goes out. There is only one per generation.
- The seal goes to the winner of the **Founders' Contest**, held every seven years. It starts tomorrow. "You are entered. Your friend in the grey coat saw to it." (Velours smiles.)

**Pépite** hangs around the party from the moment it arrives: she wants a close look at Escarbille ("You glow a little, did you know?"), and she introduces Madam Carafe and Mister Jar, her favourite glasses.

**The attack.** As the tribute crates are being loaded, one of them starts to smoke. The black wax melts. Then they all burst open together.
- It is not iron: the top crates were full of **magmins** (stat block "Magmin"), who leap out laughing and set fire to everything they touch, and from the bottom crates come **salamanders** (stat block "Salamander"), chained by iron collars that give way. They are the "guardians" Ignar sends every year to escort the tribute; this year, someone broke the collars. Someone wanted disorder in the market the day the party arrives.
- Enemies: five **salamanders**, six **magmins** and four **magma mephits** (stat block "Magma Mephit") that come out of the furnaces. Total 10,000 XP: a Moderate fight for four level 11 characters.
- **The glass.** Each overturned stall (an action, or a blow from a salamander's tail) covers its squares and the neighbouring ones with shards: difficult terrain, and 1d4 piercing per square crossed without thick footwear. The hall's great panes fall if they are struck or if a salamander burns them: DC 15 Dexterity saving throw for whoever is underneath, 4d6 slashing.
- **Pépite** has climbed onto a stall to see better, and a salamander is looking at her. She cries "Madam Carafe!" and refuses to let go of her glasses. Saving her (reaching the stall, carrying her out of the hall, or drawing off the salamander) is the real urgency of the fight; she must never die, but she must be frightened.
- **Escarbille** does not fight, but fire does not burn her: she can walk into the flames the magmins light to get people out of there. The salamanders look at her oddly and hesitate to strike her (they recognise something).
- **Velours** takes cover behind the platform. Perception, DC 15, during the fight: he is not watching the salamanders, he is watching Escarbille, and taking notes in a little notebook.

**After the fight.** The salamanders' collars were filed, not broken (Investigation, DC 13). On one of them, a small fresh mark of a silver key, half rubbed away (Investigation, DC 18: the same as on Velours's ring). It was Velours who had the crates opened: he wanted to see what the mountain did to Escarbille, and what she would do before fire. He will never admit it; accused, he compliments the accuser and asks for proof. Dame Fonderelle, for her part, saw Escarbille walk in the fire, and has decided to back the party in the contest.

## Scene 3 — The Founders' Contest (45 minutes)

Place `ponts_de_fondebrune`, ambiance `forge`, music `fete_ville`, then `course_contre_la_montre` for the race, then `tension` for the duel.

The contest is held above the lava channel: four terraces of black stone, two on each side of the gorge, linked by **bridges of chains and planks**, and in the middle of the gorge, above the lava, a **round platform** hung from six chains, where the duels are fought. The whole town watches from the terraces. Three teams are entered: the party, the **High Flow team** (four young dwarf founders, very sure of themselves) and the **Glassmakers team** (three glassblowing women and an old master). Three events; win an event, score a point; the seal goes to the team with the most points.

**First event: the making.** Each team has an hour and a forge to make **a key that opens the Council's lock**, a bronze lock of which only the keyhole is known. Three successes before three failures, and each character can help once in their own way:
- Smith's or locksmith's tools, Sleight of Hand, DC 16: forge or file the key.
- Investigation or Arcana, DC 15: understand the lock by ear (tapping on it like Dame Fonderelle).
- Athletics, DC 14: work the bellows without flagging while the metal heats.
- **Escarbille** can lay her hand on the metal to heat it just right: one more success, but she leaves a little colour in it (she yawns). Let her offer, and let the players choose.
- Winning: the party scores a point. The Glassmakers make a very beautiful glass key that breaks in the lock; the High Flow team makes one that opens the lock, but takes longer than the party if the party succeeded.

**Second event: the bridge race.** Start from the north-west terrace, touch the bell on each terrace, come back. Every team runs at the same time, over the bridges. Play it in three rounds of racing, each character choosing a route:
- The **chain bridges** sway: Acrobatics or Athletics, DC 14, or you move at half speed. Failing by 5 or more: you slip and hang on by one hand (Athletics, DC 12, to climb back up).
- Above the channel, the **heat** rises from the lava: DC 13 Constitution saving throw for each round spent on a middle bridge; on a failure, 2d6 fire damage.
- **High Flow cheats**: in the second round, one of their dwarves cuts a chain of the bridge the party is crossing (Perception, DC 15, to see it first; otherwise, DC 15 Dexterity saving throw or you fall onto the platform below, 3d6 bludgeoning, and lose a round). Catching the cheat in the act gets them disqualified by Dame Fonderelle.
- Flying or teleporting spells are allowed ("The contest judges the arrival, not the road"), but the crowd boos, and Torbe, watching, frowns.
- Winning: the first team back scores a point.

**Third event: the duel of honour.** One champion from each team faces **Torbe Martelnoir** on the round platform, above the lava, until one of them yields or is pushed off the platform (the chains catch you, you do not fall into the lava, but you have lost). Torbe is a **gladiator** (stat block "Gladiator"). He fights cleanly, bows before and after, and respects those who fight well.
- The party's champion wins by pushing Torbe off the platform (Shove), by knocking him Prone and holding him for three rounds, or by making him yield (reducing him to less than half his hit points). No killing: whoever kills in a duel of honour in Meltbrow is driven out of town.
- The other two teams lose their duels against Torbe.
- Torbe, beaten fairly, holds out his hand and opens his fist: walnut shards. "Good. Very good." He becomes a friend of the party.

**The tally.** If the party has two points or more, it wins. On a tie, Dame Fonderelle taps a glass, listens, and gives the seal "to those whose glass sang truest": the party, if Escarbille walked in the fire at the market. Dame Fonderelle takes the **Founders' Seal** from the Council's chest, a plate of thick glass the size of a hand, with a small blue flame burning in the middle that never goes out. She hands it to the party. The whole town applauds.

## Scene 4 — Brasillon (30 minutes, second fight)

Place `ponts_de_fondebrune`, ambiance `forge`, music `tension`, then `boss`.

Just as the seal's blue flame passes from hand to hand, the lava in the channel begins to boil. **Hell hounds** come up the gorge leaping from rock to rock, and behind them, striding down the channel itself, lava up to his knees, a fire giant: **Brasillon**, Ignar's son. He has come for the tribute, and he was told (he does not say by whom) that the Founders' Seal was being handed over today. He laughs like a bellows:
- "My father's iron, and my father's seal. Everything that burns in these mountains is my father's."
- Then he sees **Escarbille**. He stops. He sniffs. He understands, all at once, that she has the god's fire in her. "And that. That is my father's too."

**The choices.**
- **The duel before the fire.** Fire giants respect the duel, the forge and a word given before the fire. A character can challenge Brasillon to a duel, in front of the lava, by the old law (History or Religion, DC 14, to know it; Dame Fonderelle whispers it if nobody knows). Brasillon must accept, or lose face before his hounds. The duel takes place on the round platform, one on one, until one yields. Brasillon yields at half his hit points, furious, and leaves without the tribute. A party that cheats during the duel unleashes the hounds and the giant.
- **The fight.** If nobody challenges him, or if he is humiliated, Brasillon attacks. Enemies: **Brasillon** (stat block "Fire Giant"), four **hell hounds** (stat block "Hell Hound") and the two **salamanders** that stayed chained at the end of the gorge. Total 11,400 XP: a Moderate fight for four level 11 characters.
  - The **bridges**: Brasillon can tear down a chain bridge with both hands (an action); everything on it falls onto the terrace below (3d6 bludgeoning) or, if the square is above the channel, catches onto the chains (Athletics, DC 15, or a fall into the lava: 10d10 fire damage, to be played only for a character who tried something truly crazy).
  - The **lava**: Brasillon and the hounds can walk in the channel; the characters cannot.
  - **Torbe**, if he is the party's friend, fights at its side. The founders, from the terraces, throw buckets of sand on the hounds (one hound per round loses its fire breath on its next turn).
  - **Velours** stays out of it. Perception, DC 16: during the fight, he meets Brasillon's eyes and raises two gloved fingers, the way you greet someone you know.
- **Brasillon beaten** (or yielded) steps back into the lava, spits, and says: "My father will know. My father always comes for what is his." He does not die here: if he drops to 0, he collapses into the channel and the lava carries him off, alive, downstream; he will be back in chapter 15. His dead hounds leave collars of black iron marked with a crown.

## End of the chapter (10 minutes)

Music `braise_theme`.

That evening, the town throws the party a feast, and for the first time in a hundred years, the tribute does not leave. Dame Fonderelle, on the Council's terrace, tells the party: "He will come back, or his father will. You have put us in a fine mess. Thank you." She gives:
- the **Founders' Seal**, which opens the door of the Monastery of Bellows and makes the guide-monks obey;
- the **Map of the Ashen Heights** (`[MONDE] {"carte": "Carte des Hautes-Cendres"}`), an engraved copper plate;
- glassmaker's boots for everyone (triple soles, no more cuts on the glass);
- to whoever won the duel, a **Meltbrow hammer**, a **+2 weapon** (stat block "Weapon, +1, +2, or +3") forged by Torbe, or another +2 weapon of their choice.

**Ruffin Clearsand** introduces himself at the feast, charming, a cup of wine in hand: "The desert? I know it like my reflection. I'll take you to the monastery in three days, not one more." Velours recommends him warmly. Insight, DC 17: Ruffin and Velours already know each other (a glance that was too quick). The party may hire him or not: without him, it will have to find the road alone, and the next chapter allows for that.

**Escarbille**, on the roof of the hall, watches the lava flow down the gorge. She has two more red locks. If a character joins her: "He looked at me like a thing. The giant. Like my seal, like your hammer." Then, lower: "In my dreams, the old man has a crown. It doesn't suit him. It's too small."

What the party should have understood: it has the Founders' Seal and the road to the Monastery of Bellows; Ignar now knows that an "ember that walks" is in his mountains; Velours seems to know everyone, even the giants.

Rewards: the seal, the map, the boots, the +2 weapon; the contest purse (two thousand gold pieces, shared). Grant the party level 12 (`niveau`) at the end of this chapter.

## Difficulty scaling

- **Three characters or fewer**: at the market, three salamanders and four magmins; on the bridges, two hell hounds, and Brasillon yields as soon as he is Bloodied.
- **Four characters of level 11**: as written.
- **Five characters, or level 12**: at the market, a sixth salamander; on the bridges, a **fire elemental** (stat block "Fire Elemental") rises from the lava behind Brasillon.
- If a fight goes badly through bad luck: the founders open the hall's sand sluices (the fire is smothered, the magmins flee); or Torbe leaps onto the platform and takes the giant by the beard.

## Timing

If an hour into play the party has not started the contest, make the market a short fight (the salamanders flee into the lava when half of them have fallen). If the contest drags, play the race in two rounds instead of three. If the session has to end before Brasillon, stop on the lava boiling under the platform and the first hell hound leaping onto the terrace.
