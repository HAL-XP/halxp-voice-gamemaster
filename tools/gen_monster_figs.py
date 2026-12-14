"""Painted figurines for the monsters the adventures and contracts use most: for each, a round token picture (FLUX), a full-body
picture square to the viewer (FLUX), its model (TRELLIS), its entry in data/tokens.json (the types the GM may write in `type`, without
accents) and in web/art/fig/index.json under the token's picture. What already exists is kept, so the script can be run again after a
failure; delete a monster's fig_<id>.jpg and fig/<id>_peint.glb to paint it again.
Usage: python tools/gen_monster_figs.py [id ...]"""
import json, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import gen_art, gen_fig

ROOT = Path(__file__).resolve().parent.parent
ART = ROOT / "web" / "art"
TOKEN = (". circular token portrait for a tabletop RPG, the creature's head and upper body, centered, dark neutral background, painterly digital "
         "illustration, muted teal and slate palette with warm lantern rim light, high detail, no text, no frame")
TAIL = (", centered, plain flat light grey background, soft even studio light, no pedestal, no base, no text, no rider, "
        "realistic dark fantasy concept art, classic fantasy roleplaying rulebook illustration, detailed oil painting")
UPRIGHT = (", full-body creature illustration, whole body visible from head to feet, standing, seen straight from the front, body and face square "
           "to the viewer, looking at the viewer" + TAIL)
BEAST = (", full-body creature illustration, the whole creature visible from head to tail, standing on its feet on the ground, seen from the front "
         "and a little above, head and chest square to the viewer, looking at the viewer, the back and the tail visible behind it" + TAIL)

