# The Three Waves, Chapter 5: The Provost's Debt

Continuation of: `trois-vagues-4-le-chant-des-monts-chauves`

The fifth and final chapter of the original Three Waves campaign, to be played after "The Song of the Bald Mountains." Two sessions of one and a half hours each. Written for 3 characters of level 7; it plays from 2 to 5 characters, from level 6 to level 9, with the balancing scale given at the bottom. Creatures: SRD 5.2 only, with their bestiary card in parentheses.

## The party's level (read this first)

This campaign follows the party, not the other way around. When you launch it, look at the highest level on the character sheets and the number of characters present: adjust each fight to suit them, using the balancing guide and the "Difficulty Scale" section. If the party arrives here higher or lower than expected, don't say so: play the chapter as written, to their size.

## The campaign in three sentences (GM secret)

The **Circle of Three Waves** was never more than one man and his purse: **Master Aurèle Kervadec, Provost of Lights** at Port Lumen, the officer in charge of all the lighthouses on the coast. Twenty years ago, his ship, *the Luminous*, was lost on the Shallows; the **Sleeper** gave him back to the shore, him alone, against a promise: "I gave you back to the shore. You will give me back the shore." The three silences were the locks of her sleep; the lighthouses are the bars that keep her at sea: tonight, at the great tide, he extinguishes the last and greatest, the **King Beacon**.

## What came before (this is where it all matters)

Read the campaign journal and count **how many silences have been broken**: the bell of the Abbey (chapter 2), the name of the well (chapter 3), the song of the Organ (chapter 4). This number, from zero to three, sets the final: it is the number of **waves** that will assault the King Beacon (see scene 3; at least one always comes). Tell the players by what they see arriving:

- **no silences broken**: the sea is high and heavy, nothing more. People at the port say it is a bad tide.
- **one**: the water has risen a meter in the Low Quays; you move by boat there.
- **two**: the Low Quays are drowned, the city's wells give seawater, and at night you hear something breathing under the quay.
- **three**: she is awake. The sea pulls back very far, like before a wave, and does not come back yet. Everyone watches the sea.

Also read what the party did with the Drowned Bell, the Weigher and her ledger, Hoël, and whether he got in the carriage at the pass. Never contradict what the players have lived through. If nothing is known (new game): two silences are broken, the party has the Cantor's Notebook with the address of the Provost's Hall, and it arrives on foot by the Pass Gate.

## The essence of the chapter for the GM

Tone of the campaign, as requested by the table: mystery, without making it an investigation. Here, the mystery closes: the players know almost everything, they lack the why. Give it to them through the objects and through the Provost's daughter, not through a speech.

**Port Lumen** is the great city of the coast. Its pride is its fires: a hundred lanterns along Lantern Quay, and at the end of a causeway, on a black rock, the **King Beacon**, the lighthouse seen from all the coast. Tonight, the lighters of the Provost's office go along the quay and, for the first time in living memory, **they extinguish them**. Order from the Provost: "oil economy, in rough weather." No one dares say anything.

The Provost is not mad and hates no one. He has kept his word for twenty years to something that gave him back life, he has paid from his fortune, then from others', and he believes that by paying to the end he will save at least the city, "since it will take the shore anyway." He is wrong, and part of him knows it.

His daughter, **Azenor**, knows it entirely. She is an apprentice keeper. For a year she has been relighting in secret, at night, the fires her father makes go dark. **She is the one who wrote, without signing, the very first letter that brought someone to the lighthouse of Mistsalt.** Keep this revelation for scene 2.

## Non-player characters

- **Master Aurèle Kervadec, the Provost of Lights**, sixty years old. Low and weary voice, complete sentences, never a word raised; he says "the shore" as others say a first name. He wears a bronze key at his neck and, on his left hand, a copper ring with three waves, more worn than all those the party has seen. Token type « seigneur ».
- **Azenor Kervadec**, twenty-two years old, an apprentice keeper. Speaks plainly, looks directly, has hands stained with oil. She loves her father and will not follow him. She does not ask to be spared: she asks to be relighted. Token type « marin femme ».
- **Captain Brieg**, chief of the lighters. Old soldier, obeys, does not like what he is being made to do tonight. Token type « capitaine de la garde ».
- **Lady Soazig**, clerk of the Provost's office, seventy years old. Deaf in one ear, knows where every paper is, has never asked a question. Token type « scribe femme ».
- **The lighters**: men and women of the Provost's office, pole on their shoulder. Token type « garde ».
- **The Beacon knights**: two honor guards of the King Beacon, in armor. Token type « chevalier ».

