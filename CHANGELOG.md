# What's new

Newest first. Each entry is also a release on GitHub (Releases, on the right of the repository page).

## 0.16.0 — 17 December 2026

### People where the game master says they are
- When the party enters an inn, its **innkeeper stands behind the counter** already (the six inns that name theirs).
- Anyone the game master gives a line to **gets a token on the map at once**, next to the player who acted, with a figurine guessed
  from the name (a goblin, a village woman…); the game master is also told to place the people he describes when a scene opens.
  Before, an inn described as full stayed empty on the map until someone spoke.

### Figurines that match the painting
The battle maps come in two styles: painted straight from above, or at an angle. Each map now says which, and the figurines follow:
**seen from higher up (60°) on the maps painted from above**, as before (42°) on the others, changing by themselves when the party
walks from one map to the next. A new map must say its style (a test checks it).

### The microphone is let go
The page kept the microphone once it had used it, so no other program on the computer could take it (« in use by Google Chrome »).
It is now released as soon as a sentence is recorded, and when the app goes to the background.

## 0.15.0 — 17 December 2026

### A home page that starts from what you want to do
We were lost ourselves on the old start screen: everything started from a table, and the key actions hid inside a running game.
The new home page, the same for the game master and the players, on a phone or a computer:
- **A game going on** is on top: « Join with Brannoc » in one tap.
- **Continue** picks up the last session.
- **My characters**, each with its table, its place in the world and its day, and the button that fits: « Join », « Play alone »
  (your own table opens with the character, where it stands, in two taps), « Bring to… » another of your tables.
- **My tables** after them, and « My settings » for this device.

Inside a table, starting a game is now « Ready to play? » in three short steps (who plays, what, sound), already filled in: the
open world's journey when the characters stand in it, the last game otherwise. Your own character is ticked for you; another
player's character can only be taken by the table's master. Sound is never cut for you: a line says when it is also playing on
someone else's screen.

In a game, tap your portrait for « My character »: your sheet, the world map, « Go my own way », « Who is where in this world »,
« Leave the game ». Settings are split into « This screen » (for everyone) and « The table » (its master only).

Measured by the tests: playing your character alone went from 12 clicks over 6 screens to 2; starting the family evening from 6
to 2; joining from a phone from 4 to 1; leaving the group and going on alone from 8 to 3.

### Install it as an app
The table installs on a phone or a computer (Chrome, Edge: « Install app »; Safari on iPhone: Share → « Add to Home Screen »): a
d20 icon, full screen, straight to the home page. Nothing is cached, so you always get the latest version; with no network a small
page says so, with a retry button.

### Also
- The README says how to play at home on the wifi, or online on your own server, whenever you like, each with your own
  characters and one shared open world.

## 0.14.0 — 16 December 2026

### The code keeps the book outside fights too
Three more boxes in Settings → « Code referee », ticked by default:
- **Rests**: short and long rests applied by the code (Hit Dice spent and healed, the features that come back, spell slots,
  Exhaustion). A long rest gives back all Hit Dice, as in the 2024 rules.
- **Checks with a DC**: the DC stays on the server, the code tells the game master success or failure; he may still overrule.
- **Coins and things**: purchases, loot and gifts written as intents and applied to the sheet; a purchase the character cannot
  pay is refused; a potion drunk leaves the bag and its healing is applied.

The game master's instructions are lighter now that the code holds these rules.

### Fights that fit the table
- A fight opened without a player's initiative **waits for it**: his die is on his screen, nobody acts before he rolls.
- On a hit the code judged, the **weapon's damage dice come onto the map** by themselves.
- **A character playing alone** gets fight budgets one notch lower; more than two enemies against him is flagged as too
  dangerous before the fight starts, and the game master keeps a way out (flight, surrender) if he falls low.

### On the road
- While the party travels, the board shows **the road of that country** (coast, mountain pass, forest, countryside, ash), the
  **bivouac by night** and the road again at dawn, instead of the town it left.
