# The Hunt of the White Stag

Original adventure for one evening of about two and a quarter hours, for 3 to 5 characters of level 3 to 4; scaling instructions at the bottom. Tone: a hunt and a rescue in an old enchanted forest, wolves grown too bold, woodcutters who do not know what they have done, and a fairy-tale menace deep in the brambles. Creatures: SRD 5.2 only, with their bestiary stat block in parentheses.

## The essentials for the GM

The Royal Vale is a small, old kingdom east of the Lands, beyond the Bounds Pass. In its middle lies **Oldchase**, the great royal forest. Four hundred years ago, **Aubry the First** made peace with the forest there, at the foot of **the King Oak**: this is **the Oak Pact**. The kings may hunt Oldchase, but they never cut its old oaks, and they never harm **the White Stag**, the forest's guardian. Ever since, every heir, on their first hunt, goes to greet the King Oak.

Yesterday was the first royal hunt of **Prince Aymeric**, fifteen, grandson of Queen Ermengarde. In the middle of the afternoon, the huntsmen saw the White Stag between the trees. The prince, proud and in a hurry, spurred his horse and followed it alone. At dusk, his horse came back without him to **the White Stag Lodge**, the saddle empty, its flanks scratched by thorns. Tonight, wolves grown bold scattered the huntsmen who went out to look for him. **Dame Mahaut de Ferrière**, Grand Huntress of the Order of the Stag, no longer has enough people: she hires the characters.

The truth: **the Highcut Company**, woodcutters from the east of Clavière, out of work since the business of the Walking Forest, was hired by a stranger to fell "the old oaks near the King Oak". They know nothing of the pact. Two oaks have already fallen, the third is to fall tomorrow. The forest is angry: the wolves no longer fear men, the trees stir at night.

A green hag, **Mother Thorn**, who lives deep in the bramble thickets, feeds on that anger. The white stag the prince followed was her: a pale glimmer between the trunks, a stag's bell imitated to perfection, a white shape in the mist. She has locked Aymeric in a **cage of living thorns**, together with the hound Clarion who had followed him. She knows that under the Pact, the White Stag protects Aubry's blood: tonight, at moonrise, it will come for the prince. She is waiting for it. With the guardian's heart, the forest's anger will be hers.

The real White Stag waits at the King Oak, with the dryad **Leafwen**. It does not fight for those who broke the pact, but it helps those who honour it.

Who paid the woodcutters? A man in grey gloves, who gave no name, and whose contract bears a wax seal in the shape of a **griffin**. The adventure never says it more clearly than that: it is a shadow, not a proof.

## Non-player characters

