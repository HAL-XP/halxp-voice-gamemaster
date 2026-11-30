"""The pictures of the things laid on the maps (data/objets_carte.json): each seen from straight above, painted like the maps, with nothing around it.
A first picture is painted from words; the other states of the same thing are drawn from that picture, so that an open chest is the same chest.
Then the background is taken off. What already exists is kept.
Usage: python tools/gen_decor.py [name ...]        Output: web/art/decor/<name>.png (+ .prompt.txt)
"""
import base64
import io
import json
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image, ImageEnhance

from gen_art import cred

OUT = Path(__file__).resolve().parent.parent / "web" / "art" / "decor"
STYLE = ("Top-down game asset for a tabletop RPG battle map, seen from directly above at 90 degrees, strict orthographic bird's-eye view, no perspective, no horizon. "
         "Hand-painted digital illustration, muted teal and slate palette with warm wood tones, soft even light from above, small soft drop shadow directly under the object. "
         "One single object, centred, filling about two thirds of the frame, isolated on a plain flat pure white background, no floor, no ground texture, no text, no border, no characters. ")
TURN = "Keep the same chair, same wood, same colours, same size, same lighting, same view slightly from above, same plain white background."
KEEP = " Keep the same object, same materials, same colours, same size, same top-down view from directly above, same plain white background."

