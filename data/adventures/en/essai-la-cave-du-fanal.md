# Test: The Beacon's Cellar

Original mini-adventure to test the table, fifteen to twenty minutes, for 1 to 4 characters of level 2. It serves to try the table: a discussion scene, a skill check, a short combat on the map, loot recorded on the sheets, and a level-up at the end. Keep it fast: no long descriptions, one or two sentences per line, and move on.

It takes place in Mistsalt, a fishing village, but does not depend on any other story: mention neither the lighthouse, shipwreckers, nor keeper.

## The essentials for the GM

Under the Beacon tavern, an old cellar opens onto a smuggler's tunnel that descends to a sea cave. Twenty years ago, smuggler **Morvan the One-Eyed** and his crew wrecked their boat there with his last chest. The great tide of tonight reopened the tunnel, and Morvan's drowned men are climbing up, scratching under the cellar trap. They want one thing: that no one touches the chest.

## Non-player characters

- **Maëlle**, the young mayor. Direct, speaks fast. Tic: a "Listen." when she grows impatient, rarely. She pays twenty gold pieces per person to keep the cellar safe before the tavern opens.
- **Corentin**, fourteen years old, tavern apprentice. Nervous, talks too much. He's the one who heard the scratching. He holds the lantern and does not enter the cave.

## Places (identifiers for `lieu`)

`village`, `taverne`, `grotte`

## Scene 1 — The Quay (3 minutes)

Place `village`, ambiance `village_nuit`, music `mystere`.

Opening in three or four lines at most: late afternoon, fog, Maëlle waits on the quay with Corentin (place their two tokens). Corentin tells: something scratches under the cellar trap since tonight's tide, and the smell of mud rises between the planks. Maëlle makes her offer and asks the characters what they do.

As soon as they accept, go to the tavern. If they ask questions: Corentin knows people talk about an old smuggler's tunnel sealed "in his grandfather's time."

## Scene 2 — The Tavern Cellar (4 minutes)

Place `taverne`, ambiance `taverne`, music `tension`.

The room is empty, the trap door is at the foot of the long table, where people are served. Show it right away: `[CARTE] {"objets": [{"nom": "trappe de la cave", "cache": false}]}`. You hear scratching (`coup`).

- Listen to or examine the trap door: asks for a Perception or Investigation check, DC 12, from one character. Success: they count at least three distinct scratchings and find, slipped under a board, a stained register page: "Morvan, final voyage, one chest, the One-Eyed's share." Failure: they understand nothing, and the trap door flies open the moment it's opened.
- Open the trap door (`porte_grince`, and `[CARTE] {"objets": [{"nom": "trappe de la cave", "etat": "ouverte"}]}`): a steep staircase, water up to the ankles, the far wall collapsed onto a tunnel descending. Corentin holds out his lantern and stays at the top.

Go to the cave as soon as they descend.

## Scene 3 — The Cave (8 minutes, combat)

Place `grotte`, ambiance `grotte_marine`, music `combat`.

The tunnel opens at the top of a staircase carved into the rock. On the pebble beach, a chest bound in iron half buried near the boat: show it, `[CARTE] {"objets": [{"nom": "coffre de Morvan", "cache": false}]}`. As soon as a character moves toward it, the drowned emerge from the water (`eclaboussure`, `cri_monstre`).

- Enemies: **zombies** in sailor's clothing (token type « zombie », stat block "Zombie"). One per character, two at minimum. With them, **Morvan the One-Eyed**, a **ghoul** with a leather eye patch (token type « goule », stat block "Ghoul"): he arrives on the second round from the water's edge.
- Place the tokens with their `fiche` to get their numbers, ask for initiative, and play the entire combat on the map: movements, attacks, hit points, round by round.
- Morvan speaks while fighting, raspy voice, three-word sentences: "Not the chest." "The One-Eyed's share."
- If the combat turns bad: the tide carries away a zombie, or Morvan focuses on the chest rather than on a wounded character.
- If a character proposes leaving the chest or returning Morvan's share (Persuasion, DC 13): the drowned stop, and Morvan sinks into the water with just one coin.

## The Chest and the End (3 minutes)

Music `victoire`.

The chest opens easily (`porte_grince`, and `[CARTE] {"objets": [{"nom": "coffre de Morvan", "etat": "ouvert"}]}`). Inside, to be shared among the characters and recorded on their sheets with `butin`:

- **Two healing potions** (stat block "Potion of Healing"), one for each of the first two characters who search.
- **A waxed canvas bag strangely light**, unidentified: it is a Bag of Holding (stat block "Bag of Holding"). Record it first under the name "Waxed Canvas Bag" with only what can be seen. If a character examines it, plunges their arm in, or casts Detect Magic or Identify, reveal it and rename it on the sheet.
- **Forty gold pieces** in old coins, to be shared: update the purses with `argent`.

Back at the top, Maëlle pays the twenty gold pieces promised to each (`argent`). Then announces that the test is over and grants level 3 to the group with `"niveau": 3` in `[ETAT]`: each player will see their level-up offered on their screen. End with a farewell line from Maëlle.

## Scaling

- One character only: one less zombie (one zombie and Morvan), and Morvan has half his hit points.
- Three characters or more: as written.
- Level 1 characters: no Morvan, only the zombies.

## Timing

If at ten minutes the group is not in the cave, the trap door gives way on its own and a first drowned man rises into the cellar: combat begins in the tavern, the rest of the drowned wait below.