# id -> (types the GM may write, height in metres on the table, foe by default?, pose, the face, the whole figure)
MONSTERS = {
    "guenaude_verte": (["guenaude verte", "guenaude"], 1.75, True, UPRIGHT,
                       "A green hag, sickly green warty skin, long stringy black hair with moss, hooked nose, yellow eyes, cruel grin",
                       "a green hag, hunched old crone with sickly green warty skin, long stringy black hair tangled with moss and twigs, ragged dark shawl, long black claws"),
    "guenaude_nocturne": (["guenaude nocturne"], 1.75, True, UPRIGHT,
                          "A night hag, blue-black skin, wild white hair, small curved horns, burning red eyes, sharp teeth",
                          "a night hag, gaunt crone with blue-black skin, wild white hair, small curved horns, burning red eyes, tattered black robes, long claws, a dark gem pendant"),
    "geant_du_feu": (["geant du feu", "geant de feu"], 4.2, True, UPRIGHT,
                     "A fire giant, coal black skin, flaming orange beard and hair, heavy iron helmet, stern brutal face",
                     "a fire giant, massive muscular build, coal black skin, a beard and hair of living orange flame, heavy blackened iron plate armour, a huge greatsword held point down in both hands"),
    "geant_des_collines": (["geant des collines", "geant"], 4.0, True, UPRIGHT,
                           "A hill giant, ruddy coarse face, small dull eyes, matted brown hair, crude hide collar",
                           "a hill giant, a huge brutish giant man, ruddy skin, matted brown hair, fully dressed in a long crude hide tunic, a fur cloak and leather boots, a tree-trunk club in one hand"),
    "ogre": (["ogre"], 2.8, True, UPRIGHT,
             "An ogre, brutish lumpy face, underbite with tusks, greasy hair, small mean eyes",
             "an ogre, huge brutish humanoid, big belly, greasy hair, crude hide loincloth and fur mantle, a heavy wooden greatclub held in both hands"),
    "troll": (["troll"], 2.9, True, UPRIGHT,
              "A troll, rubbery mottled green skin, long hooked nose, tangled black hair, black eyes, long fangs",
              "a troll, tall gangly creature with rubbery mottled green skin, very long arms, long clawed fingers, tangled black hair, hunched forward, scraps of hide"),
    "ame_en_peine": (["ame en peine", "ame en peine spectrale"], 1.95, True, UPRIGHT,
                     "A wraith, a hooded shadowy figure of black tatters, two cold glowing eyes in the dark hood, no visible face",
                     "a wraith, a tall hooded spectral figure of torn black robes that fade into dark smoke at the bottom, two glowing pale eyes in the hood, long ghostly clawed hands"),
    "worg": (["worg"], 1.4, True, BEAST,
             "A worg, a huge evil wolf, dark grey matted fur, burning yellow eyes, snarling fangs",
             "a worg, a huge evil wolf bigger than a horse foal, dark grey matted fur, burning yellow eyes, snarling fangs, four legs on the ground"),
    "hibours": (["hibours", "ours hibou"], 2.3, True, UPRIGHT,
                "An owlbear, a great owl's head with a hooked beak and round angry eyes, brown feathers turning into fur",
                "an owlbear, a huge bear body with brown fur and feathers, a great owl head with a hooked beak and round angry eyes, standing up on its hind legs, clawed forearms raised"),
    "loup_garou": (["loup garou", "lycanthrope"], 2.1, True, UPRIGHT,
                   "A werewolf, a wolf head with a snarling muzzle, grey fur, yellow eyes, ragged shirt collar",
                   "a werewolf in hybrid form, a tall muscular wolf-man with grey fur, a snarling wolf head, torn trousers, clawed hands, standing on two legs"),
    "salamandre": (["salamandre"], 2.4, True, UPRIGHT,
                   "A salamander, a serpentine fire creature, red and orange scales, a fin of flames along the head, burning eyes",
                   "a salamander, the upper body of a fiery humanoid with red and orange scales on a coiled long snake tail resting on the ground, rearing upright, a spear held in both hands, small flames along the back"),
    "golem_de_pierre": (["golem de pierre", "golem"], 3.2, True, UPRIGHT,
                        "A stone golem, a carved grey granite head with blank glowing rune eyes",
                        "a stone golem, a huge humanoid statue of carved grey granite blocks, heavy fists, runes carved on the chest, standing still"),
    "golem_de_fer": (["golem de fer"], 3.6, True, UPRIGHT,
                     "An iron golem, a dark iron helmet-like head, a glowing slit of fire for eyes",
                     "an iron golem, a huge humanoid of riveted dark iron plates like an animated armour giant, glowing fire inside the chest seams, heavy fists"),
    "vouivre": (["vouivre", "wyverne"], 2.8, True, BEAST,
                "A wyvern, a long dragon-like head with a narrow toothy jaw, dark green and brown scales, yellow eyes",
                "a wyvern, a two-legged dragon with brown and dark green scales, leathery wings folded against the body, standing on its two clawed legs, a long tail with a barbed stinger curled up"),
    "sylvanien": (["sylvanien", "treant", "arbre ancien"], 4.5, False, UPRIGHT,
                  "A treant, an ancient tree with a wise face in its bark, mossy brows, leaves for hair",
                  "a treant, a huge ancient walking oak tree in a humanoid shape, a wise face in the bark, branch arms, root feet, green leaves on its crown, moss on the trunk"),
    "arbre_eveille": (["arbre eveille", "arbre anime"], 3.2, True, UPRIGHT,
                      "An awakened tree, a twisted tree with an angry knotted face in the bark",
                      "an awakened tree, a gnarled walking tree with twisted branch arms and root feet, an angry knotted face in the bark, sparse autumn leaves"),
    "araignee_geante": (["araignee geante", "araignee"], 1.1, True, BEAST,
                        "A giant spider, many glinting black eyes, hairy black and brown body, dripping fangs",
                        "a giant spider, a huge hairy black and brown spider standing on its eight legs on the ground, many glinting eyes, fangs"),
    "griffon": (["griffon"], 2.0, True, BEAST,
                "A griffon, an eagle head with a golden beak, white and brown feathers, fierce eyes",
                "a griffon, the head, wings and front talons of a great eagle and the body of a lion, tawny fur and brown feathers, wings folded on its back, standing on four legs"),
    "hippogriffe": (["hippogriffe"], 1.9, True, BEAST,
                    "A hippogriff, an eagle head with a hooked beak, grey and white feathers, proud eyes",
                    "a hippogriff, the head, wings and front talons of an eagle and the body of a horse, grey feathers and a dappled grey horse body, wings folded on its back, standing on four legs"),
    "licorne": (["licorne"], 1.9, False, BEAST,
                "A unicorn, a noble white horse head with a single spiralled ivory horn, silver mane, gentle eyes",
                "a unicorn, a noble pure white horse with a single long spiralled ivory horn on its forehead, silver mane and tail, cloven hooves, standing on four legs"),
    "pegase": (["pegase"], 1.9, False, BEAST,
               "A pegasus, a noble white horse head, white mane, feathered wings behind",
               "a pegasus, a noble white horse with great white feathered wings folded along its sides, white mane and tail, standing on four legs"),
    "jeune_dragon_vert": (["jeune dragon vert", "dragon vert"], 3.0, True, BEAST,
                          "A young green dragon, a horned head with a frilled crest, emerald scales, slit yellow eyes, sly grin",
                          "a young green dragon, emerald green scales, a crest of horns and a frill along the head and neck, wings folded against its body, sitting upright on its haunches with its head raised, a long tail curled around its feet"),
    "jeune_dragon_rouge": (["jeune dragon rouge", "dragon rouge", "dragon"], 3.4, True, BEAST,
                           "A young red dragon, a horned head with swept-back horns, crimson scales, burning orange eyes, smoke from the nostrils",
                           "a young red dragon, crimson scales, swept-back horns, wings folded against its body, sitting upright on its haunches with its head raised, a long tail curled around its feet"),
    "chimere": (["chimere"], 2.0, True, BEAST,
                "A chimera, a lion head roaring beside a goat head and a dragon head",
                "a chimera seen straight from the front, a big lion body standing on four legs, three heads side by side growing from its shoulders, all facing the viewer: in the middle a maned lion head, on its left a black horned goat head on a thick neck, on its right a red dragon head on a scaly neck, small leathery wings folded on its back"),
    "harpie": (["harpie"], 1.6, True, UPRIGHT,
               "A harpy, a wild woman's face with tangled dark hair, cruel eyes, feathered shoulders",
               "a harpy, the upper body of a wild haggard woman with tangled dark hair and the wings, legs and talons of a vulture, wings folded, standing on its talons"),
    "hobgobelin": (["hobgobelin"], 1.85, True, UPRIGHT,
                   "A hobgoblin soldier, orange-red skin, flat face, yellow eyes, iron helmet",
                   "a hobgoblin soldier, disciplined militaristic humanoid with orange-red skin and a flat face, dark red lacquered scale armour, a longsword in hand and a round shield on the arm"),
    "gobelin": (["gobelin"], 1.2, True, UPRIGHT,
                "A goblin, small green-skinned face, big pointed ears, wide mouth with sharp teeth, beady yellow eyes",
                "a goblin, small scrawny green-skinned humanoid with big pointed ears and a wide toothy grin, ragged leather armour, a short curved scimitar in one hand and a small wooden shield"),
    "gobelours": (["gobelours"], 2.1, True, UPRIGHT,
                  "A bugbear, a hairy bear-like goblinoid face, flat nose, small ears, sharp teeth",
                  "a bugbear, a tall hairy goblinoid with coarse brown fur, a bear-like face, long arms, hide armour, a spiked morningstar in one hand"),
    "gnoll": (["gnoll"], 2.1, True, UPRIGHT,
              "A gnoll, a hyena head with spotted fur, bared fangs, mad eyes",
              "a gnoll, a tall lanky savage humanoid with the head of a spotted hyena (short blunt muzzle, round ears, dark spots on dirty yellow-grey fur), a ragged black mane down the neck, hunched, crude leather armour with bone trinkets, a spear in hand"),
    "bulette": (["bulette"], 1.9, True, BEAST,
                "A bulette, an armoured shark-like head with a huge toothy jaw, blue-grey plates",
                "a bulette, a huge burrowing beast like an armoured land shark, thick blue-grey armour plates, a big dorsal fin, a huge toothy jaw, four short powerful clawed legs"),
    "vampire": (["vampire"], 1.85, True, UPRIGHT,
                "A vampire lord, pale aristocratic face, swept-back black hair, red eyes, fangs, high collar",
                "a vampire lord, pale aristocratic man with swept-back black hair, red eyes, a long black coat with a high-collared crimson-lined cape, elegant dark doublet, clawed pale hands"),
    "armure_animee": (["armure animee", "armure vivante"], 1.85, True, UPRIGHT,
                      "An animated armour, an empty knight's helmet, darkness behind the visor, a faint blue glow",
                      "an animated suit of armour, an empty full plate knight armour standing on its own, dark gaps between the plates, a faint blue glow inside the visor, a longsword in hand"),
    "necrophage": (["necrophage", "revenant"], 1.85, True, UPRIGHT,
                   "A wight, a withered undead warrior face, grey dried skin, glowing cold eyes, a rusted helmet",
                   "a wight, a withered undead warrior with grey dried skin, glowing cold eyes, rusted chain mail and a torn dark cloak, a notched longsword in hand"),
    "tertre_errant": (["tertre errant"], 2.4, True, UPRIGHT,
                      "A shambling mound, a heap of rotting vines and moss with no face, dripping",
                      "a shambling mound, a huge lumbering humanoid heap of rotting vines, roots, moss and swamp weeds, two thick vine arms, no face"),
    "gargouille": (["gargouille"], 1.9, True, UPRIGHT,
                   "A gargoyle, a grey stone demon face with horns, fanged grin, blank eyes",
                   "a gargoyle, a grey stone winged demon with horns, a fanged grin, stone wings folded on its back, clawed hands and feet, standing"),
    "chien_de_l_enfer": (["chien de l'enfer", "molosse infernal", "chien infernal"], 1.3, True, BEAST,
                         "A hell hound, a black hound head with glowing ember eyes, smoke and sparks from its jaws",
                         "a hell hound, a big black hound with smouldering red cracks in its fur, glowing ember eyes, smoke from its jaws, four legs on the ground"),
    "squelette": (["squelette"], 1.8, True, UPRIGHT,
                  "A skeleton warrior, a grinning skull with faint lights in the sockets, a rusty helmet",
                  "a skeleton warrior, a human skeleton of yellowed bones, a rusty open helmet, scraps of chain mail, a rusty shortsword in hand and a battered round shield"),
}
CALLS = {"flux": 0, "trellis": 0}