# name: words (painted from scratch)
BASE = {
    "coffre_ferme": "A closed wooden treasure chest with iron bands and a padlock, its curved lid seen from above.",
    "porte_fermee": "A heavy oak door leaf seen from directly above as a long thick horizontal wooden beam with iron hinges at its left end and iron studs, like a door on a floor plan.",
    "grille_fermee": "A flat rectangular iron portcullis grate lying on the ground, taller than wide: a lattice of thick dark iron bars riveted at the crossings inside a plain iron frame, nothing else, no stone.",
    "trappe_fermee": "A square wooden trapdoor set flat in a floor, closed, thick planks, iron hinges on one side and an iron pull ring.",
    "levier_leve": "An old iron switch lever: a tall iron handle with a round wooden grip, leaning to the left, rising out of a small dark iron gear box with two cogwheels.",
    "brasier_allume": "A round iron brazier on three legs full of burning coals and bright orange flames.",
    "feu_allume": "A campfire: a ring of stones with burning logs and bright orange flames.",
    "torche_allumee": "A burning wooden torch lying in an iron floor stand, bright orange flame.",
    "lanterne_allumee": "A brass and glass oil lantern standing on the ground, lit, warm yellow glow in its glass.",
    "tonneau": "A wooden barrel standing upright, its round top with planks and iron hoops seen from above.",
    "caisse": "A square wooden shipping crate, closed lid nailed with planks, rope handles.",
    "table_longue": "A long rectangular wooden refectory table, horizontal, twice as wide as tall, with a clay jug, two bowls and a candle on it.",
    "table_ronde": "A small round wooden tavern table with four legs, two pewter tankards and one lit candle on its top.",
    "bureau": "A wooden writing desk with neatly stacked papers, an inkwell, a quill and a closed ledger on it.",
    "chaise": "A simple wooden chair with a back.",
    "banc": "A long plain wooden bench, horizontal, three times as wide as tall.",
    "echelle": "A wooden ladder lying flat, vertical in the frame, seven rungs.",
    "corde": "A thick hemp rope neatly coiled in a round pile, one loose end sticking out.",
    "corde_coupee": "Two short lengths of thick hemp rope lying side by side, each with a frayed cut end.",
    "sac": "A full burlap sack tied with a cord, bulging.",
    "livre_ferme": "A large closed leather-bound book with brass corners and a clasp, lying flat.",
    "lit_fait": "A simple wooden bed seen from directly above, vertical in the frame, twice as tall as wide: a wooden frame, a straw mattress, a grey wool blanket neatly made and one white pillow at the top.",
    "couchage_roule": "A rolled-up bedroll: a grey wool blanket rolled tight into a cylinder and tied with two leather straps, lying on its side.",
    "couchage_deplie": "An unrolled bedroll laid flat on the ground seen from directly above, vertical in the frame, twice as tall as wide: a long grey wool blanket on a brown leather ground sheet, a small folded cloak as a pillow at the top.",
    "statue": "A stone statue of a robed figure standing on a square stone plinth, seen from directly above: the top of the head, the shoulders and the square base.",
    "porte_derobee": "A thick block of grey stone wall seen from directly above as a long horizontal slab, carved like rough masonry with mortar lines, a faint straight seam across it and a small iron pivot pin at its left end.",
    # traps (data/pieges.json): what the players see once one is found or has gone off
    "piege_plaque": "A single square grey flagstone pressure plate, very slightly sunken, a thin dark gap all around its edges, a small worn carved rune in its centre, dust disturbed on it.",
    "piege_fil": "A thin taut tripwire stretched straight across the frame from left to right between two small iron pegs hammered at each end, a tiny brass bell hanging from its middle.",
    "fosse_ouverte": "A square pit dug in the ground seen from directly above: a deep dark shaft with rough stone walls fading into black, its hinged stone lid swung open and hanging against one edge.",
    "gravats": "A heap of fallen rubble seen from above: broken grey stones, chunks of plaster, two broken wooden roof beams and dust, spread in a rough square.",
    "filet": "A heavy rope net lying spread flat on the ground in a rough square, thick knotted hemp mesh, small round lead weights tied along its edges.",
    "rocher": "A huge perfectly round boulder of solid grey granite seen from directly above, rough chiselled surface, a few cracks and moss, deep shadow around it.",
}
# name: (the picture it is drawn from, what changes)
EDIT = {
    "coffre_ouvert": ("coffre_ferme", "Open the lid of the chest wide: the lid is swung back and the inside of the chest is visible from above, empty dark wood interior."),
    "porte_brisee": ("porte_fermee", "The door is smashed: the beam is broken in two splintered halves lying slightly apart, with wood splinters around."),
    "trappe_ouverte": ("trappe_fermee", "Open the trapdoor: the wooden lid is flipped open to one side and a square black hole with the top rungs of a ladder is visible where it was."),
    "brasier_eteint": ("brasier_allume", "Put the fire out: no flames, no glow, only cold grey ashes and black coals in the brazier."),
    "brasier_renverse": ("brasier_allume", "The brazier is knocked over on its side, glowing coals and small flames spilled out across the ground beside it."),
    "feu_eteint": ("feu_allume", "Put the fire out: no flames, no glow, only charred black logs and grey ashes inside the ring of stones."),
    "torche_eteinte": ("torche_allumee", "Put the torch out: no flame, no glow, a blackened charred tip."),
    "lanterne_eteinte": ("lanterne_allumee", "Put the lantern out: no light, no glow, dark glass."),
    "lanterne_brisee": ("lanterne_allumee", "The lantern is smashed: bent brass, broken glass shards around it, a small pool of oil, no light."),
    "tonneau_brise": ("tonneau", "The barrel is smashed: broken staves and bent iron hoops lying scattered in a heap."),
    "caisse_ouverte": ("caisse", "Open the crate: the lid is off and leaning on its side, straw packing visible inside."),
    "caisse_brisee": ("caisse", "The crate is smashed: broken planks and straw lying scattered in a heap."),
    "bureau_fouille": ("bureau", "The desk has been ransacked: papers scattered everywhere, the ledger open, the inkwell spilled, a drawer pulled out."),
    "chaise_brisee": ("chaise", "The chair is smashed: broken legs and splintered pieces lying in a heap."),
    # a chair faces one of four ways: the first picture has its back at the top (far from us); these are the same chair turned, the west one is the east one mirrored
    "chaise_s": ("chaise", "Turn the chair half a turn around: we now see it from behind, its backrest at the bottom of the picture nearest to us, hiding part of the seat, the seat and front legs beyond it towards the top. " + TURN),
    "banc_renverse": ("banc", "The bench is tipped over on its side: we see its underside and legs from above."),
    "sac_vide": ("sac", "The sack is empty: flat, open, its cord loose beside it."),
    "livre_ouvert": ("livre_ferme", "Open the book flat: two pages of handwritten text and a small illumination visible."),
    "statue_renversee": ("statue", "The statue has toppled: it lies broken in three pieces on the ground beside its plinth."),
    "lit_defait": ("lit_fait", "The bed is unmade: the blanket is thrown back and rumpled in a heap at the foot of the bed, the sheet is creased and the pillow is dented."),
    "echelle_a_terre": ("echelle", "Keep the ladder exactly the same but turn it so it lies horizontal in the frame."),
    "piege_bloque": ("piege_plaque", "A thick iron spike is wedged firmly into the gap at one edge of the plate, jamming it."),
    "piege_fil_coupe": ("piege_fil", "The wire is cut in its middle: two loose slack ends curl on the ground, the little bell lies on its side."),
    "fosse_pieux": ("fosse_ouverte", "Sharp wooden stakes stick up from the bottom of the pit, their pale pointed tips visible in the dark shaft."),
}


