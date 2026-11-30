# The Ember Beneath, Chapter 4: The Silver Key

Sequel to: `braise-3-sous-les-cheminees`

Fourth and last chapter of the first tier of the Ember campaign, to play after "Under the Chimneys." Two sessions of an hour and a half, for 3 to 5 characters of level 4 (scaling at the bottom). Creatures: SRD 5.2 only, with their stat block between parentheses.

## The party's level (read this first)

Written for four characters of level 4. At the start, look at the highest level on the sheets and the number of characters present, and tune each fight with the encounter-building budget and the "Difficulty scaling" section.

## The campaign in four sentences (GM secret)

Under Clavière sleeps the last **Ember** of Ardéon the Smith, behind the **Door of Seven**; the Chancery drinks its heat through the ducts of the **Breath**. **Escarbille** is a spark of that god, and she steals the keys to free him. The Chancellor, **Ottilie Verrouard**, wants the Ember for herself: she lets the thief get on with it, but she means to hold both the keys and the thief at the moment the door opens. Tonight her clerk **Lambert Grisaille** sets a trap for Escarbille in front of the door; tomorrow, at the **Council of Keys**, he will accuse the party in public.

## What happened before

Read the campaign journal. It says who holds each key (Iron, Bronze, Copper: Escarbille, the party, or their owner), what the party did with the **valves** in the ducts, whether Mister Button is alive, whether Brosse is free, and what evidence the party has against Grisaille: the glove embroidered "L. G.", the transfer order with his initials, the letter "The keys before the thief. Then, the door. O.", the thugs' confessions. Never contradict what the players lived through. If nothing is known: Escarbille has the Iron, Bronze and Copper Keys; the party has the glove and the letter; it opened the Chimneys valve and closed the Hill's.

**The valves matter**:
- If the Hill was closed: the Chancery is shivering and suspicious; there are two more **guards** (stat block "Guard") inside, and Ottilie has doubled the rounds.
- If the **Return** was opened: Escarbille is stronger; once tonight, by laying her hand on a lock, she melts it (a door, a gate or a cage opens, with no trap).
- If nothing was touched: the Chancery is calm and sure of itself; its guards are less watchful (Advantage on group Stealth checks in scene 2).

## The essentials of the chapter for the GM

This is the finale of tier 1: a heist, then a fight, then a trial. Let the players prepare their job: it is their plan, and a good plan should work.

- **The evidence** is at the Chancery, in the Chancellor's study: the **Ledger of the Breath** (the heat sold to the rich, year by year, with the names) and a letter from Ottilie to Grisaille: "Have them accused. Have them lost. The keys before the thief. — O." Ottilie never keeps anything that names her in full. This letter is enough to bring Grisaille down, not her.
- **The Silver Key** is under the Chancery, in an iron cage hanging in front of the Door of Seven, at the bottom of the **Founders' Stair**.
- **Tonight**, Escarbille will go down to the door through the ducts, with her keys. Grisaille waits for her there with steel guardians and a sergeant, to take her and her keys and hand them over to Ottilie.
- **The Door of Seven**: seven locks in a circle. A key turned in it stays caught: the door keeps it until all seven have turned. The city's four keys can turn in it tonight; the other three locks are made of wood and of ash, and the last one is shaped like a hand.
- **Tomorrow**, at the Council of Keys, on Lantern Square: the trial. The evidence brings Grisaille down. Ottilie drops him, pretends to be betrayed, clears the party and hires them to run after the thief. She must not fall in this chapter: she is the villain of all four tiers.

## Non-player characters

- **Ottilie Verrouard**, Chancellor of the Chancery of Keys. Fifty, elegant, in pearl-grey gloves. Velvet voice, slow, perfectly polite, never raises her tone. Tic: twirls a ring of silver keys on her finger. She wants the Ember, and she is always one move ahead. She appears only at the Council (scene 4). Stat block **noble** (stat block "Noble") for what anyone sees of her; in truth she is a wizard, but she casts no spell in public. Token type « dame noble ».
- **Lambert Grisaille**, clerk of the Chancery. "Sorry, so sorry," and he sniffs. Tonight he is afraid, which makes him dangerous. Stat block **spy** (stat block "Spy"). Token type « erudit ».
- **Sergeant Mâchefer**, head of the Chancery guards: a wall of muscle in a breastplate of tarnished silver, always chewing something, never finishing his sentences. He obeys whoever pays him. Stat block **tough boss** (stat block "Tough Boss"). Token type « mercenaire ».
- **Captain Mathurine Tourneclé**, of the Watch (already known). Four words per sentence, the jingling key ring. Stat block **guard captain** (stat block "Guard Captain"). Token type « capitaine femme ».
- **Escarbille**, the thief (already known). Since she learned what she is, she is less afraid and more sorrowful. Stat block **spy** (stat block "Spy"); she never strikes, and she resists fire. Token type « voleuse ».
- **The city's allies** (already known): Master Crochetout, Dame Rouage, Mother Tison, Pipette and the Lamplighters, Gaspard the Tomcat, Brother Cendrin. Each brings one thing to the plan (scene 1).
- **Mister Button**, the homunculus (already known), if he still lives. Stat block **homunculus** (stat block "Homunculus").

