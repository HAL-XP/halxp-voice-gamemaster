# The Ember Beneath, Chapter 10: The Still Garden

Sequel to: `braise-9-le-coeur-de-bois`

Sixth and last chapter of the second tier of the Ember campaign, "The Walking Forest," to play after "The Heartwood." Two sessions of an hour and a half, for 3 to 5 characters of level 10 (scaling at the bottom). Creatures: SRD 5.2 only, with their stat block between parentheses.

## The party's level (read this first)

Written for four characters of level 10. At the start, look at the highest level on the sheets and the number of characters present, and tune each fight with the encounter-building budget and the "Difficulty scaling" section. The final fight is won mostly by relighting the garden: a party that only hits things will find it hard, and that is on purpose.

## The campaign in four sentences (GM secret)

The last **Ember** of Ardéon the Smith sleeps under Clavière behind the **Door of Seven**; **Escarbille**, the god's spark, won the **Sap Key** by putting out the burning Heartwood with her hands, and left half her light in it. The green hag **Dame Lichen**, who called herself the Grey Count, wants that key to stop the forest forever and make it her garden; her "son," the young green dragon **Sinople**, wants a treasure that grows and his mummy's admiration. Tonight they snatch Escarbille (or the key) and carry her off to their **Still Garden**, on the first slope of the Ashen Heights, where the forest cannot climb. Meanwhile, in Clavière, Chancellor **Ottilie Verrouard** has already sent someone to wait for the party at the end of the road.

## What happened before

Read the campaign journal. It says:
- How many **fire marks** the Heartwood took (from zero to six): that is the light Escarbille has left. Fewer than three marks: she is grey but still lights a flame with a fingertip. Three to five: she lights nothing anymore. Six: she can barely stand.
- Which **gifts** Queen Amber gave (the dragon slayer sword matters a lot here), and whether **Brunehaut** became an ally.
- Whether the party noticed the **winged shadow** over the trees, or what Ferrand said about the dragon.
- Whether the party accepted the **Grey Count's map** in chapter 6 and still has it.

If nothing is known (new game): the Heart took three marks; Escarbille is grey and lights nothing anymore; the party received the dragon slayer sword; Brunehaut left for Clavière with Ottilie's letter; the party still has the Grey Count's map.

## The essentials of the chapter for the GM

The forest is arriving at the foot of the Ashen Heights. Tonight is the last night it walks. The chapter has four parts:

1. **The snatching.** While the forest walks, Sinople swoops on the camp and carries off Escarbille, with the Sap Key. If the players planned for everything and stop him, he takes the key alone, torn away by the hag's ivy hand: then Escarbille comes with the party to the garden, which is very good too. Both paths work; only Dame Lichen's note changes.
2. **The pursuit.** The garden is outside the forest, on the black slope. The party picks its road: the true one, with the **Map of Seasons** and the Old Walker, or the shortcut through the **Black Wood** on the **Grey Count's map**, which lies, costs time, but shows the hag's weakness.
3. **The Still Garden.** A garden of stone and frost where Lichen's magic holds everything still. Four cold **braziers** in the four corners: each brazier relit breaks the stillness in its quarter of the garden, wakes the petrified trees against the hag, and gives Escarbille back a little light. It is the garden's puzzle and the key to the final fight against Sinople, Lichen and two shambling mounds.
4. **The foot of the Ashen Heights.** The forest stops. The farewells. Escarbille has half her light and knows what she needs: the Ashen Crown. And an elegant rider, sent by Ottilie, waits at the edge of the trees.

## Non-player characters