- Road music by day and by night at the camp, played by the table on its own.
- The painted doors, stairs and trapdoors of the older maps lead where the stories say (the lighthouse trapdoor down to the cave,
  its ladder up to the lantern room, the monastery cellar to its crypt, the clockmaker's stair to the great clock…); the others
  are marked to be played in words.

### Pathfinder: eight classes, levels 1 to 20
- **Bard, druid, ranger and witch** join fighter, cleric, rogue and wizard; level-up from 1 to 20 for all eight, with their
  choices (muses, orders, hunter's edges, patrons and familiar).
- 731 feats and 439 spells across the four traditions, with focus spells (compositions, hexes, order and warden spells).
- The code applies the three actions, the multiple attack penalty, degrees of success against the creature's AC, conditions with
  a value, Hero Points, slots and Focus Points, Hunt Prey and its edges, Courageous Anthem.
- **The rules text is the books' own words**, under the ORC License (proper nouns of the setting left out, as the license reserves
  them), with a faithful French translation.

### The free rules, word for word
The descriptions taken from the System Reference Document 5.2.1 (spells, class features, magic items, traps…) are now its exact
text, under CC-BY-4.0, with a French translation that follows it sentence for sentence. Several numbers were corrected against it
(magic item tables, a few stat blocks).

### Also
- The README shows the open world's map, the three campaigns and a battle map.

## 0.13.0 — 16 December 2026

### The code referees the fights, the game master tells them

Until now the game master (the language model) kept the fight in its head: hit points, conditions, whose turn it is, whether an
attack hits. It mostly got it right, but not always, and a wrong number told aloud is hard to take back. Now **the table's code holds
the fight** and the game master tells it. Each part is a box in Settings → « Code referee », ticked by default; unticked, the
game master does it as before.
- **The state of the fight**: hit points, temporary hit points, conditions, spell slots, concentration, the order and whose turn it
  is are written by the code only. The game master says what happens (« 8 damage to Brannoc », « + Prone ») and the code applies it,
  or refuses with a note. At 0 hit points: unconscious and prone, death saves, massive damage, all by the rules.
- **Hits**: an attack roll is compared with the target's Armor Class by the code (natural 20 and 1, critical hits on a paralysed or
  unconscious target in reach), and the damage dice open by themselves on a hit, with resistances and immunities. The game master may
  still overrule it, and that is written in the game's journal.
- **The monsters' dice**: the code rolls the creatures' attacks from their stat blocks and shows the dice on the screens. The game
  master may quietly soften a blow that would be too cruel; the journal keeps the real roll.
- **An unclear sentence in a fight** (« I shoot at the other one ») becomes **two buttons** on that player's screen; the game master
  hears only the one tapped, and never guesses.
- **Initiative is rolled once per character and per fight**, and a player chooses their own action on their turn: the game master
  can no longer roll for them.

### Dice that come when they should
- A roll opens on a screen only when the table expects it: no stray dice between turns, no second set for one shot.
- **Damage dice open only on a hit.**
- The game master can **lock a player's dice** on their screen (and unlock them).
- « I stand up » takes Prone off. Savage Attacker works again in the next fight. During the cinematic zoom the dice stay on screen.
- **Fighting styles** (Archery +2 and the others) are chosen at level-up and counted by the screen.