## Places (identifiers for `lieu`)

`chapelle_froide`, `chancellerie`, `porte_des_sept`, `place_des_lanternes` (some already known)

## The city map

If the party is not already at the Cold Chapel on the world map (new game): `[MONDE] {"lieu": "La Chapelle Froide"}` first. The party has the Plan of Clavière, the Lamplighters' Plan and the Plan of the Breath. If it no longer has them (new game): `[MONDE] {"carte": "Plan de Clavière"}`, `[MONDE] {"carte": "Plan des Allumeurs"}`, `[MONDE] {"carte": "Plan du Souffle"}`. The Chancery is at the top of Key Hill; from the Chapel, the way up goes through the Chimneys and the ducts of the Plan of the Breath: `[MONDE] {"voyage": {"vers": "Les Cheminées"}}`, then `[MONDE] {"voyage": {"vers": "La Colline des Clés"}}` to get there on the night of the job; `[MONDE] {"voyage": {"vers": "Place des Lanternes"}}` the next day for the Council.

## Scene 1 — The Plan (20 minutes)

Place `chapelle_froide`, ambiance `chapelle_froide`, music `cambriolage`.

The Cold Chapel, the evening before. Everyone the party has helped comes by, one at a time, with something. The players build their plan; you say what each ally can do, and you keep the list. Each ally comes only if the party helped them or treated them well; otherwise they send an apologetic note.

- **Master Crochetout**: he made the Chancery's locks, twenty years ago. He hands over his **master's pass**, which opens one ordinary Chancery door, once, with no roll and without setting off the needle hidden in it. "Hm-hm, pretty, pretty. All their locks have a tooth. Not this one." He also knows the door of the Chancellor's study isn't his work: "That one, she had it made elsewhere."
- **Dame Rouage**: she made the clock that times the Chancery's rounds. She hands over a **pocket watch** set to it: "Tick... tock... On the half hour, the corridor is empty." Once in scene 2, the party has Advantage on one group Stealth check.
- **Mother Tison** and the Companions: at the agreed hour, they come and raise a din in front of the Chancery's great gate, with anvils on carts, demanding "their fire." The guards at the entrance all go to see.
- **Pipette and the Lamplighters**: at the signal (a whistle), they put out every streetlamp on the Hill. Total darkness outside, for half an hour.
- **Gaspard the Tomcat**: he knows the Chancery's roof and its archive skylight. "Mmmh... The statues up there. They move at night. I'm not going."
- **Brother Cendrin**: he teaches them the **founders' prayer**, which he alone knows by heart: "Iron to hold, bronze to count, copper to warm, silver to pay, wood to grow, ash to remember, and the heart to open." He doesn't know what it's for. It will serve twice tonight.
- **Captain Tourneclé**: she comes alone, out of uniform, if the party sends her a message (Pipette knows where to find her). She wants to see the evidence. With at least two pieces of evidence against Grisaille, she agrees: "One night. I see nothing." The Watch won't patrol the Hill. If she's told the hour, she will be outside the Chancery in the morning to receive whatever is brought to her.
- **Escarbille** doesn't come. But a Lamplighter brings a note from her, in charcoal: "Tonight I go down. Don't come. Or come. I don't know anymore." The door is beneath the Chancery: the players will make the connection.

## Scene 2 — The Chancery (40 minutes)

Place `chancellerie`, ambiance `chancellerie`, music `cambriolage`, then `tension`, then `combat` if the alarm rings.

A palace of white stone with silver roofs, hot as an oven (unless the Hill valve was closed: then everyone shivers, and the guards wear scarves). An entrance hall, the **Founders' Gallery** (a great hall where the founders' statues each hold out a key; others keep watch in the Archives and the kitchens), the **Archives** (under a skylight, shelves up to the ceiling, an iron gate across the far end), the **Chancellor's study**, **Grisaille's** office, and at the back a cellar door that opens onto the Founders' Stair. Four **guards** (stat block "Guard") make their rounds, two by two.