- **Dame Lichen**, green hag, who was the Grey Count. Moss-coloured skin, hair of grey lichen, teeth like gravestones, very gentle yellow eyes. A voice of creaking dead leaves; she laughs in hiccups; she calls everyone "my little bud." Tic: keeps fussing with a mushroom stuck in her hair, as she once did with the flower in her buttonhole. She wants nothing to move without her. Stat block **green hag** (stat block "Green Hag"). Token type « sorciere ».
- **Sinople**, young green dragon, her "son": bottle-green scales, a crest of leaves, very fine eyelashes. Velvet voice, vain, a liar, more sensitive to compliments than to gold. Tic: "How do I look?" He wants a treasure that grows and for his mummy to be proud. Stat block **young green dragon** (stat block "Young Green Dragon").
- **Escarbille**: grey, hair the colour of ash, still funny, more and more tired. She never lies to the party. Stat block **spy** (stat block "Spy"); she does not strike; fire does not burn her. Token type « voleuse ».
- **Tiloup**, twelve, Granny Heather's grandson: quick, boastful, climbs everything. Tic: "I know, I know!" before he doesn't. He wants to see the world outside, and he follows the party in secret. Token type « enfant ».
- **Granny Heather**, eldest of the Walkers: slow, creaking voice. Tic: lays her hand on the nearest trunk before she answers. Token type « vieille femme ».
- **The Old Walker**, the oldest tree, the one who leads the walk: a voice so slow that one sentence takes a minute. Stat block **treant** (stat block "Treant"); he does not leave the forest.
- **Queen Amber**, **Sir Bramble**, **Pampre** and **Frostthread**, the Autumn Court (already known). They cannot go to the garden: it is outside the forest, on the ash, and the fey have no power there. Token types « dame noble », « chevalier ».
- **Counsellor Velours**, envoy of the Chancery: a smooth man in his forties, pearl-grey coat, kid gloves, a ring of small silver keys like Ottilie's. A soft, warm voice, hence his nickname. Tic: pays a compliment before every piece of bad news. He wants to escort the party to the Ashen Crown, for his mistress. Stat block **mage** (stat block "Mage"); he does not fight in this chapter. Token type « noble ».
- **Brunehaut Highcut**, if she became an ally: she went back to Clavière; she is not here, but Velours mentions her without meaning to (see the end). Token type « mercenaire femme ».

## Places (identifiers for `lieu`)

`clairiere_des_cloches`, `jardin_immobile` (the foot of the Ashen Heights has no battle map: the ending is played in narration, or on `clairiere_des_cloches` if you want to place tokens for the feast)

## The World Map

If the party is not already at the Heartwood on the world map (new game): `[MONDE] {"lieu": "Le Cœur-de-Bois"}` first. If nothing is known, the party still has both maps: `[MONDE] {"carte": "Carte des Saisons"}`, `[MONDE] {"carte": "Carte du Comte"}`. The forest walks one last night: `[MONDE] {"jour": 1}` at the start of scene 1. Outside, the ash moor ends sharply against the black slopes of the Ashen Heights, covered in glass that glitters in the moonlight, with smoke rising from the craters. The Still Garden is just above the southern edge, on the first slope.
- By the Walkers' road: `[MONDE] {"voyage": {"vers": "Le Jardin Immobile"}}`.
- By the Grey Count's shortcut: `[MONDE] {"voyage": {"vers": "Le Bois Noir"}}`, then `[MONDE] {"voyage": {"vers": "Le Jardin Immobile"}}`.
- At the end: `[MONDE] {"voyage": {"vers": "Le Pied des Hautes-Cendres"}}`.

## Scene 1 — The Snatching (15 minutes)

Place `clairiere_des_cloches`, ambiance `foret_marche`, music `marche_nocturne`, then `tension`.

The last night of walking. The fey and the party camp together in a clearing the forest carries south like a tray on a giant's shoulders: the ground rolls, the trees advance all around, the bells in the beeches ring by themselves at each of the forest's steps. Pampre sings, Escarbille sleeps against a root, the Sap Key held tight in her grey hands.

- **What the players can plan.** If they saw the winged shadow or heard Ferrand, they can keep watch, hide Escarbille, stand guard with the dragon slayer. Ask them what they are doing before it happens: it is the only time in the tier the dragon can be expected.
- **What happens.** In the middle of the night, a smell of rotting leaves. Perception, DC 15: a sudden silence in the bells, as if the wind had stopped. Then **Sinople** drops out of the sky onto the clearing.
  - He uses his **poison breath** once on the camp (saving throw as his stat block says; the fey scatter, shrieking), grabs Escarbille in one claw, and climbs away. A character ready to strike at the right moment can hit him once or twice; Sinople does not stay to fight.
  - If the party truly stops him from taking Escarbille (she is hidden, covered by bodies, under a magical shield, or he was hurt badly enough to drop her), an ivy hand bursts from the ground beside her (Dame Lichen, invisible, at the edge of the clearing) and tears the Sap Key from her fingers. Sinople catches it in flight and is gone. Escarbille, furious, leaves with the party.
- **Dame Lichen's note**, found in the morning, written in mushrooms on a stump:
  - if she took Escarbille: "Fire for sap. Come to the garden, my little buds. Bring whatever light she has left, it will be needed."
  - if she took only the key: "The sap is mine. If the little flame wants it, let her come and fetch it. Alone would be polite."
- **Escarbille, through the stone**, if she was taken, an hour later, in a faint voice: "Cold. Very cold. Dead flowers everywhere. A dragon looking at himself in a puddle with no water. Hurry."

## Scene 2 — The Pursuit (20 minutes)