### Every building has its inside
- **37 new interiors**: every inn, shop, temple and hall the adventures and the open world send you into now has its own battle map,
  with its doors linked both ways (walk through the inn's door, the board changes; walk back out, you are on the square again).
  Inns have rooms upstairs: a table of six can sleep there.
- A place with no map no longer blanks the board: it stays on the last one, and the game master plays it in words.

### Open world
- **Set out by touching a town on the world map** (« Set out for… »): the quickest way by known roads, and the world map shows the
  journey day by day.
- **Split up and join again**: each character has its own place and day in the world. « Go my own way » opens your own table in
  one tap; « Bring » (under « In this world ») brings you back to your friends, adding the road days if you were far away. One sheet per character, the
  same on every table.
- **La Couronne d'Aubry** gets exotic creatures in all eight chapters: griffon riders, harpies, giant spiders, gargoyles and a
  wyvern, all from the SRD and with their figurines.
- Music: a mood's pieces now play in turn, and the inn's music stops when the party sets out.

### Cheaper to run
- The maps are no longer all sent to the model at once: only the index, and the sheet of the place where the party stands. The
  model's instructions went from about 346,000 to about 100,000 tokens.
- 99 % of each call is read from the prompt cache, and a long game is summarised in the background.
- A game master's call costs about $0.016 instead of $0.04: **about $1.5 to $2.5 per hour of play with Sonnet** (see the README).

### Also
- The README's adventure list is now a short table; full descriptions are in **ADVENTURES.md**.

## 0.12.0 — 14 December 2026

### The open world, and how it plays

**What it is.** Next to the one-shots and the campaigns, the adventure list now opens on « The Lands: Between Adventures »: no
plot laid out, the world itself. The group starts in a town (Brumesel if nothing else is known), reads the contract board, listens to
the rumours, and goes where it wants. A **contract** is a short evening, an hour to an hour and a half: a quarter of an hour in town,
ten minutes of road, forty minutes on the spot, ten for the reward. Journeys are played on the world map, a day at a time (the token
moves along the road); a long road may bring a road encounter, on a battle map of that country. Contracts are doors, not corridors:
a rumour may lead to a one-shot or a campaign chapter, and the group chooses whether to go.

**A character's life between tables.** The open world is meant for playing apart from your main campaign, on your own or with whoever is
around, and coming back stronger:
1. **Make the character** in your workshop, without joining a table (accounts on).
2. **Play the open world on your own table**: take contracts that fit your level. There is no experience to count: the game master
   grants a level after a real milestone (a lair cleared, a contract that mattered), at most once a session, and each player picks
   their own hit points, features and spells on screen.
3. **Everything you did stays on the sheet**: the adventures played and each contract done, with where, at which table and when.
4. **Bring the character to the campaign table** (« Bring one of my characters », or from the lobby). It is the same sheet on both tables,
   and it **keeps its level**. When it stands more than two levels above the table's best, the screen says by how much. The game
   master sizes fights with each character at its own level, and reads on the sheet what the character lived elsewhere.
5. **The world remembers for everyone**: a village your group freed on its own table is free at the campaign table too. The game master
   there knows it from the world's chronicle, and the locals talk about who did it.

**One world or several.** Every table of a server plays in the same Les Terres by default, so what one group makes true is true for
all. A table can be made for **another instance of the world** instead (a new world starts fresh: nothing in its chronicle, the old
powers asleep), and its master can move it in Settings → Game master → World, where the world's latest facts are listed too. A group's
own journey (where it stands on the map, which maps of the land it owns) always stays with its campaign.

### The open world, in detail
- **Les Terres, a world to roam between adventures**: one world map painted in one hand (a great bay in the north-west, the misty
  lighthouse coast, snowy passes, a dry east and the fire lands, and a classic kingdom in the north), 30 places and 37 roads, travel by
  days on the map, maps of the land found or bought in play. 67 **contracts** on the boards of 11 towns and villages, for levels 1 to
  15, each on a battle map, with road encounters for each country; two old powers stir beneath it all, and the game master lets
  their signs show as the party acts.
- **One world shared by every table** of a server: what a group makes true (a village freed, a contract done and by whom) goes in the
  world's chronicle, which every game master of that world reads; each group keeps its own place on the map. A new table can start in
  **another instance of the world**, fresh; its master can switch in Settings → Game master → World, and sees the latest facts there.
- **Characters that travel**: a contract done is written on the sheet of each one who played it; a character brought to a table keeps
  its level, and the screen says when it is more than two levels above the others.

### Le Val-Royal, a classic kingdom
- A royal castle town on its river, a great hunting forest, keeps, an abbey above the kings' crypt, dwarven mines and a baron's castle.
- **Four one-shots in a ladder**, levels 1-2, 3-4, 5-6 and 7-8: a stolen seal at the castle, the hunt of the White Stag, the watchers of a
  ruined keep, the siege of a bridge fort.
- **« The Crown of Aubry »**, a campaign in eight chapters for levels 3 to 10: court intrigue, a forest that closes its paths, an abbey's
  archives, the crypt of the kings, and a crown that must be given, never taken.

### The table
- **36 new battle maps** in the realistic aerial style: the Val-Royal's places, six road maps (cliff, snowy pass, forest, countryside
  with its mill, the ash road, a night camp) and sixteen for contracts that had borrowed a look-alike.
