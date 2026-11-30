# The Four Bells of Clearpeak

Original adventure for one evening of about two hours, for 3 to 5 characters of level 6 to 8; scaling instructions at the bottom. Tone: an investigation in a mountain monastery cut off from the world by the storm, a monster hidden among the monks, a final fight in the wind, above the void. Creatures: SRD 5.2 only, with their bestiary card in parentheses.

## The essentials for the GM

The monastery of Clearpeak is perched at the very top of the Needle, above the valley of Valcombe. A stone bridge, the **Sky Bridge**, links it to a second peak, the **Bell Rock**, where four bronze bells hang under stone arches. For four hundred years, on that rock, **the Sleeper** has slept, a very old wind of the summits. While it sleeps, the valley has mild summers and gentle winters. Every morning at dawn, the monks ring the four bells in the order of their chant, and the Sleeper goes back to sleep.

For nine days, the bells have been silent. The Sleeper stirs, and the valley is battered by storms: hail, avalanches, roofs torn off. The Mother Abbess has sent the little novice Pio down to seek help.

The truth: three months ago, an **oni**, a blue horned ogre-mage who changes shape at will, came up to the monastery. He locked away the cellarer, **Brother Bastien**, and took his face. Since then, one by one, he has made four more monks disappear ("gone on pilgrimage", he says): they are all locked in the ice cellar under the monastery, put to sleep by the cold, alive. The oni is keeping them for the great feast he has promised himself. Nine days ago, he stole the clapper of the North bell and hid it in the founder's crypt, where no one goes. Without it, the chant cannot be rung, and the Sleeper is waking.

What he wants: tonight, at the rising of the full moon, the Sleeper will be fully awake. The oni will go to the Bell Rock with his **iron gourd**, and shut the Sleeper inside it. Master of such a wind, he will hold the whole valley: sheep, harvests, and children, in tribute.

## Non-player characters

- **Pio**, eleven, novice. Chatty, he counts his steps so as not to look at the void. He knows the dawn chant by heart, the one that gives the order of the bells. He wants Brother Côme found, who is teaching him to read.
- **Mother Aurore**, the abbess, very old, nearly blind, very sharp of hearing. Soft, firm voice; she counts her words. Tic: "Listen to the wind." She suspects something is wrong in her house, without knowing what. She keeps the **dawn candle**.
- **Brother Bastien**, the cellarer: he is the oni. Tall, round, red-cheeked, a laugh that rattles the bowls. Tic: "Eat, eat, my friends!" He serves everyone twice and never eats ("I tasted in the kitchen"). He wears the keys to the storeroom and the ice cellar on his belt. He wants to delay the visitors, keep them away from the crypt and the ice cellar, and get Dame Isaure blamed. He is an **Oni** (card "Oni").
- **Dame Isaure de Vauclair**, a knight on pilgrimage, grey braid, hard stare. Tic: "We shall see." Every night she goes down to the foot of the crypt stair to pray for her brother, a monk here, who died last year, buried behind the iron door nobody has opened for her in three months, and she does not want anyone to know. A **Knight** (card "Knight") who can become an ally.
- **Master Fulbert Grêlon**, a scholar of storms, nervous, covered in notebooks, a kite on his back and a barometer around his neck. Tic: "Fascinating!" He wants to measure the Sleeper, and asks too many questions about the bells: a perfect suspect, but innocent. He has read in an old treatise that "a mountain demon can drink a wind into an iron gourd, on the night of the full moon, if it is awake".
- **Brindille**, the monastery's big dog (card "Mastiff"). Gentle with everyone, except Brother Bastien, whom she never takes her eyes off, growling.
- **The locked-up brothers**: the real Brother Bastien (thin, bearded, three months in the ice cellar), Brother Côme, Sister Agathe, Brother Lucas, Brother Mathurin. They are common folk (card "Commoner") and do not fight.

## Places (identifiers for `lieu`)

`pont_de_corde`, `monastere_cimeclaire`, `crypte_cimeclaire`, `pont_du_ciel`

Here the `pont_de_corde` is the monks' bridge, on the way to Clearpeak; the hut is their empty waystation. At the start of scene 1, write `[CARTE] {"objets": [{"nom": "coffre du péage", "retire": true}, {"nom": "barrière du péage", "retire": true}, {"nom": "feu des péagers", "etat": "éteint"}]}`: there are no toll-keepers and no toll.

## Scene 1 — The monks' bridge (20 minutes, fight or trickery)

Place `pont_de_corde`, ambiance `montagne_vent`, music `tension` then `combat`.

