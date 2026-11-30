# The Ember Beneath, Chapter 5: The Shifting Edge

Sequel to: `braise-4-la-cle-d-argent`

First chapter of the second tier of the Ember campaign, "The Walking Forest," to play after "The Silver Key." Two sessions of an hour and a half, for 3 to 5 characters of level 5 (scaling at the bottom). Creatures: SRD 5.2 only, with their stat block between parentheses.

## The party's level (read this first)

Written for four characters of level 5. At the start, look at the highest level on the sheets and the number of characters present, and tune each fight with the encounter-building budget and the "Difficulty scaling" section. Level 5 changes a lot (Extra Attack, 3rd-level spells): the fights of this tier are written for it, so don't be afraid to run them as written.

## The campaign in four sentences (GM secret)

Under Clavière sleeps the last **Ember** of Ardéon the Smith, behind the **Door of Seven**; four of its locks have turned, three remain: wood, ash and the hand. **Escarbille**, the god's spark, has gone with the **Walking Forest**, a forest born of Ardéon's ashes that moves every night toward whatever smells of the god; in the heart of that forest grew the **Sap Key**, guarded by the fey of the **Autumn Court**. The Chancellor, **Ottilie Verrouard**, has sent after the party a company of lumberjack mercenaries, the **Highcut Company**, with secret orders to fell the forest's heart and pull the key out of it. And through the forest wanders a charming old nobleman, the **Grey Count**, who is neither old, nor noble, nor charming.

## What happened before

Read the campaign journal: it says which keys have turned in the Door of Seven and which the party kept, whether Grisaille is in the cells, and whether the party accepted Ottilie's commission (a thousand gold pieces to "bring back the thief and the keys"). Never contradict what the players lived through. If nothing is known: the four city keys have turned, the party accepted the commission "for show," it has one of Escarbille's two sending stones, and the whole city watched it leave.

## The essentials of the chapter for the GM

**The travel rule of this tier.** The forest moves a few leagues every night, always to the southwest, toward the Ashen Heights where the god's body lies. Its places stay in the same position relative to each other: the **Map of Seasons** (end of scene 4) shows the inside of the forest, and it does not change. What changes is the outside: each night, `[MONDE] {"jour": 1}`, and you describe what can be seen from the forest's edge in the morning. In this chapter: first night, the red ramparts of Clavière two leagues away; second night, Clavière is only a red line on the horizon and the forest is crossing wheat fields. Sleeping while the forest walks is a scene in itself (scene 3).

**The laws of the fey**, to keep throughout the tier, even though the Court only appears in chapter 7 (the Walkers know them and teach them to the party in scene 4):
- You eat or drink nothing among the fey without paying (a memory, a song, a name). Whoever has eaten without paying becomes the **guest** and can no longer leave without the host's permission.
- You never give your whole true name.
- You don't say "thank you" to a fey: it means "I owe you something."
- A promise made to a fey holds, always, on both sides.

**This chapter**: the departure with the Highcut Company, a half-swallowed farm where a family must be saved, the first night when the forest starts walking with the camp inside it, then **Rootvillage**, home of the **Walkers**, people who have followed the forest for three generations. Their eldest gives the Map of Seasons and tells the way: the Ford, the Bells, the Court.

**Brunehaut Highcut** is frank, funny and likeable; she believes she is cutting "a cursed forest that eats farms." Her sealed orders are in a chest on her wagon. She hasn't read them: she was told to open them only "at the heart." They say: "Fell the heart. Take the key. The heroes must not have it before you. — O." If the party reads them, it knows what Brunehaut doesn't. This chest travels with her until chapter 9 (`coffre de Brunehaut` on the camp map).

**Escarbille**, at the other end of the sending stone (twenty-five words, once a day, both ways), says this in this chapter: "I'm at the Court. They're nice. But I can't leave anymore. I ate some blackberries. That was stupid." She doesn't know much more; she's a little scared and she's bored.

## Non-player characters