def one(name):
    types, height, foe, pose, face, body = MONSTERS[name]
    try:
        if not (ART / f"tok_{name}.jpg").exists():
            gen_art.generate(f"tok_{name}", 512, 512, face + TOKEN); CALLS["flux"] += 1
        if not (ART / f"fig_{name}.jpg").exists():
            gen_art.generate(f"fig_{name}", 768, 1024, body + pose); CALLS["flux"] += 1
            if (ART / f"fig_{name}.jpg").stat().st_size < 100_000:          # the painter's safety check sends back a black picture
                (ART / f"fig_{name}.jpg").unlink()
                raise RuntimeError("black picture from the safety check")
        if not (ART / "fig" / f"{name}_peint.glb").exists():
            gen_fig.generate(name); CALLS["trellis"] += 1
        return name, None
    except Exception as e:
        return name, f"{type(e).__name__}: {e}"


if __name__ == "__main__":
    names = sys.argv[1:] or list(MONSTERS)
    with ThreadPoolExecutor(4) as pool:
        done = list(pool.map(one, names))
    cat_path, index_path = ROOT / "data" / "tokens.json", ART / "fig" / "index.json"
    cat, index = json.loads(cat_path.read_text(encoding="utf-8")), json.loads(index_path.read_text(encoding="utf-8"))
    for name, error in done:
        if error:
            print(f"FAILED {name}: {error}", flush=True)
            continue
        types, height, foe, *_ = MONSTERS[name]
        picture = f"tok_{name}.jpg"
        for t in types:
            cat["types"][t] = picture
            if not foe and t not in cat["neutres"]:
                cat["neutres"].append(t)
        index[picture] = {"file": f"{name}_peint.glb", "h": height, "turn": index.get(picture, {}).get("turn", 0.0)}          # a turn set by hand is kept
    cat_path.write_text(json.dumps(cat, ensure_ascii=False, indent=1), encoding="utf-8")
    index_path.write_text(json.dumps(index, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"CALLS flux={CALLS['flux']} trellis={CALLS['trellis']}", flush=True)
    print(f"RESULT {sum(1 for _, e in done if not e)}/{len(done)}", flush=True)