## Places (identifiers for `lieu`)

`quai_des_fanaux`, `hotel_de_la_prevote`, `fanal_roi`

## The world map and travel

This chapter has its own map, that of **Port Lumen**. The party enters by the Pass Gate. Two maps are gained here (write their exact names):

- **Plan of the Coast's Fires**: taken from the Provost's office. It shows the Provost's Hall, the Oil Hall, and the King Beacon, with its causeway. It is mistaken on one point; see the maps list.
- **Azenor's Sketch**: given by Azenor. It shows the Keepers' Chapel, the Low Quays, and the boat path to the foot of the King Beacon.

From the Pass Gate to the quay, an hour through the city: `[MONDE] {"voyage": {"vers": "Quai des Fanaux"}}`, without advancing the day.

## Scene 1 — Lantern Quay (25 minutes, encounter)

Place `quai_des_fanaux`, ambiance `village_nuit`, music `mystere` then `combat`.

Night falls, it is raining. Along the quay, six great lanterns on their masts; three still burn. A team of lighters advances from one to the other with their poles, and extinguishes them. Before the Provost's Hall porch, an unharnessed black carriage. At the end of the quay, the King Beacon causeway sinks into the sea; there, the great lighthouse is dark.

- The **lighters**: Captain Brieg (a **Guard Captain**, card "Guard Captain"), one **spy** of the Provost's office (card "Spy") per character, mixed among the passersby, and four **guards** (card "Guard"). Aim for a Weak fight: they are people doing their trade.
- **Without fight**: if the party arrives in the carriage from the pass or shows the Cantor's Notebook, Brieg takes them for the continuation of the master of song and escorts them to the porch. Otherwise, Persuasion DC 14 (advantage if a character rekindles a lantern before him: he removes his hat), or Deception DC 15.
- **Relighting the lanterns** is possible and counts for scene 3: each lantern of the quay relit and still burning when the party leaves the quay wins one round in the final (the first wave arrives one round later per lantern, two rounds at most). Write for example `[CARTE] {"objets": [{"nom": "lanterne de la fontaine", "etat": "allumée"}]}`. The lighters extinguish them again if left to their work.
- What is wrong, to find by a gesture: the lighters' poles all have a new snuffer, forged this month (Investigation DC 12); the passersby look at the sea and not the lanterns; the **Provost's Hall gate** is locked from inside (lock DC 15, or Brieg's key).
- Brieg, beaten or convinced: "The Provost has gone up to the Beacon with the two knights and had the oil brought down, to the Oil Hall. Down, do you hear? No one has ever brought oil down from a lighthouse." His daughter stayed at the Hall, "locked in, for her own good."

## Scene 2 — The Provost's Hall (40 minutes, exploration)

Place `hotel_de_la_prevote`, ambiance `phare_interieur`, music `mystere` then `tension`.

The Provost's great office. Dark flooring marked with a rose of winds, wood panels, three tall windows where rain streams down, a low fire. And, on a round table, a **relief model of the shore** with a small brass lighthouse for each fire. Almost all are lying down.

Let the players search. Five things are found; three are enough to understand everything.

- **The model.** Each small fallen lighthouse is an extinguished fire, and beneath each a date. The first fallen three months ago: Mistsalt. The three still standing: two small fires to the north, and the King Beacon. Investigation DC 12: someone has righted several of these, by hand, recently, and another has laid them back down.
- **The log of *the Luminous*** (in the Provost's office, to search: `[CARTE] {"objets": [{"nom": "bureau du Prévôt", "etat": "fouillé"}]}`). A book swollen with seawater, twenty years old. Last page, in trembling handwriting: "Forty men. She gave me back to the shore, me alone. She said: I gave you back to the shore, you will give me back the shore." And below, in recent ink: "Three locks, then the fires. The last fire the night of the great tide. After, I will owe her nothing."
- **The register of fires** (on the lectern). The accounts of the Provost's office: the Kervadecs' fortune passes through it entirely in three years, in "wax," "loans to salt makers," "choir fees." The last line, in Lady Soazig's hand: "Still owed: nothing. Still in the till: nothing."
- **The Provost's strong box** (locked, DC 15; the key is on the Provost's neck). Inside: the **Plan of the Coast's Fires**, `[MONDE] {"carte": "Plan des feux de la côte"}`, two **Potions of Healing** (card "Potion of Healing"), and a **Gem of Brightness** (card "Gem of Brightness") in a case marked "for the day we must relight."
- **Azenor.** She is locked in the next room: you hear her knock at the small south door (locked, DC 13, or battered down: `[CARTE] {"objets": [{"nom": "porte du réduit", "etat": "ouverte"}]}`). Freed, she quickly says what she knows: her father is at the King Beacon; he had all the oil brought down to the Oil Hall; he wedged the lens with an iron bar; and the causeway will be under water before midnight. She knows another way: a boat, from the Low Quays, to the keepers' stair. She sketches **Azenor's Sketch**: `[MONDE] {"carte": "Croquis d'Azenor"}`. If you ask her, or when the party speaks of Mistsalt, she drops her eyes: "The letter to the mayor of Mistsalt, that was me. I could not go to every lighthouse."

**The guardians of the office.** The Provost left behind what has guarded his house for three generations: a **Shield Guardian** (card "Shield Guardian"), standing between the windows like ceremonial armor, and an **Animated Armor** (card "Animated Armor") per character, in the wood panels. They wake when the strong box, the office, or the small door is forced, not before. Aim for a Moderate fight. Azenor can stop them with a word if she is already freed ("They know my voice"): that is the reward for seeking her first.

**Carrying away oil.** Without oil, you cannot relight the King Beacon. The Oil Hall is two streets away: Azenor leads the party there, the barrels are there, under seals of the Provost's office. It takes one, it weighs a hundred kilos: two characters to carry it, or a wheelbarrow, or a spell. Note who carries it: in scene 3, you will have to bring it up.

## Scene 3 — The King Beacon (45 minutes, final fight)

Place `fanal_roi`, ambiance `mer_tempete`, music `tension` then `boss`.

The arrival: by the causeway (the Plan of the Fires says it is passable: it is no longer, the water covers it to the waist and each character makes a Strength save DC 13 or loses ten minutes and arrives soaked, Prone at the foot of the tower) or by Azenor's boat and the keepers' stairs (without trouble). Then three hundred steps.

The top of the tower. A round platform of pale stones, in the open air, ringed by a wall as broad as a battlement and an iron railing; at the center, the great lamp of brass and glass, cold. An iron bar is wedged across the lens. All around, far below, the black sea. The Provost stands near the lamp, bareheaded. He does not turn around right away.

- **He speaks first.** "You have come a long way. So have I." He denies nothing. He explains in three sentences what he owes, and to what. He offers the party to come back down: "In an hour, it will be done, and there will be no debt for anyone." Insight DC 12: he looks at the iron bar like one looks at something one would like to see taken away by another.
- **Convincing him** is possible, not easy: Persuasion DC 17, reduced to 14 if Azenor is there, to 12 if you put the *Luminous* log in his hands open to the last page ("Forty men. You owe her forty, not a shore."). If successful, he does not fight, sits against the lamp and says how to relight it; his knights lay down their arms. The waves come anyway.
- Enemies, if he fights: **the Provost** (a **Mage**, card "Mage") and his two **Beacon knights** (card "Knight"). Aim for a Moderate fight to start, becoming Hard with the waves; the scale is below.
- **The waves.** Count the broken silences in the journal: that is the number of waves, **at least one**. The first arrives at the end of the second round (plus one round per lantern of the quay relit, two at most), the following ones every two rounds. Each wave climbs along the tower, passes the railing and takes shape on the battlement. **When a wave arrives, what remains of the previous one falls back to the sea.**
  - **first wave**: **the Surge**, a dark blade of water that rears up (a **Water Elemental**, card "Water Elemental"). All bare flames on the platform go out.
  - **second wave**: **the Drowned of the Luminous**, three silhouettes of water and salt still wearing their seaman's jackets (three **Specters**, card "Specter", and at their head a **Ghost**, card "Ghost": the Provost's first mate, who seeks only him). If the Provost is still standing, they go to him first.
  - **third wave**: **the Hand**. It is not a creature you fight: five columns of water tall as the tower close over the lamp (a **Hydra**, card "Hydra", made of seawater: its heads are fingers). It wants only the lamp and those standing less than three meters from it.
