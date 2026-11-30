# The Ember Beneath, Chapter 6: The Waterless Ford

Sequel to: `braise-5-la-lisiere-mouvante`

Second chapter of the Walking Forest tier, to play after "The Shifting Edge." Two sessions of an hour and a half, for 3 to 5 characters of level 6 (scaling at the bottom). Creatures: SRD 5.2 only, with their stat block between parentheses.

## The party's level (read this first)

Written for four characters of level 6. At the start, look at the highest level on the sheets and the number of characters present, and tune each fight with the encounter-building budget and the "Difficulty scaling" section.

## The campaign in four sentences (GM secret)

Under Clavière sleeps the last **Ember** of Ardéon the Smith, behind the **Door of Seven**; three locks remain closed: wood, ash and the hand. **Escarbille**, the god's spark, is the guest of the **Autumn Court** at the heart of the **Walking Forest**; she ate blackberries without paying and can no longer leave. The Chancellor, **Ottilie Verrouard**, has sent the **Highcut Company** to fell the forest's heart and pull the **Sap Key** out of it. The **Grey Count**, met in this chapter, is in truth **Dame Lichen**, a green hag who wants the key to stop the forest forever and make it her garden; she has a "son," a young green dragon, **Sinople**, who waits in the **Black Wood**.

## What happened before

Read the campaign journal: it says whether the farm's awakened trees were spared (the forest remembers), whether the party read Brunehaut's orders, whether Colin the lumberjack was carried off during the first night, whether the Company travels with the party or behind it, and what the party thinks of Brunehaut. Never contradict what the players lived through. If nothing is known: the trees were spared, the orders were not read, Colin disappeared, the Company follows an hour behind, and Tiloup guides the party with the Map of Seasons.

## The essentials of the chapter for the GM

Three stages, ever closer to the forest's heart, and a meeting that matters for the whole tier:

1. **The Waterless Ford**: the forest drank the river; what remains is a bed of white pebbles, an old stone bridge and, under it, a poet **troll** who charges for passage "a riddle or a foot." On the bank, in a dead oak, sleeps **Mother Bark**, a very old dryad who knows the truth about the Count and says it in three words.
2. **The Grey Count** arrives at the ford on a grey horse: gallant, funny, he has known the forest "for years." He offers to guide the party, gives a map (the **Count's Map**, which lies: its shortcut runs through the Black Wood, Sinople's lair), says Escarbille is the Queen's "prisoner," and tries to wring out a **promise**: "Promise me you'll let me speak to the Queen." He does not unmask in this chapter. A promise made to a fey holds, and a green hag is a fey: if he gets it, he will be able to plead at the Court in chapter 7.
3. **The Spider Hollow** (optional but rewarding): Colin the lumberjack, or Tiloup himself, is caught in a cocoon there.
4. **The Clearing of Bells**: you ring there to be invited to the Court. They must be rung in the right order. At night, will-o'-wisps lead the careless toward what sleeps in the dry mud.

Escarbille, through the stone, in this chapter: "The Queen is afraid of me. Me too, a bit. If you ring, ring well. The Count, I don't like him." Only give it if someone talks to her; if no one does, the stone grows warm in a pocket at the moment the Count arrives at the ford.

## Non-player characters