Place `clairiere_des_cloches` then narration (or the Black Wood with no map), ambiance `foret_nuit`, music `poursuite`.

In the morning the forest slows. Everyone feels it is about to stop. The garden is on the slope, outside the trees, a few hours' walk away. Granny Heather lays her hand on a trunk and says: "The grey garden. We never go there. Trees that go in never come out."

**The two roads**, and the choice belongs to the players:
- **The Walkers' road**, with the **Map of Seasons**: at the southern edge, the **Old Walker** stretches an enormous root across the ash, like a bridge, to the foot of the slope. It takes him a minute to say: "I... cannot... go... any... further." The party reaches the garden in two hours. Escarbille, if she is there, has lost no more light.
- **The Black Wood shortcut**, on the **Grey Count's map**: the map the Grey Count gave them in chapter 6 shows a shorter path through the Black Wood, a grove of black, leafless trees to the west. It lies: the path goes in circles, the wood is Sinople's old lair, and it takes three hours instead of two. But the lair is empty, and there are things in it:
  - deer bones, a bed of rotten leaves as big as a barn, and a broken black glass mirror Sinople used to admire himself in;
  - under the leaves (Investigation, DC 14), **Dame Lichen's notebook**, bark sewn with spider silk. It reads: "The garden holds as long as the fire sleeps. Never let the four corners be lit." And further on: "The giant king wears the Smith's crown. It holds fire without burning. If the sap is not enough to stop the forest, the crown..." The rest is torn out.
  - On a failure (or on the way out): two **awakened trees** (stat block "Awakened Tree") Lichen left as sentries block the path. They can be fought (900 XP, an Easy fight) or talked to (Nature or Animal Handling, DC 15; a druid has Advantage): they are cold, they would like to go back to the forest, and they leave for it if released from their watch.
  - The price of the shortcut: one hour more. If Escarbille is in the garden, she has lost one more mark of light there (count it as a fire mark).

**Tiloup.** On either road, Perception, DC 14, to spot a small figure following the party, hopping from tree to tree, then rock to rock. Found out, he says: "I know, I know! Granny said no. But I want to see outside." Sending him back is possible (he sulks and comes back anyway); so is keeping him, and he will be useful in the garden: he climbs everything and he has a tinderbox. Never put him in mortal danger: if he is threatened, someone must have a chance to save him.

## Scene 3 — The Still Garden (50 minutes, final fight)

Place `jardin_immobile`, ambiance `jardin_immobile`, music `tension`, then `boss`, then `braise_theme` when the last brazier is lit.

On the black slope, behind an iron gate, a garden all in grey. Stone trees with stone leaves, animals turned to statues mid-movement (a leaping deer, a fox looking back, owls taking off and not taking off), paths of frost-covered flagstones, dead hedges, a round basin with a black glass bottom and no water, and to the north-east, against a high wall, a greenhouse of black glass where something warm glows very faintly. In the four corners, four tall iron braziers, cold. It is a biting cold, much colder than the night.

If Escarbille was taken, she is in the greenhouse, asleep on a **throne of dead roots**, chained with ivy. If only the key was taken, the Sap Key lies on that throne, its two leaves frozen.

**The stillness.** As long as at least two braziers are out, the garden's magic is stronger: once per round, at the start of her turn, Dame Lichen can choose a creature in the garden, which makes a DC 14 Constitution saving throw; on a failure, it has the Restrained condition from the frost until the end of its next turn. When three braziers burn, the DC drops to 10; when all four burn, it is over.

**The braziers**, the garden's puzzle:
- The four braziers (`brasero du nord-ouest`, `brasero du nord-est`, `brasero du sud-ouest`, `brasero du sud-est`) are out, full of old frozen wood. They are lit with a flame: a torch, a fire spell, Tiloup's tinderbox (Sleight of Hand or Survival, DC 12, in this cold), or Escarbille's hand if she is free and has enough light left (fewer than three marks). An action next to the brazier. `[CARTE] {"objets": [{"nom": "brasero du nord-ouest", "etat": "allumé"}]}` for the one being lit.
- Which brazier first? Lichen's notebook says so ("the four corners"), Escarbille feels it ("Fire! She hates fire!"), and a character who studies the frost (Arcana or Nature, DC 13) sees it is thinner around the braziers, as if they remembered being warm.
- **Each brazier lit** breaks the stillness in its quarter of the garden: the frost melts, the stone animals in that quarter turn back into animals (panicked, they flee over the wall, which makes a fine mess: a deer knocking an enemy over, owls blinding the hag for a round), and the petrified trees of the quarter wake: one **awakened tree** (stat block "Awakened Tree") per quarter, which fights Lichen and her mounds. Run them in blocks, without rolling all their dice.
- If Escarbille is in the garden, **each brazier lit gives her back a little light**: her hair turns from grey back to red, lock by lock. At the fourth, she wakes (if she was asleep) and lights a flame on her fingertip, laughing.
- Lichen knows it: she focuses on whoever heads for the braziers, and Sinople breathes on them.

