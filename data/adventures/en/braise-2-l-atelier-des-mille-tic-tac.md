# The Ember Beneath, Chapter 2: The Workshop of a Thousand Ticks

Sequel to: `braise-1-la-nuit-des-mille-cles`

Second chapter of the Ember campaign, to play after "The Night of a Thousand Keys." One to two sessions of an hour and a half, for 3 to 5 characters of level 2 (scaling at the bottom). Creatures: SRD 5.2 only, with their stat block between parentheses.

## The party's level (read this first)

Written for four level 2 characters. At launch, look at the highest level on the sheets and the number of characters present, and set each fight with the encounter-building rules and the "Difficulty scaling" section. Do not tell the players you are adjusting.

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

- **Dame Philomène Rouage**, master clockmaker, eighty years old, small, stooped, three-lensed spectacles. Speaks in measure, with pauses. Tic: counts "tick... tock..." between two sentences. She trusts no one, poster faces least of all, but she loves it when good work is respected. She wants no one touching her clocks. Token type « vieille femme ».
- **Pipette**, eleven, boss of the Lamplighters (already known). "Don't worry, I know a way through." She helps the party, but if anyone means to hurt Escarbille, she gets angry and leaves. Token type « fillette ».
- **Brother Cendrin**, priest of the Cold Chapel (already known). Answers beside the point, then says something true. Token type « pretre ».
- **Gaspard the Tomcat**, roofer (already known). "Mmmh... over the top is shorter." One pie per person carried. Token type « artisan ».
- **Escarbille**, the thief (already known). Cheeky, laughing, blows on her fingers when she's afraid. Tonight she is graver: she dreamed that the old man was crying. Stat block **spy** ("Spy"); she does not strike, she resists fire. Token type « voleuse ».
- **Lambert Grisaille**, clerk of the Chancery (already known). "Sorry, so sorry." He does not come in person tonight; he waits in a carriage at the foot of the Chime (scene 5). Stat block **spy** ("Spy"). Token type « erudit ».
- **Mister Button**, the homunculus with mother-of-pearl eyes (already known). He squeaks. Stat block **homunculus** ("Homunculus").
- **Brosse**, the leader of Grisaille's thugs tonight: a bald giant who speaks of himself in the plural ("We ain't happy"). Stat block **tough** ("Tough"). Token type « homme de main ».

## Places (identifiers for `lieu`)

`chapelle_froide`, `atelier_horloger`, `grande_horloge`, `toits_de_claviere` (already known), `rues_de_claviere` (the alleys under the roofs)

## The city map

If the party is not already at the Cold Chapel on the world map (new game): `[MONDE] {"lieu": "La Chapelle Froide"}` first. The party has the **Plan of Clavière** and the **Lamplighters' Plan**. If it no longer has them (new game): `[MONDE] {"carte": "Plan de Clavière"}`, `[MONDE] {"carte": "Plan des Allumeurs"}`. The Chime is an hour's walk from the Cold Chapel in normal times, two hours when hiding: `[MONDE] {"voyage": {"vers": "Le Carillon"}}` at the start of scene 2.

## Scene 1 — The Cold Chapel (15 minutes)

Place `chapelle_froide`, ambiance `chapelle_froide`, music `braise_theme`.

Morning. The chapel is big, tall, icy: stone pews, a giant headless statue of a smith with its hands held out open, an altar shaped like an anvil, and on the altar a copper lamp where a flame the size of a thumb burns. Some twenty Lamplighters sleep in a heap under blankets. Brother Cendrin heats a turnip soup and sings off-key.

- The **glove** from the bag, examined (Investigation, DC 12): in the lining, stitched in silver thread, a little key, the livery of Chancery staff, and two embroidered letters: "L. G." Together with the initial on the transfer order (if they have it), this is a clear lead to Lambert Grisaille. It is not yet evidence a judge will accept.
- **Brother Cendrin** and the legend, if shown the warm print or asked about the chapel (Religion or History, DC 10, or simply listening to him all the way through, which takes time): "This was the Smith's house. Ardéon. He gave his fire to people, all of it, all of it, until he went out. The first locksmiths carried something warm here... I don't remember what. They locked it away. To keep it." He sings the Dark Minute rhyme and stops at "the fire asleep out of sight": "Funny notion, hiding a fire where no one can see." He knows nothing more. Not yet.
- **Pipette** knows where the Clockmakers' Guild keeps its key, through the Lamplighters of the Chime: "Old Rouage keeps it in her clock that knows what time everything is." She also knows the Watch has sealed off the Chime since this morning, because of them.
- **Mister Button** is spying. Perception, DC 14, or passive Perception: a mother-of-pearl eye at a broken pane of a stained-glass window. Spotted, he flies off. He can be chased for a minute around the chapel (Athletics or Acrobatics, DC 12, twice in a row, or a spell, a net, a thrown blanket). Caught, he bites (he can poison), squeaks, struggles; he wears a tiny silver collar stamped with a key. Arcana, DC 12: it is a **homunculus**, a creature a wizard makes from their own blood; it feels what its master feels, and the master senses what it sees. A slain homunculus melts into a puddle of grey goo; its master feels it. Don't say so, but from then on, Ottilie knows the party is clever.
- Preparations: the Lamplighters can buy what the party needs (rope, tools, coats, smocks) at street prices. Announce the prices, keep track of the purses.