- **The Grey Count**, in truth **Dame Lichen**. As the count: a tall, thin old gentleman, trimmed grey beard, grey velvet frock coat, a deep warm voice, gallant, speaks of "my dear forest." Tic: keeps adjusting a flower in his buttonhole (Perception, DC 16: it's a mushroom). He wants the Sap Key and, for now, a promise. Stat block **green hag** (stat block "Green Hag"), but he doesn't fight here: if attacked, he vanishes in an illusion of a fog of leaves and comes back the next day as if nothing had happened, offended. Token type « noble ».
- **Bertolf**, the troll of the bridge. Huge, grey-green, a nose like a squash, a crown of wilted flowers. Gravel voice, declaims his poems, very bad ones, striking poses. Tic: counts the syllables of his lines on his fingers, and never manages it. He wants an audience and a foot (not necessarily in that order). Stat block **troll** (stat block "Troll"); his severed limbs fight on their own: **troll limb** (stat block "Troll Limb").
- **Mother Bark**, a very old dryad asleep in a dead oak. A woman of grey bark with lichen hair, half emerging from the trunk. Voice of roots, sentences of exactly three words. She wants the water given back, or failing that to be left to sleep. Stat block **dryad** (stat block "Dryad"). Token type « guerisseuse ».
- **Tiloup**, twelve, guide (already known). "I know, I know!" He promised his grandmother to stop at the Bells. Token type « enfant ».
- **Brunehaut Highcut** and the Company (already known): they go ahead in the morning to hunt for food, and set game traps. Brunehaut, stat block **tough boss** (stat block "Tough Boss"), token type « mercenaire femme »; **Ferrand the Surly**, token type « homme de main ».
- **Colin**, young lumberjack (if he was carried off in chapter 5): sixteen, sticking-out ears, terrified, very polite. Token type « villageois ».
- **Frostthread**, the Queen's herald, at the end: a tiny **sprite** (stat block "Sprite"), shrill, in a great hurry, cheeky; he announces everyone with ridiculous titles.

## Places (identifiers for `lieu`)

`gue_sans_eau`, `creux_des_araignees`, `clairiere_des_cloches`

## The World Map

If the party is not already at Rootvillage on the world map (new game): `[MONDE] {"lieu": "Le Village-Racine"}` first. The party has the **Map of Seasons** (if it no longer has it: `[MONDE] {"carte": "Carte des Saisons"}`). From Rootvillage to the Ford, one day: `[MONDE] {"voyage": {"vers": "Le Gué Sans Eau"}}`. The Hollow, an hour from the Ford: `[MONDE] {"voyage": {"vers": "Le Creux des Araignées"}}`. The Bells, half a day further: `[MONDE] {"voyage": {"vers": "La Clairière des Cloches"}}`. Each night: `[MONDE] {"jour": 1}`; outside, in the morning, the forest crosses a heather moor, then passes beside a village whose people have all come out into the square to watch it, in silence.

At the Ford, the Grey Count gives his map, the **Count's Map**: `[MONDE] {"carte": "Carte du Comte"}`. It looks finer and more precise than the Map of Seasons, and shows a shortcut through the **Black Wood** to the heart. It lies: the Black Wood is Sinople's lair. The Map of Seasons shows the Black Wood in black, with no path, and a little mark Tiloup recognizes: "That one means 'we don't go there.'"

## Scene 1 — The Waterless Ford (30 minutes)

Place `gue_sans_eau`, ambiance `gue_sec`, music `foret_theme`, then `combat` if the troll gets angry.

Late afternoon. The forest opens onto a wide dry riverbed: white pebbles, cracked mud, animal bones everywhere, not a drop of water. "The forest drank the river," says Tiloup. "It gets thirsty when it walks." An old humpbacked stone bridge spans the bed. Further down, a path descends to a ford of flat stones. On the east bank, a dead oak, huge, grey as an old bone.

**The Company's and the ford's traps.** The Company passed through in the morning, ahead: it set a game trap on the ford path, the **feuilles bien rangées** (neatly arranged leaves): a **spiked pit**. The clue: leaves too neatly arranged on the path, a smell of fresh resin (Investigation, DC 15; or a ranger who recognizes a lumberjack's trap, Survival DC 12). Under the bridge's arch, **roots** cover an old dried-up waterhole: a **hidden pit** (`racines sous l'arche`). The clue: the roots sound hollow, and the troll never steps there (Investigation, DC 15, or simply watching where the troll puts his feet).

**Bertolf, the troll of the bridge.** When the first character sets foot on the bridge, or comes near the ford, a gravel voice thunders under the arch: "Halt! To pass, it's a riddle or a foot!" Bertolf comes out, immense, a crown of wilted flowers on his head, and at once declaims a poem of his own (improvise something very bad, with forced rhymes: "O forest, you are lovely, and you walk all about, / you're red and you're tall and you're... not short, without doubt..."). Ways to get across, all good:
- **A riddle**: a player asks one. Bertolf thinks very hard, scratching his head: roll an Intelligence check for him, DC 10 for an easy riddle, 15 for a good one. If he doesn't get it, he lets them pass, sulking. If he gets it, he demands "the foot," then accepts a second riddle "because that was fun."
- **Flattering him**: listening to his poems, applauding, telling him he has talent (Performance or Persuasion, DC 15; Advantage if a character composes a line for him or delicately fixes his rhymes). On a success, he lets the whole party pass and offers to read "the whole collection." They must refuse politely, or spend an hour.
- **Tricking him**: crossing by the ford while someone else keeps the troll busy (group Stealth, DC 13), avoiding the spiked pit.
- **Fighting**: Bertolf is a **troll** (stat block "Troll"); a fight between Low and Moderate. His severed arms and legs grow back, and the fallen pieces fight on their own: each time he loses a limb, a **troll limb** (stat block "Troll Limb") attacks on the next turn. Fire and acid stop him regrowing. If someone speaks into the stone during the fight, Escarbille shouts: "Fire! They don't like fire!" Bertolf flees under his arch (beware the hidden pit: he knows how to avoid it) when Bloodied, weeping that nobody loves poetry.
- Under the arch, on his **couverture** (blanket), his treasure: buttons, a silver spoon, a collection of his poems (very bad, but there's one truly beautiful poem in the middle, about the river that went away: read it if a player reads it), and a hundred and forty gold pieces.

**Mother Bark.** In the dead oak on the east bank, as you come closer, you see a woman's shape in the bark, eyes closed. She sleeps. You wake her with a drop of water (rare here: a flask, a potion, a spell that makes water) or a song (Performance, DC 12). She opens her eyes, half emerges from the trunk, and speaks in sentences of three words:
- "The Count lies." (about the Count, whenever she is asked; even before he has arrived).
- "Bells are calling." "Small one first. Big one sleeps." (about the Court and the Bells).
- "Water went away." "It will return. Later." (about the river).
- "Fire in girl." "Queen is afraid." (about Escarbille).
- If someone promises her not to cut her oak, and not to let anyone do so (a promise to a fey: it holds), she gives a pouch of forest seeds: it is a **bag of beans** (stat block "Bag of Beans"). "Plant them. Not here."
- If the Company is there, Brunehaut looks at the dead oak like an expert ("Fifty cords, dry as a bone"); if a character tells her a woman sleeps inside, she is silent a long time, then says: "Lads, we don't touch that one."

## Scene 2 — The Grey Count (15 minutes)

Place `gue_sans_eau`, ambiance `gue_sec`, music `mystere`.

Just as the party has crossed the bridge (or in the middle of a conversation with Bertolf, who falls silent at once and goes back under his arch), a rider comes out of the trees on a tall grey horse: the **Grey Count**. He doffs his hat, admires "the heroes of Clavière," and offers his services: he has travelled this forest "for years," he knows the Court, the Queen, the paths.

What he says, and what is true:
- "Your friend is the Queen's prisoner." False, but nearly true: she is her guest. Insight, DC 16: he is lying on this precise point.
- "The Queen only receives those who ring at the Bells." True.
- "I know a shortcut through the Black Wood." He gives his map, the **Count's Map** (`[MONDE] {"carte": "Carte du Comte"}`), drawn in a superb hand, with the shortcut in red. Tiloup, if he sees the two maps side by side, goes pale: "The Black Wood means 'we don't go there.'"
- "Just one thing, my friends. Promise me you'll let me speak to the Queen, when you stand before her." He insists with charm, then with sadness, then with a small gift (a silver brooch shaped like a leaf, very beautiful, which does nothing). If a character promises, note it: in chapter 7, the Queen will have to let him plead. If no one promises, he smiles and says: "You'll change your minds."
- **Unmasking him, not yet**: Detect Magic shows an illusion on him (an aura of Illusion); Arcana, DC 15, on what you see: his feet leave no prints in the dry mud. His buttonhole flower is a mushroom (Perception, DC 16). Mother Bark watches him pass without a word, eyes closed, then says: "The Count lies." If he is accused to his face, he laughs, offended: "Dryads are jealous of everything that walks." If he is attacked, he vanishes in a whirl of dead leaves and comes back the next day, hand on heart, with no apparent grudge.

The Count doesn't travel with the party, unless invited; he "goes ahead, by the shortcut." He reappears at the Bells anyway, at the right moment.

## Scene 3 — The Spider Hollow (25 minutes, fight, optional)

Place `creux_des_araignees`, ambiance `creux_araignees`, music `tension` then `combat`.

An hour from the Ford, following the Map of Seasons, the forest dips into a dark vale where the light turns green. If **Colin** was carried off during the first night, this is where his tracks lead (Survival, DC 12: broken branches, his dropped hatchet). Otherwise it's **Tiloup** who slips off during the midday rest, to "go and see," and doesn't come back; you hear him scream.

The Hollow is hung with giant webs, from tree to tree. Cocoons hang everywhere; some are shaped like people. At the far end, under the roots, the den.

- **The web traps**: two webs stretched at ground level like nets, to the west and the east (`fils au ras du sol (ouest)`, `fils au ras du sol (est)`): these are natural **falling nets**. The clue: threads that glint at ground level when you lower the lantern or torch (Perception, DC 11). Once seen, they can be cut or burned.
- **The inhabitants**: two **ettercaps** (stat block "Ettercap"), half human half spider, who snigger and speak with a hiss; four **giant spiders** (stat block "Giant Spider"); and a **phase spider** (stat block "Phase Spider") that leaps out of nowhere. A Low fight for four characters of level 6, but in the webs: difficult terrain wherever there is silk, and the spiders move through it unhindered.
- **Talking**: the ettercaps are not stupid. They want to eat, and they want the forest to stop walking ("Every night our webs tear!"). The prisoner can be bargained for food (the Mortiers' ham!), a promise or a service (Persuasion, DC 15; Intimidation, DC 14 if the party has just killed a spider in front of them). They then say something precious: "The old one in the frock coat, he comes to talk to the dragon, in the Black Wood. He brings us sheep. Nice old one."
- **The cocoon that moves**, to the southeast (`cocon qui bouge`): Colin, or Tiloup, alive, poisoned (he must be cut out, an action to cut the cocoon, and tended; otherwise he is Poisoned until evening and very unhappy).
- **A traveller's cocoon**, to the west (`cocon d'un voyageur`): an old adventurer, long ago. Inside: a **cloak of elvenkind** (stat block "Cloak of Elvenkind"), forty gold pieces and a journal that ends with: "The count says the Black Wood is a shortcut."

Colin, saved, weeps in Brunehaut's arms (if she's there) or in those of the character who pulled him out; he'll tell everyone the party saved him, and the Company will remember it in chapter 9. Tiloup, saved, acts proud, then shakes all evening, and doesn't say "I know" for a whole hour.

## Scene 4 — The Clearing of Bells (35 minutes, fight)

Place `clairiere_des_cloches`, ambiance `clairiere_cloches`, music `feerie`, then `combat` at night.

At dusk, a great round clearing closed by a ring of beeches; in their branches hang dozens of bronze bells, of every size, tinkling softly in the wind: a huge one at the top, a tiny one on the right, a middle-sized one on the left, and dozens of others. In the centre, a flat stone carved with spiralling lines. This is where you ring to be invited to the Court.

**The riddle of the Bells.** On the stone, in fine letters that spiral round (History or Arcana, DC 12, to read them, or Tiloup reciting it by heart, since it's a Walkers' nursery rhyme):

"The biggest one sleeps, the smallest one sings, the middle one answers."

The bells are not map objects: a player says which one they ring, and you play the answer. The right ringing: the **small** one first, then the **middle** one; the **big** one is not touched. Mother Bark said so too, if she was woken ("Small one first. Big one sleeps.").
- Ringing the small one: a clear chime, and all the little bells of the clearing answer, laughing.
- Then the middle one: a deep, soft sound, and everything falls silent. The ringing is right: now you must wait for midnight, for the Court to answer.
- Ringing the **big** one (by mistake, for fun, or to see): an enormous boom that shakes the leaves; all the bells fall silent at once; and something, in the hollow of dry mud to the east, wakes up. The shambling mound (below) comes at once, instead of waiting for the wisps to feed it.
- Ringing any old way: nothing. You have to start again, and the little bells make fun of you.

**Escarbille**, at the other end of the stone, if spoken to here: "The Queen is afraid of me. Me too, a bit. If you ring, ring well. The Count, I don't like him."

**The night of the wisps.** You must wait for midnight in the middle of the clearing. The Grey Count arrives around eleven, sits by the fire (the `feu de camp`, lit at the `campement`) and tells stories of the Court, very funny, all a little false. Then, between the trees, small pale lights come on: three **will-o'-wisps** (stat block "Will-o’-Wisp"). They look like children's lanterns. They dance, they call, they take the voice of someone you love (Escarbille's voice, Pipette's, a character's mother's).
- Whoever follows them (Wisdom, DC 13, not to follow a loved voice the first time) is led toward the hollow of dry mud, to the east. Right at its edge, under the brambles, a **terrier effondré** (collapsed burrow): a **hidden pit**. The clue: brambles torn out in a circle, grass that gives underfoot (Investigation, DC 15). The wisps make the careless fall in, for the mound.
- In the dry mud sleeps a **shambling mound** (stat block "Shambling Mound"), a walking heap of rotting plants that swallows what it catches. It rises when someone falls into the burrow, when the big bell is rung, or when the wisps call it in round three.
- A Moderate fight, at night. The wisps love fear and pain; they turn invisible and only attack those already wounded. The mound is slow, terrible up close; it can be kept at a distance, burned (fire does nothing special to it, but it shrinks back from torches: let it hesitate a round before a brandished torch), or circled round to save the one it has swallowed.
- **The Grey Count** during the fight: he "helps" with lots of gestures and shouts, and does nothing useful. Perception, DC 14: a wisp passes beside him without touching him, and bows. If he's alone with a wounded character, he offers to heal them "in exchange for a little promise."
- Tiloup climbs a beech and rings the little bells for all he's worth: it's no use, but it feels good.

## End of the Chapter (10 minutes)

Place `clairiere_des_cloches`, music `feerie` then `victoire`.

At midnight, if the ringing was right, all the bells of the clearing ring together, by themselves, a chime as soft as a laugh. A blue light comes down from a branch: **Frostthread**, the Queen's herald, a sprite no bigger than a hand, who announces the party in a very shrill voice with ridiculous titles (invent them from what the characters have done: "Sir Web-Cutter, Lady Who-Made-The-Troll-Laugh, the Great Ham-Eater"...). He hands over the invitation: a red maple leaf that never wilts. "The Queen will receive you tomorrow evening. Eat nothing without paying. Don't say thank you. That's all. Goodbye. No, wait." And, to the party's great disappointment: "The Count too, of course. Everyone knows the Count."

If the ringing was wrong: they must start again the next night (`[MONDE] {"jour": 1}`), and the Company catches up with the party in the meantime.

Tiloup has to go home: he promised his grandmother. He hugs everyone, cries a little, and heads back to Rootvillage with a Walker who came to fetch him. He says, leaving: "I know, I know. I'll be back." (He will be, in chapter 10.)

What the party should have understood: the Grey Count lies, and he has a link with a dragon in the Black Wood; the Count's Map is a trap; Escarbille is not a prisoner but a guest; the Queen is afraid of her; the Company sets traps and follows the same path.

Rewards: Bertolf's treasure (a hundred and forty gold pieces, a silver spoon, the collection of poems); Mother Bark's **bag of beans**; the **cloak of elvenkind** and the forty gold pieces from the cocoon. Grant level 7 to the party (`niveau`) at the end of this chapter.

## Difficulty scaling

- **Three characters or fewer**: Bertolf loses no limbs that fight on their own; in the Hollow, a single ettercap and two giant spiders, with no phase spider; at the Bells, two wisps, and the shambling mound only rises in round four.
- **Four characters of level 6**: as written.
- **Five characters, or level 7**: in the Hollow, a second phase spider; at the Bells, four wisps, and the mound rises from round two.
- If a fight goes badly through bad luck: Bertolf, touched by a well-made rhyme, starts crying instead of hitting; in the Hollow, the ettercaps offer a deal; at the Bells, the little bells ring by themselves and the wisps, who hate that sound, flee.

## Timing

If an hour into play the party hasn't crossed the Ford, Bertolf gets bored and offers himself: "Right. One poem from you, and you pass." If the Spider Hollow tempts no one, skip it: the traveller's cocoon and Colin can wait for another session. If the session must end before midnight at the Bells, stop on the wisps lighting up between the trees.
