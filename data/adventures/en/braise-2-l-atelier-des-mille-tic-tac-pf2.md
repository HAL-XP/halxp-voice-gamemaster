# The Ember Beneath, Chapter 2: The Workshop of a Thousand Ticks (Pathfinder)

Sequel to: `braise-1-la-nuit-des-mille-cles-pf2`

Second chapter of the Ember campaign, to play after "The Night of a Thousand Keys." One to two sessions of an hour and a half, for 3 to 5 level 2 characters (instructions for levels 1 and 3 at the bottom). Rules: Pathfinder 2e Remaster; the campaign is played here with these rules, and its Pathfinder chapters cover levels 1 to 3 for now. Creatures: the table's Pathfinder bestiary (names to put in `fiche`), and stat blocks specific to this chapter, given below (Brosse and his thugs, the workshop's guardians, Escarbille, Grisaille, and the traps as hazards), built with the creature and hazard creation tables of GM Core.

## The party's level (read this first)

Written for four level 2 characters: the party leveled up at the end of chapter 1. At launch, look at the highest level on the sheets and the number of characters present, and set each fight with the GM Core XP budget and the "Difficulty Scaling" section. For four characters: trivial 40, low 60, moderate 80, severe 120, extreme 160; for each character more or fewer, add or remove 20 to moderate, 30 to severe. A creature is worth, by its level compared with the party's: -4: 10 XP, -3: 15, -2: 20, -1: 30, equal: 40, +1: 60, +2: 80, +3: 120. Do not tell the players you are adjusting.

## The campaign in four sentences (GM secret)

Beneath Clavière sleeps the last **Ember** of Ardéon the Smith, behind the **Door of Seven**; the Chancery secretly drinks its heat through the pipes of the **Breath**. **Escarbille**, the thief the posters call the Soot Hand, is stealing the seven keys to free "an old man who's cold" she dreams of every night; she herself is, without knowing it yet, a spark of that god. The Chancellor **Ottilie Verrouard** wants the Ember for herself and lets her be; her clerk **Lambert Grisaille** framed the party for the first theft and is now trying to grab the keys before the thief, to hand them to his mistress. The party, wanted, must prove its innocence.

## What happened before

Read the campaign journal if it exists: it says how the party got out of the cells, whether a fake guard talked, what they said to Escarbille, and whether they kept the transfer order with Grisaille's initial. Never contradict what the players experienced. If nothing is known (new game): the party escaped over the roofs with Pipette, Escarbille gave them a meeting "at the Chime, for the bronze," and they slept at the Cold Chapel. Posters with their faces cover the city.

## The essence of the chapter for the GM

The party is one day ahead, no more. The **Bronze Key** belongs to the Clockmakers' Guild; its eldest, **Dame Philomène Rouage**, eighty years old, keeps it hidden in the heart of the **Great Clock** of the Chime, the clock that strikes the hours for the whole city. The heart only opens if the hands are set "to the hour when the city falls silent": midnight, the hour of the Dark Minute. In her workshop, Dame Rouage also keeps a **fake key** in a trapped strongbox, for thieves.

Tonight, three parties want the key:
- **Escarbille** will come through the clock face, from outside, just before midnight.
- **Grisaille**'s men will break into the workshop on the eleventh stroke of eleven, with **Mister Button**, to take the key before the thief.
- The party, which can win Dame Rouage's trust, or not.

This is the heart of the chapter: the players truly choose what they do with the Bronze Key. Return it to Dame Rouage, keep it, give it to Escarbille: everything is playable, and chapter 3 works in every case. Remember the campaign rule: later, a key turned in the Door of Seven never comes back out; tonight, no one yet knows where that door is.

Clues in this chapter, one piece each: the glove comes from the Chancery; Mister Button belongs to someone on the Hill; the Great Clock runs on heat rising from below, through a pipe bearing the Chancery's seal; Escarbille dreams of an old chained giant.

## Non-player characters