- **Dame Mahaut de Ferrière**, Grand Huntress of the Order of the Stag, fifty, a weathered face, a boar scar on her chin, dog hair all over her green coat. Hoarse voice, she speaks the way one blows a horn. Tic: she calls everyone by a hound's name ("Come on, my pointers!"). She wants to bring the prince back alive before the queen hears of it, and she blames herself bitterly. A **Scout** (stat block "Scout"); she stays at the Lodge to hold her people together, unless the table needs her in the final.
- **Thibaud Shortleash**, the master of hounds, small, thin, red-haired, a fresh bite on his hand. High voice, he whispers as if the animals were listening. Tic: "The dogs know." He lost sight of his pack at the ford, and his best scent hound, Clarion, followed the prince. He knows the trails as far as the ford, not beyond. A **Scout** (stat block "Scout").
- **Gonthier Three-Fingers**, foreman of the Highcut Company, a greying wardrobe of a man, three fingers on his left hand, a checked jacket soaked with sap. Slow, deep voice, he weighs every word. Tic: he pats the nearest trunk, the way one pats a horse ("You'll hold another hundred years, you will"). Brunehaut, the Company's chief, stayed in the west; he leads the twenty men who took the road east to find work. He wants to pay his lads, and he is afraid: the forest creaks at night, two men have vanished. Honest, but stubborn. A **Tough Boss** (stat block "Tough Boss") who only fights to defend his men. The party first meets him at the Lodge, where he came to buy salt, then at his camp.
- **Prince Aymeric**, fifteen, fair, thin and straight-backed, a torn blue doublet, a single boot. He plays the grown-up with a voice that cracks. Tic: "I am the prince, after all." Brave, proud, a little reckless, kind underneath: he held Clarion against him all night so the dog would not be cold. He understood too late that this stag left no tracks. A **Noble** (stat block "Noble") who wants to fight and should not.
- **Clarion**, the prince's scent hound, a big fawn dog with trailing ears (stat block "Mastiff"). Once freed, he fights Mother Thorn and finds his master anywhere.
- **Leafwen**, the dryad of the King Oak: a woman with skin of pale bark, hair of red and gold leaves that fall when she is sad. A voice like wind in the leaves, very slow. Tic: she repeats the last word said to her, as if to taste it. She wants the pact to hold and the axes to stop. She distrusts men, and Mother Thorn even more. A **Dryad** (stat block "Dryad").
- **The White Stag**, the forest's guardian: an immense stag, white as fresh snow, antlers like a winter tree, golden eyes. It does not speak, but it understands everything. It wants the pact to hold. If you need numbers, it is a white **Giant Elk** (stat block "Giant Elk"), never hostile to the party.
- **Mother Thorn**, the green hag: an old woman with skin of damp moss, bramble hair hung with black berries, fingers too long with thorn nails. The gentle voice of a grandmother, which suddenly cracks into a cackle. Tic: she hums a nursery rhyme, "One thorn for the king, two thorns for the queen...". She wants the White Stag's heart, and she loves to frighten. She can turn invisible, mimic any voice, make lights and false images dance, and put on the look of a kindly old woman. A **Green Hag** (stat block "Green Hag"). On the map her things keep their French names (« chaudron de Mère Épine »).

## Places (identifiers for `lieu`)

`taverne`, `gue_du_bois`, `camp_des_bucherons`, `creux_des_araignees`, `chene_qui_dort`, `antre_de_la_ronce`

Here the `taverne` is **the great hall of the White Stag Lodge**, the royal hunting lodge at the eastern edge of the forest: antlers above the fireplace, horns hanging from the beams, dogs lying in front of the fire. Do not say the map's name. The landlady's armchair is Dame Mahaut's, her chest is the Order's. At the start of scene 1, write `[CARTE] {"objets": [{"nom": "caisse de harengs", "retire": true}, {"nom": "table des pêcheurs", "retire": true}, {"nom": "tabouret des pêcheurs", "retire": true}, {"nom": "tonnelet de rhum", "retire": true}]}`: the sea is far away.

Here the `gue_du_bois` is **Beech Ford**, on the little river Brune, two hours from the Lodge. The crate fallen from the pack is the hunt's provisions, dropped by a packhorse when the wolves charged: at the start of scene 2, write `[CARTE] {"objets": [{"nom": "caisse de cierges", "retire": true}]}`. The scrap of cloth tied to the cross is a huntsmen's sign: "this way".

The `camp_des_bucherons` is indeed the Highcut Company's camp. The big striped tent is Brunehaut's, which the chief lent to Gonthier with her chest; Big Barrel's bedroll is empty, the giant stayed in the west with her. At the start of scene 3, write `[CARTE] {"objets": [{"nom": "cage du chien clignotant", "retire": true}, {"nom": "filet à fées (ouest)", "retire": true}, {"nom": "filet à fées (est)", "retire": true}]}`: here there are no fey to catch, only wolves to keep away, hence the beast pits.

Here the `creux_des_araignees` is **Threadvale**, a hollow the huntsmen avoid, on the shortcut between the camp and the King Oak.

Here the `chene_qui_dort` is **the King Oak**, at the heart of the forest: the greatest tree of the Vale, red and gold in this season. The foot of the Old Walker is the foot of the King Oak; the hammer's notch is the cut where Aubry the First drove in his hunting knife four hundred years ago, and left it there as a pledge: the horn handle still sticks out of the bark. Do not say the map's name.

The `antre_de_la_ronce` is Mother Thorn's den, just as it is.