- **Brunehaut Highcut**, head of the Highcut Company. Tall, red-haired, a frank laugh, a two-handed axe taller than a child. Tic: measures everything by eye ("That one, forty cords"). She wants to be paid and to bring her lads home alive. Stat block **tough boss** (stat block "Tough Boss"). Token type « mercenaire femme ».
- **The Company lads**: some twenty lumberjacks, wagons, four big dogs. Stat blocks **tough** (stat block "Tough") for the lumberjacks, **mastiff** (stat block "Mastiff") for the dogs. Brunehaut's second, **Ferrand the Surly**, thin, unshaven, never smiles and reads orders over people's shoulders. Token type « homme de main ».
- **The Mortier family**, from the swallowed farm: **Jean Mortier**, big, calm, never lets go of his pitchfork; **Margot Mortier**, who shouts orders at everyone, even the bears; their three children **Pierrot**, **Lise** and **Baby** (who really is called Baby, "we didn't have time"); and **Fleurette**, the cow, stuck in the barn. Token types « paysan », « paysanne », « enfant ».
- **Tiloup**, twelve, of the Walkers: lively, boastful, climbs everything, barefoot in all seasons. Tic: "I know, I know!" just before not knowing. He wants to see the world outside. Token type « enfant ».
- **Granny Heather**, eldest of the Walkers, a hundred years old. Slow voice, creaking like dry wood. Tic: lays her hand on the nearest trunk before answering, "to ask." She wants the forest to get where it's going without being hurt; she doesn't like axes. Token type « vieille femme ».
- **Escarbille**, only through the stone in this chapter.

## Places (identifiers for `lieu`)