**The ways in**, as the players choose:
- **Over the roof and through the archive skylight**: a **gargoyle** (stat block "Gargoyle") squats on the ridge, still as a statue. It wakes when someone touches the skylight. Stealth, DC 13, to open the skylight without it stirring. It fights on the roof and doesn't come down inside.
- **Through the great gate**, during the Companions' din: the courtyard is empty; the hall door is locked (Crochetout's pass, or Thieves' Tools DC 15, with the hidden needle).
- **Through the kitchens**, at the back: a service door and a cook asleep on a chair; Stealth, DC 12.

**The traps and defenses** (see the map):
- **The Founders' Gallery**: in front of the study door, a pressure plate; at the foot of the Founders' Stair, in front of the study, the seventh statue, that of the first Chancellor, has its mouth open: it is a **fire-casting statue**. The clue: the rug burned in a fan shape in front of it, and a tiny glyph on its pedestal (Perception, DC 10 next to the statue; Arcana, DC 15, to read it; scratch it off to disarm the trap). The guards always walk along the left wall: a player who watches them notices.
- **The study door**: a Chancery lock with its **poisoned needle**. The clue: the little shiny hole (Perception, DC 15); and Crochetout said so. Crochetout's pass doesn't work here ("That one, she had it made elsewhere"). Thieves' Tools, DC 15.
- **In front of the archive gate**: a three-meter **hidden pit**, the old woodshed cellar, under a lid of flagstones. The clue: the rug sags, a draft of warm air (Investigation, DC 15).
- **The archive gate**: closed, with no lock. Four levers in the wall, each marked with a metal: iron, bronze, copper, silver. A plaque: "In the order of the prayer." Pulling them down in the order of the founders' prayer (iron, bronze, copper, silver) opens the gate (`[CARTE] {"objets": [{"nom": "grille des archives", "etat": "ouverte"}]}`). A wrong order rings a bell: two guards arrive two rounds later, and the levers spring back up. Without Cendrin's prayer: it is carved in old script above the gate (History, DC 13, to read it).

**What they find**:
- **The Archives**: behind the gate, centuries of accounts, and at the back, on a lectern, a big iron-bound **chest** with "LEDGER OF THE BREATH" written on it in gold letters. It is a **mimic** (stat block "Mimic"): Ottilie has a sense of humor. The clue: the chest is warm, there is no dust under it although everything else is dusty, and one of its hinges is a tooth (Perception, DC 14; Investigation, DC 12, for someone who examines it without touching it). The real ledger isn't there. But on the shelves lies the **oath parchment**: the founders' text, ending with "until a spark comes back for it"; Ottilie has annotated it in her own hand, in the margin, with a single word: "At last."
- **The Chancellor's study**: a black wood desk, an armchair, a warm fireplace, a large portrait of Ottilie, and a small empty **gilded cage** where someone usually sleeps (Mister Button). The desk has a secret drawer (Investigation, DC 13, or the **wand of secrets** from the mantelpiece, see below): inside, the **real Ledger of the Breath**, and the letter to Grisaille. On the mantelpiece, in a leather case, a **wand of secrets** (stat block "Wand of Secrets"). Arcana, DC 14, on the cage and the books in the study: this is the study of someone who works magic, and good magic. Don't say it any louder than that.
- **Grisaille's office**: empty tonight. On the table, "confessions" written in advance, in the name of each character, with a forged signature. One more piece of evidence, and a moment of sour laughter. A crumpled note in the wastebasket: "Tonight, down below, the thief. Mâchefer and the guardians. Do not hurt her: Madame wants her whole."

If the alarm rings: the four guards come, plus two more per round as long as the bell rings. They want to arrest, not kill. The party can flee through the cellar door toward the Founders' Stair: the guards won't follow them down ("It's forbidden, down there").

## Scene 3 — The Door of Seven (35 minutes, final fight)

Place `porte_des_sept`, ambiance `porte_des_sept`, music `tension`, then `boss`, then `braise_theme` when the keys turn.

The **Founders' Stair** spirals down a long way into rising heat. On the middle landing, a **hidden pit**: the founders put it there a thousand years ago, and a whole step of flagstones tips. The clue: a fine line all around the slab, and rat claw marks that stop dead (Investigation, DC 15). At the bottom, a great hall of black basalt, hot as a forge, and at the far end, the **Door of Seven**.