## Scene 1 — The White Stag Lodge (15 minutes)

Place `taverne`, ambiance `taverne`, music `mystere`.

On the world map, before anything else: `[MONDE] {"lieu": "Le Pavillon du Cerf Blanc"}`, and the **Map of the Royal Vale** if the party does not already have it (a huntsman's map on fine parchment, unfolded by Dame Mahaut on the long table): `[MONDE] {"carte": "Carte du Val-Royal"}`.

Opening: it is late, rain falls on the forest's edge. A horn sounds in the distance, three long blasts, then nothing (`cor_chasse`): a lost huntsman calling. The characters are at the Lodge, passing through on the road to Highwall or sent by the Seneschal, as the table prefers. Dame Mahaut comes in soaked, throws her gloves on the long table, and goes straight to them: "You have weapons and look like you know how to use them. The prince is lost in Oldchase. I need you tonight."

What she says:
- The prince followed the White Stag, alone. His horse, **Pommel**, came back at dusk, scratched by thorns. "No one hunts the White Stag. The prince knows that. Or he knew it."
- Her huntsmen, out on a search, were scattered by wolves at Beech Ford. "The wolves of Oldchase have feared our horns for four hundred years. Not tonight."
- She pays a hundred gold pieces to each for the prince alive, and she does not want the queen to know before he is home.
- The Oak Pact, if asked: she tells it in a low voice, like a huntsman's prayer.

Let them speak to whoever they want, a line or two each:
- **Thibaud**, the master of hounds, in the corner by the hearth, has his hand bandaged: "The dogs took the horse's trail, not the stag's. A stag that leaves no trail is no stag." He will guide them to the ford.
- **Pommel**, in the stable: with Animal Handling DC 12 or Speak with Animals, the horse trembles and points west, where "the tree bit". In his mane, a black, prickly berry that does not grow in the hedges here (Nature DC 13: a witch's bramble, the kind that grows where something wicked lives).
- **Gonthier Three-Fingers**, sitting alone at the back table, came to buy salt and bacon for his men. The huntsmen look at him askance: woodcutters in the royal forest. He keeps quiet, then growls: "We've a proper contract. We cut what we're told to cut." Insight DC 12: he is afraid, and not of the huntsmen. If he is put at ease, he admits that two of his lads vanished last night, and that "the trees make noises". He goes back to his camp before dawn and says where it is, west of the ford.

Mahaut lends horses, torches, a horn of the Order ("Three long blasts: we're coming.") and a green cloak to each: the forest folk let the Order of the Stag pass. They leave before dawn.

## Scene 2 — Beech Ford (25 minutes, tracking and fight)

Place `gue_du_bois`, ambiance `foret_jour`, music `foret_theme` then `combat`.

The dawn is grey, the river steams in the cold. Thibaud stops at the edge of the beeches: "My dogs ran off that way. I'll go no farther, lads. I have to find them." He stays at the ford's cross if the table wants to keep him.

**The trail.** Let the characters search. What they find:
- On the east bank, under the old oak, a **fine leather glove embroidered with a silver stag**: the prince's glove (Perception DC 10). `[CARTE] {"objets": [{"nom": "gant du prince", "genre": "sac", "case": [18, 5]}]}`.
- Pommel's tracks, at a gallop, come from the west, along the road. Beside them, no stag tracks at all: only, here and there, fresh brambles that grew overnight in the middle of the path, in a line, as if to show a way (Survival DC 13). They lead west and north-west, toward the heart of the forest.
- In the water, downstream, wolf prints far bigger than an outspread hand: dire wolves among the others (Survival DC 12).
- On the stump, a planted axe: a woodcutter's axe engraved "H-C", and a stain of dried blood. One of Gonthier's lads came through here running.

**The wolves.** When the party is out on the causeway, or when it lingers too long, the pack comes out of the beeches on both sides at once, without howling, and that silence is what frightens. Two **Dire Wolves** (stat block "Dire Wolf") and four **Wolves** (stat block "Wolf"). They are not wicked: they are angry, like the forest, and tonight man is prey. Aim for a Low fight.

- The wolves hunt as a pack: they surround whoever stays alone on the stones, and push into the water (on either side of the causeway, the water is waist-deep: one moves at half speed).
- **Scaring them off**: three long blasts of the Order's horn, a waved torch, a big fire: Intimidation DC 14 (advantage with the horn: it reminds them of something very old). As soon as the biggest dire wolf falls or flees, the others run.
- A druid, a ranger or Speak with Animals can ask why they attack. The pack leader growls: "Men eat the father-trees. The pact is dead." That is a good lead toward the woodcutters' camp.

After the fight, Thibaud (if he stayed) whistles: two of his dogs come back, tails low. He returns to the Lodge with them and news for Mahaut. Two ways leave the ford westward: the haulage road, wide and new, toward the woodcutters' camp (axes can be heard far off, `hache`), and the huntsmen's trail, toward the King Oak, through Threadvale.

## Scene 3 — The Company's camp (25 minutes, meeting and choice)

Place `camp_des_bucherons`, ambiance `camp_bucherons`, music `tension` then `combat`.

Under the tall firs it is dark even at noon; the camp lives by the light of its fire. A clearing of beaten earth, three tents, stacked logs, pitch wagons. Some twenty woodcutters in checked shirts, axes within reach, all facing the forest. To the north, at the end of the haulage road, the stumps of the two great oaks already felled: they ooze a red, warm sap.

Gonthier receives the characters by the fire, friendlier than at the Lodge if they were straight with him. His men are exhausted: two missing, tools that move at night, roots that come up out of the earth under the tents, and this morning, a tent found empty, covered in brambles.

What can be learned:
- **The contract.** Gonthier was hired ten days ago, in Tideport, by "a gentleman in grey gloves, polite, who paid in advance". Three hundred gold pieces to fell "the three old oaks north of the King Oak", before the end of the royal hunt. "A royal contract, he said. For a new road." The paper is in Brunehaut's chest, in the big tent. Gonthier cannot read and shows it gladly if asked nicely; otherwise, it can be taken: the chest is locked (thieves' tools DC 13, the key hangs from Gonthier's neck) and trapped with a poisoned needle (object « aiguille du coffre de Brunehaut »: Perception DC 15 to see the small shiny hole; only Brunehaut knew). `[CARTE] {"objets": [{"nom": "coffre de Brunehaut", "etat": "ouvert"}]}`.
- **What the contract says**: a few lines with no name, no signature, no arms. At the bottom, a grey wax seal in the shape of a **griffin**. History DC 14: several houses of the Vale bear griffins in their arms, the Baron of Griffemont's first, but also two or three merchant families of Tideport. A seal can be copied. Let the table suspect: no one here can prove it.
- **The pact.** No one told the woodcutters. If he learns of it (Persuasion DC 12, or a good telling of Aubry's pact; advantage with the wolf leader's words, or the prince's glove under his nose), Gonthier goes pale: "We've cut down the forest's fathers." He stops the felling. His men grumble, they want their pay: a character who promises to speak for them to Dame Mahaut, or who gives them something to live on, calms them.
- **The missing men.** They went to fetch water toward Threadvale. If no one goes to look for them, they will never be seen again.
- **What Gonthier saw**: last night, an old woman came to the edge of the camp, all kindness, her apron full of berries. She said: "Cut, my little ones, cut the third, and the forest will let you go." The dogs did not bark: they lay down whimpering.

**The forest wakes.** At the moment that suits you, when the party is done talking, or at once if someone raises an axe against the third oak: the earth shakes (`arbre_craque`). One of the tall trees of the eastern edge tears its roots out of the ground and walks on the camp, crushing a tent. With it, two **Wolves** (stat block "Wolf") come out of the treeline. The tree is an **Awakened Tree** (stat block "Awakened Tree"), roused by the forest's anger. Aim for a Low fight.

- The woodcutters flee toward the pitch wagons. Gonthier fights to cover his men.
- **The pitch**: a holed, burning barrel covers two squares with fire, and the tree fears fire. But a fire that catches in the firs means the whole camp burns: the table decides.
- **Calming it** instead of felling it: a character who lays a hand on the bark and speaks of the pact, or who swears before it that the cutting is over, makes a Nature or Persuasion check DC 14 (advantage if Gonthier has already sworn to stop, and if he throws his axe at the tree's feet). Success: the tree stops, plants its roots again and becomes a tree once more, and the wolves leave. A druid or a ranger can make this check as a bonus action.
- If the table chose to fight the woodcutters instead of talking: Gonthier and two **Toughs** (stat block "Tough"), and it is a High fight, pointless and dangerous. Better that they talk first.

Gonthier, at the end, gathers his men: "We go back to the Lodge, we give ourselves up to the Grand Huntress, and we wait." He says where the King Oak is, due west, two hours' walk, by the haulage road or through Threadvale, shorter, where his two men vanished.

## Threadvale (detour, 15 minutes, fight)

Place `creux_des_araignees`, ambiance `creux_araignees`, music `tension` then `combat`.

If the party takes the shortcut, looks for the missing woodcutters, or comes from the ford by the huntsmen's trail without passing the camp. A sunken hollow under close-set trees, a green gloom, threads everywhere. In the middle, a giant web stretched close to the ground. Bones, cocoons. The forest's anger has made the spiders bold too.

- Two **Giant Spiders** (stat block "Giant Spider") lie in wait in the branches above the webs, and an **Ettercap** (stat block "Ettercap") comes out of the den under the roots as soon as a thread is touched. Aim for a Moderate fight.
- The threads close to the ground, west and east, are webs stretched like nets (Perception DC 11 when the lantern is lowered).
- **The moving cocoon**: Léonce, one of the two woodcutters, alive, poisoned, suffocating. Cutting him free takes an action; if he stays in there for three rounds of combat, he faints. The other, old Ansiau, is in the **den's cocoon**, alive too, if someone is brave enough to fetch him. `[CARTE] {"objets": [{"nom": "cocon qui bouge", "etat": "ouvert"}]}`.
- **A traveller's cocoon**: a huntsman of the Order dead for years, with his **elven cloak** (stat block "Cloak of Elvenkind") and forty gold pieces.
- Léonce, once awake, says he saw a white stag pass last night, above the hollow, "shining like a lantern and not bending a blade of grass". And behind it, an old woman humming.

Threadvale opens onto the King Oak: it saves half an hour.

## Scene 4 — The King Oak (20 minutes, meeting)

Place `chene_qui_dort`, ambiance `foret_jour`, music `feerie`.

A peaceful clearing where the light falls all at once, as in a church. In the middle, the King Oak: an immense oak with red and gold leaves, its roots spread like feet. Birds sing in its nest. Everything is too calm. At the foot of the tree, lying down, the **White Stag**, the real one: white as fresh snow, antlers like a winter tree. It rises without haste and looks at the characters. Before it, out of the oak's bark, steps Leafwen, the dryad. At the start of the scene, write `[CARTE] {"objets": [{"nom": "tas de vieilles feuilles", "retire": true}]}`.

Leafwen is cold: "Men. Men again. Have the axes gone quiet? Quiet." She knows two old oaks have fallen, and she weeps leaves for them. What changes everything:
- **Honouring the pact.** Has the party stopped the felling? Does it wear the Order's green cloaks? Did it calm the awakened tree instead of cutting it down? Does it lay its weapons at the foot of the King Oak without being asked? Each such gesture softens Leafwen. If the party did none of this, it needs a Persuasion check DC 15 and a promise: to stop the axes.
- **Aubry's notch.** The first king's hunting knife is still driven into the cut. Leafwen tells it: "He drove in his blade and said: as long as it stays there, my line will not cut." No one must pull it out. A character who tries meets the Stag's gaze, and the oak groans (`arbre_craque`).
- **What Leafwen knows**: "The stag your prince followed was not my stag. It was a glimmer, a voice, a lie. The old woman of the brambles knows how to do that." She knows Mother Thorn's den, to the north, deep in the thickets, an hour's walk. She also knows what the hag wants: "At moonrise, the Stag will go for Aubry's blood. It will go, even if it is a trap. That is the pact. And she will take its heart."
- **The dilemma**: the Stag can be allowed to come to the final (a powerful ally, but it is the one Mother Thorn is after) or asked to wait, and the party goes alone. The Stag bows its head to whoever asks politely. If it comes, it arrives on the third round of the final.

**The gifts of the King Oak**, if Leafwen is appeased:
- **The Stag's blessing**: the Stag comes close and rubs its antlers against the bark. A small piece of white wood falls: a **splinter of the Stag's antler**. Held against a thorn cage, it makes it open by itself (an action). It is the simplest way to open the prince's cage.
- **What the brambles obey**: Leafwen knows the words that command the hag's thorns, without being able to say them herself: "A bramble born of Mother Thorn gives back only at her word. Make her say: *Bramble, give back what was taken.*"
- Two handfuls of golden sap, in walnut shells: two **potions of healing** (stat block "Potion of Healing").
- The thorn cages can be burned, too, she says, but the cage's fire also burns whoever is inside.

Omen (if the table plays with the Dormants): Leafwen lays her hand on the biggest root and frowns: "The sap is warm. It should not be. Far, very far to the west, the red trees of the Walking Forest are moving east, toward something warm under the earth. My Stag felt it before I did: last week, it fled a warmth rising from the ground, and that is when the old woman lost track of it." `[EVEIL] {"presage": "Warm sap under the King Oak: the Walking Forest moves toward a warmth in the east"}`.

## Scene 5 — The Bramble Den (30 minutes, final)

Place `antre_de_la_ronce`, ambiance `foret_nuit`, music `tension` then `boss`.

Night falls. The witch's brambles, thicker and thicker, lead to a hollow deep in a thicket: walls of black brambles with thorns as long as fingers, a narrow path coming in from the south. In the middle, a big iron cauldron over a fire of green flames. Top right, a hut of bark and bones on tangled roots. On the left, two cages of living thorns: in one, a fair-haired boy asleep; in the other, a big fawn dog that lifts its head and whines. Top left, two dead trees covered in ribbons, antlers and bones. Bottom right, a still black pool. No one in sight. A nursery rhyme, very soft, somewhere: "One thorn for the king, two thorns for the queen..."

**Mother Thorn** (stat block "Green Hag") is there, invisible, sitting at the edge of the black pool. She is waiting for the Stag, not the heroes, and she does not like her evening spoiled.

- **Her tricks.** She starts by playing: she mimics the prince's voice crying for help from the pool, Dame Mahaut's voice behind the thicket ("This way, my pointers!"), a stag's bell. She makes pale lights dance and shows an image of the prince running toward the hut. Insight DC 14 to recognise an imitation. Then she appears, a kindly old woman with an apron full of berries, and offers a bargain: "The boy for the stag, my lambs. Bring me the stag, and I'll give you back the prince."
- **The fight.** When they refuse or strike, she cackles and the thicket wakes: the two dead offering trees tear out their roots, covered in snapping ribbons. They are two **Awakened Trees** (stat block "Awakened Tree"). Aim for a High fight.
- **Mother Thorn fights like a coward**: invisible, she strikes with her poisoned claws, hides in the pool (she swims, she breathes underwater), casts her Ray of Sickness at whoever goes near the cages, and makes voices speak everywhere to sow confusion. When she attacks, she becomes visible again: the dog Clarion, if he is free, always smells her and barks toward her.
- **The pit under the leaves**, near the entrance: a hidden pit (object « fosse sous les feuilles »). Clue: a smell of fresh earth and leaves laid too neatly (Perception DC 13). Mother Thorn gladly pushes those who flee into it.
- **The cauldron**: whoever falls in takes two six-sided dice of fire damage. It can be tipped over (Athletics DC 15, an action): the green fire runs toward the pool and, on the way, sets alight the awakened trees beside it (they fear fire), then the cauldron goes out. `[CARTE] {"objets": [{"nom": "chaudron de Mère Épine", "etat": "éteint"}]}`.
- **The cages.** Each opens by one of these three means:
  - **The splinter of the Stag's antler** held against the thorns (an action): they part like fingers letting go.
  - **Fire**: the cage has 20 hit points, armour class 11, it fears fire (double damage). But each time it burns, whoever is inside takes half the damage. Swords work too, but slowly: the thorns grow back five hit points every round.
  - **The hag's word**: "Bramble, give back what was taken." The thorns obey only her voice. She must be made to say it: tricked (Deception DC 15, for instance by making her believe the Stag is coming and that she must free the prince to lure it), forced (she begs and says it when she drops below a quarter of her hit points), or copied (an illusion of her own voice does not work, but a character who imitates her perfectly does, with Performance DC 16 and the exact phrase).
  - Once the cage is open: `[CARTE] {"objets": [{"nom": "cage du prince", "etat": "ouverte"}]}` (and the same for the **hound's cage**, « cage du limier »).
- **The prince**, once freed, wants to fight with a stick: he is weak, cold and fifteen. He obeys whoever speaks to him with respect ("Your Highness, cover the dog."). **Clarion**, once freed, leaps at Mother Thorn.
- **The White Stag**, if the party let it come, enters on the third round by the southern path, head low, and charges Mother Thorn. She forgets everything else for it: a good chance to strike her, but if it drops to zero hit points here, she tries to take its heart on the next round, and she must be stopped.
- **Mother Thorn's end**: below a quarter of her hit points, she begs, offers a bargain ("I'll say the word, I'll say the word!"), then tries to flee under the black pool. Let her go or not, as the table likes: a hag who flees always comes back, one day.

When she falls or flees, the thicket's brambles wither in moments, the awakened trees stop and fall asleep standing, and the moon rises above the hollow.

**The hut.** A moss bed, shelves of jars, a chest. In **the hut's chest** (« coffre de la hutte »): eighty gold pieces in old coins of the Vale, **goggles of night** (stat block "Goggles of Night"), and a **wand of web** (stat block "Wand of Web"). On the **shelf of jars**: eyes, teeth, braided hair, and a jar full of black raven feathers, on which Mother Thorn has scratched a crown with her claw. See the end. `[CARTE] {"objets": [{"nom": "coffre de la hutte", "etat": "ouvert"}]}`.

## End (5 minutes)

Music `foret_theme` then `victoire`.

They ride home by night, the prince on the White Stag's back if it is there (it lets only him ride), Clarion in front. At the King Oak, Leafwen waits: if the prince stops to greet the oak, as every heir must, and says he is sorry, she lets a single golden leaf fall into his hand. At the Lodge, Dame Mahaut hugs her prince half to death, then gives him a huntress's slap: "That's from your grandmother." Aymeric laughs and cries at the same time.

Rewards: Dame Mahaut pays the hundred gold pieces promised to each (`argent`). The prince gives the character who got him out of the cage his hunting brooch, a silver stag (twenty-five gold pieces), and his word, "which will be worth a lot one day". Mahaut gives the party the **elven boots** (stat block "Boots of Elvenkind") of one of her best huntsmen, who died last year, and makes them all "friends of the Order of the Stag": they may hunt in Oldchase. Add what was found in the hut, the elven cloak from Threadvale, Leafwen's potions. Write it all down with `butin`. If Gonthier and his men gave themselves up, Mahaut makes them pay by replanting: for each oak felled, a hundred acorns to plant.

The griffin contract, if they have it, interests Dame Mahaut a great deal. She tucks it into her doublet, and says only: "There are griffins on many coats of arms in this kingdom. Say nothing. Not yet."

Hook for what comes next: a few days later, Queen Ermengarde, the Grey Queen, has the heroes thanked by her Seneschal, Gautier de Merle, at Highwall castle; on the Seneschal's contract board, other affairs wait for trustworthy people, and the road to Clavière takes back to the Lands whoever wishes. But first, there is the jar of black feathers. In the den, gathering her jars, Mother Thorn muttered, if anyone heard her: "The ravens of Corbelle are calling their lady home. They are calling their lady, and she will come back." At the Lodge, the huntsmen cross themselves: Corbelle is the black keep, empty since the Night of the Ravens, eighty years ago. And these last nights, at Sauvelle Meadow, lights have been seen in its windows.

## Difficulty scaling

Go by the highest level on the cards and by the number of characters present. Benchmarks for four characters: at level 3, Low 600 XP, Moderate 900, High 1,600; at level 4, Low 1,000, Moderate 1,500, High 2,000. A wolf is worth 50, a dire wolf 200, a giant spider 200, an ettercap 450, an awakened tree 450, Mother Thorn 700 (Gonthier, if he fights, 1,100, a tough 100).

- **Level 3**: as written. At the ford, two dire wolves and four wolves (600, Low). At the camp, the awakened tree and two wolves (550, Low). In Threadvale, two spiders and the ettercap (850, Moderate). In the final, Mother Thorn and the two awakened trees (1,600, High).
- **Level 4**: at the ford, four dire wolves and four wolves (1,000, Low). At the camp, the awakened tree, two dire wolves and two wolves (950, Low). In Threadvale, three spiders and two ettercaps (1,500, Moderate). In the final, Mother Thorn, the two awakened trees and two dire wolves come out of the thicket (2,000, High); the cage grows back ten hit points per round instead of five.
- **Three characters**: at the ford, one dire wolf and four wolves; at the camp, the tree alone; in Threadvale, one spider and the ettercap. In the final, only one awakened tree wakes (the other stays asleep, covered in ribbons).
- **Two characters**: at the ford, one dire wolf and two wolves; at the camp, the tree calms at DC 12; no detour through Threadvale, or a single spider. In the final, no awakened tree: Mother Thorn alone, and Clarion is already half out of his cage, he frees himself on the first round. If the party is very weak, Leafwen comes herself and fights beside them.
- **Five characters**: at the ford, one more dire wolf; at the camp, two more wolves; in Threadvale, one more spider. In the final, a dire wolf and two wolves come out of the thicket on the second round.
- If the fight goes badly by bad luck: Clarion frees himself by gnawing the thorns and leaps at the hag's throat; three long horn blasts in the night, and Dame Mahaut arrives with two huntsmen; or the White Stag comes of its own accord, even if it was asked to wait.

## When a spell jumps a scene

At these levels, a few spells change a lot: let them work, and give the players another problem.
- **Speak with Animals**: Pommel, the wolves, the spiders, Clarion talk. They say what they saw, in their beasts' words: "the light that smelled of nothing", "the old woman who smells of the pond". It makes the trail shorter, not the final.
- **Locate Object, Locate Animals or Plants**: the glove leads to the prince, a dog smells its master; the direction is right, but Mother Thorn's thicket scrambles everything within a hundred metres, and the path must be found.
- **Pass without Trace, Hunter's Mark**: all the better, this is hunters' country. The wolves and spiders find you anyway: they smell the anger you carry with you, says Leafwen.
- **See Invisibility, Faerie Fire, Detect Magic**: they show Mother Thorn, or her false images. That is what they are for: she loses her best trick and gets angry.
- **Sleep, Hold Person, Charm Person**: Mother Thorn is a fey, not a humanoid: Hold Person and Charm Person do not take her. Sleep can (two failed saving throws in a row): then the cages must be opened quickly, for she wakes when struck.
- **Burning Hands, Scorching Ray, Flaming Sphere**: perfect against the awakened trees; against the prince's cage, they burn the prince too.
- **Augury**: answer honestly. "Woe" if they want to take the Stag to the final without protecting it.

## Timing

If at forty minutes the party has not left the ford, the witch's brambles grow before everyone's eyes, in a line, westward: they only have to follow them, and they lead to the camp. If at an hour and a quarter the party has not reached the King Oak, the White Stag comes to it, at the camp or in Threadvale, and Leafwen steps out of a nearby tree to say what she knows. If at an hour and three quarters the final has not begun, the moon rises: the Stag leaves alone for the den, Mother Thorn is waiting for it, and they must run.