- **37 monsters stand as painted 3D figurines** (hags, giants, trolls, owlbears, werewolves, golems, dragons, griffons, a unicorn...),
  each with its own token picture.
- Speech to text (ElevenLabs Scribe) no longer loses a sentence when a name it listens for is too long.

## 0.11.0 — 13 December 2026

### Characters
- **Guided character creation for the fifth edition**, in the order of a modern role-playing game: species (and its lineage),
  class, background, abilities, skills, the class's level-1 choices, equipment, spells, name. Everything is worked out and kept
  within a level-1 sheet: the 27-point buy (8 to 15) or the standard array, the background's +2/+1 or +1/+1/+1 on its three
  abilities, 17 at most; the background's skills plus exactly the class's number from its list; cantrips and prepared spells as
  the class gives. « Choose for me » for one step, « The rest for me » for all of it. Free tables get the SRD 5.2.1's 12 classes,
  9 species and 4 backgrounds.
- **Your own background**, by the SRD's rules for creating one: a name, three abilities (then +2/+1 or +1/+1/+1), an origin feat,
  two skills, a tool and 50 gp. « Propose » fills it from one sentence describing it; everything stays editable.
- **A workshop** (with accounts): a player makes and edits characters without joining a table.

### Starting a game together (with accounts)
- **« Ready? » before the narrator speaks**: starting or resuming a campaign asks every player first; each picks a character and
  taps « I'm ready », and the game opens for all at once. One screen per account; « Start without waiting » for the late ones.
- A game no longer starts with every character on the table when nobody has taken a seat.

### The game master
- **The model is a setting**: Sonnet or Opus (Settings → Game master), each with its own prompt, ready for other providers.
  Opus stays the default; `DND_MODEL=sonnet` makes Sonnet the server's default: half Opus's price, and ahead of it in our blind
  review of the same 40-turn game.
- **What it costs, in Settings**: tonight, this month and in total, from the API's own counts.
- Shorter replies (40-60 words out of a new scene); a creature's dice are never read out as numbers; a failed check reveals nothing.

### The map and the voices
- **A cinematic camera** on the shared screen (on by default, a box in Settings turns it off): in a fight the map moves in on the
  creature whose turn it is and the nearest one it faces, eases back when the fight ends, and shakes on a natural 20 or a natural 1.
  Never on a phone, never while a player aims or has a hand on the map.
- **Voices on ElevenLabs v4 Turbo everywhere**, the acted lines included.

### Running a table
- The screens' code and styles are checked again at every load: a phone no longer mixes yesterday's styles with today's script.
- `tools/cloud_push.sh` refuses to update a server while a game or a « Ready? » is going on (`FORCE=1` to pass).

## 0.10.0 — 11 December 2026

### Pathfinder Second Edition (beta, opt-in)
- **The Remaster rules next to the fifth edition**, under the ORC License (see the ORC Notice in `NOTICE.md`): the three actions of
  a turn and the reaction on every sheet, the multiple attack penalty, four degrees of success, conditions with values, Hero Points,
  dying and recovery checks kept by the table, the creatures of *Monster Core* for the game master, and the map's traps played
  with Pathfinder's saves, DCs and degrees of success.
- **Five adventures in Pathfinder**, from our own: *The Lighthouse of Mistsalt* and *Master Cadran's Clock* (levels 1-2), *The Hollow
  Moon Market* (levels 3-5), and the start of the campaign *The Ember Beneath*, chapters 1 and 2 (levels 1-3). Same stories and
  maps, *Monster Core* creatures and fights sized with the *GM Core* budgets.
- **Guided character creation** (ancestry, heritage, class and its choices, background, boosts, skills, feats, equipment, spells)
  and **level-ups from 2 to 5**, from the *Player Core* options: 7 ancestries, 40 backgrounds, 4 classes, 255 feats, 153 spells.
  **A guide** at each step says what matters, marks the advised choice for what is already chosen, and can choose for you, one
  step or all the rest.
- The spells' effects on the map know Pathfinder's spells and damage (vitality, void, sonic, mental...).
- **In English and in French**: every rules text (spells, feats, actions, conditions, creatures...) in our own words in both, the
  official English terms, feet on an English table.
- A table plays the rules it was made with. Pathfinder is offered when the server starts with `DND_PF2=1`: it is a beta, played
  so far on our trial table, not yet a full campaign.