def fal(model, body, timeout=240):
    req = urllib.request.Request(f"https://fal.run/{model}", data=json.dumps(body).encode(), headers={"Authorization": f"Key {cred('FAL_KEY')}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


def fetch(url):
    return urllib.request.urlopen(url, timeout=120).read()


def as_data(raw, kind="png"):
    return f"data:image/{kind};base64," + base64.b64encode(raw).decode()


def cut_out(raw):
    """Take the white background off, trim the empty border, and fit the thing in a square of 384 px with a little air around."""
    url = fal("fal-ai/birefnet", {"image_url": as_data(raw, "jpeg"), "model": "General Use (Light)", "output_format": "png"})["image"]["url"]
    im = Image.open(io.BytesIO(fetch(url))).convert("RGBA")
    box = im.getchannel("A").point(lambda a: 255 if a > 24 else 0).getbbox()
    if box:
        im = im.crop(box)
    side = max(im.size)
    square = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    square.paste(im, ((side - im.width) // 2, (side - im.height) // 2))
    out = io.BytesIO()
    square.resize((384, 384), Image.LANCZOS).save(out, "PNG", optimize=True)
    return out.getvalue()


def bar(name):
    """A door or a gate stands on a map as a thick bar across the way: the picture of its leaf, laid on its side and narrowed."""
    im = Image.open(OUT / f"{name}.png").convert("RGBA")
    im = im.crop(im.getchannel("A").point(lambda a: 255 if a > 24 else 0).getbbox())
    if im.height > im.width:
        im = im.rotate(90, expand=True)
    im = im.resize((372, 104), Image.LANCZOS)
    square = Image.new("RGBA", (384, 384), (0, 0, 0, 0))
    square.paste(im, (6, 140))
    square.save(OUT / f"{name}.png", optimize=True)


def after(name):
    if name in ("porte_fermee", "porte_brisee", "grille_fermee", "porte_derobee"):
        bar(name)
    if name in ("chaise", "chaise_c"):          # its three other faces. The model paints a chair seen from its side in three-quarter view, which does not sit
        im = Image.open(OUT / f"{name}.png")          # with the rest: the side faces are the first picture given a quarter turn, the west one the east one mirrored
        east = im.rotate(-90)
        east.save(OUT / f"{name}_e.png", optimize=True)
        east.transpose(Image.FLIP_LEFT_RIGHT).save(OUT / f"{name}_o.png", optimize=True)
        if f"{name}_s" not in EDIT:          # no painted back view of that one: the first picture given half a turn
            im.rotate(180).save(OUT / f"{name}_s.png", optimize=True)
    if name == "levier_leve":          # the lever pulled is the same lever, leaning the other way
        Image.open(OUT / "levier_leve.png").transpose(Image.FLIP_LEFT_RIGHT).save(OUT / "levier_baisse.png", optimize=True)
    if name in ("table_longue", "table_ronde"):          # a table tipped over: the same top seen on its edge, a little darker (the model will not tip a table)
        im = Image.open(OUT / f"{name}.png").convert("RGBA")
        im = im.crop(im.getchannel("A").point(lambda a: 255 if a > 24 else 0).getbbox())
        wide, tall = (372, 96) if name == "table_longue" else (300, 150)
        im = im.resize((wide, tall), Image.LANCZOS)
        dark = ImageEnhance.Brightness(im.convert("RGB")).enhance(.72)
        dark.putalpha(im.getchannel("A"))
        square = Image.new("RGBA", (384, 384), (0, 0, 0, 0))
        square.paste(dark, ((384 - wide) // 2, (384 - tall) // 2))
        square.save(OUT / f"{name}_renversee.png", optimize=True)


def make(name):
    target = OUT / f"{name}.png"
    if target.exists():
        return name, "kept"
    try:
        if name in BASE:
            prompt = STYLE + BASE[name]
            raw = fetch(fal("fal-ai/flux/dev", {"prompt": prompt, "image_size": {"width": 768, "height": 768}, "num_images": 1, "enable_safety_checker": True})["images"][0]["url"])
        else:
            source, change = EDIT[name]
            src = OUT / "sources" / f"{source}.jpg"
            if not src.exists():
                return name, f"FAILED: paint {source} first"
            prompt = change if change.endswith(TURN) else change + KEEP
            raw = fetch(fal("fal-ai/flux-pro/kontext", {"image_url": as_data(src.read_bytes(), "jpeg"), "aspect_ratio": "1:1", "num_images": 1, "prompt": prompt})["images"][0]["url"])
        (OUT / "sources").mkdir(parents=True, exist_ok=True)
        (OUT / "sources" / f"{name}.jpg").write_bytes(raw)          # the picture before the background is taken off: the other states are drawn from it
        target.write_bytes(cut_out(raw))
        (OUT / f"{name}.prompt.txt").write_text(prompt + "\n", encoding="utf-8")
        after(name)
        return name, "made"
    except Exception as e:
        return name, f"FAILED {type(e).__name__}: {e}"


if __name__ == "__main__":
    wanted = sys.argv[1:] or list(BASE) + list(EDIT)
    with ThreadPoolExecutor(4) as pool:
        for group in ([n for n in wanted if n in BASE], [n for n in wanted if n in EDIT]):          # the first pictures before those drawn from them
            for name, what in pool.map(make, group):
                print(name, what, flush=True)