- **Relighting the King Beacon** ends it all. It takes three gestures, in whatever order you wish, and each takes one action:
  - **remove the bar** wedging the lens: Strength (Athletics) check DC 15, or two characters together, DC 12. `[CARTE] {"objets": [{"nom": "barre de la lentille", "etat": "baissé"}]}`.
  - **pour the oil**: the barrel must be at the top (bringing it up by the trap takes a full round for whoever carries it, and that one does nothing else; show it then: `[CARTE] {"objets": [{"nom": "tonneau d'huile", "cache": false}]}`); pouring is an action, no check. `[CARTE] {"objets": [{"nom": "tonneau d'huile", "etat": "brisé"}]}`. Without a barrel: the Gem of Brightness, placed in the lens, replaces it for tonight.
  - **light it**: a flame, a fire spell, a lighter. In this wind, Dexterity check DC 13 for a lighter or torch; a spell succeeds automatically. `[CARTE] {"objets": [{"nom": "lampe du Fanal-Roi", "etat": "allumé"}]}`.
- **When the lamp lights**, describe it at length: the beam sweeps the bay, and everything the sea had brought up falls back all at once. The creatures of the waves vanish. On the quay below, you see the lanterns relight one by one: the lighters have understood.
- Terrain: the lamp provides total cover; the battlement is difficult terrain, slippery; its railing holds, you do not fall by chance (a creature pushed against it stops there); the stair trap closes.
- The knights surrender when the Provost falls or yields, or at the first wave. The Provost, at zero hit points, is not dead: he is on his knees, and it is up to the players to say what becomes of him.