Opening: the council of Valcombe pays a hundred and fifty gold pieces per person for the bells to ring again. Pio has been guiding the characters since dawn; behind him he leads Pebble, the mule loaded with provisions. In mid-afternoon, under snow falling sideways, they reach the rope bridge, above a bottomless gorge. On the roof of the hut across the way, two great grey shapes with leathery wings: **Wyverns** (card "Wyvern"), driven from the summits by the storm, who have made a nest of the waystation. Pio: "They never came down this low."

- **Sneak across**: the snow hides well. Group Stealth check, DC 15. On the swaying bridge, running requires Acrobatics DC 10, or fall Prone.
- **Lure them away**: the mule's dried meat, thrown far into the gorge or onto the north-east path, draws them off (Animal Handling DC 15, or a well-chosen spell). Pio cries a little for Pebble if someone suggests the mule: a good idea can save him.
- **Scare them**: fire, a great noise: Intimidation DC 16, with Advantage from a fire or thunder spell. They fly off, but will come back.
- **Fight**: aim for a Moderate fight. The wyverns prefer to attack whoever is on the bridge. The wind makes the bridge snap: all the map's rules for the bridge and its ropes apply. Kill no one with the gorge: whoever falls catches the ropes (DC 13 Dexterity saving throw) or is fished out, in bad shape, from a ledge ten meters below the bridge.

## Scene 2 — Clearpeak (35 minutes, investigation)

Place `monastere_cimeclaire`, ambiance `monastere`, music `chant_des_moines`.

The monastery: a courtyard of flagstones under snow, a great pole in the middle where prayer ribbons snap, the storeroom to the north under its roof and arch, the Mother's cell to the north-west, the chapel to the north-east, the guests' dormitory to the south-west, the refectory to the south-east, and at the back of the refectory, to the east, the gate of the Sky Bridge, from which you can see, through the snow, the Bell Rock and its four arches. At moments the wind howls, then falls silent all at once, like a breath.

Mother Aurore receives the characters under the chapel porch. She tells them: the silent bells, the stolen clapper, four brothers gone "on pilgrimage" without saying goodbye, which is not like them. She asks them to find the clapper. Brother Bastien arrives laughing, offers soup, and takes charge of everything: he lodges the characters in the dormitory, offers to guide them everywhere, except "down below, it's damp, nothing to see".

Night falls fast. Let the characters talk to whoever they like, one or two lines per person. What each knows:
- **Pio**: the dawn chant, which he sings if asked, counting on his fingers: "The North rocks it, the East tucks it in, the South sings to it, and the West puts it to sleep." He saw two Brother Bastiens on the same night: one in the courtyard, one at the storeroom window. He was told he dreamed it.
- **Dame Isaure**: curt, she distrusts strangers. If caught at night on the crypt stair, she admits she comes to pray for her brother in front of the iron door, which Bastien keeps locked "because of the ice" (Insight DC 12: she is telling the truth). One night she saw a cold mist slip under the crypt door "as if it knew where it was going".
- **Master Fulbert**: he talks about the Sleeper, and about his treatise on iron gourds, with misplaced enthusiasm. Brother Bastien tries to get him blamed: "He asks a lot of questions, that scholar." If questioned seriously, he lends his notes: the Sleeper will wake fully at moonrise, tonight.
- **Mother Aurore**: at night she has heard a step too heavy in the courtyard, "the step of a man carrying another man on his back".

Clues to unmask Brother Bastien:
- **Brindille** growls at him and him alone (Animal Handling DC 10 to understand it is no accident).
- **The storeroom ledger**, in the storeroom (locked door, the key is on Bastien's belt; Thieves' Tools DC 15, or Strength DC 17). Investigation DC 14: three months ago, the handwriting changes all at once. And since then, whole sides of meat have been brought up from the valley, though the monks eat only soup. `[CARTE] {"objets": [{"nom": "registre du cellier", "etat": "ouvert"}]}`.
- **The tracks in the snow**, from the storeroom door to the Sky Bridge gate: a man's footprints, but sunk as deep as a giant's (Survival DC 13).
- **He never eats**, and he never comes to the offices (Insight DC 14 watching him at supper).
- **The Mirror of Dawn**, in the chapel: a great mirror of polished bronze. By the light of the dawn candle, it shows things as they are. Mother Aurore lends the candle to whoever tells her frankly what they suspect. Whoever has Brother Bastien reflected in it sees a blue giant, horned, with white tusks. `[CARTE] {"objets": [{"nom": "cierge de l'aube", "etat": "allumée"}]}`.
- A paladin's **Divine Sense**, or a detection spell, marks him as a fiend.

