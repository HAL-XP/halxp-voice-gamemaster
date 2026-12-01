# What's new

Newest first. Each entry is also a release on GitHub (Releases, on the right of the repository page).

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