## Scene 2 — Getting into the Chime (15 minutes)

Place `toits_de_claviere` if going over the roofs, `rues_de_claviere` by the pole-men's way (its ladders and drainpipe lead to the roofs), otherwise narration; ambiance `ville_nuit`, music `cambriolage`.

Evening. The Chime is a quarter of clock towers, lit dials, and stepped alleys where you hear everywhere, very loud, the ticking of a thousand mechanisms. The Watch has set checkpoints at every entrance, with the party's posters. Three ways in, all good:

- **In disguise**: at night, the Clockmakers' Guild sends its oilers to oil the street clocks. Pipette steals grey smocks and oil cans. At the checkpoint: Deception, DC 12 (Advantage if one of them knows tools or pretends to oil the checkpoint itself).
- **Over the roofs**, with Gaspard the Tomcat: two pies per person, paid in advance. Athletics or Acrobatics, DC 10, to keep up with Gaspard; a failure costs 1d6 damage and a tile falling into the street (group Stealth, DC 11, so no one below looks up).
- **Through the pole passage**, with the Lamplighters: the ladders, gutters, and back courtyards the children use to light the lamps. Group Stealth, DC 11. On a failure: a dog barks, a window opens, and an old lady throws her peelings at the party, crying thief; time to run.

A failure never blocks: it costs time (Grisaille's men will already be in the workshop on arrival) or noise (the Watch sets up one more checkpoint, and getting out will be harder).

## Scene 3 — Dame Rouage's workshop (30 minutes, fight)

Place `atelier_horloger`, ambiance `atelier_horloges`, music `mystere`, then `combat` when Grisaille's men arrive.

The workshop stands at the foot of the Great Clock, built against its tower: a big low room full of clocks of every size, hundreds of them, all beating slightly out of step. Workbenches covered with gears, a whole wall of cuckoo clocks, a thick red **rug** at the entrance, a pot-bellied strongbox, a bronze automaton statue at the foot of the tower stairs, and a **gate** closing off those stairs. Dame Rouage opens a copper peephole in her door and says: "Tick... tock... We do not receive. Least of all poster faces."

**Winning her trust.** She does not believe in speeches. She believes in work.
- She passes a broken cuckoo clock through a hatch in the door: "Fix it. Tick... tock... Then we'll see." Tinker's Tools or clockmaking (DC 12), or Intelligence (DC 14), or an idea that amuses her (a mage who makes it sing with a cantrip, a bard who imitates the cuckoo so well she laughs): she opens up.
- Showing her the warm print or the red hair: she goes pale. "Soot from below. My great clock coughs it up, sometimes. I don't like it." Advantage on what follows.
- Telling her about Grisaille and the Chancery: she dislikes the Chancery, which charges her for the heat that turns her Great Clock. Persuasion, DC 13.
- If she trusts them: she says where the real key is (in the heart of the Great Clock, at the top of the tower), shows the fake key in the strongbox ("for thieves"), and explains her defenses, all of them. She opens the stair gate with a lever hidden under her workbench.

**The workshop's defenses** (Dame Rouage made them herself; if she trusts the party, she tells them; otherwise the players must spot them):
- **The doormat rug**: you have to wipe your feet. Really. It is an **animated rug of smothering** (stat block "Animated Rug of Smothering") that stays still as long as you wipe your feet coming in; it wraps around anyone who enters without doing so. The clue: the embroidered sign above the door, "WIPE YOUR FEET. WE ARE WATCHING YOU.", and the rug quivering (Perception, DC 12).
- **The cuckoo wall**: a flagstone in front of the stairs goes "tick" underfoot. It is the plate of the **poisoned darts**: the cuckoos spit darts instead of singing. The clue: a single flagstone that makes a little noise, and tiny holes in each cuckoo's beak (Perception, DC 15; or Dame Rouage: "Not the flagstone that ticks."). Plugging the beaks with wax or cloth silences them.
- **The Bronze Watchman**: the automaton statue at the foot of the stairs, mouth open in a round O. In front of the strongbox, a pressure plate: it is a **fire-casting statue**. Whoever steps on it gets a blast of flame. The clue: the floor blackened in a fan shape in front of the statue, and, up close, a tiny glyph engraved on the Watchman's chest (Perception, DC 10 next to the statue; Arcana, DC 15, to read "fire"; scratching off the glyph disarms the trap).
- **The strongbox**: its lock hides a **poisoned needle**, which pricks anyone who opens it without the key Dame Rouage wears around her neck. Inside, the **fake Bronze Key**, very handsome, and a notebook. The clue: a tiny shiny hole in the lock (Perception, DC 15).
- **The hands**: hung on the wall, two great steel clock hands, as long as swords. They are **animated flying swords** (stat block "Animated Flying Sword"), which defend the workshop when Dame Rouage knocks three times on her workbench.

**The strongbox notebook** (if read, with or without permission): the Great Clock's accounts. It runs on heat that rises through a brass pipe, stamped with a little silver key, and the Chancery bills that heat at "a hundred gold pieces a winter." In the margin, in Dame Rouage's hand: "Where does it come from? They won't say. It drops every winter."

**The eleventh stroke.** At eleven, the Great Clock strikes. On the eleventh stroke, the door bursts apart (or, if it is open, swings wide): Grisaille's men. **Brosse**, a **tough** (stat block "Tough"), a second **tough**, and a **scout** (stat block "Scout") who stays at the door with his bow. **Mister Button** flies above them, if he still lives. They want the key and head for the strongbox.

- If Dame Rouage trusts the party, she knocks three times: the two flying swords and the rug attack only Grisaille's men (the rug grabs whoever doesn't wipe his feet: Brosse, of course). The traps work for everyone: this is the moment for clever players to march the thugs onto the flagstone that ticks or the Watchman's plate.
- If she doesn't trust them (the party broke in, or sneaked in): the guardians attack everyone, and it is a three-sided fight. She hides under her workbench and shouts clockmaker's insults ("You pack of pendulums!").
- Grisaille's men, if they take the fake key, run straight outside shouting victory. That is a good outcome for the party: Grisaille will think he has won, and the real key is still up there.
- They flee if Brosse goes down. Brosse, captured, sulks ("We ain't saying nothing"), then tells everything for a pie (Persuasion, DC 10, with the pie): "The clerk pays. He's waiting downstairs in the carriage. He says the lady on the Hill will be pleased."

