# halxp-voice-gamemaster

**A voiced AI game master for tabletop RPG nights at home.** A language model (Claude) runs the game and **speaks** it: narration,
a distinct voice for every non-player character, music, ambience and sound effects. A shared screen shows a **tactical map** with 3D
figurines, spell areas and status effects; every player uses their own phone or laptop on the home wifi for their sheet, dice and
push-to-talk.

Compatible with the fifth edition rules (2024 revision), **free part only**: the System Reference Document 5.2.1 (see `NOTICE.md`).
Independent project, not affiliated with Wizards of the Coast.

> **Language.** The game was developed for a French family table: the screens, the game master and the adventures are in **French**
> today. **An English version is being made right now**, French kept, with a language choice for every table: first the game master's
> narration, voices and speech recognition, then the interface, the rules names and the adventures. Watch the repository for updates.

*Screenshots in English are coming with the English version.*

## What you get

- An original campaign in five chapters, *Les Trois Vagues*, and a short adventure to start, *Le Phare de Brumesel*.
- About twenty painted battle maps with objects to use (doors, chests, levers, braziers…), a world map and travel between places.
- Guided character creation on the SRD options, level-ups, inventory, spells.
- Fights on a grid: initiative and turns, actions, bonus actions and reactions held by the screen, 3D dice, concentration and death
  saving throws kept by the table itself (the GM narrates, the code keeps the rules).
- Status effects drawn on the figurines, spell and weapon effects, figurines left on the ground.

## Services used and what they cost

Everything runs on one PC at home (we use Windows with an NVIDIA card). Only the game master's brain and, if you want them, the
premium voices are paid; the rest is free or runs locally.

| Part | Service or model | Where it runs | Cost |
|---|---|---|---|
| Game master | Claude (Opus), through the Claude Code CLI or the Anthropic API | cloud | about **$3.5 to $6 per hour of play** at API prices (measured on 3 real family sessions; long fights cost more, the context grows). With the CLI on a Claude subscription it counts against your plan's usage instead of being billed. |
| GM and NPC voices | ElevenLabs (Flash v2.5), a different voice per character | cloud | about 27,000 characters per hour of play, **roughly $1 per hour** depending on your ElevenLabs plan |
| Voices, free option | Edge TTS | cloud | free |
| Players speaking | Whisper (faster-whisper) | your PC (GPU recommended) | free |
| Maps, portraits, props, 3D figurines | FLUX dev and TRELLIS through fal.ai | cloud | already made and included; making new ones costs about $0.03 to $0.05 per picture |
| Music, ambience, sound effects | ACE-Step, MusicGen, Stable Audio Open, AudioLDM2, ElevenLabs sound effects | made once | included |

**All in, with API keys: roughly $5 to $7 per hour of play**, almost all of it the language model.

## Install

> **With a coding agent** (Claude Code, Codex…): point it at [`AGENTS.md`](AGENTS.md). It holds the install steps with a
> check for each, how to extend the free rules with your own 2024 books for private use, and how to write or import adventures,
> campaigns and maps.

1. **Python 3.11 or newer**, then in this folder: `pip install -r requirements.txt`
2. **The game master**, one of:
   - **Claude Code** (the `claude` command-line program) signed in with **your own** Claude account: the default engine.
     Install it (https://docs.anthropic.com/claude-code) and run `claude` once to sign in.
   - **An Anthropic API key**, pay-per-use: create a `.credentials` file in this folder with the line `DND_ANTHROPIC_API_KEY=...`,
     and put `"moteur": "anthropic-api"` in `data/config.json`.
   Measured on our games with the Opus model: about 3 to 6 US dollars per hour of play at API prices.
3. **Voices**: Edge voices by default (free, online). For ElevenLabs voices, add `ELEVENLABS_API_KEY=...` to `.credentials`.
4. **Players speaking** instead of typing: Whisper runs on the machine, much faster with an NVIDIA graphics card.
5. **Playing in English**: put `"language": "en"` in `data/config.json`. The game master then narrates and voices everyone in English
   (English voices from `data/voices_en.json`) and understands players speaking English. The screens are still in French for now.

## Run

`python -m server.app` (or `start_table.bat` on Windows, `./start_table.sh` elsewhere).

The server prints two addresses: `https://localhost:8443/` on the machine, and `https://<wifi-address>:8443/` for phones and other
computers at home. The certificate is made on the spot: the browser warns the first time, accept it.

On the first screen: create the characters, pick an adventure, tick who plays on which screen, then « Commencer ».

## Contributing

Pull requests and issues are welcome: see [`CONTRIBUTING.md`](CONTRIBUTING.md) (SRD content only, small focused
changes, test on a scripted table first).

## Licences

- Code: MIT (`LICENSE`).
- Rules content: SRD 5.2.1, Creative Commons Attribution 4.0 (`NOTICE.md`).
- Pictures, maps and figurines were generated for this project (FLUX and TRELLIS through fal.ai); the adventures, the world and the
  characters are original.
- Sounds were generated for this project; a few were made with models for **non-commercial** use only, marked NC in `audio/LICENSES.md`.
- Fonts Sofia Sans Condensed and Spectral: SIL Open Font License. three.js: MIT.

---

## En français

Un maître du jeu tenu par une IA, qui **parle** la partie (narration, une voix par personnage, musique, ambiances, bruitages), avec une
**carte tactique** à figurines 3D sur l'écran commun et un téléphone par joueur sur le wifi de la maison. Règles de la 5e édition
(2024), partie libre seulement (SRD 5.2.1). Le jeu a été développé en français : écrans, MJ et aventures sont en français.

Installation : Python 3.11+, `pip install -r requirements.txt`, puis Claude Code connecté à **votre** compte (ou une clé d'API
Anthropic dans `.credentials`), et `python -m server.app`. Ouvrez l'adresse affichée sur l'ordinateur et sur les téléphones.