- **Dame Philomène Rouage**, master clockmaker, eighty years old, small, stooped, three-lensed spectacles. Speaks in measure, with pauses. Tic: counts "tick... tock..." between two sentences. She trusts no one, poster faces least of all, but she loves it when good work is respected. She wants no one touching her clocks. She does not fight. Token type « vieille femme ».
- **Pipette**, eleven, boss of the Lamplighters (already known). "Don't worry, I know a way through." She helps the party, but if anyone means to hurt Escarbille, she gets angry and leaves. Token type « fillette ».
- **Brother Cendrin**, priest of the Cold Chapel (already known). Answers beside the point, then says something true. Token type « pretre ».
- **Gaspard the Tomcat**, roofer (already known). "Mmmh... over the top is shorter." One pie per person carried. Token type « artisan ».
- **Escarbille**, the thief (already known). Cheeky, laughing, blows on her fingers when she's afraid. Tonight she is graver: she dreamed that the old man was crying. Stat block "Escarbille" below (creature 2): she does not strike, she resists fire. Token type « voleuse ».
- **Lambert Grisaille**, clerk of the Chancery (already known). "Sorry, so sorry." He does not come in person tonight; he waits in a carriage at the foot of the Chime (scene 5). Stat block "Grisaille" below (creature 1). Token type « erudit ».
- **Mister Button**, the homunculus with mother-of-pearl eyes (already known). He squeaks. `fiche` "Homunculus" (level 0).
- **Brosse**, the leader of Grisaille's thugs tonight: a bald giant who speaks of himself in the plural ("We ain't happy"). Stat block "Brosse" below (creature 2). Token type « homme de main ».

## Places (identifiers for `lieu`)

`chapelle_froide`, `atelier_horloger`, `grande_horloge`, `toits_de_claviere` (already known), `rues_de_claviere` (the alleys under the roofs)

## The city map

If the party is not already at the Cold Chapel on the world map (new game): `[MONDE] {"lieu": "La Chapelle Froide"}` first. The party has the **Plan of Clavière** and the **Lamplighters' Plan**. If it no longer has them (new game): `[MONDE] {"carte": "Plan de Clavière"}`, `[MONDE] {"carte": "Plan des Allumeurs"}`. The Chime is an hour's walk from the Cold Chapel in normal times, two hours when hiding: `[MONDE] {"voyage": {"vers": "Le Carillon"}}` at the start of scene 2.

## Scene 1 — The Cold Chapel (15 minutes)

Place `chapelle_froide`, ambiance `chapelle_froide`, music `braise_theme`.

Morning. The chapel is big, tall, icy: stone pews, a giant headless statue of a smith with its hands held out open, an altar shaped like an anvil, and on the altar a copper lamp where a flame the size of a thumb burns. Some twenty Lamplighters sleep in a heap under blankets. Brother Cendrin heats a turnip soup and sings off-key. If the party had a real night's rest here, send the long rest before the scene.

