"""Painted figurines for the portraits the table uses: one full-body picture per portrait (FLUX), then its model (TRELLIS), then its
line in web/art/fig/index.json. What already exists is kept, so the script can be run again after a failure.
Usage: python tools/gen_figs_batch.py [name ...]"""
import json, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import gen_art, gen_fig

ART = Path(__file__).resolve().parent.parent / "web" / "art"
STYLE = (", full-body character illustration, whole body visible from head to feet, standing, seen straight from the front, body and face square to the viewer, looking at the viewer, centered, "
         "realistic anatomy and natural lifelike proportions, small head, long legs, plain flat light grey background, soft even studio light, "
         "no pedestal, no text, realistic dark fantasy concept art, classic fantasy roleplaying rulebook illustration, detailed oil painting")
FACE = (". circular token portrait for a tabletop RPG, head and shoulders, centered, dark neutral background, painterly digital illustration, "
        "muted teal and slate palette with warm lantern rim light, high detail, no text, no frame")

# name -> (portrait files it stands for, height in metres, what it shows)
FIGS = {
    "guerrier": (["pj_guerrier.jpg"], 1.8, "a bearded human warrior in chain mail and plate, a red cloak, a longsword in one hand and a round shield on the other arm"),
    "noye": (["tok_zombie.jpg"], 1.7, "a drowned undead fisherman, bloated grey skin, seaweed and a torn oilskin coat, arms hanging, head tilted"),
    "clerc": (["pj_clerc.jpg"], 1.45, "an old dwarf cleric man, long grey braided beard, hooded robe, a holy symbol on a chain, a mace in one hand and a round shield in the other"),
    "roublarde": (["pj_roublarde.jpg"], 1.7, "a human rogue woman, black bob haircut, dark leather hood and armour, a dagger in each hand, ready stance"),
    "occultiste_tieffelin": (["pj_occultiste_tieffelin.jpg"], 1.8, "a tiefling warlock man, ash grey skin, ram horns, a tail, long charcoal coat with a high collar, one raised hand holding a small green flame"),
    "paladin": (["pj_paladin.jpg"], 1.8, "a paladin woman with dark skin and close braids, polished plate armour with a sun emblem, longsword in hand and a shield on the arm"),
    "magicien": (["pj_magicien.jpg"], 1.75, "a middle-aged human wizard man, neat grey goatee, round spectacles, deep green robe with a high collar, a wooden staff in one hand and an open book in the other"),
    "artificier": (["pj_artificier.jpg"], 1.7, "a human artificer woman in her thirties, leather apron over a padded coat, brass goggles on her forehead, a big wrench in one hand and a small clockwork device in the other"),
    "barde": (["pj_barde.jpg"], 1.75, "a charming human bard man, curly dark hair, a feathered cap, colourful doublet, playing a lute, a rapier at the belt"),
    "roublard": (["pj_roublard.jpg"], 1.7, "a lean adult rogue man in his thirties, short tousled brown hair, stubble, teal hood, dark leather armour with a strap across the chest, a short sword in one hand and a dagger in the other, ready stance"),
    "ensorceleuse": (["pj_ensorceleuse.jpg"], 1.75, "a tiefling sorceress with pale violet skin, two small curved horns and a tail, long white hair, dark travelling cloak, a warm ember of magic floating above one open hand"),
    "barbare": (["pj_barbare.jpg"], 2.2, "a huge barbarian man, wild red beard and braids, fur mantle, bare arms with blue war paint, a great axe held in both hands"),
    "moine": (["pj_moine.jpg"], 1.65, "a human monk woman, shaved head, simple saffron and grey wraps, barefoot, a quarterstaff held in a martial stance"),
    "druide": (["pj_druide.jpg"], 1.7, "a half-elf druid woman, tangled brown hair with leaves and feathers, moss green cloak, a gnarled wooden staff, a sickle at the belt"),
    "rodeur": (["pj_rodeur.jpg"], 1.8, "a wood elf ranger man, long dark hair, green hooded cloak, leather armour, a longbow in hand and a quiver on the back"),
    "occultiste": (["pj_occultiste.jpg"], 1.8, "a pale human warlock man, slicked black hair, long dark high-collared coat, a thin rod in one hand, violet light around the other hand"),
    "bandit": (["tok_bandit.jpg"], 1.75, "a rough coastal wrecker bandit man, stubble, wet leather coat with a hood, a cudgel in one hand and a lantern hook at the belt"),
    "goule": (["tok_goule.jpg"], 1.7, "a ghoul, gaunt grey skin, long claws, sharp teeth, sunken yellow eyes, ragged sailor clothes, hunched and ready to leap, eerie not gory"),
    "malfrat": (["tok_malfrat.jpg"], 1.9, "a big brutal thug, broken nose, shaved head, heavy patched coat, a heavy club in one fist"),
    "corentin": (["tok_corentin.jpg"], 1.6, "a lanky sixteen year old youth, lean serious face, messy sandy hair, oversized hand-knitted wool fisherman pullover, worn trousers and boots, an iron key on a cord around his neck, holding a small lantern"),
    "gwenael": (["tok_gwenael.jpg"], 1.8, "the ghost of an old lighthouse keeper, pale blue all over, white beard, long oilskin coat that fades into mist at the feet, a spectral lantern in his hand, sad hollow eyes"),
    "maelle": (["tok_maelle.jpg"], 1.7, "a young woman mayor of a fishing village, brown hair in a practical braid, long wool coat, boots, holding a lantern up"),
    "ysolde": (["tok_ysolde.jpg"], 1.7, "a tavern keeper woman in her forties, auburn hair pinned up, green wool shawl over a dress and apron, a short sword held low at her side"),
    # a figurine for every other portrait of the gallery
    "artificier_gnome": (["pj_artificier_gnome.jpg"], 1.25, "a gnome artificer man, short and stocky, wild grey hair, magnifying monocle, leather tool harness, a hammer in one hand and a small brass automaton in the other"),
    "gnome": (["pj_gnome.jpg"], 1.25, "a gnome artificer woman, short and stocky, wild white hair, brass goggles on her forehead, leather apron full of tools, a glowing flask in hand"),
    "drakeide": (["pj_drakeide.jpg"], 1.95, "a bronze dragonborn warrior, scaled reptilian head with small horns, tail, steel armour with one large pauldron, a greatsword held point down"),
    "guerrier_chevalier": (["pj_guerrier_chevalier.jpg"], 1.82, "a human knight man in his forties, greying short hair, trimmed beard, full plate armour, blue cloak, a longsword and a kite shield"),
    "guerrier_elfe": (["pj_guerrier_elfe.jpg"], 1.8, "a wood elf fighter man, long blond hair tied back, green and bronze lamellar armour, a curved sword in each hand"),
    "guerrier_orc": (["pj_guerrier_orc.jpg"], 1.95, "an orc fighter man, grey-green skin, tusks, shaved head with a topknot, battered steel pauldrons and mail, a heavy glaive held upright"),
    "guerriere": (["pj_guerriere.jpg"], 1.72, "a woman fighter in her thirties, short cropped black hair, scar across the cheek, chain mail and a red scarf, a longsword in hand and a shield on the arm"),
    "guerriere_archere": (["pj_guerriere_archere.jpg"], 1.7, "a human archer woman, blonde braid over the shoulder, leather armour, a longbow drawn halfway and a quiver on the back"),
    "guerriere_naine": (["pj_guerriere_naine.jpg"], 1.4, "a dwarf fighter woman, broad and sturdy, thick auburn braids, scale armour, a warhammer in both hands"),
    "guerriere_veterane": (["pj_guerriere_veterane.jpg"], 1.72, "a human fighter woman in her fifties, grey cropped hair, eye patch, dark skin, dented breastplate with a faded crest, a battle axe resting on the shoulder"),
    "nain_guerrier": (["pj_nain_guerrier.jpg"], 1.45, "a stout dwarf fighter man, braided copper beard with rings, dented helmet, heavy plate armour, a battle axe and a round shield"),
    "magicien_gnome": (["pj_magicien_gnome.jpg"], 1.25, "a gnome wizard man, short, bald head, huge white moustache, tiny round glasses, plum coloured robe, a wand raised and a big book under the arm"),
    "magicien_jeune": (["pj_magicien_jeune.jpg"], 1.78, "a young human wizard man in his twenties, messy brown hair, patched grey travelling robe, a satchel of scrolls, a wand held out"),
    "magicien_noir": (["pj_magicien_noir.jpg"], 1.8, "a human wizard man with dark brown skin, shaved head, short grey beard, ochre robe with geometric embroidery, a tall carved staff"),
    "magicienne": (["pj_magicienne.jpg"], 1.7, "a human wizard woman, long silver-grey hair under a deep blue hood, deep blue cloak and robe, a small golden spark of light above her raised hand"),
    "magicienne_agee": (["pj_magicienne_agee.jpg"], 1.6, "an old human wizard woman, white hair in a tight bun, burgundy robe, a crystal pendant, a gnarled staff in one hand"),
    "magicienne_elfe": (["pj_magicienne_elfe.jpg"], 1.75, "a high elf wizard woman, long silver hair, pointed ears, midnight blue robe with silver stars, a mote of light above one open hand, a slender staff"),
    "magicienne_tieffeline": (["pj_magicienne_tieffeline.jpg"], 1.72, "a tiefling wizard woman, deep red skin, long swept-back horns, a tail, black braided hair, dark teal scholar's coat, an open spellbook in one hand"),
    "occultiste_age": (["pj_occultiste_age.jpg"], 1.75, "an old human warlock man, gaunt, long grey hair, tattered black robe, a raven perched on his shoulder, leaning on a twisted staff"),
    "occultiste_elfe": (["pj_occultiste_elfe.jpg"], 1.7, "a drow warlock woman, obsidian skin, short white hair, silver spider-silk shawl over dark robes, violet light around one raised hand"),
    "occultiste_feerique": (["pj_occultiste_feerique.jpg"], 1.8, "a human warlock man with warm brown skin, curly hair crowned with small antlers and ivy, moss green doublet, a wooden rod wrapped in vines"),
    "occultiste_femme": (["pj_occultiste_femme.jpg"], 1.7, "a human warlock woman, long black hair with one white streak, pale skin, dark purple hooded cloak, an eye-shaped amulet, a thin black rod in hand"),
    "occultiste_jeune": (["pj_occultiste_jeune.jpg"], 1.68, "a young half-elf warlock woman, auburn hair in a loose braid, sea-green cloak, faint glowing blue runes on her neck and hands, a driftwood wand"),
    "morvan": (["tok_morvan.jpg"], 1.75, "a one-eyed ghoul smuggler captain, gaunt grey skin, bald, a black leather eye patch tied over his left eye, one sunken yellow eye, sharp teeth, long claws, a torn dark navy sailor coat, hunched and ready to leap, eerie not gory"),
    # the missing man or woman of each class: the face first, then the figurine
    "barbare_femme": (["pj_barbare_femme.jpg"], 1.9, "a tall muscular barbarian woman, long black braids, fur mantle, bare arms with red war paint, a greatsword held in both hands"),
    "barde_femme": (["pj_barde_femme.jpg"], 1.68, "a human bard woman, wavy chestnut hair, a wide feathered hat, wine-red doublet and boots, playing a lute, a rapier at the belt"),
    "clerc_femme": (["pj_clerc_femme.jpg"], 1.68, "a human cleric woman in her forties, dark hair in a braid, chain mail under a white and gold tabard, a holy symbol on a chain, a mace in one hand and a shield on the arm"),
    "druide_homme": (["pj_druide_homme.jpg"], 1.78, "a human druid man, long tangled grey-brown hair and beard with twigs, a cloak of hides and leaves, a gnarled staff, a sickle at the belt"),
    "ensorceleur": (["pj_ensorceleur.jpg"], 1.78, "a human sorcerer man, sharp handsome face, short black hair, faint golden scales on his cheekbones and hands, dark red travelling coat, flames curling around one open hand"),
    "moine_homme": (["pj_moine_homme.jpg"], 1.75, "a human monk man, shaved head, short dark beard, simple saffron and grey wraps, barefoot, fists raised in a martial stance"),
    "paladin_homme": (["pj_paladin_homme.jpg"], 1.85, "a human paladin man, short blond hair, square jaw, polished plate armour with a sun emblem, a white cloak, a warhammer in hand and a shield on the arm"),
    "rodeuse": (["pj_rodeuse.jpg"], 1.7, "a human ranger woman, sun-browned skin, dark brown braid, green hooded cloak, leather armour, a longbow in hand and a quiver on the back"),
}

