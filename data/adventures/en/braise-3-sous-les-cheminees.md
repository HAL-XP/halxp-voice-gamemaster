# The Ember Beneath, Chapter 3: Under the Chimneys

Sequel to: `braise-2-l-atelier-des-mille-tic-tac`

Third chapter of the Ember campaign, to play after "The Workshop of a Thousand Ticks." Two sessions of an hour and a half, for 3 to 5 characters of level 3 (scaling at the bottom). Creatures: SRD 5.2 only, with their stat block between parentheses.

## The party's level (read this first)

Written for four characters of level 3. At the start, look at the highest level on the sheets and the number of characters present, and tune each fight with the encounter-building budget and the "Difficulty scaling" section.

## The campaign in four sentences (GM secret)

Under Clavière sleeps the last **Ember** of Ardéon the Smith, behind the **Door of Seven**; the Chancery secretly drinks its heat through the ducts of the **Breath** and sells it to the rich folk of the Hill. **Escarbille**, the thief, is stealing the seven keys to free the chained god she dreams of; she is, and she will learn it here, a spark of that god, which leapt from the Ember the day the Chancery drilled a new duct. The Chancellor, **Ottilie Verrouard**, wants the Ember for herself and lets her get on with it; her clerk **Lambert Grisaille** had the party framed and hunts the keys for her. This chapter is the chapter of the truth: where the heat goes, and who Escarbille is.

## What happened before

Read the campaign journal: it says who holds the **Bronze Key** (Dame Rouage, the party, or Escarbille), whether Grisaille lost his bag and his letter signed "O.", and whether Mister Button is dead or alive. Never contradict what the players lived through. If nothing is known: Escarbille has the Bronze Key, which the party let her keep; the party has read the letter "The keys before the thief. Then, the door. O."

## The essentials of the chapter for the GM

The **Chimneys** is the quarter of the forges. For a year now its fires won't catch: the coal burns badly, the iron won't redden. The reason: the old forges of the **Fire Companions** were built a thousand years ago over the heat that rose from the Ember, and the Chancery has diverted it toward the Hill through the ducts of the Breath. The doyenne of the Companions, **Mother Tison**, wears the **Copper Key** around her neck without knowing what it opens.

What the chapter reveals, in order, each piece earned by something the players do:
1. Under the great forge, a trapdoor with the Chancery's seal leads into the **Breath Ducts**: brass pipes that draw the heat up from below.
2. In the ducts, **Martel**, an azer, has guarded "the Master's road" for a thousand years. He says what lies at the end of it: the Master, Ardéon, who sleeps and beats weaker and weaker. He did not know the Master was being robbed.
3. In the **valve hall**, the party can give the heat back to the forges, or to the Master, or leave it to the Hill: a real choice, which matters in chapter 4.
4. In the **abandoned kiln** where she lives, Escarbille and Mother Tison tell the truth together: sixteen years ago, Mother Tison found Escarbille as a baby, all warm in the ashes of this very kiln, the night the Chancery drilled a new duct. Brother Cendrin, or a Religion check, recalls the founders' oath: "Keep it until a spark comes back for it." Escarbille is that spark.

Then Grisaille's men, who have followed the party, attack the kiln.

## Non-player characters

- **Mother Tison**, dwarf, doyenne of the Fire Companions. Big voice, enormous laugh, arms like hams, scorched apron. Tic: calls everyone "my little coal." She wants her forges burning again. She raised Escarbille in secret and protects her like a she-bear. Token type « forgeronne ».
- **Martel**, azer, guardian of the Ducts. A bronze dwarf with hair and beard of flame, hammer in hand. Voice like a cracked bell, speaks of himself in the third person, very old, very literal. Tic: taps his hammer on his palm before every answer. He wants to serve the Master and does not know the Master is being robbed. Stat block **azer sentinel** (stat block "Azer Sentinel").
- **Escarbille**, the thief (already known). Here, at home, she is less cheeky and younger: she tidies her drawings away when people come in, she is ashamed of her hammock. Stat block **spy** (stat block "Spy"); she never strikes, and she resists fire. Token type « voleuse ».
- **Pipette**, chief of the Lamplighters (already known). She knows where Escarbille lives. She will only tell people who have proved they mean her no harm. Token type « fillette ».
- **Brother Cendrin**, priest of the Cold Chapel (already known). He can come to the kiln with the party, or hear the story afterward. Stat block **priest acolyte** (stat block "Priest Acolyte"). Token type « pretre ».
- **The Companions**: **Jacquot**, tall, red-haired and shy, and **Berthe**, a small woman with arms covered in old burns, who laughs at anything. Token types « forgeron » and « artisane ».
- **Brosse**, leader of Grisaille's hired muscle (already known, if he is free; otherwise his sister **Brossette**, who also talks about herself in the plural). Stat block **tough** (stat block "Tough"). Token type « homme de main ».