## End of campaign (20 minutes)

Music `triste` then `victoire`.

**If the King Beacon is relit.** The Sleeper does not rise. If at least one silence still held, she sleeps again: the sea drops in the night, the wells give fresh water in the morning. If all three were broken, she stays awake, at sea, held by the fires: say it plainly. The shore will henceforth live with something that watches behind the horizon, and with lighthouse keepers who know why they light.

**If the party fails** (all Prone, or the lamp still dark at the end of the round after the last wave). No one dies on the tower: the wave carries everyone back to the shore, in the morning, on the beach of the Low Quays, alive. The lower city is under water, the King Beacon has fallen. And each character wakes with, in their head, the same phrase: "I gave you back to the shore." It is an end, and it is the beginning of another campaign, if the table wants it.

**The choices that matter.** What to do with the Provost? The city would judge him; Azenor asks that he finish his days keeper of the smallest lighthouse of the shore, "to light it every evening"; the debt, meanwhile, is not paid: forty men. And who keeps the King Beacon now? Azenor takes it if you offer it to her. She offers the party what the Provost's office gave only three times: the title of **Keepers of the Fires**, and a bronze key that opens all the lighthouses of the shore.

Come back to what the players left behind them, by the journal, one sentence each: Mistsalt and its relit lighthouse, the abbey and its bell, Greysalt and its well, High Horn and Enora who keeps a song in her throat. Leave each player the last word of their character.

Rewards: the city gives two hundred gold pieces per character. From the Provost's office strong box, Azenor gives a **Cloak of the Manta Ray** (card "Cloak of the Manta Ray"), a **Ring of Water Walking** (card "Ring of Water Walking"), and the Gem of Brightness if it was not used. Award the party the next level (`niveau`).

## Difficulty Scale

Adjust to the highest level on the character sheets and the number of characters present. "Per character" counts those who play tonight.

- **Level 6**: on the quay, only two guards with Brieg and the spies. In the office, no Shield Guardian: the armors alone. At the King Beacon, only one knight; the Surge has only half its hit points, and the Hand has only three fingers (three heads).
- **Level 7**: as written.
- **Level 8 or 9**: on the quay, one more spy. In the office, one more armor. At the King Beacon, one more knight; with the Surge comes a second Water Elemental at level 9.
- **Two characters**: at the King Beacon, only one knight, only two Specters with the Ghost, and the first wave arrives one round later.
- **Five characters**: one more knight, one more Specter, and the bar of the lens is welded by salt (DC 17, or three characters together, DC 13).
- If the fight turns bad by chance: Azenor arrives by the stair with Captain Brieg and four lighters; the Ghost stops before the Provost and does not strike; or lightning strikes the lamp and lights it for a moment, long enough for a wave to fall back.

## Timing

First session: scenes 1 and 2; stop when the party leaves the Oil Hall with its barrel. Second session: scene 3 and the end. Keep twenty real minutes for the end: it is the last of the campaign.

## Traps (kept by the table)

- `hotel_de_la_prevote`: the **lock needle** of the Provost's chest: it pricks whoever opens it without the Provost's key. Clue: a pinhole under the keyhole. Forcing the chest also wakes the shield guardian.
