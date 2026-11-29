"""Paint one picture per weapon, armour and shield of web/equipment.json into web/art/obj/<slug>.jpg (the slug artOf() of web/app.js
asks for). Pieces already painted are skipped; give names to repaint them: python tools/gen_obj_art.py [--force] [name ...]
OBJ_MODEL names another fal model for the pieces the default one draws wrong (the glaive and the sickle were painted with fal-ai/flux-pro/v1.1)."""
import json, os, re, sys, unicodedata
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gen_art

ROOT = Path(__file__).resolve().parent.parent
gen_art.OUT = ROOT / "web" / "art" / "obj"

LOOK = {
    "Club": "a short stout wooden club, rough hewn oak, leather-wrapped grip",
    "Dagger": "a small medieval dagger, a short knife-length double-edged blade barely longer than its handle, simple crossguard, leather grip, tiny weapon, with its small leather sheath beside it",
    "Greatclub": "a giant's wooden club as long as a man, one single thick tree limb, narrow grip end widening to a massive gnarled knotted head, bound with two iron bands",
    "Handaxe": "a small one-handed hand axe, single steel bit, short wooden haft",
    "Javelin": "a light throwing javelin, slender wooden shaft, small leaf-shaped iron head",
    "Light Hammer": "a small one-handed throwing hammer, compact square iron head, short wooden handle",
    "Mace": "a medieval flanged mace: a short steel rod topped by a round head made of six thick radiating steel flanges, leather-wrapped grip, no axe blade",
    "Quarterstaff": "a plain long wooden quarterstaff, straight seasoned ash, iron-shod ends",
    "Sickle": "a grain reaping hook: a short straight wooden handle held at its end, and from the tip of the handle a thin steel blade curling round in an open hook shaped like a question mark, the handle is at the end of the blade, not the middle, farm tool",
    "Spear": "a spear, long wooden shaft, broad leaf-shaped steel spearhead",
    "Dart": "three small throwing darts, weighted iron points, short wooden shafts with feather fletching",
    "Light Crossbow": "a light wooden crossbow, slim stock, steel prod, a bolt beside it",
    "Shortbow": "a short wooden recurve bow, strung, leather-wrapped grip",
    "Sling": "an ancient shepherd's sling: two long braided hemp cords joined by a small diamond-shaped leather cradle, lying loosely coiled, with a handful of smooth round river stones beside it, no gun",
    "Battleaxe": "a battle axe, broad bearded steel blade, long wooden haft with a leather grip",
    "Flail": "a military flail, spiked iron ball on a chain fixed to a wooden handle",
    "Glaive": "a medieval european glaive, a pole weapon of a castle guard: a plain round wooden pole as long as a spear running across the whole picture, with a broad knife-like steel blade socketed on its far end, the wooden pole makes up most of the weapon, museum polearm, not a sword, no hilt, no crossguard",
    "Greataxe": "a great two-handed axe, huge double-bitted steel head, long iron-banded haft",
    "Greatsword": "a two-handed greatsword, very long broad steel blade, wide crossguard, long leather grip",
    "Halberd": "a halberd polearm, axe blade backed by a hook and topped with a spike, long wooden pole",
    "Lance": "a jousting lance seen whole: a three metre long tapering smooth wooden shaft with a small steel point, a conical steel hand guard (vamplate) near the grip end, painted spiral stripes",
    "Longsword": "a knightly longsword, straight double-edged steel blade, cruciform guard, wheel pommel",
    "Maul": "a two-handed maul, massive iron sledgehammer head on a long wooden haft",
    "Morningstar": "a morningstar, round iron head studded with spikes rigidly mounted on a wooden shaft",
    "Pike": "an infantry pike, extremely long thin wooden pole with a small steel spearhead",
    "Rapier": "a rapier, long slender thrusting blade, swept steel hilt with a cup guard",
    "Scimitar": "a curved cavalry sabre, shamshir, the whole steel blade bends in one long smooth arc like a banana, single cutting edge on the outer curve, small brass guard, slightly hooked grip, no straight blade",
    "Shortsword": "a short sword, broad straight double-edged blade, simple guard, round pommel",
    "Trident": "a three-pronged steel trident on a long wooden shaft",
    "Warhammer": "a warhammer, one-handed, steel hammer head with a back spike on a wooden haft with langets",
    "War Pick": "a war pick, long curved steel spike head on a sturdy wooden haft",
    "Whip": "a coiled braided brown leather bullwhip alone, long tapering lash coiled in loops, stiff short leather handle, nothing else",
    "Blowgun": "a tribal blowgun: one very long thin straight hollow bamboo tube like a slender flute, lying flat, with five tiny feathered needle darts beside it",
    "Hand Crossbow": "a miniature medieval crossbow small enough for one hand, a tiny wooden tiller with a short steel bow mounted crosswise at the front and a taut string, medieval, no gun, no barrel, no rifle",
    "Heavy Crossbow": "a heavy arbalest crossbow, thick stock, wide steel prod, a windlass crank",
    "Longbow": "a tall yew longbow, strung, as tall as a man, horn nocks",
    "Musket": "a long matchlock musket, wooden stock, long iron barrel, brass fittings",
    "Pistol": "a single-shot flintlock pistol, curved wooden grip, short iron barrel, brass fittings",
    "Padded Armor": "a quilted padded gambeson armour, thick stitched layers of linen, on a wooden armour stand",
    "Leather Armor": "a boiled leather cuirass with leather shoulder pieces, on a wooden armour stand",
    "Studded Leather Armor": "a leather jerkin armour reinforced with close-set steel rivets, on a wooden armour stand",
    "Hide Armor": "a crude armour of thick furs and animal hides stitched together, on a wooden armour stand",
    "Chain Shirt": "a chainmail shirt, a short-sleeved tunic made only of fine interlocking steel rings, flexible woven metal mesh, draped on a wooden armour stand, no plates",
    "Scale Mail": "a knee-length coat of armour entirely covered with hundreds of small overlapping rounded steel scales like fish scales or dragon skin, scale armour, on a wooden armour stand",
    "Breastplate": "a fitted polished steel breastplate cuirass over supple leather, on a wooden armour stand",
    "Half Plate Armor": "a half plate armour, shaped steel plates over the torso, shoulders and thighs, no leg harness below the knee, on a wooden armour stand",
    "Ring Mail": "a brown leather armour vest covered all over with rows of large flat steel rings sewn side by side onto the leather, ring armour, on a wooden armour stand",
    "Chain Mail": "a full hauberk of interlocking steel rings with long sleeves, mail coif and gauntlets, on a wooden armour stand",
    "Splint Armor": "a splint armour of narrow vertical steel strips riveted to leather, over chain at the joints, on a wooden armour stand",
    "Plate Armor": "a complete suit of full plate knight's armour with visored helmet, gauntlets and greaves, on an armour stand",
    "Shield": "a round-topped wooden heater shield rimmed and bossed with steel, leather straps",
}
STYLE = ("single object, shown whole, centered, laid out as a museum piece on a dark slate-blue cloth, soft raking studio light, "
         "worn and used, realistic materials, no person, no hands, no text, no writing, realistic dark fantasy concept art, "
         "classic fantasy roleplaying rulebook equipment illustration, detailed oil painting")


def slug(name):
    s = unicodedata.normalize("NFD", name)
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn").lower()
    return re.sub(r"[^a-z0-9]+", "_", s).strip("_")


def paint(item):
    try:
        gen_art.generate(slug(item["nom"]), 896, 512, f"{LOOK[item['en']]}, {STYLE}", os.environ.get("OBJ_MODEL") or "fal-ai/flux/dev")
    except Exception as e:  # one failure must not stop the others
        print(f"FAILED {item['nom']}: {e}", flush=True)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--force"]
    force = "--force" in sys.argv or bool(args)
    items = [i for i in json.loads((ROOT / "web" / "equipment.json").read_text(encoding="utf-8"))["objets"] if i["genre"] != "objet"]
    todo = [i for i in items if (not args or i["nom"] in args) and (force or not (gen_art.OUT / f"{slug(i['nom'])}.jpg").exists())]
    missing = [i["en"] for i in todo if i["en"] not in LOOK]
    assert not missing, missing
    print(f"{len(todo)} to paint", flush=True)
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(paint, todo))
    print("done", flush=True)
