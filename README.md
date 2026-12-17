# halxp-voice-gamemaster

**A voiced AI game master for tabletop RPG nights at home.** A language model (Claude) runs the game and **speaks** it: narration,
a distinct voice for every non-player character, music, ambience and sound effects. A shared screen shows a **tactical map** with 3D
figurines, spell areas and conditions; every player uses their own phone or laptop on the home wifi for their sheet, dice and
push-to-talk. Any number of players and characters, on any number of devices: one player can run several characters, several
players can share one screen, and the shared screen can be a TV that only shows the map.

**English and French.** Each table plays in one language (the game master's narration, the voices, speech recognition and the
adventures follow it), and each player picks the language of their own screen in Settings. Rules terms are the official English
words of the System Reference Document, distances in feet on an English screen. The game was first developed for a French family
table, so French is complete too.

Compatible with the fifth edition rules (2024 revision), **free part only**: the System Reference Document 5.2.1 (see `NOTICE.md`).
Independent project, not affiliated with Wizards of the Coast.

**Pathfinder Second Edition too (beta)**: the Remaster rules under the ORC License, with a character creation that guides you step
by step (and can choose for you), level-ups to 5, *Monster Core* creatures, traps played with Pathfinder's saves and five adventures,
in English and French. Start the server with `DND_PF2=1` to offer it when a table is made. Pathfinder is a trademark of Paizo Inc.; this project is not published, endorsed, or specifically approved by Paizo Inc.