The door: round, six meters wide, lying in the floor in the middle of the hall, of dark metal veined with red, warm to the touch. Seven locks in a circle, each of a different material: iron, bronze, copper, silver, wood, ash, and at the top, a lock shaped like an **open hand**. In the middle, engraved, a giant lying down with his hands open. Beneath it, very slow, very heavy, a heartbeat. North of the door, one on each side, a statue of a giant smith with hammer raised. Between them, in a glowing niche, hanging from a chain, an **iron cage** in which the **Silver Key** gleams. A lever against the wall lowers the cage.

**The founders' trap.** Both smith statues have open mouths. In front of the door, a wide pressure plate: the left-hand statue is a **fire-casting statue**. The clue: the floor glazed in a fan shape in front of the door, and a glyph on the statue's hammer (Perception, DC 10, close by). Escarbille herself can walk through the breath of flame without feeling a thing. Clever players will push their enemies into it.

**The cage.** The cage's padlock hides a **poisoned needle** (the Chancery puts a tooth in everything). The clue: the little shiny hole (Perception, DC 15). The padlock's key hangs around Mâchefer's neck.

**The ambush.** Grisaille waits in the shadows behind the right-hand statue, with **Sergeant Mâchefer** (stat block "Tough Boss") and a **threshold guardian**, a big **animated armor** (stat block "Animated Armor") in the Chancery's colors, and, if he lives, Mister Button. In the middle of the hall they have rigged a **falling net** to catch the thief: an ankle wire in front of the door (Perception, DC 11: the wire, and the net rolled up in the cage's chains). Grisaille's orders are not to hurt her.