**If Bastien is unmasked before nightfall**, he bursts out laughing, grows, turns blue, horns and tusks (`cri_monstre`), casts Darkness on the courtyard and flees as mist toward the Sky Bridge. Go straight to scene 4, without the gargoyles, or with them if evening has already come. He does not fight at the monastery: he has an appointment with the moon.

## Scene 3 — The ice cellar and the crypt (25 minutes)

Place `crypte_cimeclaire`, ambiance `crypte_glacee`, music `mystere`.

The crypt stair, at the back of the storeroom, goes down into the cold (`pas_escalier`). At the bottom, the stair ends at the iron door of the ice cellar. Behind it, a single great vaulted hall gripped by frost: the ice cellar to the west, the monks' tombs to the south, the founder's crypt to the north-east. It is dark.

**The ice cellar.** Locked door: Bastien's key, Thieves' Tools DC 16, or Strength DC 18 (`porte_grince`). `[CARTE] {"objets": [{"nom": "porte de la glacière", "etat": "ouverte"}]}`. Inside: cut blocks of ice, hanging sides of meat, and, lying on straw under the frost, the five monks. They are barely breathing. Warming them (a fire, a blanket and a round of care, or any spell that heals) wakes them. The real Brother Bastien, thin, bearded, says in a cracked voice: "He took my face. He took the clapper. He put it with the Mother." "The Mother" is the founder, in the crypt.

**The founder's crypt.** A low hall, rows of monks' tombs, and to the north-east, in a niche, on a dais, the statue of **Mother Sigrune**, the founder, holding a stone lamp before her. At the foot of the dais, right of the statue, the **founder's reliquary**, a black wooden chest. That is where the oni hid the clapper, passing as a mist.

- **The founder's lamp** (object "dalle de la lampe", genre statue de feu; its source is the statue). A flagstone in front of the statue breathes the lamp's fire in a cone on whoever sets foot on it. The oni's mist did not set it off.
- Clues: on the plinth, the epitaph: "Walk in my steps, and my lamp lights your way. Walk beside them, and my lamp burns you." In the floor, a line of footprints carved into the stone climbs from the south in an arc, by the right, up to the reliquary: whoever follows them does not step on the flagstone. Old scorch marks, fanning out in front of the statue. And on the lamp, a tiny glyph (the table knows how to have it found and read).
- **In the reliquary**: the **clapper of the North bell**, a mass of bronze the size of a child (heavy: whoever carries it has their Speed reduced by three meters), and a **Ring of Feather Falling** that Mother Sigrune wore (card "Ring of Feather Falling"). `[CARTE] {"objets": [{"nom": "reliquaire de la fondatrice", "etat": "ouvert"}]}`.
- If Dame Isaure is with them, she knows the epitaph by heart, but not its meaning.

## The gargoyles (whenever it suits you, 15 minutes, fight)

Place `monastere_cimeclaire`, ambiance `tempete_montagne`, music `combat`.

At nightfall, when the characters come back up from the crypt or go out into the courtyard, the Sleeper draws a great breath, the snow spirals above the monastery (`tonnerre`), and the gargoyles tear themselves from the roof gutters. Four **Gargoyles** (card "Gargoyle"), one at each corner of the courtyard. Aim for a Low fight: they are there to raise the pressure, not to kill.

- The monks run to shelter in the chapel. Dame Isaure fights, if she has been left free to do so.
- Meanwhile Brother Bastien, in the confusion, turns into mist and slips off toward the Sky Bridge, his iron gourd at his belt. A character watching him sees him go (Perception DC 15).

## Scene 4 — The Sky Bridge (30 minutes, final)

Place `pont_du_ciel`, ambiance `tempete_montagne`, music `boss`.

The Sky Bridge: a stone arch three meters wide, fifteen long, edged by a mere low curb, above two hundred meters of void. On the other side, the Bell Rock: a round stone plateau under four arches, a bell at each, to the north, east, south and west, a rope hanging from each bell; a fifth one, cracked and mute, lies to the south-west. In the centre, on the stone cradle, the snow is spinning on itself, faster and faster: the Sleeper waking. The full moon rises behind.

The oni is on the rock, in his true form, the uncorked iron gourd raised toward the cradle. He sneers: "Too late, my friends. Eat, eat!"