## Places (identifiers for `lieu`)

`forge_des_compagnons`, `conduits_du_souffle`, `four_abandonne`, `chapelle_froide` (already known)

## The city map

If the party is not already at the Cold Chapel on the world map (new game): `[MONDE] {"lieu": "La Chapelle Froide"}` first. The Chimneys are next to the Cold Chapel, a quarter of an hour on foot: `[MONDE] {"voyage": {"vers": "Les Cheminées"}}`. At the end of the chapter, Martel or the ducts' logbook gives the party the **Plan of the Breath**, engraved on a brass plate: `[MONDE] {"carte": "Plan du Souffle"}`. It shows the ducts, the Chancery, and a round room under the Hill marked only with a circle of seven dots.

## Scene 1 — The Companions' Forge (25 minutes, fight)

Place `forge_des_compagnons`, ambiance `forge`, music `cheminees` then `combat`.

A huge forge, an old hall of black stone: six hearths, anvils, leather bellows as big as cows, tools hanging everywhere, a great quenching tub, empty and dry. Everything is cold. Some twenty Companions sit around doing nothing. Mother Tison is beating an anvil in a rage, and the iron won't redden.

- She recognizes the faces from the posters and bursts out laughing: "You? Key thieves? My little coal, you haven't got a thief's hands, you've got a kitchen boy's hands." She doesn't believe the Watch, on principle. But she doesn't talk about her key to strangers.
- Her troubles: the fires that won't catch, and, for three nights now, something that **eats the tools**. In the morning they find gnawed hammers and tongs turned to rust dust. She pays twenty gold pieces to whoever gets rid of it.
- If someone mentions a red-haired girl to her (Insight, DC 13): she closes up, her eyes go wet, and she changes the subject by yelling at Jacquot.

**The night of the tools.** If the party keeps watch in the forge (or at nightfall in any case): through a floor grate under the biggest hearth climb two **rust monsters** (stat block "Rust Monster"), drawn by the iron, and half a dozen **giant fire beetles** (stat block "Giant Fire Beetle"), drawn by the heat seeping from the grate. An Easy fight, but a funny one: the rust monsters don't want to kill, they want to eat, and they corrode nonmagical metal weapons and armor. Say so as soon as the first antenna touches a sword: the players will change tactics, and that is the point.
- Clever ways to get rid of them: throw them a heap of nails or old horseshoes (they stop to eat, one action each), lure them into the dry quenching tub and shut the grate over it, chase them off with sticks and leather aprons.
- The Companions help by shouting and banging on pots (once per round, one rust monster has to pick another target).

**The trapdoor.** Under the great hearth, the grate the beasts came up through opens onto a round shaft where the air is warm. At the bottom, a new **iron trapdoor**, locked with a big padlock bearing the seal of the little silver key: the Chancery. Mother Tison has never seen this trapdoor; she goes red with fury.
- The padlock hides a **poisoned needle**. The clue: a tiny shiny hole in the padlock, next to the keyhole (Perception, DC 15); and Mother Tison, who knows padlocks, says: "The Chancery always puts a tooth in its locks."
- Opening it: Thieves' Tools, DC 13; or Mother Tison hammers on it (Strength, DC 15, with Advantage, and the whole forge applauds).
- Behind it: an iron ladder goes down into the heat. Mother Tison wants to come. She is a **warrior veteran** (stat block "Warrior Veteran") if she fights; she only fights to protect someone. Let the players decide whether they bring her; otherwise she waits for them with soup.