What happens, in whatever order the players choose:
- If the party arrives before Escarbille: Grisaille, discovered, sniffs and tries to bargain: "Sorry, so sorry. Leave, and we'll forget all about it. Madame is generous." He is lying. Insight, DC 12: he is more afraid of her than of the party.
- Escarbille arrives through a Breath grate high up in the wall, in the second round of the fight or at the most dramatic moment. She jumps, rolls, and heads straight for the door. If nobody cuts the wire, the net falls on her and Mâchefer comes to scoop her up: it is up to the characters to stop him.
- **The fight**: Mâchefer hits hard and shoves; the animated armor protects Grisaille; Grisaille shoots his hand crossbow at the party, never at Escarbille. Escarbille doesn't strike, but once per round she can walk through the statue's flame, blow hot smoke (Disadvantage on an enemy's next attack), or melt a lock if the Return was opened.
- Mâchefer surrenders if he drops below half his hit points (Bloodied) while Grisaille is down: "Didn't get paid to..." Grisaille, alone, collapses and weeps. He can be captured: it is almost necessary, for the Council. If he gets away, Tourneclé arrests him in the morning on the service stairs, his cravat askew.

**The keys turn.** Once things are calm, Escarbille sets the keys she has into the locks, one by one, in the order of the prayer. For those the party holds (Bronze, Copper, Silver if they took it), the players decide: give it to her, turn it themselves, or keep it. Each turned key sinks in with a jolt, the door keeps it, and a red line lights up in the metal around it. Behind the door, the heartbeat grows stronger. Escarbille laughs and cries at the same time.
- If all the city's keys have turned: four red lines; on the door, a map lights up in strokes of fire: a great forest to the west, mountains of fire to the south. The wood and ash locks glow faintly.
- The hand-shaped lock: Escarbille lays her own hand in it. It is warm; nothing opens. "Not yet. The others first."
- If the party keeps a key: she doesn't hold it against them. "Look after it. I'll come back for it. I'll have to."

**Escarbille's departure.** She has to go: the **Walking Forest**, which has stood against the western ramparts for a month, sets off again tonight, and the wooden lock is calling her. Before leaving, she gives the party one of two **sending stones** (stat block "Sending Stones"): two smooth black pebbles, still warm. "I'm keeping one. If you want to know where I am, talk into it. Not too often, it tickles." And she leaves through the Breath grate.

Loot: on Mâchefer, the padlock key and forty gold pieces; on Grisaille, his notebook (the names of those who buy the heat, all on the Hill), a **potion of healing** (stat block "Potion of Healing") and his hand crossbow.

## Scene 4 — The Council of Keys (20 minutes)

Place `place_des_lanternes`, ambiance `ville_fete`, music `mystere`, then `triste`, then `victoire`.

The next day, noon. On Lantern Square, a platform has been put up, draped in grey velvet, with seven armchairs for the guild masters and a silver throne for the Chancellor. The crowd is enormous: everyone wants to see the thieves of the Iron Key judged.

- If the party shows up on its own (with Tourneclé, it is easier), the crowd boos at first, then falls silent.
- **Ottilie Verrouard** presides, grey-gloved, smiling, the ring of keys turning on her finger. "We are listening."
- The evidence: the Ledger of the Breath (the crowd rumbles: the heat sold, the names of the rich), the "O." letter, the fake confessions, Grisaille's notebook, Grisaille himself if he is a prisoner. The guild masters the party has helped stand up one by one to speak for it: Crochetout, Dame Rouage, Mother Tison. Each ally present gives the party Advantage.
- **The trial**: one Persuasion check (or Intimidation, or Performance for a bard who gives a speech) per character who speaks, DC 12, with Advantage for each strong piece of evidence. It is not about winning or losing: the evidence is enough. The roll only says how loudly the crowd cheers the party, and how far Ottilie has to show her hand to get out of it.
- **Ottilie** turns slowly to Grisaille and says, in a voice broken and perfect: "Lambert. How could you. With my signature." She swears she knew nothing of the heat theft, blames the clerks before her, and promises before the whole city that the Breath will be given back to the Chimneys. The crowd applauds her.
- Insight, DC 16: she isn't surprised, not for a second; her ring turns faster. Perception, DC 15: in her sleeve, a glint of mother-of-pearl moves, like an eye (Mister Button, if he lives); or, if he is dead, a smear of grey goo on her glove. None of this is proof. If a player accuses her to her face, she smiles: "You've had a difficult night." Tourneclé, under her breath: "Not today. Not yet."
- **Grisaille** is led away by the Watch. Passing the party, he murmurs: "Sorry. She'll let you gather the other keys. After that, she'll take everything from you."
- **The verdict**: the party is cleared, the posters are torn down, Crochetout weeps for joy shaking everyone's hands. Ottilie rises and offers, in front of everyone, a **commission from the city**: "The thief has fled with the forest. Bring her back, and our keys. A thousand gold pieces." The party can accept, refuse, or pretend. She already knows they will go.

## End of the chapter and of the first tier (10 minutes)

Place `place_des_lanternes`, music `braise_theme`.

At sunset the whole city climbs the western ramparts to watch the **Walking Forest** leave: thousands of red-leaved trees moving slowly off to the southwest, with a great noise of roots and earth. The sending stone in a character's pocket grows warm. If someone speaks into it, Escarbille answers, in twenty-five words at most, something like: "I'm in the trees. They sing. They smell like him. Come, but careful: here, you eat nothing without paying."

What the party must have understood: the Chancery was stealing a god's heat; Grisaille was only a hand; someone higher up wants to open the door and needs them for it; three locks remain closed: the wood, in the heart of the Walking Forest, the ash, in the fire mountains to the south, and the hand, Escarbille's.

Rewards: in front of everyone, Crochetout presents the party with his own master's **gloves of thievery** (stat block "Gloves of Thievery"), "for honest folk who open the right doors"; the Locksmiths' Guild pays a hundred gold pieces to each for its restored honor; and what was taken from the Chancery (the wand of secrets, if nobody claims it). Grant level 5 to the party (`niveau`) at the end of this chapter: tier 2, "The Walking Forest", starts at level 5.

## Difficulty scaling

- **Three characters or fewer**: no gargoyle on the roof (it is asleep); at the Door of Seven, Mâchefer is a plain **tough** (stat block "Tough") and there are two more toughs, with no animated armor.
- **Four characters of level 4**: as written.
- **Five characters, or level 5**: a second **animated armor** at the Door of Seven, and two Chancery **guards** with Grisaille; the gargoyle also fights in the archives.
- If a fight goes badly through bad luck: Escarbille melts the cage's chain, and the cage drops onto the animated armor; or Martel the azer, who felt the Master beat stronger, bursts out of a duct shouting "Martel is coming!" and fights for the party for three rounds.

## Pacing

If after an hour of play the party hasn't got into the Chancery, simplify: the Chime's bell strikes midnight, the Hill's Dark Minute puts every light out, and the kitchen door is open. If they dawdle in the Chancery, the alarm bell rings and they have to go down. If the session must end before the Council, stop on the keys turning and Escarbille's departure; the Council opens the next session.