- The **glove** from the bag, examined (Seek, Perception check DC 15; or Recall Knowledge with Society DC 15 to recognize the livery): in the lining, stitched in silver thread, a little key, the livery of Chancery staff, and two embroidered letters: "L. G." Together with the initial on the transfer order (if they have it), this is a clear lead to Lambert Grisaille. It is not yet evidence a judge will accept.
- **Brother Cendrin** and the legend, if shown the warm print or asked about the chapel (Recall Knowledge with Religion or Society, DC 14, or simply listening to him all the way through, which takes time): "This was the Smith's house. Ardéon. He gave his fire to people, all of it, all of it, until he went out. The first locksmiths carried something warm here... I don't remember what. They locked it away. To keep it." He sings the Dark Minute rhyme and stops at "the fire asleep out of sight": "Funny notion, hiding a fire where no one can see." He knows nothing more. Not yet.
- **Pipette** knows where the Clockmakers' Guild keeps its key, through the Lamplighters of the Chime: "Old Rouage keeps it in her clock that knows what time everything is." She also knows the Watch has sealed off the Chime since this morning, because of them.
- **Mister Button** is spying (`fiche` "Homunculus", level 0). Seek, Perception check against its Stealth DC (15); roll it secretly for anyone exploring with Search: a mother-of-pearl eye at a broken pane of a stained-glass window. Spotted, he flies off (fly 40 feet). He can be chased for a minute around the chapel (Athletics or Acrobatics, DC 16, two successes in a row; or a spell, a net, a thrown blanket, that is a Strike against his AC 17). Caught (grabbed), he bites (homunculus poison, Fortitude DC 15), squeaks, struggles; he wears a tiny silver collar stamped with a key. Recall Knowledge with Arcana or Crafting, DC 14: it is a **homunculus**, a construct a wizard makes from their own blood; it shares everything it sees and hears with its master. A slain homunculus melts into a puddle of grey goo; its master feels it (2d10 mental damage for them, far from here). Alone, it is a trivial encounter (20 XP). Don't say so, but from then on, Ottilie knows the party is clever.
- Preparations: the Lamplighters can buy what the party needs (rope, a climbing kit, thieves' toolkit, coats, smocks) at street prices. Announce the prices, keep track of the purses.

## Scene 2 — Getting into the Chime (15 minutes)

Place `toits_de_claviere` if going over the roofs, `rues_de_claviere` by the pole-men's way (its ladders and drainpipe lead to the roofs), otherwise narration; ambiance `ville_nuit`, music `cambriolage`.

Evening. The Chime is a quarter of clock towers, lit dials, and stepped alleys where you hear everywhere, very loud, the ticking of a thousand mechanisms. The Watch has set checkpoints at every entrance, with the party's posters. Three ways in, all good:

- **In disguise**: at night, the Clockmakers' Guild sends its oilers to oil the street clocks. Pipette steals grey smocks and oil cans. At the checkpoint: Impersonate or Lie (Deception) against the guards' Perception DC, 16. +1 circumstance bonus if one of them knows tools (trained in Crafting), +2 if they pretend to oil the checkpoint itself.
- **Over the roofs**, with Gaspard the Tomcat: two pies per person, paid in advance. Climb (Athletics) or Balance (Acrobatics), DC 14, to keep up with Gaspard; anyone who wants can Follow the Expert behind him. A critical failure costs 1d6 bludgeoning damage (a slip caught in time) and a tile falling into the street: everyone then attempts a Stealth check (Avoid Notice) DC 16, and if at least half the party succeeds, no one below looks up.
- **Through the pole passage**, with the Lamplighters: the ladders, gutters, and back courtyards the children use to light the lamps. Everyone Avoids Notice (Stealth DC 16); at least half the party must succeed. On a failure: a dog barks, a window opens, and an old lady throws her peelings at the party, crying thief; time to run.

A failure never blocks: it costs time (Grisaille's men will already be in the workshop on arrival) or noise (the Watch sets up one more checkpoint, and getting out will be harder).

## Scene 3 — Dame Rouage's workshop (30 minutes, fight)

Place `atelier_horloger`, ambiance `atelier_horloges`, music `mystere`, then `combat` when Grisaille's men arrive.

The workshop stands at the foot of the Great Clock, built against its tower: a big low room full of clocks of every size, hundreds of them, all beating slightly out of step. Workbenches covered with gears, a whole wall of cuckoo clocks, a thick red **rug** at the entrance, a pot-bellied strongbox, a bronze automaton statue at the foot of the tower stairs, and a **gate** closing off those stairs. Dame Rouage opens a copper peephole in her door and says: "Tick... tock... We do not receive. Least of all poster faces."

**Winning her trust.** She does not believe in speeches. She believes in work.
- She passes a broken cuckoo clock through a hatch in the door: "Fix it. Tick... tock... Then we'll see." Repair (Crafting DC 16, with a repair toolkit or her own tools, which she lends), or Recall Knowledge with a useful Lore (Clockwork, Engineering) DC 14, or an idea that amuses her (a mage who makes it sing with a cantrip, a bard who imitates the cuckoo so well she laughs): she opens up. A failure can be retried, but each attempt costs a quarter of an hour.
- Showing her the warm print or the red hair: she goes pale. "Soot from below. My great clock coughs it up, sometimes. I don't like it." +2 circumstance bonus to the following checks to convince her.
- Telling her about Grisaille and the Chancery: she dislikes the Chancery, which charges her for the heat that turns her Great Clock. Make an Impression (Diplomacy) DC 16; on a critical success, she tells them right away where the real key is.
- If she trusts them: she says where the real key is (in the heart of the Great Clock, at the top of the tower), shows the fake key in the strongbox ("for thieves"), and explains her defenses, all of them. She opens the stair gate with a lever hidden under her workbench. Without her, the gate can be picked (Pick a Lock, Thievery DC 18) or Forced Open (Athletics DC 20, noisy).

**The workshop's defenses** (Dame Rouage made them herself; if she trusts the party, she tells them; otherwise the players must spot them; their Pathfinder numbers are in "Creature and Hazard Profiles" below):
- **The doormat rug**: you have to wipe your feet. Really. It is a **rug of smothering** (stat block "Rug of Smothering" below, creature 1) that stays still as long as you wipe your feet coming in (one Interact action); it wraps around anyone who enters without doing so. The clue: the embroidered sign above the door, "WIPE YOUR FEET. WE ARE WATCHING YOU.", and the rug quivering (Seek, Perception against its Stealth DC, 18).
- **The cuckoo wall**: a flagstone in front of the stairs goes "tick" underfoot. It is the plate of the **poisoned darts**: the cuckoos spit darts instead of singing (hazard "Ticking Flagstone", level 2). The clue: a single flagstone that makes a little noise, and tiny holes in each cuckoo's beak (Seek, Perception DC 18; or Dame Rouage: "Not the flagstone that ticks."). Plugging the beaks with wax or cloth silences them.
- **The Bronze Watchman**: the automaton statue at the foot of the stairs, mouth open in a round O. In front of the strongbox, a pressure plate: it is a **fire-casting statue** (hazard "The Bronze Watchman", level 2). Whoever steps on it gets a blast of flame. The clue: the floor blackened in a fan shape in front of the statue, and, up close, a tiny glyph engraved on the Watchman's chest (Seek, Perception DC 14 next to the statue; Recall Knowledge with Arcana or Occultism, DC 16, to read "fire"; scratching off the glyph disarms the trap).
- **The strongbox**: its lock hides a **poisoned needle** (hazard "Strongbox Needle", level 1), which pricks anyone who opens it without the key Dame Rouage wears around her neck. Inside, the **fake Bronze Key**, very handsome, and a notebook. The clue: a tiny shiny hole in the lock (Seek, Perception DC 17). The lock itself can be picked (Pick a Lock, Thievery DC 18, two successes).
- **The hands**: hung on the wall, two great steel clock hands, as long as swords. They are **animated flying swords** (stat block "Animated Flying Sword" below, creature 0), which defend the workshop when Dame Rouage knocks three times on her workbench.

**The strongbox notebook** (if read, with or without permission): the Great Clock's accounts. It runs on heat that rises through a brass pipe, stamped with a little silver key, and the Chancery bills that heat at "a hundred gold pieces a winter." In the margin, in Dame Rouage's hand: "Where does it come from? They won't say. It drops every winter."

**The eleventh stroke.** At eleven, the Great Clock strikes. On the eleventh stroke, the door bursts apart (or, if it is open, swings wide): Grisaille's men. **Brosse** (stat block "Brosse", creature 2), a **bruiser** (stat block "Bruiser", creature 0), and a **lookout** (stat block "Lookout", creature 0) who stays at the door with his bow. **Mister Button** (`fiche` "Homunculus", level 0) flies above them, if he still lives. They want the key and head for the strongbox. Initiative: a Perception check for everyone; a hidden character who was watching the door can roll Stealth.

- Budget, for four level 2 characters: Brosse, the bruiser and the lookout, 40 + 20 + 20 = 80 XP, a moderate encounter; with Mister Button, 100 XP, between moderate and severe. The workshop's guardians are worth 70 XP (two flying swords, 20 + 20; the rug, 30); the three hazards, 6 to 8 XP each, strike everyone.
- If Dame Rouage trusts the party, she knocks three times: the two flying swords and the rug attack only Grisaille's men (the rug grabs whoever doesn't wipe his feet: Brosse, of course). The fight becomes easy: that is on purpose, the fun lies elsewhere. The traps work for everyone: this is the moment for clever players to Shove the thugs onto the flagstone that ticks or the Watchman's plate (Shove, Athletics against the target's Fortitude DC; success, 5 feet; critical success, 10 feet).
- If she doesn't trust them (the party broke in, or sneaked in): the guardians attack everyone, and it is a three-sided fight, 150 to 170 XP in all, but the two sides also fight each other: play it as a severe encounter. The guardians strike the nearest creature. If the party is already hurt, only one flying sword comes off the wall. Dame Rouage hides under her workbench and shouts clockmaker's insults ("You pack of pendulums!").
- Grisaille's men, if they take the fake key, run straight outside shouting victory. That is a good outcome for the party: Grisaille will think he has won, and the real key is still up there.
- They flee if Brosse goes down. Brosse, captured (a creature reduced to 0 HP by a nonlethal attack falls unconscious), sulks ("We ain't saying nothing"), then tells everything for a pie (Request, Diplomacy DC 14 with the pie; or Coerce, Intimidation DC 18): "The clerk pays. He's waiting downstairs in the carriage. He says the lady on the Hill will be pleased."