## 0.9.1 — 5 December 2026

- **A fresh install hears its players**: the first words spoken to a table that had never written its `runtime/` folder were lost
  (the recording had nowhere to go). Found by the repository's own tests on 0.9.0.

## 0.9.0 — 5 December 2026

### Characters
- **Picked from lists, never typed**: class, subclass, species and background in the character editor are lists, and the subclasses
  are explained as cards (what each one gives, level by level).
- **Who has played what**: a sheet keeps the adventures its character has played, and the adventure picker says so.
- **The dead stay dead** from one session to the next.

### Voices
- **One narrator, one voice**: the expressive model is used only for a line that acts something out; every other line keeps the
  steady model and is sent with the speaker's previous line, so the tone carries on instead of changing every sentence. A line said
  again in another place is its own recording, not the same file played ten times.
- The steady voice moves to ElevenLabs v4 Turbo (as fast as Flash 2.5 here); a change of model never mixes old recordings with new.

### A table away from the house (all optional; the defaults stay local and free)
- **On a rented server**: `deploy/` installs the table on a fresh Ubuntu 24.04 (x86 or ARM) behind Caddy with a real certificate,
  as a service that restarts by itself; `tools/cloud_push.sh` sends your table there over SSH. Tested on a blank machine.
- **Listening without a graphics card** (`DND_STT=scribe`): the players' speech goes to ElevenLabs Scribe, told the names of the game
  (the characters, the creatures on the map, the adventure), so the invented names come out right. On our test sentences: 7 % wrong
  words against 15 % for local Whisper, and nearly every name. With a graphics card, Whisper stays loaded as the spare.
- **The room's lamps through a relay** (`DND_LIGHTS=relay`): a server cannot reach WiZ bulbs on your home network, so
  `tools/lights_relay.py` runs at home, connects out to the server (nothing to open on the box), and obeys only for its own bulbs.
  No relay: no lamp, and the game goes on.

### Accounts (`DND_ACCOUNTS=on`)
- **The rules first** on the lobby, then the tables and your characters of those rules; a table plays the rules it was made with.
- **A character belongs to its player**, not to a table: brought to another of your tables (« Bring one of my characters », or from the
  lobby in one click), it is the same sheet on both, and what it lives on one is on the other. A warning first when it is in a
  campaign going on. The table's master says whose a character is, or keeps it for a Google address until that person signs in.

### Maybe next
- **Pathfinder Second Edition** (the Remaster rules, under the ORC license) next to D&D, with its own character creation and
  levels: it is being tried at our own table. No date promised.

## 0.8.0 — 4 December 2026

### Adventures
- ***The Ember Beneath*, chapters 11 to 16** (levels 11 to 17): the climb into the Ashen Heights and the forge town on its lava flow,
  the glass desert where reflections tell the truth, the city of the azers under their volcano, the crater where a god's skeleton
  lies, the fire giants' court in its ribcage, and the lava lake under the god's stone heart. A region map to travel by stages, and
  nine new battle maps painted from above with their traps (a rolling iron sphere, a fire-breathing statue), levers and locked doors.
- **Houses you can walk into**: the three stone houses of the bay in *The Three Waves* open onto a map of their inside; a door on the
  map offers Enter and Leave.

### The rules, held by the table
- **Advantage and Disadvantage from the rules** are worked out for each attack (the attacker's and the target's conditions, a prone
  target near or far, an enemy next to an archer, long range; both cancel out), shown over the map and thrown with the dice.