## Scene 2 — The Breath Ducts (30 minutes)

Place `conduits_du_souffle`, ambiance `conduits`, music `tension`.

Down below, it is as hot as a bread oven. Brass pipes as thick as barrels run along galleries of ancient stone, very ancient, far older than the city: the walls are carved with hammers, anvils and flames. Iron catwalks cross shafts that breathe up scorching air. The pipes are all marked with the little silver key, and with a plate: "BREATH — PROPERTY OF THE CHANCERY". They hiss, knock and gurgle.

What the gallery teaches whoever looks:
- The carvings (History or Religion, DC 12): the same story, wall after wall: a bearded giant gives fire to people and goes out, and little figures carry a flame underground and close seven doors. The giant holds his hands open, like the statue in the Cold Chapel.
- The pipes (Investigation, DC 11): the heat flows only one way: from below, upward, toward the Hill. The oldest bear a date: sixty years ago. The newest: sixteen years.

**The gallery's dangers** (see the map):
- **The holed catwalk**: on the catwalk over the great shaft, one section of floor has no rivets; it is a hinged lid that tips, and below it, three meters down, iron spikes: a **spiked pit** put there by the Chancery to stop the curious. The clue: the rivetless plates, and the skeleton of a giant rat impaled below, glimpsed by leaning over (Investigation, DC 15; or a player who asks to look at the rivets, or who throws a stone ahead).
- **The old vault**: in the collapsed western gallery (a shortcut to the abandoned kiln), two new props hold up a cracked vault, with a wire stretched between them at ankle height: a **collapsing roof**. The clue: fresh rubble, the new nails, the wire glinting in torchlight (Perception, DC 11).
- **The steam vent**: a split pipe spits a jet of scalding steam every two minutes (at the start of every second round, in combat). Anyone in front makes a DC 11 Constitution saving throw or takes 1d6 Fire damage. You can see the jet coming: the pipe whistles louder and louder.

**The little fires.** Where the pipes leak, the Ember's heat gives birth to creatures of flame: two **magma mephits** (stat block "Magma Mephit") who mock the party by tossing lava balls at each other, and a **magmin** (stat block "Magmin") who amuses itself setting bags on fire. They are pranksters before they are wicked: they can be distracted (a torch, a lump of coal as a gift, a joke: Persuasion, DC 12), or fought. Careful: mephits and magmins explode when they die. Spared, they snicker: "The big beardy one, down there, he sleeps weaker and weaker. We eat what leaks. Yum."

**Martel.** East of the cavern, in the narrow passage down to the **valve hall**, between the great pipe and the rock, an azer stands guard, motionless, like a bronze statue, his beard in flames. He taps his hammer on his palm: "Martel guards the Master's road. Who goes there?"
- He lets through those who give the Smith's salute: hand on the heart, then held out open, saying "Fire given." Brother Cendrin may have taught it to the party; Mother Tison does it without thinking, out of Companion habit; a statue in the Cold Chapel does it too (a player who remembers that deserves to be told so).
- Otherwise: Persuasion, DC 14, or Religion, DC 12, to recognize him as the servant of a fire god and speak to him accordingly. Whoever carries a key stolen from the Door (Iron, Bronze) has Advantage: Martel can smell it.
- If he isn't convinced, or if he is attacked, he fights, together with the mephits if they are still around. He stops the moment someone gives the salute, even in the middle of the fight.
- What he says once he trusts them, tapping his palm before each sentence: "Martel has guarded the Master's road for a thousand winters. The Master sleeps. Down below. Behind the door with seven locks." "For sixty winters, men have been putting in pipes. Martel thought they were keeping him warm." "Martel counts. The Master beats weaker. Every winter." If someone explains that the pipes drink the heat instead of giving it: he goes silent for a very long time. Then he says: "Martel is a fool." His flames sink low. He needs comforting, and it is a fine scene.
- Martel never leaves his post. But he knows: "A little flame passes here at night. She smells of the Master. Martel lets her pass. She sleeps in the old kiln, at the end of the gallery that is falling down."