## Scene 4 — The heart of the Great Clock (25 minutes)

Place `grande_horloge`, ambiance `atelier_horloges`, music `tension`, then `escarbille` for the meeting.

At the top of the tower stairs: the gear room, behind the immense glass face of the Great Clock. Toothed wheels as big as carts turn slowly, an iron pendulum as thick as a tree trunk swings back and forth through the middle of the room, and the clock face, a whole wall, shows the darkened city and the backs of the two hands. In the middle of the gears, the **heart of the clock**: a round copper box, with no lock, with a little dial of its own and two hands that can be turned by hand.

**The trapped stairs.** If Grisaille's men fled upward (because they didn't get the key and the lookout went up to look), they trapped the stairs behind them: two new props set under a cracked vault, and a wire stretched between them at ankle height. It is a **collapsing roof** (hazard "Vault Props", level 1). The clue: the props' new nails, which gleam, and the wire (Seek, Perception against its Stealth DC, 17; roll it secretly for anyone climbing while Searching). Once seen, it can be cut or stepped over with no check. Only in that case, lay the trap on the map at the start of the scene: `[CARTE] {"objets": [{"nom": "étais de la voûte", "genre": "plafond piégé", "case": [3, 12], "trouver": {"comp": "Perception", "dd": 17}, "note": "deux étais neufs et un fil à la cheville, posés par les voyous"}]}`. If the thugs didn't flee that way, there is no trap and you lay nothing.