**The garden's traps** (Lichen likes visitors who never leave):
- at the gate, the `socle aux épines`: **poisoned darts**, petrified thorns shot from the pillars. The clue: holes in both gate pillars, and thorns stuck in the flagstones opposite (Perception, DC 15). Plugging them with earth, cloth or wax silences them.
- in the path, the `dalle sans givre`: a **hidden pit**. The clue: it is the only flagstone on the whole path without frost, because it moves (Investigation, DC 15; or Tiloup pointing at it).
- at the greenhouse door, the `verrière de la serre`: a **collapsing roof**. The black glass roof falls on whoever crosses the greenhouse door, held by a wire. The clue: a wire of frozen ivy stretched low across the threshold, and shards of black glass already fallen all around (Perception, DC 11). Cut the wire, or step over it once it is seen.
- on `coffre de Sinople`, the `épine du coffre de Sinople`: a **poisoned needle**. The clue: a shiny thorn in the lock (Perception, DC 15). The chest's key hangs from one of Sinople's horns; the twisted bronze key found in Lichen's purse in chapter 8, if the party has it, opens it too (without setting off the needle).

**The fight.** Dame Lichen waits in front of the greenhouse; Sinople lies curled around the dry basin, admiring himself in its black glass bottom. With them, two **shambling mounds** (stat block "Shambling Mound") that Lichen "stilled" years ago and releases with a snap of her fingers.
- Enemies: **Sinople** (stat block "Young Green Dragon"), **Dame Lichen** (stat block "Green Hag"), two **shambling mounds**. Total 8,200 XP: a Moderate fight for four level 10 characters; a Hard one while the garden is still.
- **Lichen talks before she strikes**, in her voice of dead leaves: she offers a bargain. The key for Escarbille's life (if she took her); or Escarbille's life for the key (if she came with the party). She keeps her word, like all the fey, but she chooses her words: "I will let her leave" means "leave here," not "leave here alive and stay alive until tomorrow." Insight, DC 16, to sense the trap in the sentence.
- **Sinople is vain.** A well-turned compliment (Persuasion, DC 18; Advantage if it is sincere and precise: his eyelashes, his crest, the colour of his scales in the moonlight) makes him waste his turn admiring himself in the basin and asking "Really?" A well-placed taunt (Intimidation or Performance, DC 16) stings him: he charges the mocker without thinking. Humiliated or Bloodied, he whimpers "Mummy, they've scratched me!" and flies off toward the craters. He does not return this tier.
- **The dragon slayer**, if the party has it: Sinople recognises it at the first blow and is frightened. Play it.
- **Lichen cornered** (Bloodied, or Sinople gone, or three braziers lit) offers another bargain: her life for a secret. She knows that "the fire giants' king wears the Ashen Crown, the Smith's crown, and it holds fire without burning. Your little flame needs it. Without it, she goes out before winter." It is true. If the party accepts, she leaves by turning into a heap of dead leaves the wind carries off; if the party refuses, she fights to the end, and the secret is in the Black Wood notebook (if it was found) or in Escarbille's mouth, who heard it in her sleep.
- **Freeing Escarbille**: go into the greenhouse (mind the glass roof), cut the throne's ivy (an action, Strength DC 12, or a slashing weapon). Free, she does not fight, but she lights the braziers if she still has a flame.

**Sinople's chest**, a pile of flower pots with dead flowers, east of the basin: his "treasure that grows." Inside, under the soil of the pots, the dragon's real hoard:
- twelve hundred gold pieces from ten lands, among them Clavière coins struck with a key;
- six gems (garnets and two emeralds), a hundred gold pieces each;
- a **rope of entanglement** (stat block "Rope of Entanglement"), a living vine Sinople stole from the fey, which winds itself around whoever it is shown;
- a **periapt of wound closure** (stat block "Periapt of Wound Closure"), a golden acorn on a cord;
- and, in the smallest pot, a single living flower, red as an ember: Sinople kept it because it "grows by itself." Escarbille takes it and puts it in her hair.

When the fight is over, the garden warms all at once. The stone trees shed their stone like a coat, their leaves fall red again, and they walk, slowly, down toward the forest at the foot of the slope, to rejoin it.