- An attack out of reach or out of sight does not leave; hit points stay between 0 and the maximum.
- **Rests**: when the game master grants one, the table does it (hit points, spell slots, death saves, a level of Exhaustion, a
  warlock's pact slots).
- **A roll thrown twice counts once**: a second throw for a request already answered (the first one still on its way while the
  game master speaks), or an initiative when the fight already has it, is refused with a message; the game master never hears it.
- A spell that lasts but whose area only picks its targets (Dragon's Breath, Fear, Sleep, Hypnotic Pattern…) no longer leaves its
  area on the map.

### The game master
- **Talks less**: one to five lines a reply, a search told in one sentence (what is found goes into the bag), the end of a fight in
  two; the table counts each reply and tells the game master when one ran long.

### The map and the screen
- **Painted things that change**: a table knocked over, a barrel broken, a statue toppled no longer shows its painting under its
  new state.
- **Laptop screens**: the history beside the map ends where the map ends, and the bar under the map runs the whole width, so the text
  field has its room; nothing overlaps from 1280×720 to 1920×1080.

## 0.7.0 — 3 December 2026

### Fights
- **Enemies strike when you leave their reach**: walking out of a creature's reach on your turn, the table rolls its opportunity
  attack from its stat block (its best melee attack, a 10 ft reach too, Advantage and Disadvantage from conditions), takes the damage
  off and tells the game master. Dropped to 0 Hit Points, the character stops where it was struck. Once a round per creature, none
  after Disengage, none from a creature that cannot act.
- **Sneaking past creatures**, outside a fight: say you go quietly ("je me faufile", "discrètement", "I sneak"), and a walk within sight
  of creatures asks your Stealth; the table weighs it against each one's passive Perception and tells the game master who saw you.
- **A tap on an enemy** in a fight aims at it and offers your attacks, Shove and its card, right there on the map.
- On a phone, an attack chosen on the sheet closes the drawer, so the Attack button over the map is in sight; zoomed in, the dice stay
  on the part of the map you see. The same roll asked twice is answered by one throw.

### The map
- **Props in 3D**: the 99 props of the maps redrawn from 3D models at the figurines' angle, each with its four facings; the nearer one
  drawn in front. `?objets=2d` in the address brings back the old pictures.
- **Touching a thing walks there first**: the character goes next to it by the shortest way on foot, then the gesture goes to the game
  master; no way on foot, or not enough movement left in a fight: nothing moves and the screen says why.
- **Things painted on the maps are usable**: wells, bells, boats, a cart, workbenches, an altar, standing stones, stalls, basins,
  tombs, winches and more (37 on 22 maps), each with its gestures (ring the bell, draw water, push the boat into the water).
- **Lights one can put out**: the tavern's lanterns painted on the walls and its fireplace; a painted light put out is darkened, and a
  room lit by its own lamps grows dim as they go out, never black.
- The abbey cloister's painted doors are its real doors now.
- **Preview, off by default — a grid that follows the painted floor**: on maps painted at an angle, the squares lie on the floor instead
  of flat on the picture (the tokens, props, taps, light and spell areas follow it). Six maps are set; `DND_FLOOR=1` turns it on, and
  a page (`/static/calage.html`, on a trial table) sets the grid of a map: its corners, pins on the floor, its squares.

## 0.6.0 — 3 December 2026

### On a phone
- **The table fits a phone**: tabs at the bottom (Map, Sheet, Dice, Log), the character sheet opens as a drawer over the map with the
  attacks and spells, the map zooms with two fingers or the buttons, and the 3D dice are drawn bigger on a small screen.
- **Choosing an adventure** on a phone or a computer: filters (one-shots, campaigns, levels), one card per campaign with its chapters,
  saved games folded away, and the Start button always in sight.

### Spells
- **Walls are laid on the ground**: Wall of Fire, Wall of Thorns, Blade Barrier, Wind Wall, Wall of Stone, Wall of Ice, Wall of Force
  and Prismatic Wall. A tap where the wall starts, a tap for which way it runs; one square thick, as long as the spell says (sizes
  from the SRD 5.2.1). A button next to it gives the spell's other form: a ring or a dome. Grease gets its 3 m square.
- **Areas that last stay on the map**, several at once, and go when the caster's concentration ends. An area around its caster (Spirit
  Guardians, the auras) follows the caster. Moonbeam (an action, 18 m), Flaming Sphere (a bonus action, 9 m) and the conjured animals
  or celestial (as the caster moves, 9 m) get a "Move" button; Cloudkill and Incendiary Cloud drift 3 m away from their caster at
  the start of the caster's turn.

### Voices
- **Expressive ElevenLabs voices** (Eleven v3): the game master's lines may whisper, laugh or sigh. On or off for the narrator and for
  the other characters in Settings → Voices.
- The narrator keeps one voice: with a small ElevenLabs plan, lines sent too many at once were refused and silently spoken by an Edge
  voice instead, sentence by sentence. Lines now wait their turn.
- Narration a little faster by default (115 %), faster still in a fight (125 %); both in Settings.

### Screens
- **A move takes the straight way**: among ways of the same length, the one nearest a straight line, on the screen and on the map.
- The end-of-turn button calls once the action is spent, so a turn is not forgotten.
- Ending the game is in Settings only; closing the tab during a game asks first.
- The projector view opened from a player's browser no longer takes that player's characters away from their own tab.
- A pass over every page on a phone, a laptop and a 4K screen: one scroll per page, themed scrollbars, the subtitle centred, wider
  panels on a big screen. The English sheet editor shows class, species and background in English.
- Attack effects with painted weapons (swords, axes, spears, arrows, bolts, javelins), and adventure covers in the realistic style.

## 0.5.0 — 2 December 2026

### Thanks
- To **u/Ambitious-Amoeba7380** on Reddit, who installed the table, played it and wrote down what felt off. Most of the voice and
  game master changes below come from those notes. Thank you!

### Voices
- **Settings → Voices**: choose free Edge voices or ElevenLabs (with your key), the game master's own voice, and which voices passing
  characters may get. Every voice has a sample, an on/off switch and a description you can rewrite in your own words ("tired harbour
  guard, dry and curt"): the game master casts each character from those descriptions. The adventure's characters are never listed,
  so nothing is spoiled.
- **Free voices cast properly**: without an ElevenLabs key the table speaks Edge, and those voices had no gender or age, so a passing
  character got a random one (an adult guard could speak as a little girl). They are now labelled, with more men's voices, and a
  child's voice is only given when the game master voices a child.
- "Hm" is no longer spelt out as the letters H, M, and the game master stops opening lines with it.

### Game master
- **Follows the table off script**: the adventure is a situation, not a path. An idea the adventure did not plan is played for real,
  no invisible walls, the threat keeps moving on its own, and the world brings the story back. The adventure's timing is a guide.

### Maps
- Every battle map in a realistic style: night aerial photographs of the same layouts, every wall, door and prop where it was.

### Demo
- A party of two, Wren the fighter and Ansel the wizard (Fire Bolt, Magic Missile), both rolling initiative and taking turns.
- **In French** too (`?lang=fr`), with French voices.
- Choose your spells on the sheet: it saves for the game.
- It says plainly that it is scripted: a "Scripted demo" tag on the banner, what the real table does that the demo cannot, and the
  game master named "The GM (scripted)".

### Screens
- The map keeps its height whatever the bar under it shows; a roll asked for sits in the bar.
- With figurines on, a click anywhere on a figure reaches it, the one in front where two overlap.
- The README trailer redone on the realistic quay.

## 0.4.0 — 1 December 2026

### Try it
- **A demo you play in your browser** (GitHub Pages, no install): ten minutes with a scripted game master and the real board
  rules running in the page, dice and sound effects included; an arrival card says what the demo does and what the real table adds.
- **A new two-minute trailer**: a player types what her wizard does, the game master answers aloud, a Fire Bolt, a natural twenty.

### Fights
- **Shove**: push a creature in a fight (its save, the push, falls and traps on the way, prone), done by the table.
- **Blows land when they land**: the hit points come off when a spell's missile, an arrow or a blade reaches its target, once,
  not before the effect and not twice.
- In a fight a click on a creature aims at it (a second click lets go); its card opens on the right click or a long press.
- The game master tells a death where the body lies (no "falls into the water" when its token stays on the quay).

### Maps
- The rooftops of Claviere repainted, and you can climb down to the streets (ladder, drainpipe, or a fall) and back up.
- A map can have several pictures, one picked per visit; Gaspard's hideout repainted.
- The map shows from the game master's first word; people on the first map get their large portrait as they arrive.
- Figurines hold their torches.

### Screens
- Metres or feet switch live, without leaving the game; the plain dice rattle is back; the browser tab names the adventure;
  object actions fully in English at an English table.

## 0.3.0 — 30 November 2026

### Security
- `POST /api/unlock` answered with the table master's code, and any code unlocked free editing of the sheets. Fixed: it checks the
  code and returns nothing. Update if you run a table others can reach.

### Adventures
- Two high-level one-shots: *The Fall of High Dawn* (levels 10-12) and *The Dream of Orogrand* (15-17), with their maps.

### Sound
- **Music and ambiences in Settings**: every category grouped by family, saying when the game master plays it and in which
  adventures; listen, switch pieces on or off, add your own files or YouTube links (Spotify and Deezer cannot be driven from a page).
- **Dice you can hear land**: each bounce of the 3D dice plays a recorded knock at the moment of the impact, its strength matching
  the blow, a different voice per die; a rolling sound follows the dice and stops with them.
- More than fifty new ambiences, music pieces and sound effects (Stable Audio Open and ACE-Step, commercial use allowed).

### At the table
- Each line of the conversation log shows who speaks, with their face.

### Tests
- `python tools/run_tests.py` runs every test (fast ones, then browser tests on scripted tables, muted); GitHub runs the fast ones on
  every push and pull request. Running them found and fixed several bugs (the unlock above, invitations naming no table, two texts).

## 0.2.0 — 30 November 2026

### New adventures
- **The Ember Beneath**, a new campaign for levels 1 to 20: its first ten chapters (levels 1 to 10) are playable. Tier 1, *The City
  of a Thousand Locks* (Clavière: a stolen key, a framed party, rooftops, clockwork traps, a heist and a trial); tier 2, *The
  Walking Forest* (a forest that moves every night, a poet troll, the fey Autumn Court, a root labyrinth, a burning heartwood).
  24 new battle maps and two region maps.
- **Five new one-shots**: *Master Cadran's Clock* (levels 1-2), *The Hollow Moon Market* (3-5), *The Four Bells of Clearpeak*
  (6-8), *The Fall of High Dawn* (10-12) and *The Dream of Orogrand* (15-17), each with its own maps.
- The README shows every adventure as one picture with a list of their hooks.

### Traps, puzzles and the rules the table keeps
- **Traps kept by the table**: the eight SRD 5.2.1 traps (hidden pit, spiked pit, collapsing roof, falling net, fire-casting
  statue, poisoned darts, poisoned needle, rolling stone) laid on the maps. Hidden until a Perception or Investigation check finds
  them; walking onto one sets it off; the table asks the saving throw with its DC, rolls the damage and applies the condition,
  scaled to the party's level from 1 to 20. A trap you have seen is walked around.
- **Secret doors and hidden things** a search finds by itself.
- **Levers that work gates by themselves**, and **combinations** (the right three levers open the chest).
- **Falls**: 1d6 per 3 m (10 feet), 20d6 at most, Prone, rolled by the table.
- **Jumps**: drag your figurine across a gap and a jump arc shows the distance (long jump from your Strength score, with or without
  a run-up); every screen sees the figurine leap. "Jump" in the actions shows your distances.

### The board looks better
- **Fog of war** on every map: line of sight from the characters, remembered per place; a creature out of sight never reaches a
  screen.
- **Living light**: torches and braziers flicker, glow warm, and fire spells flash.
- **Figurines walk their path** square by square instead of sliding.
- **Faces in the conversation log**: who speaks, with their portrait (and an emblem for the game master).

### At the table
- **Join or leave a running game**: a late player sits down with a character and the GM brings them in; "Leave the game" in
  Settings takes a character out while the others play on.
- **Metres or feet** per screen (Settings, Distances); the GM speaks in the table's units.
- **New music and ambiences** (ACE-Step and Stable Audio Open, commercial use allowed): an Ember theme, a heist, forges,
  monks' chant, a fey market and fourteen new ambiences.

### Fixes
- The key lookup crashed, so an ElevenLabs key in `.credentials` was never read and voices fell back to Edge. Thanks to Reddit user
  u/Smurftra for finding it.

### Repository
- Licence: code under the GNU AGPL v3, original content under CC BY-NC-SA 4.0 (`LICENSE-CONTENT.md`).
- Issue forms (bug report, idea) and a pull request template.

## 0.1.0 — 29 November 2026

First public release: a voiced AI game master (narration and a voice per character, music, ambience, sound effects), a shared
tactical map with 3D figurines and dice, sheets on each player's phone or laptop, English and French, SRD 5.2.1 rules, *The
Lighthouse of Mistsalt* and *The Three Waves*.