**The room's hazards.**
- The **pendulum**: at the end of each round, it sweeps the squares in its path (see the map). Anyone there attempts a DC 16 Reflex save: success, nothing; failure, 1d6+2 bludgeoning damage and pushed 10 feet; critical failure, double damage, pushed 10 feet and knocked prone. It can be used against someone (Shove them into its path), or ridden across (Climb, Athletics DC 16; on a critical failure, they fall prone in its path).
- The **great wheels**: difficult terrain; a creature pushed into them is immobilized by the teeth (Escape, Athletics or Acrobatics DC 16, to get free).
- The **clock face**: it can be opened (a hinged pane, on the right side) to step out onto the hands, about 130 feet above the square. The hands are as wide as a beam: Balance (Acrobatics DC 14) to walk on them; failure, no progress; critical failure, they slip and must Grab an Edge (Reflex DC 16) on the big hand. A fall from here would be deadly: always leave a handhold, a ledge or a rope for whoever falls, this is a family table.

**The riddle of the heart.** The box's little dial bears an engraving: "I open at the hour when the city falls silent." Midnight, the hour of the Dark Minute, when the city puts out its lights. Setting both hands to twelve: the heart opens (`[CARTE] {"objets": [{"nom": "cœur de l'horloge", "etat": "ouvert"}]}`). A wrong hour rings a deafening bell stroke through the whole tower (Fortitude save DC 16: failure, deafened for one minute; critical failure, deafened for one hour and stunned 1) and alerts the whole Chime. Dame Rouage, if she is there and trusts them, gives a hint: "Tick... tock... The hour of silence." A character who is stuck can also Recall Knowledge (Society DC 14): the Dark Minute rhyme, sung the night before.

**Escarbille.** She arrives through the clock face, from outside, walking along the big hand, at five to midnight. She sees the party and sighs: "Of course. You lot are everywhere." She does not fight. What happens depends on the players:
- If she has the key before them, she stays on the hand, out of reach, and talks.
- If they have it, she sits on a toothed wheel, feet dangling over the drop, and talks.
- She shows a charcoal drawing on a crumpled paper: an immense giant lying under the earth, chained with seven chains, a little flame in his chest. "I see him every night. He says: I'm cold. They're drinking me. Come and get me, little flame." Her eyes are full of tears and she blows her nose loudly to hide it.
- She asks for the key, kindly. She does not lie: she doesn't know what will happen once she has all the keys. Sense Motive (Perception against her Deception DC, 17) confirms it.
- What she says if spoken to well (Make an Impression, Diplomacy DC 16, or Sense Motive DC 17): "Look where the heat goes. It doesn't go down. It goes up. Under the Chimneys, there are pipes stealing it."