# faces to paint first (name -> what the round portrait shows)
FACES = {
    "tok_morvan": "A one-eyed undead ghoul smuggler captain, gaunt grey skin, bald head, pointed ears, a black leather eye patch with a strap covering his left eye completely, a single glowing yellow right eye, sharp bared teeth, a torn dark navy sailor coat with a striped collar, menacing",
    "pj_roublard": "A lean human rogue man in his thirties, short tousled brown hair, stubble, green eyes, teal hood, dark leather armour with a strap across the chest, wry half smile",
    "pj_barbare_femme": "A fierce barbarian woman, long black braids, fur mantle, red war paint across the eyes, strong jaw, defiant grin",
    "pj_barde_femme": "A charming human bard woman, wavy chestnut hair, a wide feathered hat, wine-red doublet, a lute neck over the shoulder, playful smile",
    "pj_clerc_femme": "A human cleric woman in her forties, dark hair in a braid, chain coif pushed back, white and gold tabard, a holy symbol on a chain, calm resolute eyes",
    "pj_druide_homme": "A human druid man, long tangled grey-brown hair and beard with twigs and leaves, a cloak of hides, weathered face, quiet watchful eyes",
    "pj_ensorceleur": "A human sorcerer man, sharp handsome face, short black hair, faint golden scales on his cheekbones, dark red coat with a high collar, a small flame floating beside his face, confident smirk",
    "pj_moine_homme": "A human monk man, shaved head, short dark beard, simple saffron and grey wraps, calm focused face",
    "pj_paladin_homme": "A human paladin man, short blond hair, square jaw, polished plate gorget with a sun emblem, white cloak, earnest steady look",
    "pj_rodeuse": "A human ranger woman, sun-browned skin, dark brown braid, green hood pushed back, a bow over the shoulder, sharp attentive eyes",
}