## Scene 4 — The Foot of the Ashen Heights (20 minutes)

No battle map: narration (or place `clairiere_des_cloches` to put down tokens for the feast), ambiance `foret_jour`, music `foret_theme`, then `feerie`, then `braise_theme`.

In the morning the forest reaches the foot of the Ashen Heights and stops. For good: it cannot climb onto the ash and glass. The Old Walker sets his roots into the black ash, raises his head toward the craters' smoke, and takes a long minute to say: "We... have... arrived." All around, at once, the trees take root with a huge, soft sound, like a thousand people sitting down.

- **The farewell feast**: the fey dance (this time the Queen allows dancing without losing a night to it), the Walkers bring out their stores, Pampre makes up verses about every character (prepare one per character, very bad and very kind). Queen Amber kisses Escarbille on the forehead: "Come back when you shine. I will keep you a seat at my right hand, and blackberries. Paid in advance."
- **Tiloup**, if he followed the party, wants to go with it into the Ashen Heights. Granny Heather lays her hand on a trunk for a long time, then says yes: "The forest has arrived. He is just starting." It is up to the players to accept or not; he would be a companion (token « enfant », no combat stat block, to be kept away from blows).
- **Escarbille**: she has half her light, or a little more if all four braziers burned while she was in the garden. She holds the Sap Key. She tells the party, seriously, for once: "I think I gave too much. The crown, up there, it holds fire. I need it. For me, and for the old man. Are you coming?" She offers to keep the Sap Key herself, or to entrust it to the party ("You won't lose it"). The Door of Seven will keep it once it turns; until then, it is the players' choice.
- **Counsellor Velours.** At the edge of the trees, where the ash begins, a rider waits on a grey horse, away from the feast. He dismounts, bows, compliments each of them (before every piece of bad news, always), and introduces himself: envoy of the Chancery of Keys, "with the congratulations of Madam Chancellor." He pays half of the commission promised in chapter 4 (five hundred gold pieces, in a purse embroidered with a small silver key) and "suggests," very politely, escorting everyone to **Fondebrune**, the forge town clinging to the slopes, where people know things about the Ashen Crown.
  - Insight, DC 15: he knows too much. He knows about Escarbille, about her light, and about the crown, though nobody told him.
  - Perception, DC 14: on his finger, a ring of small silver keys, the same as Ottilie's.
  - If Brunehaut is an ally, Velours says offhandedly that she "went back to Clavière and is being looked after": a threat, or a worry, to leave ripening for tier 4.
  - He does not fight, does not lie to anyone's face, and does not insist. Refusing his escort is possible: he smiles, mounts, and says: "We shall meet again in Fondebrune. One always does."

## End of the Chapter and of the Second Tier (10 minutes)

Music `braise_theme`.

At sunset, from the first slope, the party can look one last time at the still forest, red and gold, laid at the foot of the volcanoes like a cloak. Above, the road climbs toward the Ashen Heights, the black ash, the glittering glass, and far up there, the glow of forges: Fondebrune. Escarbille, the red flower in her hair, walks ahead whistling, a little slower than before.

What the party should have understood: the Sap Key is won, and the fifth lock of the Door of Seven awaits it; Escarbille is going out, and only the **Ashen Crown**, the Smith's crown worn by the fire giants' king, can give her back her light; the Chancery follows the party step by step, and Counsellor Velours knows far too much.

Rewards: Sinople's hoard; Velours's purse; what the Walkers give at parting (food for two weeks and a Walkers' blanket for each, which stays warm at night). Grant the party level 11 (`niveau`) at the end of this chapter: tier 3, "The Ashen Crown," starts at level 11.

## Difficulty scaling

- **Three characters or fewer**: a single shambling mound; Lichen's stillness works only every other round; two braziers are enough to drop the DC to 10.
- **Four characters of level 10**: as written.
- **Five characters, or level 11**: a third shambling mound, and two of Lichen's awakened trees guard the southern braziers until they are lit (they then change sides).
- If the fight goes badly through bad luck: a brazier lights by itself when Escarbille screams with anger in the greenhouse (she leaves a mark of light in it); or the petrified trees of a quarter wake before its brazier is lit, because Tiloup lit it in secret with his tinderbox.

## Timing

If an hour into play the party has not reached the garden, shorten the pursuit: the Old Walker stretches his root at first light. If the garden fight drags, have Sinople flee earlier (a fire mote on his nose, a scratched scale, and it's over) and let Lichen offer her bargain. If the session has to end before scene 4, stop on the garden warming and the trees walking back down to the forest; the feast and Velours open the next session.
