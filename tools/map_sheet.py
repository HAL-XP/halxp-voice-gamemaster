"""See a map's grid over its picture, to check one against the other: blocked squares in red, things to climb on in yellow, water in blue,
the void hatched in black, the named zones as dots, and the things laid on it. One picture per place in runtime/cartes/.
Usage: python tools/map_sheet.py [place ...]        (no place: every map of data/maps)
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "runtime" / "cartes"
TINT = {"#": (220, 40, 40, 95), "o": (240, 200, 40, 85), "~": (40, 120, 240, 80), "x": (0, 0, 0, 150)}


def sheet(place: str) -> Path:
    m = json.loads((ROOT / "data" / "maps" / f"{place}.json").read_text(encoding="utf-8"))
    kinds = json.loads((ROOT / "data" / "objets_carte.json").read_text(encoding="utf-8"))["genres"]
    im = Image.open(ROOT / "web" / "art" / m["image"]).convert("RGBA").resize((1536, 1024))
    over = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(over)
    cw, ch = im.width / m["cols"], im.height / m["rows"]
    font = ImageFont.truetype("arial.ttf", 13)
    for y, line in enumerate(m.get("grille", [])):
        for x, k in enumerate(line):
            if k in TINT:
                d.rectangle([x * cw + 1, y * ch + 1, (x + 1) * cw - 1, (y + 1) * ch - 1], fill=TINT[k])
    for x in range(m["cols"] + 1):
        d.line([x * cw, 0, x * cw, im.height], fill=(255, 255, 255, 60))
    for y in range(m["rows"] + 1):
        d.line([0, y * ch, im.width, y * ch], fill=(255, 255, 255, 60))
    for x in range(m["cols"]):
        d.text((x * cw + 3, 1), str(x), fill=(255, 255, 255, 230), font=font)
    for y in range(m["rows"]):
        d.text((2, y * ch + 14), str(y), fill=(255, 255, 255, 230), font=font)
    im = Image.alpha_composite(im, over)
    for o in m.get("objets", []):
        kind = kinds.get(o["genre"], {})
        w, h = o.get("taille") or kind.get("taille", [1, 1])
        state = kind.get("etats", {}).get(o.get("etat") or kind.get("defaut"), {})
        pic = ROOT / "web" / "art" / "decor" / state.get("img", "-")
        side = int(max(w, h) * o.get("echelle", 1) * cw)
        cx, cy = (o["case"][0] + w / 2 + o.get("dx", 0)) * cw, (o["case"][1] + h / 2 + o.get("dy", 0)) * ch
        if pic.is_file():
            sp = Image.open(pic).convert("RGBA").resize((side, side)).rotate(-(o.get("angle", 0) + state.get("pivot", 0)), expand=False)
            if o.get("cache"):
                sp.putalpha(sp.getchannel("A").point(lambda a: a // 2))
            im.alpha_composite(sp, (int(cx - side / 2), int(cy - side / 2)))
        ImageDraw.Draw(im).rectangle([o["case"][0] * cw, o["case"][1] * ch, (o["case"][0] + w) * cw, (o["case"][1] + h) * ch], outline=(255, 255, 255, 255) if not o.get("cache") else (255, 0, 255, 255), width=2)
    d = ImageDraw.Draw(im)
    for name, (x, y) in m.get("zones", {}).items():
        d.ellipse([(x + .5) * cw - 5, (y + .5) * ch - 5, (x + .5) * cw + 5, (y + .5) * ch + 5], fill=(0, 255, 160, 255), outline=(0, 0, 0, 255))
        d.text(((x + .5) * cw + 7, (y + .5) * ch - 7), name[:22], fill=(255, 255, 255, 255), font=font, stroke_width=2, stroke_fill=(0, 0, 0, 255))
    OUT.mkdir(parents=True, exist_ok=True)
    out = OUT / f"{place}.jpg"
    im.convert("RGB").save(out, quality=80)
    return out


if __name__ == "__main__":
    for place in sys.argv[1:] or sorted(p.stem for p in (ROOT / "data" / "maps").glob("*.json")):
        print(sheet(place))