The players' choices, all playable:
- **Giving her the key**: she takes it, deeply moved, blows on their hands (a gentle warmth that lasts all night), and leaves along the hands. Dame Rouage, if she learns of it, is furious, then, after a long "tick... tock...", says: "She cried. Thieves don't cry."
- **Keeping it or returning it to Dame Rouage**: Escarbille nods. "All right. Then I'll be back. Not against you." She leaves.
- **Catching her**: she is slippery (Grapple, Athletics against her Fortitude DC, 18 with her "Slippery" circumstance bonus). Caught, she doesn't struggle. Tied up, she heats her bonds until they burn, an hour later, and leaves, leaving a kind note. Handed to the Watch, she escapes from her cell before dawn, and the lock is still warm. She cannot be held: don't say it, show it.

## Scene 5 — The carriage (10 minutes, optional)

Place `toits_de_claviere` or narration, ambiance `ville_nuit`, music `poursuite`. The coach's alley can be played on `rues_de_claviere`, reached down the ladder or the drainpipe.

At the foot of the tower, in an alley, a black carriage waits, its lanterns out. Inside, **Lambert Grisaille**, waiting for his men. If the party comes down fast (or if Brosse talked), they see it. Grisaille, discovered, sniffs: "Sorry, so sorry," and the coachman whips the horses.

- Stopping it: jumping onto the carriage (Long Jump or Climb, Athletics DC 16), cutting the traces (one Interact action with a blade, once aboard), frightening the horses (Demoralize does not work on them: Intimidation DC 16 to make them rear, or a noise, a light spell). Grisaille is not a brave fighter: caught up with, he drops a bag and runs off on foot through the alleys, where he knows every passage. Don't let him be captured in this chapter: he falls in chapter 4.
- In the bag, if taken: the fake key, if his men got it; a list of three names ("Iron — done. Bronze — tonight. Copper — the dwarf woman."), and a folded letter, sealed with a ring of silver keys, which says only: "The keys before the thief. Then, the door. O." No one knows yet who O. is. The players will guess: confirm nothing.

## Creature and Hazard Profiles (Pathfinder, built with the GM Core tables)

**Brosse, leader of the thugs** (creature 2, human, Medium). Perception +8. Skills: Athletics +10, Intimidation +8. Str +4, Dex +1, Con +3, Int -1, Wis +0, Cha +1. AC 17; Fort +11, Ref +5, Will +8; HP 38. Speed 25 feet.
- Melee (1 action): studded club +11 (forceful), Damage 1d10+4 bludgeoning.
- "We Push!" (2 actions): he Strides, then Shoves a creature within his reach (Athletics +10 against its Fortitude DC); success, pushed 5 feet; critical success, 10 feet.
- "We Ain't Happy" (reaction): when one of his men goes down where he can see, he gains a +2 circumstance bonus to damage until the end of his next turn.
- He never wipes his feet.
- For `fiche`, write "Brosse": the table does not have its stat block, use this one.

**Bruiser** (creature 0, human, Medium). Perception +6. Skills: Athletics +7, Intimidation +5. Str +3, Dex +1, Con +2, Int -1, Wis +0, Cha +0. AC 15; Fort +9, Ref +5, Will +3; HP 18. Speed 25 feet.
- Melee (1 action): club +8, Damage 1d6+2 bludgeoning.
- Bear Hug (1 action): he Grapples a creature within his reach (Athletics +7 against its Fortitude DC) so that Brosse can pound it (a grabbed creature is off-guard).
- For `fiche`, write "Bruiser": the table does not have its stat block, use this one.

**Lookout** (creature 0, human, Medium). Perception +8. Skills: Acrobatics +6, Athletics +4, Stealth +7. Str +0, Dex +3, Con +1, Int +0, Wis +2, Cha +0. AC 16; Fort +5, Ref +9, Will +6; HP 15. Speed 25 feet.
- Ranged (1 action): shortbow +8 (range increment 60 feet), Damage 1d6+1 piercing.
- Melee (1 action): dagger +7 (agile, finesse), Damage 1d4+1 piercing.
- Doorframe Shot: as long as he stays in the doorway without moving, he has standard cover (+2 to AC and Reflex).
- For `fiche`, write "Lookout": the table does not have its stat block, use this one.