**The valve hall.** In the south-east of the cavern: four great lever valves lined up against the rock; the great pressure gauge, its needle trembling, is at the other end, to the south-west, below the shaft. Each lever bears a sign:
- **the little silver key**: the Hill. Raised (open).
- **the toothed wheel**: the Chime and the Great Clock. Raised (open).
- **the hammer**: the Chimneys and their forges. Lowered (closed).
- **the flame in a hand**: the **Return**, toward the Master. Lowered (closed), and padlocked with a big rusty padlock.

The pressure gauge tells the essentials (Investigation, DC 10, or Martel explains it): you can't open everything, the pressure would rise and the pipes would burst. Two valves open at most. The players choose, and it is a real choice:
- Close the Hill and open the Chimneys: tonight the forges catch again, the whole Hill shivers, and the Chancery knows someone has been down here.
- Open the Return (break the padlock: Strength, DC 13, or Martel with one blow of his hammer, gladly): the heat flows back down toward the Master. The whole room shivers, like a sigh. Elsewhere in the city, Escarbille stops dead and puts her hand on her heart.
- Leave everything as it is: no one will know a thing, and the Master will go on cooling.
- Note carefully in the journal what they do: chapter 4 takes it into account.

Martel gives the party the **duct plate**, an engraved brass plate taken from a Chancery pipe: it is the **Plan of the Breath** (`[MONDE] {"carte": "Plan du Souffle"}`).

## Scene 3 — The Abandoned Kiln (35 minutes, final fight)

Place `four_abandonne`, ambiance `four_abandonne`, music `escarbille`, then `combat`.

At the end of the collapsed gallery, a ladder climbs up into the ruins of an old pottery in the Chimneys: a great brick kiln, round, vaulted, broken open on one side, and around it a ruined yard, shelves of broken pots, and a roof half gone that lets the stars through. It is warm in there. Inside the kiln: a hammock, a blanket, an iron box, and on every brick, in charcoal, dozens of drawings of the same giant lying down, chained with seven chains, a little flame in his chest.

If Pipette leads the party here over the surface (because they have won her trust), they arrive through the yard; through the gallery, they arrive through the hole in the kiln.

- **The iron box**, at the back of the kiln, under the hammock: Escarbille's treasure. It is shut with a small three-dial lock she made herself, with metal signs: iron, bronze, copper, silver, wood, ash. The combination is drawn on the wall above the hammock, among the giants: three little keys drawn in the order in which she stole them or means to steal them (iron, bronze, copper). Investigation, DC 12, or a player who looks closely at the drawings. In the box: the **Iron Key** (and the Bronze Key if she has it), a red pebble that looks like an ember and is just a pebble, a burnt rag doll, and a tiny baby's bonnet, singed.
- Escarbille has protected her nest without malice: between the hole in the kiln and the hammock, an ankle wire drops a **falling net** on the intruder. The clue: a copper wire stretched low, and a bird-catcher's net rolled up in the vault (Perception, DC 11). Pipette, if she is there, giggles: "Watch the net. She put it up for me, the time I ate her bread and butter."

**Escarbille comes home.** She finds the party in her place. If someone is holding her box, she stops dead. She doesn't fight: "That's mine. Well. It's not mine. But I'm the one keeping it."
- If **Mother Tison** is there (she followed, or came with the party): she starts to cry, and she is the one who tells the truth. "Sixteen years ago. In this very kiln. We'd heard a great bang under the ground, the night they drilled their pipe. In the morning, in the ashes, there was a baby. All warm. Like a loaf of bread. We called her Escarbille, because she'd come out of the fire." (An escarbille is a cinder that flies out of a fire.) Escarbille didn't know. Leave a silence.
- If Mother Tison isn't there: the singed bonnet in the box and the date on the new pipes (sixteen years) are enough for attentive players. Escarbille only says she was found "in a kiln" and that nobody ever told her which one.
- **The oath**: Brother Cendrin, if he is there, or a character who succeeds on a DC 13 Religion check, remembers the end of the old founders' prayer that Cendrin has always half recited: "Keep it until a spark comes back for it." Escarbille is the spark.
- **The hand**: if someone touches her, her hand is as warm as a hearthstone, and you can feel a very slow beat that is not her own.
- What she wants, now that she knows: "So he's my old man. That's why he calls me." She still wants to open the door, more than ever. She asks the party to help her, not to follow her: "I need someone who stays standing if I fall."