## Scene 4 — The heart of the Great Clock (25 minutes)

Place `grande_horloge`, ambiance `atelier_horloges`, music `tension`, then `escarbille` for the meeting.

At the top of the tower stairs: the gear room, behind the immense glass face of the Great Clock. Toothed wheels as big as carts turn slowly, an iron pendulum as thick as a tree trunk swings back and forth through the middle of the room, and the clock face, a whole wall, shows the darkened city and the backs of the two hands. In the middle of the gears, the **heart of the clock**: a round copper box, with no lock, with a little dial of its own and two hands that can be turned by hand.

**The trapped stairs.** If Grisaille's men fled upward (because they didn't get the key and the scout went up to look), they trapped the stairs behind them: two new props set under a cracked vault, and a wire stretched between them at ankle height. It is a **collapsing roof**. The clue: the props' new nails, which gleam, and the wire (Perception, DC 11). Once seen, it can be cut or stepped over. Only in that case, lay the trap on the map at the start of the scene: `[CARTE] {"objets": [{"nom": "étais de la voûte", "genre": "plafond piégé", "case": [3, 12], "trouver": {"comp": "Perception", "dd": 11}, "note": "deux étais neufs et un fil à la cheville, posés par les voyous"}]}`. If the thugs didn't flee that way, there is no trap and you lay nothing.

**The room's hazards.**
- The **pendulum**: at the end of each round, it sweeps the squares in its path (see the map). Anyone there makes a Dexterity saving throw DC 12; on a failure, 1d6 bludgeoning damage and pushed three meters. It can be used against someone, or ridden across (Athletics, DC 12).
- The **great wheels**: Difficult Terrain; a creature pushed into them is stuck (Athletics, DC 12, to get free).
- The **clock face**: it can be opened (a hinged pane, on the right side) to step out onto the hands, forty meters above the square. The hands are as wide as a beam (Acrobatics, DC 10, to walk on them).

**The riddle of the heart.** The box's little dial bears an engraving: "I open at the hour when the city falls silent." Midnight, the hour of the Dark Minute, when the city puts out its lights. Setting both hands to twelve: the heart opens (`[CARTE] {"objets": [{"nom": "cœur de l'horloge", "etat": "ouvert"}]}`). A wrong hour rings a deafening bell stroke through the whole tower (Constitution saving throw DC 10, or Deafened for one minute) and alerts the whole Chime. Dame Rouage, if she is there and trusts them, gives a hint: "Tick... tock... The hour of silence."