[![Watch the two-minute demo, sound on: a player types what her wizard does, the game master answers aloud, a d20 thrown on the map, a Fire Bolt, a critical hit](docs/screenshots/demo_poster.jpg)](https://hal-xp.github.io/halxp-voice-gamemaster/screenshots/demo.mp4)

**▶ [Watch the two-minute demo](https://hal-xp.github.io/halxp-voice-gamemaster/screenshots/demo.mp4)** (sound on: voices, music, dice).

**🎲 [Play a ten-minute demo in your browser](https://hal-xp.github.io/halxp-voice-gamemaster/play/)**: no install, nothing to pay. Its game master
follows a script (recorded voices); the map, the figurines, the 3D dice, the fog, the light and the trap are the real table's.
Install it (below) to play with the real AI game master. Also in French: **[jouer la démo en français](https://hal-xp.github.io/halxp-voice-gamemaster/play/?lang=fr)**.

🆕 **What's new**: see [`CHANGELOG.md`](CHANGELOG.md) (latest: [0.15.0](https://github.com/HAL-XP/halxp-voice-gamemaster/releases/tag/v0.15.0): a new home page that starts from your characters and what you want to do, two taps to play alone, « Ready to play? » in three steps, and the table installs as an app).

💬 **Questions, ideas, play reports**: [Discussions](https://github.com/HAL-XP/halxp-voice-gamemaster/discussions). Bugs go in Issues.

⭐ **Star the repository to follow it**: we keep adding content (adventures, maps, traps, interactive objects) and fixing bugs
as our own table plays.

![A player's screen: her character sheet on the left, and the d20 the game master asked for, ready to throw on the map](docs/screenshots/roll.jpg)

![The fifteen conditions of the rules landing one by one on the figurines: prone, grappled, deafened, blinded, charmed, frightened, poisoned, restrained, stunned, unconscious, invisible, incapacitated, paralyzed, petrified, exhaustion](docs/screenshots/conditions.gif)

**On a phone**: the map, the character sheet and the dice each on their own tab, the map zoomed with two fingers, and the dice thrown
with a flick of the finger.

<p>
<img src="docs/screenshots/phone_map.jpg" width="260" alt="On a phone: the map with the figurines, the game master's narration under it, push-to-talk, and the tabs Map, Sheet, Dice, Log">
<img src="docs/screenshots/phone_sheet.jpg" width="260" alt="On a phone: the character sheet open as a drawer over the map, on the spells, with the spell slots left">
<img src="docs/screenshots/phone_crit.jpg" width="260" alt="On a phone, in a fight: a natural twenty, and the two d8 of the doubled damage rolling on the map">
</p>

## Adventures

All original, in English and French. Full descriptions in [`ADVENTURES.md`](ADVENTURES.md).

![The world map of the open world, Les Terres: a coast of lighthouses, the green kingdom of the Val-Royal in the north, snowy passes, a red forest, a volcano and salt marshes in the south](docs/screenshots/world_map.jpg)

<img src="docs/screenshots/campaign_crown.jpg" width="270" alt="The Crown of Aubry: banners and knights at the lists below the castle of Highwall"> <img src="docs/screenshots/campaign_ember.jpg" width="270" alt="The Ember Beneath: the city of a thousand locks at dusk, its square lit by lanterns"> <img src="docs/screenshots/campaign_waves.jpg" width="270" alt="The Three Waves: a muddy road along the cliffs, smoke rising from the bay">

*The open world's map, and the three campaigns: The Crown of Aubry, The Ember Beneath, The Three Waves.*

<img src="docs/screenshots/battle_map.jpg" width="540" alt="A battle map in the aerial style: the great hall of Highwall seen from above, long tables set for a feast, a hearth, the stair to the cellars">

*One of the 145 battle maps, seen from above as the table shows it (the great hall of Highwall).*

| Adventure | Kind | Levels | Length | In one line |
|---|---|---|---|---|
| **The Lands: Between Adventures** | open world | 1-20 | 1 to 1.5 h per contract | A world map shared by every table, 67 contracts, rumours that lead to the adventures. |
| **The Lighthouse of Mistsalt** | one-shot | 1-3 | ~1 h | The lighthouse has been dark for three nights, and the fog does not lift. |
| **Master Cadran's Clock** | one-shot | 1-2 | ~2 h | At midnight the belfry strikes thirteen, and every clock in town stops. |
| **The Seal of Highwall** | one-shot | 1-2 | ~2 h | The kingdom's Great Seal has vanished on the eve of the Jubilee. |
| **The Hollow Moon Market** | one-shot | 3-5 | ~2 h | Six children have been asleep for a week, and nothing wakes them. |
| **The Hunt of the White Stag** | one-shot | 3-4 | ~2.25 h | The prince rode after the White Stag; his horse came home alone. |
| **The Watchers of Corbelle** | one-shot | 5-6 | ~2.5 h | Lights in an empty keep, and its mist coming down to the village. |
| **The Four Bells of Clearpeak** | one-shot | 6-8 | ~2 h | The monastery's bells are silent, and the storm will not leave the valley. |
| **The Siege of Fordkeep** | one-shot | 7-8 | ~3 h | A small castle, a stone bridge, a horde, one night to hold. |
| **The Fall of High Dawn** | one-shot | 10-12 | ~3 h | A flying city's three hundredth birthday, and at one in the morning it starts to fall. |
| **The Dream of Orogrand** | one-shot | 15-17 | ~3 h | Enter a sleeping titan's dream before someone steals its body. |
| **The Ember Beneath** | campaign, 16 chapters | 1-17 | 1-2 sessions per chapter | From a city of a thousand locks, through a walking forest, to the fire giants' court. Goes on to level 20. |
| **The Three Waves** | campaign, 5 chapters | 2-9 | 1-2 sessions per chapter | Letters under one seal, from a coastal village to the greatest lighthouse of the coast. |
| **The Crown of Aubry** | campaign, 8 chapters | 3-10 | 1-2 sessions per chapter | A sleeping queen, a forest closing its paths, and a crown that must be given, never taken. |

**In Pathfinder too (beta)**: *The Lighthouse of Mistsalt*, *Master Cadran's Clock*, *The Hollow Moon Market* and *The Ember
Beneath* chapters 1 and 2.

## What you get

- Original adventures (above): an open world, ten one-shots for levels 1 to 17 and three campaigns.
- Over a hundred painted battle maps with objects to use (doors, chests, levers, braziers…), a world map and travel between places.
- Guided character creation on the SRD options, level-ups, inventory, spells, a painted portrait and a 3D figurine made from a few
  words.

![The character editor on a computer: the portrait, the 3D figurine made for it, « Create portrait » open with a few words to describe the character, class, subclass, species and background](docs/screenshots/character_editor.jpg)

- Fights on a grid: initiative and turns, actions, bonus actions and reactions held by the screen, 3D dice, concentration and death
  saving throws kept by the table itself (the GM narrates, the code keeps the rules).
- Conditions drawn on the figurines, spell and weapon effects, figurines left on the ground.
- **Traps kept by the table**: the eight SRD traps (hidden pit, spiked pit, collapsing roof, falling net, fire-casting statue,
  poisoned darts, poisoned needle, rolling stone) laid on the maps, hidden until a Perception or Investigation check finds them.
  Walking onto one sets it off; the table asks the saving throw with its DC, rolls the damage and applies the condition, scaled to
  the party's level from 1 to 20. Secret doors and hidden chests are found the same way.
- **The room's lights follow the story**: the game master drives the real lamps of the room (WiZ smart bulbs on the home wifi,
  `data/lights.json`) with 13 moods (night outside, fog, tavern, campfire, torch, cave, tension, combat, ghost, lighthouse,
  dawn, darkness, and a lightning flash that comes back to the scene's light). The lamps are put back as they were when the game
  ends, and a switch in Settings leaves them alone. *Google Home support is coming.*
- **Pathfinder Second Edition (beta, `DND_PF2=1`)**: a table made with Pathfinder plays the Remaster rules: three actions and a
  reaction held by the screen, the multiple attack penalty, four degrees of success, conditions with values, Hero Points, dying
  kept by the table. Character creation from the *Player Core* options (7 ancestries, 40 backgrounds, 4 classes, 255 feats,
  153 spells) with a guide at each step that marks the advised choice and can fill in one step or all the rest; level-ups to 5.
- Settings per device: language, voice and music volumes, narration pace, microphone test, 3D dice, room lamp.

![Settings of a device: screen language, sound, narration pace, microphone, map, room lamp](docs/screenshots/settings.jpg)

- **Voices you choose** (Settings → Voices): free Edge voices or ElevenLabs with your key, the game master's own voice, and every
  voice for passing characters with a sample, an on/off switch and a description you can rewrite in your own words
  ("tired harbour guard, dry and curt"). The game master casts each character from those descriptions.

![Settings → Voices: the voice engine, the game master's voice, and the passing characters' voices with their descriptions, one rewritten](docs/screenshots/voices.jpg)

## Services used and what they cost

Everything runs on one PC at home (we use Windows with an NVIDIA card). Only the game master's brain and, if you want them, the
premium voices are paid; the rest is free or runs locally.

| Part | Service or model | Where it runs | Cost |
|---|---|---|---|
| Game master | Claude (Sonnet or Opus), through the Claude Code CLI or the Anthropic API | cloud | about **$1.5 to $2.5 per hour of play** with Sonnet at API prices, about twice that with Opus. Maps are sent only when the party is there, and 99% of the prompt is read from the prompt cache; a GM call costs about $0.016, against $0.04 before, when 3 real family sessions cost $3.5 to $6 an hour. Long fights cost more, the context grows; past a size it is summarised. With the CLI on a Claude subscription it counts against your plan's usage instead of being billed. |
| GM and NPC voices | ElevenLabs (Flash v2.5), a different voice per character | cloud | about 27,000 characters per hour of play, **roughly $1 per hour** depending on your ElevenLabs plan |
| Voices, free option | Edge TTS | cloud | free |
| Players speaking | Whisper (faster-whisper) | your PC (GPU recommended) | free |
| Maps, portraits, props, 3D figurines | FLUX dev and TRELLIS through fal.ai | cloud | already made and included; making new ones costs about $0.03 to $0.05 per picture |
| Music, ambience, sound effects | ACE-Step, MusicGen, Stable Audio Open, AudioLDM2, ElevenLabs sound effects | made once | included |

**All in, with API keys: roughly $2.5 to $3.5 per hour of play**, almost all of it the language model.

## Install

> **With a coding agent** (Claude Code, Codex…): point it at [`AGENTS.md`](AGENTS.md). It holds the install steps with a
> check for each, how to extend the free rules with your own 2024 books for private use, and how to write or import adventures,
> campaigns and maps.

1. **Python 3.11 or newer**, then in this folder: `pip install -r requirements.txt` (each package says why it is there).
2. **The game master**, one of:
   - **Claude Code** (the `claude` command-line program) signed in with **your own** Claude account: the default engine.
     Install it (https://docs.anthropic.com/claude-code) and run `claude` once to sign in.
   - **An Anthropic API key**, pay-per-use: create a `.credentials` file in this folder with the line `DND_ANTHROPIC_API_KEY=...`,
     and put `"engine": "anthropic-api"` in `data/config.json`.
3. **Voices**: Edge voices by default (free, online). For ElevenLabs voices, add `ELEVENLABS_API_KEY=...` to `.credentials`.
4. **Players speaking** instead of typing: Whisper runs on the machine, much faster with an NVIDIA graphics card.
5. **Language**: `"language": "en"` (or `"fr"`) in `data/config.json` sets the table's language: the game master narrates and voices
   everyone in it (English voices from `data/voices_en.json`), understands players speaking it, and plays the adventures written
   in it. Each player can still show their own screen in the other language (Settings, « Screen language »).
6. **Accounts are optional and off by default**: a table on the home wifi needs no sign-in at all. Google sign-in (and several
   tables on one server) only matters for a shared server: see `AGENTS.md`.

Settings use English names (`engine`, `rules`, `language`); the older French ones (`moteur`, `regles`) are still read.

## Run

`python -m server.app` (or `start_table.bat` on Windows, `./start_table.sh` elsewhere).

The server prints two addresses: `https://localhost:8443/` on the machine, and `https://<wifi-address>:8443/` for phones and other
computers at home. The certificate is made on the spot (browsers only allow the microphone on HTTPS pages): the browser warns the
first time, accept it.

On the first screen: make the characters, then « Ready to play? » (who plays, what, sound) and the game starts.

## Play at home, or online whenever you like

**At home**: one PC runs the table, phones and computers on the same wifi join it. No accounts, nothing to install on the phones.

**Online, on your own server**: put the table on a small rented Linux server (Ubuntu 24.04) with its own address and a real
certificate, and everyone plays from anywhere, at any time:
- each player signs in (Google) and has **their own characters**, one sheet each, the same on every table;
- several tables on one server: the family's evening table, and **a table of your own** to play your character alone, between
  two evenings, with « Play alone » on the home page;
- everyone shares **one open world**: what a player did alone (a village freed, a contract done) is true at the family table too,
  and the characters come back to the group stronger;
- the table installs as an app on the phones.

`deploy/install.sh` sets the server up (Python, the voices, Caddy for the certificate, a service that keeps the table running) and
`tools/cloud_push.sh` sends the table to it and updates it, never while a game is going on. Turn the accounts on there: see
`AGENTS.md`. The lights of the room stay at home, through a small relay on a home PC (`tools/lights_relay.py`).

## Contributing

Pull requests and issues are welcome: see [`CONTRIBUTING.md`](CONTRIBUTING.md) (SRD content only, small focused
changes, test on a scripted table first).

## Licences

- Code: GNU AGPL v3 (`LICENSE`). Anyone may use, change and share it; whoever runs a changed version for others, online
  included, must publish its source under the same licence. A commercial licence is available from the maintainer.
- Original content (adventures, campaigns, maps, pictures, figurines, music): CC BY-NC-SA 4.0 (`LICENSE-CONTENT.md`).
- Rules content: SRD 5.2.1, Creative Commons Attribution 4.0 (`NOTICE.md`).
- Pathfinder rules data (`data/pf2/`): ORC License, Pathfinder Player Core, GM Core and Monster Core (ORC Notice in `NOTICE.md`).
- Pictures, maps and figurines were generated for this project (FLUX and TRELLIS through fal.ai); the adventures, the world and the
  characters are original.
- The demo video is a screen recording of the table (scripted game master); its voices are ElevenLabs voices, its music ACE-Step (MIT).
- Sounds were generated for this project; a few were made with models for **non-commercial** use only, marked NC in `audio/LICENSES.md`.
- Fonts Sofia Sans Condensed and Spectral: SIL Open Font License. three.js: MIT.