**Animated Flying Sword** (creature 0, construct, mindless, Small). Perception +6; darkvision. Skills: Acrobatics +7. Str +2, Dex +3, Con +0, Int -5, Wis +0, Cha -5. AC 16; Fort +4, Ref +9, Will +3; HP 12. Immunities: those of mindless constructs (bleed, disease, healing, mental, nonlethal attacks, paralyzed, poison, unconscious). Speed fly 30 feet.
- Construct Armor: Hardness 2 (each hit it takes loses 2 points of damage); below half its HP, or at the first critical hit it takes, no more Hardness and its AC drops to 13.
- Melee (1 action): hand blade +8 (finesse, magical), Damage 1d6+2 slashing.
- Still on the Wall: hung up, it passes for a clock hand (Seek, Perception DC 17 to see that it is not one).
- For `fiche`, write "Animated Flying Sword": the table does not have its stat block, use this one.

**Rug of Smothering** (creature 1, construct, mindless, Large). Perception +6; tremorsense (imprecise) 30 feet. Skills: Stealth +8 (to pass for a rug). Str +3, Dex +0, Con +3, Int -5, Wis +0, Cha -5. AC 15; Fort +10, Ref +4, Will +5; HP 24. Immunities: as the flying sword. Speed 10 feet.
- Construct Armor: Hardness 2; below half its HP, or at the first critical hit it takes, no more Hardness and its AC drops to 12.
- Wipe Your Feet: it does not move as long as each creature that enters wipes its feet (one Interact action).
- Melee (1 action): rug flap +9, Damage 1d6+3 bludgeoning plus Wrap.
- Wrap: a Medium or smaller creature it hits is grabbed (Escape DC 18). It wraps only one creature at a time.
- Squeeze (1 action): the wrapped creature attempts a DC 17 basic Fortitude save against 1d6+3 bludgeoning damage; while wrapped, it can neither speak nor shout.
- Shared Blows: when a Strike hits the rug while it is wrapping someone, half the damage goes to the wrapped creature.
- For `fiche`, write "Rug of Smothering": the table does not have its stat block, use this one.

**Escarbille, the Soot Hand** (creature 2, human, Medium). Perception +9. Skills: Acrobatics +10, Athletics +5, Stealth +10, Thievery +10, Deception +7 (Deception DC 17). Str +0, Dex +4, Con +1, Int +1, Wis +2, Cha +2. AC 18; Fort +6, Ref +11, Will +8; HP 30; fire resistance 5. Speed 25 feet, climb 15 feet.
- She does not Strike. If attacked, she flees along the hands, the wheels or the roofs.
- Slippery: +2 circumstance bonus to her Fortitude DC against Grapple (DC 18) and to her checks to Escape.
- Warm Hands (1 action): she warms what she holds, a rope, a lock, frozen hands; no damage, but bonds held this way burn through in an hour.
- For `fiche`, write "Escarbille": the table does not have its stat block, use this one.

**Lambert Grisaille, clerk** (creature 1, human, Medium). Perception +7. Skills: Society +8, Deception +8, Diplomacy +6, Stealth +6. Str +0, Dex +2, Con +0, Int +3, Wis +1, Cha +2. AC 15; Fort +4, Ref +7, Will +9; HP 16. Speed 25 feet.
- Melee (1 action): sword cane +7 (agile, finesse), Damage 1d6+1 piercing.
- "Sorry, So Sorry" (reaction, once): when a creature comes within his reach, he drops what he holds and Steps; he spends all of his next turn fleeing (Stride three times).
- For `fiche`, write "Grisaille": the table does not have its stat block, use this one.

**Strongbox Needle** (hazard 1, mechanical, trap). Stealth DC 17 (trained). A needle coated with clockmaker's sleep-draught in the strongbox lock. Disable a Device: Thievery DC 17 (trained) jams the needle; Dame Rouage's key opens it safely. Needle (reaction): when someone opens or picks the lock without the key, Strike +11 against that creature, 1 piercing damage plus clockmaker's sleep-draught (poison, Fortitude DC 17, maximum duration 4 rounds; stage 1, slowed 1 for 1 round; stage 2, slowed 1 and clumsy 1 for 1 round). 6 XP.

