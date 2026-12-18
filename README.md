# halxp-voice-gamemaster

**A voiced AI game master for tabletop RPG nights.** A language model (Claude) runs the game and **speaks** it: narration, a voice
for every character met, music, ambience and sound effects. A shared screen shows the **tactical map** with 3D figurines; each player
has their own phone or laptop for the sheet, the dice and push-to-talk. Play **at home** on the wifi, or **online** on your own
server, whenever you like.

Fifth edition rules (2024 revision), **free part only**: the System Reference Document 5.2.1 (`NOTICE.md`). Also **Pathfinder Second
Edition** (Remaster, ORC License). English and French. Independent project, not affiliated with Wizards of the Coast or Paizo.

[![Watch the two-minute demo, sound on: a player types what her wizard does, the game master answers aloud, a d20 thrown on the map, a Fire Bolt, a critical hit](docs/screenshots/demo_poster.jpg)](https://hal-xp.github.io/halxp-voice-gamemaster/screenshots/demo.mp4)

**▶ [Watch the two-minute demo](https://hal-xp.github.io/halxp-voice-gamemaster/screenshots/demo.mp4)** (sound on) ·
**🎲 [Play a ten-minute demo in your browser](https://hal-xp.github.io/halxp-voice-gamemaster/play/)**, no install (scripted game
master, the real table's map, figurines, dice and trap; [en français](https://hal-xp.github.io/halxp-voice-gamemaster/play/?lang=fr)).

🆕 [What's new](CHANGELOG.md) (latest: [0.16.0](https://github.com/HAL-XP/halxp-voice-gamemaster/releases/tag/v0.16.0), people placed on the map when the game master names them, figurines that match each map's painting) · 💬 [Discussions](https://github.com/HAL-XP/halxp-voice-gamemaster/discussions)
for questions and play reports, Issues for bugs · ⭐ Star it to follow: our own table plays it, and the project grows with it.

![A player's screen: her character sheet on the left, and the d20 the game master asked for, ready to throw on the map](docs/screenshots/roll.jpg)

<p>
<img src="docs/screenshots/phone_map.jpg" width="260" alt="On a phone: the map with the figurines, the game master's narration under it, push-to-talk, and the tabs Map, Sheet, Dice, Log">
<img src="docs/screenshots/phone_sheet.jpg" width="260" alt="On a phone: the character sheet open as a drawer over the map, on the spells, with the spell slots left">
<img src="docs/screenshots/phone_crit.jpg" width="260" alt="On a phone, in a fight: a natural twenty, and the two d8 of the doubled damage rolling on the map">
</p>

## What you get

- **The game master tells, the table keeps the rules.** Hit points, conditions, turns, whether an attack hits, the monsters' dice,
  rests, checks against a DC, coins and items are held by the code; the game master narrates and may overrule. Each part can be
  switched off in Settings.
- **Original adventures**: an open world shared by every table, ten one-shots and three campaigns (below), in English and French.
- **145 painted battle maps** with doors, chests, levers, traps and secret doors to find, interiors for every building, road maps
  for the journeys, and a world map to travel on.
- **Your characters**: guided creation, level-ups from 1 to 20, spells and inventory, a painted portrait and a 3D figurine made
  from a few words. One sheet per character, the same on every table.
- **Voices and music you choose**: free voices or ElevenLabs, each passing character cast from a description you can rewrite;
  music and ambience that follow the scene.
- **The room's lights follow the story** (WiZ smart bulbs), and put back as they were when the game ends.
- **On a phone**: the map, the sheet and the dice on their own tabs, dice thrown with a flick; the table installs as an app.
- **Pathfinder Second Edition (beta, `DND_PF2=1`)**: eight classes from level 1 to 20, the three actions, degrees of success and
  conditions with values held by the code, in the books' own words.

![The fifteen conditions of the rules landing one by one on the figurines](docs/screenshots/conditions.gif)

## Adventures

All original. Full descriptions in [`ADVENTURES.md`](ADVENTURES.md).

![The world map of the open world, Les Terres: a coast of lighthouses, the green kingdom of the Val-Royal in the north, snowy passes, a red forest, a volcano and salt marshes in the south](docs/screenshots/world_map.jpg)

<img src="docs/screenshots/campaign_crown.jpg" width="270" alt="The Crown of Aubry: banners and knights at the lists below the castle of Highwall"> <img src="docs/screenshots/campaign_ember.jpg" width="270" alt="The Ember Beneath: the city of a thousand locks at dusk, its square lit by lanterns"> <img src="docs/screenshots/campaign_waves.jpg" width="270" alt="The Three Waves: a muddy road along the cliffs, smoke rising from the bay">

*The open world's map, and the three campaigns: The Crown of Aubry, The Ember Beneath, The Three Waves.*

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

In Pathfinder too: *The Lighthouse of Mistsalt*, *Master Cadran's Clock*, *The Hollow Moon Market*, *The Ember Beneath* 1 and 2.

<img src="docs/screenshots/battle_map.jpg" width="540" alt="A battle map in the aerial style: the great hall of Highwall seen from above, long tables set for a feast, a hearth, the stair to the cellars">

## Play at home, or online

**At home**: one PC runs the table; phones and computers on the same wifi join it. No accounts.

**Online, on your own server** (a small rented Linux server): everyone plays from anywhere, at any time. Each player signs in and has
their own characters; besides the group's table, each one can **play alone** on their own table between two evenings; everyone
shares **one open world**, so what a player did alone is true at the group's table too. `deploy/install.sh` sets the server up and
`tools/cloud_push.sh` updates it (never during a game); the room's lights stay at home through a small relay (`tools/lights_relay.py`).

## What it costs

Only the game master's model and, if you want them, premium voices are paid; the rest is free or runs locally.

| Part | Service | Cost |
|---|---|---|
| Game master | Claude (Sonnet or Opus), Claude Code CLI or Anthropic API | about **$1.5 to $2.5 per hour of play** with Sonnet at API prices (twice with Opus); on a Claude subscription through the CLI, it counts against your plan instead |
| Voices | ElevenLabs Flash v2.5, or Edge voices for free | **about $1 per hour** with ElevenLabs |
| Players speaking | Whisper, on your machine (NVIDIA card recommended) | free |
| Maps, portraits, figurines | FLUX and TRELLIS through fal.ai | included; new ones about $0.03 to $0.05 each |
| Music, ambience, sounds | generated once | included |

**All in, with API keys: roughly $2.5 to $3.5 per hour of play.**

## Install and run

> **With a coding agent** (Claude Code, Codex…): point it at [`AGENTS.md`](AGENTS.md): install steps with a check for each, accounts
> for a server, your own 2024 books for private use, writing or importing adventures and maps.

1. **Python 3.11+**, then `pip install -r requirements.txt`.
2. **The game master**: Claude Code (`claude`, signed in with your own account, the default), or an Anthropic API key in a
   `.credentials` file (`DND_ANTHROPIC_API_KEY=...`) with `"engine": "anthropic-api"` in `data/config.json`.
3. **Optional**: `ELEVENLABS_API_KEY=...` in `.credentials` for ElevenLabs voices; `"language": "en"` or `"fr"` in `data/config.json`.
4. **Run** `python -m server.app` (or `start_table.bat` / `./start_table.sh`). Open `https://localhost:8443/` on the PC and
   `https://<wifi-address>:8443/` on the phones; accept the browser's warning once (the microphone needs HTTPS).

## Contributing

Pull requests and issues are welcome: see [`CONTRIBUTING.md`](CONTRIBUTING.md) (SRD content only, small focused changes, test on a
scripted table first).

## Licences

- Code: GNU AGPL v3 (`LICENSE`); whoever runs a changed version for others, online included, publishes its source. A commercial
  licence is available from the maintainer: contact@bluehairlabs.com.
- Original content (adventures, maps, pictures, figurines, music): CC BY-NC-SA 4.0 (`LICENSE-CONTENT.md`).
- Rules: SRD 5.2.1, CC BY 4.0; Pathfinder rules (`data/pf2/`): ORC License, Player Core, GM Core, Monster Core (`NOTICE.md`).
  Pathfinder is a trademark of Paizo Inc.; this project is not published, endorsed, or specifically approved by Paizo Inc.
- Pictures and figurines were generated for this project (FLUX, TRELLIS); a few sounds were made with models for non-commercial use
  only, marked NC in `audio/LICENSES.md`. Fonts: SIL Open Font License; three.js: MIT.
