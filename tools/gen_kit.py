"""The stock of pictures kept for the places made by rules: floor and wall textures for six kinds of ground, two more versions of the ten
commonest things, and irregular pieces of terrain (rocks, rubble, stumps...) that break the straight lines of a grid.
A version is named after the picture it stands for, plus _b or _c: tonneau.png has tonneau_b.png and tonneau_c.png (see Board._picture in
server/tactical.py: a thing that carries "variante": "b" shows it, and falls back on the first picture when a state has no version).
What already exists is kept.      Usage: python tools/gen_kit.py [textures] [versions] [pieces]      (nothing = everything)
"""
import sys
from concurrent.futures import ThreadPoolExecutor

from PIL import Image, ImageEnhance

import gen_decor
import gen_maze

VERSIONS = {
    "tonneau_b": "A squat wide wooden barrel of pale oak standing upright, its round lid with a wooden tap bung and two bright iron hoops seen from above.",
    "tonneau_c": "A tall old barrel of dark weathered wood standing upright with rusty hoops and no lid, full of dark water, seen from above.",
    "caisse_b": "A long flat wooden crate, twice as wide as tall, with a branded mark burnt on its lid and a rope tied around it.",
    "caisse_c": "Two small wooden crates stacked, the top one set askew, with straw sticking out between the planks.",
    "coffre_ferme_b": "A small closed traveller's chest of dark leather with brass studs, two leather straps with buckles and a brass handle, its flat lid seen from above.",
    "coffre_ferme_c": "A heavy closed iron strongbox with rows of rivets, a large keyhole plate and two ring handles, its flat lid seen from above.",
    "table_longue_b": "A long rough trestle table of bare pale boards, horizontal, twice as wide as tall, with a round loaf of bread, a knife and two wooden plates on it.",
    "table_longue_c": "A long dark polished table, horizontal, twice as wide as tall, with a narrow white cloth runner, a brass candelabra and a few scattered playing cards on it.",
    "table_ronde_b": "A small round table made of a big barrel lid, with a chessboard and a few chess pieces on its top.",
    "table_ronde_c": "A small round wooden table with an old parchment map spread on it, held by a dagger stuck in the wood, and a clay cup.",
    "banc_b": "A long old stone bench with moss on it, horizontal, three times as wide as tall.",
    "banc_c": "A long rustic bench made of one split log, flat side up, with the bark left on its two long edges, perfectly straight and horizontal, three times as wide as tall, seen exactly from overhead like on a floor plan: only its top surface is visible, a flat shape, the legs completely hidden underneath, no side visible.",
    "chaise_b": "A simple round wooden stool seen from almost straight above: its round plank seat fills most of the picture, and only the feet of its three short legs peek out a little under the lower edge of the seat.",
    "chaise_c": "A carved high-backed wooden armchair with a dark red cushion.",
    "sac_b": "Three small burlap sacks piled together, one of them open and spilling golden grain.",
    "sac_c": "A worn leather traveller's backpack with two straps and a rolled grey blanket tied on top.",
    "lanterne_allumee_b": "A black wrought-iron candle lantern with a ring handle standing on the ground, lit, warm yellow glow behind its small panes.",
    "lanterne_allumee_c": "Three thick lit candles of different heights melted together on a round clay dish, warm yellow flames, drips of wax.",
    "statue_b": "A stone statue of an armoured knight holding a sword point down, standing on a square stone plinth, seen from directly above: the top of the helmet, the shoulders, the sword hilt and the square base.",
    "statue_c": "A weathered stone statue of a seated wolf on a round stone plinth, seen from directly above: its head, back and the round base, lichen on the stone.",
}
OPENED = {
    "coffre_ouvert_b": ("coffre_ferme_b", "Open the lid of the chest wide: the lid is swung back and the inside of the chest is visible from above, empty dark interior."),
    "coffre_ouvert_c": ("coffre_ferme_c", "Open the lid of the strongbox wide: the lid is swung back and the inside of the box is visible from above, empty dark interior."),
}
PIECES = {
    "rocher": "One big rounded grey granite boulder with cracks and a little moss, irregular shape.",
    "rocher_b": "A cluster of three grey boulders of different sizes leaning against each other, irregular outline.",
    "rocher_c": "One tall jagged slab of dark slate rock, angular and sharp, irregular outline.",
    "eboulis": "A heap of fallen rubble: many broken grey stones of different sizes spread in an irregular patch, dust between them.",
    "eboulis_b": "A loose scattered trail of about fifteen small grey stones and pebbles of different sizes lying apart from each other, irregular, no frame, no border, no ring.",
    "stalagmites": "A cluster of five pale limestone stalagmites of different heights, seen from above as rounded pointed cones on a rough base, wet shine.",
    "stalagmites_b": "A cluster of white rock salt crystals and pointed salt pillars of different sizes, glittering, irregular outline.",
    "souche": "An old tree stump with its rings visible, spreading twisted roots all around it, moss and a few mushrooms.",
    "buisson": "A dense round bush of dark green leaves with small red berries, irregular leafy outline.",
    "buisson_b": "One clump of tall green ferns growing from a single centre, its fronds spreading outward in all directions like a star, dark and light greens.",
    "ossements": "A scattered heap of old yellowed bones: a ribcage, a skull, long bones, lying in an irregular patch.",
    "champignons": "A cluster of large pale blue-white cave mushrooms of different sizes growing together, softly glowing caps seen from above.",
}