**Ticking Flagstone** (hazard 2, mechanical, trap). Stealth DC 18 (trained). A spring-loaded flagstone in front of the stairs, and cuckoos that spit darts. Disable a Device: Thievery DC 18 jams the flagstone; once the holes are seen, plugging the beaks with wax or cloth (two Interact actions, no check) silences it. Darts (reaction): when a creature steps on the flagstone, the cuckoos pepper the flagstone and the adjacent squares: DC 18 basic Reflex save against 2d6+3 piercing damage; on a failure or critical failure, the target is also sickened 1 (poison). Resets at the start of the next round. 8 XP.

**The Bronze Watchman** (hazard 2, magical, mechanical, trap). Stealth DC 18 (trained) for the plate; the glyph can be seen next to the statue (Perception DC 14). Disable a Device: scratch off the glyph with a pointed tool, outside the cone (Thievery DC 16); or counteract it with dispelling magic (DC 18). Breath (reaction): when a creature enters the plate, or starts its turn there, the Watchman breathes a 15-foot cone of flame: DC 18 basic Reflex save against 2d6+3 fire damage. Resets at the start of the next round. 8 XP.

**Vault Props** (hazard 1, mechanical, trap). Stealth DC 17 (untrained: anyone can find it). Two new props and an ankle-high wire. Disable a Device: once seen, the wire can be cut or stepped over with no check; Thievery DC 15 to disarm it quietly and leave it for the thugs. Collapse (reaction): when a creature crosses the wire, the vault falls on a 10-foot square: DC 17 basic Reflex save against 2d6+3 bludgeoning damage; the rubble makes the area difficult terrain. 6 XP.

## End of the chapter (10 minutes)

Music `triste` then `victoire`.

At daybreak, Dame Rouage makes hot chocolate for everyone in the workshop (even for the clocks, she says, who were frightened). Depending on what happened, she still has her key, or she has lost it and speaks of it like a granddaughter who has left home.

What the party should have understood: Grisaille works for someone whose name starts with O, on the Hill; Escarbille dreams of a chained giant who is cold; the heat that runs the city rises from below through pipes bearing the Chancery's seal; the next key, the Copper Key, hangs around a dwarf woman's neck in the Chimneys. What comes next lies beneath the Chimneys.

Rewards: Dame Rouage gives fifty gold pieces and her old **climbing slippers** that she wore to climb inside her clocks: "For the roofs. Tick... tock... Don't wear them out." (an item of this adventure: whoever wears them gains a +1 item bonus to Athletics checks to Climb, like an extreme climbing kit, with nothing to carry in the hands). In Brosse's box, twenty gold pieces and a **potion of climbing** (a consumable of this adventure: whoever drinks it gains a climb Speed of 20 feet for 5 minutes). Give a Hero Point to anyone who took a real risk for Dame Rouage, for Escarbille or for a companion. Grant level 3 to the party (`niveau`) at the end of this chapter.

## Difficulty Scaling

- **Three characters**: at the workshop, only Brosse and the lookout (40 + 20 = 60 XP, moderate for three; 80 with Mister Button); if the workshop's guardians attack the party, a single flying sword.
- **Four level 2 characters**: as written.
- **Five characters**: add a second bruiser (100 XP, moderate for five; 120 with Mister Button), and the thugs trap the tower stairs no matter what.
- **Level 1**: Brosse takes the weak adjustment (-2 to AC, attack rolls, saves, checks and DCs, -2 to damage, 28 HP; he is then worth 40 XP), with the lookout and without a bruiser: 40 + 30 = 70 XP, between low and moderate, 100 with Mister Button. The hazards all lower their DCs and rolls by 2.
- **Level 3**: add a second bruiser and a second lookout (Brosse 30, four thugs at 15 each: 90 XP, between moderate and severe; 105 with Mister Button), the thugs trap the stairs no matter what, and the hazards raise their DCs and rolls by 2.
- If a fight goes badly through bad luck: the rug of smothering grabs the biggest thug, Dame Rouage throws a clock at Brosse's head, her old broom wakes up and sweeps the thugs' legs (`fiche` "Animated Broom", level -1, on the party's side), or the Lamplighters burst in through the window yelling and throwing firecrackers. Remember the characters have their Hero Points.

## Timing

If after an hour of play the party has not entered the workshop, have Grisaille's men arrive at the same time as them: the door is already broken in when they arrive, and Dame Rouage, hiding under her workbench, calls for help.