def one(name):
    portraits, height, what = FIGS[name]
    try:
        for face in portraits:
            if face[:-4] in FACES and not (ART / face).exists():
                gen_art.generate(face[:-4], 512, 512, FACES[face[:-4]] + FACE)
        if not (ART / f"fig_{name}.jpg").exists():
            gen_art.generate(f"fig_{name}", 768, 1024, what + STYLE)
        if not (ART / "fig" / f"{name}_peint.glb").exists():
            gen_fig.generate(name)
        return name, None
    except Exception as e:
        return name, f"{type(e).__name__}: {e}"


if __name__ == "__main__":
    names = sys.argv[1:] or list(FIGS)
    with ThreadPoolExecutor(4) as pool:
        done = list(pool.map(one, names))
    path = ART / "fig" / "index.json"
    index = json.loads(path.read_text(encoding="utf-8"))
    for name, error in done:
        if error:
            print(f"FAILED {name}: {error}", flush=True)
            continue
        for portrait in FIGS[name][0]:
            index[portrait] = {"file": f"{name}_peint.glb", "h": FIGS[name][1], "turn": index.get(portrait, {}).get("turn", 0.0)}          # a turn set by hand is kept
    path.write_text(json.dumps(index, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"RESULT {sum(1 for _, e in done if not e)}/{len(done)}", flush=True)