def tip(name, out, wide, tall):
    """A table tipped over: the same top seen on its edge, a little darker (the model will not tip a table)."""
    im = Image.open(gen_decor.OUT / f"{name}.png").convert("RGBA")
    im = im.crop(im.getchannel("A").point(lambda a: 255 if a > 24 else 0).getbbox()).resize((wide, tall), Image.LANCZOS)
    dark = ImageEnhance.Brightness(im.convert("RGB")).enhance(.72)
    dark.putalpha(im.getchannel("A"))
    square = Image.new("RGBA", (384, 384), (0, 0, 0, 0))
    square.paste(dark, ((384 - wide) // 2, (384 - tall) // 2))
    square.save(gen_decor.OUT / f"{out}.png", optimize=True)


def dim(name, out):
    """A lantern put out: the same lantern without its glow."""
    im = Image.open(gen_decor.OUT / f"{name}.png").convert("RGBA")
    grey = ImageEnhance.Brightness(ImageEnhance.Color(im.convert("RGB")).enhance(.25)).enhance(.6)
    grey.putalpha(im.getchannel("A"))
    grey.save(gen_decor.OUT / f"{out}.png", optimize=True)


def versions():
    gen_decor.BASE.update(VERSIONS)
    gen_decor.EDIT.update(OPENED)
    with ThreadPoolExecutor(4) as pool:
        for group in (list(VERSIONS), list(OPENED)):
            for name, what in pool.map(gen_decor.make, group):
                print(name, what, flush=True)
    for v in "bc":
        for name, out, wide, tall in ((f"table_longue_{v}", f"table_longue_renversee_{v}", 372, 96), (f"table_ronde_{v}", f"table_ronde_renversee_{v}", 300, 150)):
            if (gen_decor.OUT / f"{name}.png").exists():
                tip(name, out, wide, tall)
        if (gen_decor.OUT / f"lanterne_allumee_{v}.png").exists():
            dim(f"lanterne_allumee_{v}", f"lanterne_eteinte_{v}")


def pieces():
    gen_decor.BASE.update(PIECES)
    with ThreadPoolExecutor(4) as pool:
        for name, what in pool.map(gen_decor.make, list(PIECES)):
            print(name, what, flush=True)


def textures():
    for theme in gen_maze.THEMES:
        for part in ("sol", "roc"):
            try:
                gen_maze.texture(theme, part)
                print("texture", theme, part, "ok", flush=True)
            except Exception as e:
                print("texture", theme, part, f"FAILED {type(e).__name__}: {e}", flush=True)


if __name__ == "__main__":
    for part in sys.argv[1:] or ["textures", "versions", "pieces"]:
        {"textures": textures, "versions": versions, "pieces": pieces}[part]()