- Enemies: **the oni** (card "Oni") and **the Sleeper**, an **Air Elemental** (card "Air Elemental") that is on no one's side: on its turn, it strikes whatever is closest to the cradle. Aim for a High fight, which can be softened by ringing the bells.
- **The gourd.** If, at the end of the third round, the oni still holds his uncorked gourd within nine meters of the cradle, the Sleeper is drawn into it and comes back out at the oni's command: it then strikes the characters. To prevent it: make the oni drop the gourd (shove him, grapple him, or deal him at least twenty damage in a single hit: he lets it fall), or strike the gourd itself (AC 19, 20 Hit Points), or lull the Sleeper first.
- **The bells.** First the clapper must be put back in the North bell: an action and a DC 13 Strength (Athletics) check, in the wind. Then each bell is rung with an action by pulling its rope, in the order of Pio's chant: North, East, South, West. The ropes stay in place on the map: make each bell heard (`cloche`) and keep count yourself.
  - **A right bell**: the Sleeper slows. It loses one of its two attacks per right bell rung, and its Whirlwind no longer recharges. At the fourth, it lets out a long sigh and falls back asleep: the snow falls, the wind goes quiet, it leaves the fight. Once asleep again, the oni can no longer draw it in.
  - **A wrong bell** (out of order): it rings sour, the Sleeper rears up, its Whirlwind recharges at once, and they must start again from the North.
  - The oni casts Darkness on the bell being approached, Sleep or Charm Person on whoever holds a rope, and turns into Pio or Dame Isaure to sow doubt.
- **The gusts.** At the start of each round, on initiative count 20, each creature on the bridge or at the edge of the rock makes a DC 13 Strength saving throw or is pushed three meters in the direction of the wind (whichever you choose). Whoever goes over the edge catches hold with a DC 13 Dexterity saving throw and hangs on, then climbs back with Athletics DC 13. On a failure: no one dies falling here, a gust of the Sleeper throws them back onto the rock, 4d6 Bludgeoning damage, and Prone. Whoever wears Mother Sigrune's ring does not fall: they float.
- **Dame Isaure**, if she comes: she holds the bridge and strikes the oni. **Pio**, if he was allowed to come, knows the chant and shouts it at the top of his lungs from the terrace.
- The oni regenerates ten Hit Points each turn: he must be hit hard and together. If he drops below a quarter of his Hit Points and the Sleeper is asleep again, he tries to flee as mist toward the summits. Let him go or not, as the table wishes.

## End (5 minutes)

Music `chant_des_moines` then `victoire`.

At dawn, the whole community climbs onto the Bell Rock, the real Brother Bastien at their head, a blanket over his shoulders. The four bells ring the chant, in order, and day rises over a white and calm valley. Pio rings the West bell, the one that puts to sleep, and he does not count his steps.

Rewards: the council of Valcombe pays the promised hundred and fifty gold pieces to each (`argent`). Mother Aurore leaves the **Ring of Feather Falling** to whoever found it, and gives the party the founder's **Cloak of Protection** (card "Cloak of Protection") and two **Potions of Healing** (card "Potion of Healing"). If the iron gourd is still whole, Master Fulbert buys it for two hundred and fifty gold pieces "for science". Record everything with `butin`.

Hook for what comes next: shaken, the iron gourd gives out a tiny wind whistling a tune. It is not the Sleeper. It is another wind, one shut in there already, somewhere else, long ago.

## Difficulty scaling

Go by the highest level on the sheets and by the number of characters present.

- **Level 6**: at the monks' bridge, a single wyvern, and a **Griffon** (card "Griffon") circling without coming close. In the final, the oni has only 100 Hit Points, and the Sleeper is drawn in only at the end of the fourth round.
- **Level 7**: as written.
- **Level 8**: in the final, two of the gargoyles survive on the arches of the Bell Rock and attack whoever pulls the ropes (or two new ones, if all fell). The Sleeper has its Whirlwind recharged on the first round.
- **Two characters**: a single wyvern; two gargoyles; in the final, Dame Isaure comes regardless, and the clapper is already in the North bell (the real Brother Bastien insisted on putting it back himself).
- **Five characters**: one more gargoyle, and while the Sleeper is awake the oni regenerates ten more Hit Points each time (twenty instead of ten).
- If the fight goes badly through bad luck: the North bell rings by itself in a gust, a freed monk pulls a rope from the terrace, or Brindille leaps at the oni's throat and trips him.

## Timing

If at forty minutes the party has not yet reached the monastery, a gust tears the clouds open and shows the way: Pio knows a shortcut that avoids the bridge. If at an hour and a quarter no one has gone down to the crypt, Dame Isaure comes to find the characters: "There is a mist going down to the Mother. I want you to see." If at an hour and a half the oni has not been unmasked, the gargoyles rise, and he slips off toward the Sky Bridge: the final begins.
