#!/usr/bin/env bash
# Art for "Le Phare de Brumesel": one top-down map per place and one portrait per NPC. Skips files that exist.
cd "$(dirname "$0")/.."
MAP="Flat 2D top-down battle map for a tabletop RPG virtual tabletop, strict orthographic bird's-eye view looking straight down at 90 degrees, no perspective, no horizon, like a Dungeondraft battlemap. Night, cold moonlight, light mist. Hand-painted digital illustration, muted teal and slate palette, high detail, no text, no grid lines, no characters, no border."
TOK="circular token portrait for a tabletop RPG, head and shoulders, centered, dark neutral background, painterly digital illustration, muted teal and slate palette with warm lantern rim light, high detail, no text, no frame"
gen() { ls web/art/$1.* >/dev/null 2>&1 && return; python tools/gen_art.py "$@" & }
gen map_village 1536 1024 "$MAP A small fishing village quay seen from above: wet cobblestone waterfront, a wooden pier, two wrecked rowing boats on the shingle, stacked crates and fishing nets, slate rooftops of three cottages along the top edge, dark harbour water along the bottom edge."
gen map_taverne 1536 1024 "$MAP Interior of a fishermen's tavern seen from above with the roof removed: wooden plank floor, a long bar counter along one wall with barrels behind it, a large stone fireplace with glowing embers, six round tables with stools, a door on the left wall, a small back room. Warm firelight inside, stone walls around."
gen map_phare_bas 1536 1024 "$MAP Ground floor of a round stone lighthouse seen from above with the roof removed: a circular room inside thick stone walls, a ransacked keeper's bedroom with an overturned bed, a desk with scattered papers, a wooden trapdoor in the floor, the first steps of a spiral staircase along the wall, a heavy door. Outside the wall, wet rock and grass."
gen map_phare_haut 1536 1024 "$MAP Top of a lighthouse seen from above: a circular lantern room with a huge brass and glass lamp mechanism in the centre, an iron walkway gallery all around with a railing broken on one side, the top of a spiral staircase, sea far below around the tower."
gen map_grotte 1536 1024 "$MAP A sea cave seen from above with the ceiling removed: a pebble beach inside the cave, a moored rowing boat at a rock ledge, stacked looted crates and oil barrels, lanterns on the ground, dark tidal water filling the right side and flowing out through a cave mouth, rough rock walls, stairs carved in the rock on the left."
gen tok_maelle 512 512 "A young woman mayor of a fishing village, tired determined face, brown hair in a practical braid, wool coat, holding a lantern. $TOK"
gen tok_corentin 512 512 "A thin nervous fourteen year old boy, lighthouse keeper's apprentice, messy sandy hair, oversized wool sweater, an iron key on a cord around his neck. $TOK"
gen tok_ysolde 512 512 "A warm smiling tavern keeper woman in her forties, auburn hair pinned up, green wool shawl, shrewd eyes. $TOK"
gen tok_gwenael 512 512 "The ghost of an old lighthouse keeper, translucent pale blue, white beard, oilskin coat, sad hollow eyes, faint glow. $TOK"
gen tok_bandit 512 512 "A rough coastal wrecker bandit man, stubble, wet leather coat, hood, a cudgel on his shoulder, hard stare. $TOK"
gen tok_malfrat 512 512 "A big brutal thug, broken nose, shaved head, heavy patched coat, scarred knuckles. $TOK"
gen tok_goule 512 512 "A ghoul, gaunt grey skin, sharp teeth, sunken yellow eyes, ragged sailor clothes, eerie not gory. $TOK"
gen tok_inconnu 512 512 "A cloaked hooded stranger whose face is hidden in shadow. $TOK"
wait
ls web/art | grep -v prompt