`ferme_avalee`, `clairiere_des_cloches` (the first night's camp, if you want a map), `village_racine`

## The World Map

The party has the plans of Clavière; they are no use anymore. A new region map opens: the Walking Forest. Departure: `[MONDE] {"voyage": {"vers": "La Lisière Mouvante"}}`. At the farm: `[MONDE] {"voyage": {"vers": "La Ferme des Mortier"}}`. Each night in the forest: `[MONDE] {"jour": 1}`. To the village, with Tiloup: `[MONDE] {"voyage": {"vers": "Le Village-Racine"}}`. At the end of scene 4, Granny Heather gives the **Map of Seasons**: `[MONDE] {"carte": "Carte des Saisons"}`, then `[MONDE] {"montre": true}` to look at it together.

## Scene 1 — The Departure (10 minutes)

Place `ferme_avalee` (on arrival), ambiance `foret_jour`, music `foret_theme`.

The morning after the Council of Keys. Through the Sunset Gate you can see the forest: it has already gone a league in the night, and behind it the earth is turned over in long furrows, as if a herd of giants had walked there. It smells of warm resin and gingerbread.

The **Highcut Company** waits before the gate: twenty lumberjacks in checked shirts, three wagons, four dogs, and Brunehaut sitting on a stump, who stands up and holds out a hand the size of a shovel. "The city's heroes! The Chancellor's sending us along with you. I cut, you talk. We'll get on fine."

- She is sincere: Insight, DC 12, she isn't lying. She doesn't know much: she has to "bring back a wooden key," and her orders are "sealed, for the heart."
- **Ferrand the Surly**, her second, stares at the party too long. Insight, DC 14: he knows more. The Chancery pays him extra to make sure the orders are carried out, whatever Brunehaut thinks of them.
- **Brunehaut's chest** is in the lead wagon, padlocked. It hides a **poisoned needle** (clue: a small shiny hole near the keyhole, Perception DC 15). Reading the orders now takes a trick (at night, while everyone sleeps; Sleight of Hand DC 15 to take the key from Brunehaut's belt, or picking the lock, thieves' tools DC 15). It isn't required: it will still be there in chapter 9.
- The players can refuse the Company: Brunehaut shrugs, "The forest's big," and the Company follows an hour behind. It catches up in the evening.

## Scene 2 — The Swallowed Farm (30 minutes, fight)

Place `ferme_avalee`, ambiance `foret_jour`, music `tension` then `combat`.

At noon, at the forest's edge: a farm the forest took half of during the night. A huge oak has shot up overnight between the barn and the house; the yard is heaved up by roots as thick as barrels; the thatched wooden house leans, and a ladder against its gable climbs to the upper floor. From upstairs, shouting: "Help! And not through the door, it's fallen down!" It's the Mortier family, stuck up there. In the barn, Fleurette the cow is mooing her heart out.

And in the yard, two **owlbears** (stat block "Owlbear"), mad with fear because their den walked off with the forest, circle and screech. Two big oaks from the edge, **awakened trees** (stat block "Awakened Tree"), are busy "taking root" in the yard: they sweep away with their branches anything in their way, characters included. A fight between Low and Moderate for four characters of level 5; the scaling is at the bottom.

- **The leaning house**: at the end of each round, the house leans a little more. In round four, the upper floor cracks; in round six, it collapses (two six-sided dice of bludgeoning damage to anyone inside, the Mortiers included). Getting them out: by the `échelle de l'étage` inside, through the broken door; or by the window, with a rope (Athletics, DC 12 per person carried, children count as half). Margot gives orders to everyone, and she's often right.
- **Fleurette**: a cow pinned under a beam in the barn, at the foot of the oak. Freeing her: Strength, DC 14, or two people together. The owlbears look at her with interest. The children will cry all evening if she doesn't make it; they'll throw a party if she lives.
- **The house's trap**: in the left room, the old door lying flat on the floor covers a hole: the cellar has collapsed under the roots. It's a **hidden pit** (the `porte couchée`). The clue: the door creaks and shifts underfoot, fresh earth all around it (Investigation, DC 15; or Jean Mortier, if asked: "Careful, the cellar went this morning").
- **The awakened trees are not wicked**: they are trees that think, slowly. Talking to them (Nature or Animal Handling, DC 14; Advantage for a druid or a ranger; or a spell that lets you speak with plants): they understand there are people in the house, they move aside, and one of them even holds the house up with its branches so it doesn't fall. The lumberjacks want to cut them down: "Wood that moves is still wood!" Let the players choose, and note it: the forest will remember (Granny Heather will know it before they even arrive).
- **The owlbears**: they can be driven off rather than killed (a fire, a great noise, Intimidation DC 15, or hurting them: they flee when Bloodied). Fleeing, they go back into the forest.

Once the family is saved, Margot hugs everyone, even the lumberjacks. Jean gives what he has: a ham, a wheel of cheese, and "grandpa's sword," a rusty old sabre with nothing magic about it, which he hands over with great ceremony. The Mortiers set off for Clavière with Fleurette. Pierrot, seven, asks a character to promise to come back and tell him the story.

## Scene 3 — The First Night (20 minutes)

Place `clairiere_des_cloches` if you want a map (the camp is at the `campement`), otherwise narrate; ambiance `foret_marche`, music `marche_nocturne`.

You camp in the forest, an hour from the edge. The Company lights big fires, sings rather silly lumberjack songs, and Brunehaut comes to drink with the party if they accept her (a good moment to talk to her, see below). The trees have warm sap: lay a hand on a trunk and it's as warm as a horse's back.

At midnight, everything starts to move. First a dull rumble, then the ground rolls like the back of a walking beast. The trees advance, slowly, tearing up their roots with a sound like ripping sheets; the camp slides; the fires tip over; the horses whinny. This is not a fight: it is an action scene where each person chooses what they do, and where each failure costs something.

- **Holding the animals**: Animal Handling, DC 13. Failure: a horse or a mule bolts into the trees with part of the baggage (to be found in the morning, or lost).
- **Losing no one**: Perception, DC 12, to see a young lumberjack, **Colin**, carried off by a rising root that drags him into the dark. Catching him: Athletics or Acrobatics, DC 13, twice. Failure: he'll be found in chapter 6, in a cocoon in the Spider Hollow.
- **Not being crushed**: each character makes a Dexterity saving throw, DC 13, or takes three six-sided dice of bludgeoning damage when a root passes under them or a trunk shoves them. A character who "walks with the forest" (who goes with the movement instead of resisting it, a player's idea or a Nature check DC 12 to understand it) has Advantage.
- **The fire**: the Company's fires tip into the leaves. Putting them out quickly (an action and a blanket, or earth): the forest leaves the camp alone. If they burn, the trees around shudder and the roots turn nasty: Disadvantage on the following rolls. Brunehaut yells at her lads to put them out, she's a professional; Ferrand watches the fire with interest.

In the morning, `[MONDE] {"jour": 1}`. Outside, at the edge, Clavière is only a red line on the horizon; the forest is crossing wheat fields and the ears bow down before it. In the camp, a barefoot child sits on a branch and laughs: "You sleep like rocks, you lot!" It's **Tiloup**.

**What can be learned from Brunehaut**, around the fire, before the march (Persuasion, DC 12, or simply drinking with her and listening): she has felled forests in six countries; she has lads to feed; the Chancery pays triple the normal price, "and that, my dears, means there's a catch"; she hasn't read her orders because "I was told at the heart, and I do what I'm told when I'm paid triple." She has never heard a tree think.

## Scene 4 — Rootvillage (35 minutes, fight)

Place `village_racine`, ambiance `village_arbres`, music `foret_theme` then `combat`.

Tiloup leads the party, hopping along, by paths the forest "leaves open for friends": `[MONDE] {"voyage": {"vers": "Le Village-Racine"}}`. Late in the afternoon, you look up: twenty metres above the ground, in enormous trees, wooden platforms, huts with moss roofs, rope bridges, lanterns. The **Walkers** live here and have walked with the forest for three generations; when it moves, they sleep, rocked.

**The welcome.** A rope comes down, and a creaking voice drops from above: **Granny Heather**. She lays her hand on the trunk before answering. She already knows, through the forest, what the party did at the farm.
- If the awakened trees were spared: "The trees say you talk before you cut. Come up."
- If they were cut down: "The trees say you cut before you talk. Come up anyway. But leave your axes below."
- The **Company** does not come up, whatever happens: Heather refuses axes. Brunehaut is offended, then laughs, and camps below with her lads. Ferrand spits on the ground.

**The lift**: to go up there's a basket, and its three levers are at the top, on the western platform; the Walkers work it for their friends. But when the party comes back down, or if the Walkers are busy (during the evening fight, for example), they'll have to do it themselves. The principle, which Tiloup "knows, knows" (and gets wrong half the time): first release the **levier du frein** (the brake: raise it), then let go of the **levier du contrepoids** (the counterweight: lower it): the basket's hatch opens; then raise the **levier de la nacelle** (the basket). Letting go of the counterweight while the brake is still on tears the basket loose, and it drops with whoever is in it, while the whole village leans over to watch. Investigation, DC 12, on the mechanism (the brake squeals when the counterweight is touched), or a player reasoning out loud about the pulleys: they find the order; Granny Heather simply says: "Brake first, always." You only change the lever that was touched, with `qui`: `[CARTE] {"objets": [{"nom": "levier du frein", "etat": "levé", "qui": "<the character>"}]}`; the table opens the hatch on the right order, or drops the basket (trap `nacelle qui lâche`, on whoever is in the basket) on the wrong one.

**The village's traps**, against beasts that climb at night:
- On the western bridge, the `planche du pont de l'ouest` is a **falling net**. The clue: a thin wire stretched across the planks, and a net rolled up under the central platform (Perception, DC 11). Tiloup knows about it, and says so.
- On the huts' platform, the `plancher de la réserve` is a **spiked pit**: a beast trap in the hollow of the trunk. The clue: new planks with no nails, a smell of resin (Investigation, DC 15). Tiloup swears there's nothing there, "I know, I know!", then nearly falls in while showing it. Catch him with a roll (or let a character catch him: Athletics, DC 12): a good comedy moment.

**The evening.** The Walkers offer chestnut soup. Heather explains the **laws of the fey** (read them above, and have her say them, slowly, her hand on the trunk). She adds: "The little one with the smoking hair, I saw her go by. She was heading for the Court. She was singing. The fey love those who sing. They don't give them back."

**The evening assault.** At nightfall, the forest stirs, and beasts driven out by the march look for refuge up high. Up the trunks climb four **giant spiders** (stat block "Giant Spider"); and two **phase spiders** (stat block "Phase Spider") suddenly appear in the middle of the platforms, out of nowhere. A Moderate fight, up high.
- **The drop**: between the platforms, twenty metres of fall. A creature pushed off a platform or a bridge can catch a branch (Dexterity saving throw, DC 13); on a failure it falls (six six-sided dice of damage, at most, and it has to climb back up). The spiders climb everywhere and don't fall; the characters do.
- The **rope bridges** (`pont de l'ouest`, `pont du nord`, `pont de l'est`) can be cut with an action (`[CARTE] {"objets": [{"nom": "pont de l'ouest", "etat": "coupée"}]}`): everything on them falls or clings on (Athletics, DC 14). A good way to get rid of two spiders at once, and a bad idea if a friend is in the middle.
- The **lanterns**: the spiders hate bright light; a lantern thrown on a web burns it (an action).
- The Walkers fight with slings and poles; they put the children safe in Heather's hut. Tiloup absolutely wants to fight. Someone has to stop him, or keep an eye on him.
- The **Company**, below, hears the fight. If the party has been good to it, Brunehaut climbs the trunks with three lads in round three (she climbs badly and swears a lot); that earns Heather's gratitude, and a first step toward what the Company will become in chapter 9.

**The Map of Seasons.** Once the assault is driven off, Heather opens her chest and gives the party a large carved bark: the **Map of Seasons** (`[MONDE] {"carte": "Carte des Saisons"}`). It shows the inside of the forest, its clearings, its hollows, and at the centre an immense maple. She says, her hand on the trunk: "The Court is at the heart. To be received there, you must be invited. To be invited, you must ring at the Bells. To get to the Bells, you must cross the Ford." And she entrusts Tiloup to the party as a guide, "as far as the Bells, no further." Tiloup is beside himself with joy.

## End of the Chapter (10 minutes)

Place `village_racine`, music `foret_theme` then `victoire`.

The second night, in the village, the forest walks again; this time you sleep, rocked, in Walkers' hammocks (`[MONDE] {"jour": 1}`). In the morning, outside, Clavière can't be seen at all.

If someone speaks into the sending stone, Escarbille answers, delighted to have company: "I'm at the Court. They're nice. But I can't leave anymore. I ate some blackberries. That was stupid. Come quick, I'm bored."

What the party should have understood: Escarbille is the fey's guest and can't leave on her own; they must cross the Ford, ring at the Bells and be invited to the Court; the Highcut Company has orders its own leader hasn't read; the forest thinks, and remembers what is done to it.

Rewards: the Mortiers' ham and cheese (and grandpa's sabre); on the spiders, nothing, but in the webs under the platforms the Walkers find an old traveller's belongings: a purse of sixty gold pieces and two **potions of healing** (stat block "Potion of Healing"); Heather gives each one an **acorn necklace**: once, its wearer can ask a tree the way, and it shows it by bending its branches (a detail, not a magic item from the list). Grant level 6 to the party (`niveau`) at the end of this chapter.

## Difficulty scaling

- **Three characters or fewer**: at the farm, a single owlbear with the two awakened trees; in the village, two giant spiders and one phase spider.
- **Four characters of level 5**: as written.
- **Five characters, or level 6**: at the farm, a third awakened tree, and the house collapses in round five instead of six; in the village, two more giant spiders, and the phase spiders go first for those on the bridges.
- If a fight goes badly through bad luck: a convinced awakened tree grabs an owlbear and throws it into the forest; in the village, the Walkers themselves cut a bridge under three spiders, or Brunehaut arrives up the trunks, bellowing.

## Timing

If forty minutes into play the party isn't at the farm, have the Company leave without them and cut straight to the Mortiers' cries. If the night of the march drags, cut after three rolls and go to the morning with Tiloup on his branch. If the session must stop, stop after the village assault: the Map of Seasons opens the next session.