**The attack.** While they talk, **Mister Button** (or, if he is dead, a Chancery pigeon with a silver collar) has followed the party. Grisaille's men surround the yard: **Brosse** (or Brossette), a **tough** (stat block "Tough"), and three more **toughs**, two **scouts** (stat block "Scout") on the half-collapsed roof, and two **bandits** (stat block "Bandit") who throw torches onto the shelves of pots to smoke out the kiln. They want the box, and the girl.
- The fire: from the second round on, the shelves burn (squares marked on the map); anyone who enters them or ends their turn there takes 1d6 Fire damage. The smoke hampers sight in the yard (Lightly Obscured area).
- **Escarbille** still doesn't strike, but she acts: once per round, she walks laughing into the fire to pull someone out, or she blows a puff of hot smoke at an enemy, who has Disadvantage on its next attack. If Pipette is there, Escarbille protects her first.
- The half-collapsed roof: the scouts have cover up there; you climb up by the shelves (Athletics, DC 12), or bring a whole section down on them (an action, DC 14 Strength by hitting the main beam; 1d6 Bludgeoning damage to whoever is on it, and they fall).
- The thugs flee if Brosse and two other toughs drop. A prisoner talks easily now that things are going badly (Intimidation or Persuasion, DC 10): "The clerk goes before the Council of Keys in three days, with proof against you. And the Chancery keeps the last key in a cage, down below, in front of a door."

## End of the chapter (10 minutes)

Place `four_abandonne` or `forge_des_compagnons`, music `braise_theme` then `victoire`.

The thugs fled or tied up, the fire out (Escarbille puts it out by laying her hands on it, which makes her cough and laugh). If the Chimneys valve was opened, the Companions can be heard whooping in the distance: the forges are catching, and all night the quarter rings with hammers.

**The Copper Key.** Mother Tison takes it from her neck. "Never knew what it opened. If it's so the old one down there is less cold, he's welcome to it." Who does she give it to? The characters or Escarbille: it is up to the players to ask her, and up to her to choose according to what they did with the Bronze Key. If the party wants to keep it, she gives it to them: "You, at least, won't sell it."

What the party must have understood: the Chancery is stealing the heat of a god asleep under the city; Escarbille is a spark of that god; the fourth key is at the Chancery, in a cage in front of the door; in three days, at the **Council of Keys**, Grisaille will accuse the party in public, with his false evidence. They need real evidence, and there is none anywhere but in the Chancery.

Rewards: Mother Tison's twenty gold pieces for the rust monsters; a **ring of warmth** (stat block "Ring of Warmth") she forged long ago and never wore ("It's usually too hot at my place"); Martel, if he was comforted, gives his old spare hammer, a **+1 weapon** (stat block "Weapon, +1, +2, or +3"): a warhammer or a light hammer, as the player likes; on the thugs, thirty gold pieces. Grant level 4 to the party (`niveau`) at the end of this chapter.

## Difficulty scaling

- **Three characters or fewer**: a single rust monster in the forge; in the ducts, a single mephit; at the kiln, one tough and one scout fewer.
- **Four characters of level 3**: as written.
- **Five characters, or level 4**: a third rust monster; a second magmin in the ducts; at the kiln, Brosse is joined by a **spy** (stat block "Spy") instead of a scout, who goes after Escarbille.
- If a fight goes badly through bad luck: the Companions arrive with hammers, Mother Tison at their head; or Martel, who has left his post for the first time in a thousand years, bursts out of the hole in the kiln, beard ablaze.

## Pacing

If after an hour of play the party hasn't gone down into the ducts, the rust monsters come up in broad daylight and Mother Tison, mad with rage, opens the trapdoor herself. If they dawdle in the ducts, Martel sends them to the kiln: "The little flame is afraid tonight. Martel felt it."