**Escarbille.** She arrives through the clock face, from outside, walking along the big hand, at five to midnight. She sees the party and sighs: "Of course. You lot are everywhere." She does not fight. What happens depends on the players:
- If she has the key before them, she stays on the hand, out of reach, and talks.
- If they have it, she sits on a toothed wheel, feet dangling over the drop, and talks.
- She shows a charcoal drawing on a crumpled paper: an immense giant lying under the earth, chained with seven chains, a little flame in his chest. "I see him every night. He says: I'm cold. They're drinking me. Come and get me, little flame." Her eyes are full of tears and she blows her nose loudly to hide it.
- She asks for the key, kindly. She does not lie: she doesn't know what will happen once she has all the keys.
- What she says if spoken to well (Persuasion or Insight, DC 12): "Look where the heat goes. It doesn't go down. It goes up. Under the Chimneys, there are pipes stealing it."

The players' choices, all playable:
- **Giving her the key**: she takes it, deeply moved, blows on their hands (a gentle warmth that lasts all night), and leaves along the hands. Dame Rouage, if she learns of it, is furious, then, after a long "tick... tock...", says: "She cried. Thieves don't cry."
- **Keeping it or returning it to Dame Rouage**: Escarbille nods. "All right. Then I'll be back. Not against you." She leaves.
- **Catching her**: she is slippery (Athletics against her Acrobatics +4 to grapple her). Caught, she doesn't struggle. Tied up, she heats her bonds until they burn, an hour later, and leaves, leaving a kind note. Handed to the Watch, she escapes from her cell before dawn, and the lock is still warm. She cannot be held: don't say it, show it.

## Scene 5 — The carriage (10 minutes, optional)

Place `toits_de_claviere` or narration, ambiance `ville_nuit`, music `poursuite`. The coach's alley can be played on `rues_de_claviere`, reached down the ladder or the drainpipe.

At the foot of the tower, in an alley, a black carriage waits, its lanterns out. Inside, **Lambert Grisaille**, waiting for his men. If the party comes down fast (or if Brosse talked), they see it. Grisaille, discovered, sniffs: "Sorry, so sorry," and the coachman whips the horses.

- Stopping it: jumping onto the carriage (Athletics, DC 13), cutting the traces, frightening the horses. Grisaille is not a brave fighter: caught up with, he drops a bag and runs off on foot through the alleys, where he knows every passage. Don't let him be captured in this chapter: he falls in chapter 4.
- In the bag, if taken: the fake key, if his men got it; a list of three names ("Iron — done. Bronze — tonight. Copper — the dwarf woman."), and a folded letter, sealed with a ring of silver keys, which says only: "The keys before the thief. Then, the door. O." No one knows yet who O. is. The players will guess: confirm nothing.

## End of the chapter (10 minutes)

Music `triste` then `victoire`.

At daybreak, Dame Rouage makes hot chocolate for everyone in the workshop (even for the clocks, she says, who were frightened). Depending on what happened, she still has her key, or she has lost it and speaks of it like a granddaughter who has left home.

What the party should have understood: Grisaille works for someone whose name starts with O, on the Hill; Escarbille dreams of a chained giant who is cold; the heat that runs the city rises from below through pipes bearing the Chancery's seal; the next key, the Copper Key, hangs around a dwarf woman's neck in the Chimneys. What comes next lies beneath the Chimneys.

Rewards: Dame Rouage gives fifty gold pieces and her old **slippers of spider climbing** (stat block "Slippers of Spider Climbing") that she wore to climb inside her clocks: "For the roofs. Tick... tock... Don't wear them out." In Brosse's box, twenty gold pieces and a **potion of climbing** (stat block "Potion of Climbing"). Grant level 3 to the party (`niveau`) at the end of this chapter.

## Difficulty scaling

- **Three characters or fewer**: a single tough with the scout; if the workshop's guardians attack the party, a single flying sword.
- **Four level 2 characters**: as written.
- **Five characters, or level 3**: add a third **tough** and a second **scout**, and the thugs trap the tower stairs no matter what.
- If a fight goes badly through bad luck: the rug of smothering grabs the biggest thug, Dame Rouage throws a clock at Brosse's head, or the Lamplighters burst in through the window yelling and throwing firecrackers.

## Timing

If after an hour of play the party has not entered the workshop, have Grisaille's men arrive at the same time as them: the door is already broken in when they arrive, and Dame Rouage, hiding under her workbench, calls for help.
