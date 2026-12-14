"""Room on the world map for more campaigns and one-shots (DND-d46, Alex 11 Dec 2026: « des espaces pour plus de campagnes et one shots
dans la map, ou une façon de l'étendre »).

Two steps, both on a world of data/monde/ (by default « Les Terres »):

  python tools/world_region.py etendre [--monde terres] [--fois 1.5] [--essai]
      Once: the picture grows k times around the land as painted, and the new margin is painted as the unknown lands (open sea and mist,
      faded hills), in the same hand. Places and roads keep their spot on the land (coordinates recomputed); the world gets "cadre" (the
      land as first painted) and "echelle" (k). The screens keep showing the "cadre" until the party knows something outside it.

  python tools/world_region.py agrandir [--monde terres] [--large 1.5] [--haut 1.8] [--dessus 0.75] [--essai]
      Once more, after « etendre »: the picture grows again, more room above with --dessus (Alex, 14 Dec 2026). Everything moves with it.

  python tools/world_region.py region <spec.json> [--essai]
      A new land painted into the margin for a campaign or a one-shot, with its places and roads. The spec:
        {"monde": "terres", "id": "iles-sel", "nom": "Les Îles de Sel", "boite": [x0, y0, x1, y1],     on the whole picture, 0..1
         "peinture": "what is painted there, in English, from above, no text",
         "aventures": ["adventure ids whose world is this one"],
         "lieux": {"id": {"nom", "genre", "note", "u", "v"}},                                         u, v: 0..1 inside the box
         "routes": [{"id", "de", "a", "jours", "genre", "trace": [[u, v], ...]}]}                      ends: new or existing places;
                                                                                                       trace inside the box too
--essai paints nothing: it writes the mask and the new places drawn on the picture to runtime/world_region/ to look at first.
Each painting is one call to fal (Gemini 3 Pro Image edit, about 0.15 to 0.25 US dollars). The old picture and data are kept in runtime/world_region/."""
from __future__ import annotations

import argparse
import base64
import io
import json
import shutil
import sys
import time
import urllib.request
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import gen_art  # noqa: E402

OUT = ROOT / "runtime" / "world_region"
STYLE = ("hand-painted fantasy continent map seen straight from above, flat like an illustrated atlas plate, the same fine brushwork, "
         "palette and light as the rest of the map, seamlessly continuing it, no text, no letters, no labels, no icons, no compass rose, "
         "no border, no frame")
MARGIN = ("lands nobody has mapped yet, calm and nearly empty, no towns, no buildings, no roads: to the west and south-west the open grey "
          "sea of the coast goes on, with drifting mist and two or three tiny rocky islets; to the north, pale snowy mountain ranges fading into "
          "mist; to the east, dry ochre hills and badlands fading into haze; to the south, low misty moors and marshes, then the sea again. "
          "The outer parts fade softly into pale mist")


def world_path(name: str) -> Path:
    return ROOT / "data" / "monde" / f"{name}.json"


def picture_path(d: dict) -> Path:
    return ROOT / "web" / d["image"].removeprefix("/static/")


def keep(*paths: Path) -> None:
    """The files as they were, before a change, in runtime/world_region/."""
    OUT.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    for p in paths:
        shutil.copy2(p, OUT / f"{p.stem}.{stamp}{p.suffix}")


RATIOS = {"21:9": 21 / 9, "16:9": 16 / 9, "3:2": 3 / 2, "4:3": 4 / 3, "5:4": 5 / 4, "1:1": 1, "4:5": 4 / 5, "3:4": 3 / 4, "2:3": 2 / 3, "9:16": 9 / 16}
GREY = (128, 128, 128)
ASK = ("This is part of a hand-painted fantasy map seen from above. Paint over the flat grey area only, continuing the map into it so that "
       "nobody could tell where it was added: the same fine brushwork, palette and light, roads and coasts running on across the join. "
       "Leave everything that is not grey exactly as it is. In the grey area: {what}. Strictly no text, no letters, no title, no labels, "
       "no frame, no border, no compass rose, no legend, no ships, no smoke.")


def paint(im: Image.Image, mask: Image.Image, what: str, context: float = .25, resolution: str = "2K") -> Image.Image:
    """The masked part of the picture painted by Gemini 3 Pro Image (fal), in a crop with some of the map around it for context; the
    rest of the picture is kept as it was, with a soft seam. (FLUX Fill was tried first, 11 Dec 2026: on a ring around the whole map it
    drew a title in made-up letters, a frame and a compass, and a city where the sea should be.)"""
    def uri(x):
        b = io.BytesIO()
        x.save(b, "PNG")
        return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()
    key = gen_art.cred("FAL_KEY")
    if not key:
        raise SystemExit("FAL_KEY missing from .credentials")
    x0, y0, x1, y1 = mask.getbbox()
    cx, cy = round((x1 - x0) * context), round((y1 - y0) * context)
    box = (max(0, x0 - cx), max(0, y0 - cy), min(im.width, x1 + cx), min(im.height, y1 + cy))
    crop, cmask = im.crop(box), mask.crop(box)
    crop = Image.composite(Image.new("RGB", crop.size, GREY), crop, cmask)
    ratio = min(RATIOS, key=lambda k: abs(RATIOS[k] - crop.width / crop.height))
    body = {"prompt": ASK.format(what=what), "image_urls": [uri(crop)], "num_images": 1, "aspect_ratio": ratio, "output_format": "jpeg", "resolution": resolution}
    req = urllib.request.Request("https://fal.run/fal-ai/gemini-3-pro-image-preview/edit", data=json.dumps(body).encode(),
                                 headers={"Authorization": f"Key {key}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        url = json.load(r)["images"][0]["url"]
    raw = base64.b64decode(url.split(",", 1)[1]) if url.startswith("data:") else urllib.request.urlopen(url, timeout=180).read()
    out = Image.open(io.BytesIO(raw)).convert("RGB").resize(crop.size, Image.LANCZOS)
    OUT.mkdir(parents=True, exist_ok=True)
    out.save(OUT / f"last_paint_{time.strftime('%H%M%S')}.jpg", quality=88)          # what came back, whole, to look at
    full = im.copy()
    full.paste(out, box[:2])
    return Image.composite(full, im, mask.filter(ImageFilter.GaussianBlur(8)))


def joined(painted: Image.Image, land: Image.Image, at: tuple, d: dict, band: int = 50) -> Image.Image:
    """The land put back over the painting, fading into it over its outer band so the join does not show (Gemini repaints the whole
    picture a little and lightens it towards the mist), but with every place's own drawing kept whole even at the edge."""
    x0, y0 = at
    m = Image.new("L", painted.size, 0)
    dr = ImageDraw.Draw(m)
    dr.rectangle((x0 + band, y0 + band, x0 + land.width - band, y0 + land.height - band), fill=255)
    for p in d["lieux"].values():
        x, y, r = x0 + p["x"] * land.width, y0 + p["y"] * land.height, 120
        dr.ellipse((x - r, y - r, x + r, y + r), fill=255)
    edge = Image.new("L", painted.size, 0)
    ImageDraw.Draw(edge).rectangle((x0 + 4, y0 + 4, x0 + land.width - 4, y0 + land.height - 4), fill=255)
    m = ImageChops.multiply(m.filter(ImageFilter.GaussianBlur(max(24, band // 2))), edge.filter(ImageFilter.GaussianBlur(3)))
    full = painted.copy()
    full.paste(land, at)
    return Image.composite(full, painted, m)


def grown(d: dict, k: float) -> dict:
    """The same world on a picture k times larger, the land in the middle: every coordinate moves, nothing else."""
    off = (1 - 1 / k) / 2
    at = lambda v: round(v / k + off, 4)          # noqa: E731
    d = json.loads(json.dumps(d))
    for p in d["lieux"].values():
        p["x"], p["y"] = at(p["x"]), at(p["y"])
    for r in d["routes"]:
        r["trace"] = [[at(x), at(y)] for x, y in r.get("trace", [])]
    d["cadre"] = [round(off, 4), round(off, 4), round(1 - off, 4), round(1 - off, 4)]
    d["echelle"] = k
    d.setdefault("regions", [])
    return d


def etendre(name: str, k: float, essai: bool) -> None:
    path = world_path(name)
    d = json.loads(path.read_text(encoding="utf-8"))
    if d.get("cadre"):
        raise SystemExit(f"{name} has already grown (cadre {d['cadre']}): add regions with « region ».")
    pic = picture_path(d)
    land = Image.open(pic).convert("RGB")
    W, H = round(land.width * k), round(land.height * k)
    x0, y0 = (W - land.width) // 2, (H - land.height) // 2
    canvas = Image.new("RGB", (W, H), GREY)
    canvas.paste(land, (x0, y0))
    mask = Image.new("L", (W, H), 255)
    seam = 10                                                                                        # the land's very edge is repainted too, for a seam that does not show
    ImageDraw.Draw(mask).rectangle((x0 + seam, y0 + seam, x0 + land.width - seam, y0 + land.height - seam), fill=0)
    new = grown(d, k)
    OUT.mkdir(parents=True, exist_ok=True)
    if essai:
        mask.save(OUT / f"{name}_mask.png")
        canvas.save(OUT / f"{name}_start.jpg", quality=90)
        print("essai:", OUT / f"{name}_mask.png", OUT / f"{name}_start.jpg", "cadre", new["cadre"])
        return
    painted = joined(paint(canvas, mask, MARGIN, context=0), land, (x0, y0), d)
    keep(path, pic)
    painted.save(pic, quality=92)
    path.write_text(json.dumps(new, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"grown x{k}: {pic} {W}x{H}, cadre {new['cadre']}")


def moved(d: dict, old: tuple[int, int], new: tuple[int, int], at: tuple[int, int], k: float) -> dict:
    """The same world on a larger picture where the old one now sits at pixel `at`: every coordinate (places, roads, the first land's
    frame, the regions' boxes) follows; « echelle » is multiplied by k (how much bigger than the land as first painted)."""
    fx = lambda v: round((v * old[0] + at[0]) / new[0], 4)          # noqa: E731
    fy = lambda v: round((v * old[1] + at[1]) / new[1], 4)          # noqa: E731
    d = json.loads(json.dumps(d))
    for p in d["lieux"].values():
        p["x"], p["y"] = fx(p["x"]), fy(p["y"])
    for r in d["routes"]:
        r["trace"] = [[fx(x), fy(y)] for x, y in r.get("trace", [])]
    c = d["cadre"]
    d["cadre"] = [fx(c[0]), fy(c[1]), fx(c[2]), fy(c[3])]
    for reg in d.get("regions", []):
        b = reg["boite"]
        reg["boite"] = [fx(b[0]), fy(b[1]), fx(b[2]), fy(b[3])]
    d["echelle"] = round(1 / (d["cadre"][2] - d["cadre"][0]), 4)          # the screens draw the picture this many land-widths wide (web/world.js)
    return d


MARGIN_AGAIN = ("seen straight from above exactly like the land in the middle, a flat illustrated atlas plate, NO horizon, NO sky, NO "
                "perspective, NO clouds above the land. Around the painted land, more country nobody has mapped yet, with no towns, no "
                "buildings, no roads: to the NORTH, beyond the snowy mountains at the top of the land, a wide temperate country seen from above "
                "(rolling green hills, dark old forests, a broad river winding west to the sea, farmland-coloured meadows, a few far blue-grey "
                "mountain ridges at the very top); to the WEST and SOUTH-WEST the open grey sea of the coast with drifting mist and a few tiny "
                "rocky islets, the coastline continuing north along the new country; to the EAST, dry ochre hills and badlands; to the SOUTH, "
                "misty moors then the sea. Only the outermost edge of the whole picture fades softly into pale mist")


def agrandir(name: str, w: float, h: float, top: float, essai: bool) -> None:
    """Once more (Alex, 14 Dec 2026: « agrandis la carte du monde considérablement », the Val-Royal north of the coast): the picture
    grows w times wide and h times high; `top` is the share of the new height put above (0.5 = centred). Only the land as first painted
    (the « cadre ») is kept; everything around it, the old unknown margin included, is painted again in one piece at 4K (a first try kept
    the old margin: its edge showed as a pale rectangle, and the north came back as a landscape with a sky)."""
    path = world_path(name)
    d = json.loads(path.read_text(encoding="utf-8"))
    if not d.get("cadre"):
        raise SystemExit(f"{name} has not grown yet: « etendre » first.")
    pic = picture_path(d)
    cur = Image.open(pic).convert("RGB")
    c = d["cadre"]
    box = (round(c[0] * cur.width), round(c[1] * cur.height), round(c[2] * cur.width), round(c[3] * cur.height))
    land = cur.crop(box)
    W, H = round(cur.width * w), round(cur.height * h)
    x0, y0 = (W - cur.width) // 2, round((H - cur.height) * top)
    at = (x0 + box[0], y0 + box[1])
    canvas = Image.new("RGB", (W, H), GREY)
    canvas.paste(land, at)
    mask = Image.new("L", (W, H), 255)
    seam = 10
    ImageDraw.Draw(mask).rectangle((at[0] + seam, at[1] + seam, at[0] + land.width - seam, at[1] + land.height - seam), fill=0)
    new = moved(d, cur.size, (W, H), (x0, y0), max(w, h))
    OUT.mkdir(parents=True, exist_ok=True)
    if essai:
        canvas.save(OUT / f"{name}_start2.jpg", quality=90)
        print("essai:", OUT / f"{name}_start2.jpg", f"{W}x{H}", "cadre", new["cadre"])
        return
    painted = paint(canvas, mask, MARGIN_AGAIN, context=0, resolution="4K")          # a picture this large: 2K would blur the new lands
    inland = {"lieux": {k: {**p, "x": (p["x"] - c[0]) / (c[2] - c[0]), "y": (p["y"] - c[1]) / (c[3] - c[1])} for k, p in d["lieux"].items()
                        if c[0] <= p["x"] <= c[2] and c[1] <= p["y"] <= c[3]}}
    painted = joined(painted, land, at, inland)
    keep(path, pic)
    painted.save(pic, quality=92)
    path.write_text(json.dumps(new, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"grown {w}x{h}: {pic} {W}x{H}, cadre {new['cadre']}")


def upscale(im: Image.Image, scale: int = 2) -> Image.Image:
    """Real-ESRGAN on fal: the picture `scale` times larger with its lines kept sharp (a few cents)."""
    b = io.BytesIO()
    im.save(b, "PNG")
    body = {"image_url": "data:image/png;base64," + base64.b64encode(b.getvalue()).decode(), "scale": scale, "model": "RealESRGAN_x4plus", "output_format": "png"}
    req = urllib.request.Request("https://fal.run/fal-ai/esrgan", data=json.dumps(body).encode(),
                                 headers={"Authorization": f"Key {gen_art.cred('FAL_KEY')}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        url = json.load(r)["image"]["url"]
    raw = base64.b64decode(url.split(",", 1)[1]) if url.startswith("data:") else urllib.request.urlopen(url, timeout=180).read()
    return Image.open(io.BytesIO(raw)).convert("RGB")


def reechelonner(name: str, width: int, land_w: int, height: int, above: int, essai: bool) -> None:
    """Les Terres made bigger inside the world (Alex, 14 Dec 2026: « les premières régions semblent super condensées, on peut
    rééquilibrer ? »): the land as first painted is upscaled to land_w pixels wide (Real-ESRGAN), set `above` pixels from the top of a
    width x height picture, and everything around it painted again at 4K at that scale. Places, roads and the frame follow."""
    path = world_path(name)
    d = json.loads(path.read_text(encoding="utf-8"))
    if not d.get("cadre"):
        raise SystemExit(f"{name} has not grown yet: « etendre » first.")
    pic = picture_path(d)
    cur = Image.open(pic).convert("RGB")
    c = d["cadre"]
    box = (round(c[0] * cur.width), round(c[1] * cur.height), round(c[2] * cur.width), round(c[3] * cur.height))
    small = cur.crop(box)
    land_h = round(land_w * small.height / small.width)
    at = ((width - land_w) // 2, above)
    k = land_w / small.width
    # every coordinate: from the old picture's pixels, through the land, to the new picture
    fx = lambda v: round((at[0] + (v * cur.width - box[0]) * k) / width, 4)          # noqa: E731
    fy = lambda v: round((at[1] + (v * cur.height - box[1]) * k) / height, 4)          # noqa: E731
    new = json.loads(json.dumps(d))
    for p in new["lieux"].values():
        p["x"], p["y"] = fx(p["x"]), fy(p["y"])
    for r in new["routes"]:
        r["trace"] = [[fx(x), fy(y)] for x, y in r.get("trace", [])]
    new["cadre"] = [round(at[0] / width, 4), round(at[1] / height, 4), round((at[0] + land_w) / width, 4), round((at[1] + land_h) / height, 4)]
    for reg in new.get("regions", []):
        b = reg["boite"]
        reg["boite"] = [fx(b[0]), fy(b[1]), fx(b[2]), fy(b[3])]
    new["echelle"] = round(width / land_w, 4)
    if essai:
        print("essai:", f"{width}x{height}", "land", land_w, land_h, "at", at, "cadre", new["cadre"], "echelle", new["echelle"])
        return
    big = upscale(small, 2).resize((land_w, land_h), Image.LANCZOS)
    OUT.mkdir(parents=True, exist_ok=True)
    big.save(OUT / "terres_upscaled.jpg", quality=92)
    canvas = Image.new("RGB", (width, height), GREY)
    canvas.paste(big, at)
    mask = Image.new("L", (width, height), 255)
    ImageDraw.Draw(mask).rectangle((at[0] + 10, at[1] + 10, at[0] + land_w - 10, at[1] + land_h - 10), fill=0)
    painted = paint(canvas, mask, MARGIN_AGAIN, context=0, resolution="4K")
    inland = {"lieux": {key: {**p, "x": (p["x"] - c[0]) / (c[2] - c[0]), "y": (p["y"] - c[1]) / (c[3] - c[1])} for key, p in d["lieux"].items()
                        if c[0] <= p["x"] <= c[2] and c[1] <= p["y"] <= c[3]}}
    painted = joined(painted, big, at, inland, band=round(150 * k))          # the land's own misty edge fades into the new paint
    keep(path, pic)
    painted.save(pic, quality=90)
    path.write_text(json.dumps(new, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"rescaled: {pic} {width}x{height}, land {land_w}x{land_h} at {at}, cadre {new['cadre']}")


def placed(spec: dict) -> tuple[dict, list]:
    """The spec's places and roads in whole-picture coordinates."""
    x0, y0, x1, y1 = spec["boite"]
    at = lambda u, v: [round(x0 + u * (x1 - x0), 4), round(y0 + v * (y1 - y0), 4)]          # noqa: E731
    lieux = {}
    for pid, p in spec.get("lieux", {}).items():
        x, y = at(p["u"], p["v"])
        lieux[pid] = {"nom": p["nom"], "x": x, "y": y, "genre": p.get("genre", "lieu"), **({"note": p["note"]} if p.get("note") else {})}
    routes = [{**{k: v for k, v in r.items() if k != "trace"}, "trace": [at(u, v) for u, v in r.get("trace", [])]} for r in spec.get("routes", [])]
    return lieux, routes


def check_spec(d: dict, spec: dict) -> list[str]:
    bad = []
    x0, y0, x1, y1 = spec.get("boite", [0, 0, 0, 0])
    if not (0 <= x0 < x1 <= 1 and 0 <= y0 < y1 <= 1):
        bad.append("boite: [x0, y0, x1, y1] between 0 and 1")
    c = d.get("cadre")
    if not c:
        bad.append("the world has not grown yet: run « etendre » first")
    else:
        inter = max(0, min(x1, c[2]) - max(x0, c[0])) * max(0, min(y1, c[3]) - max(y0, c[1]))
        if inter > .15 * (x1 - x0) * (y1 - y0):
            bad.append("the box lies on the painted land: put it in the unknown lands around it")
    for reg in d.get("regions", []):
        b = reg["boite"]
        if min(x1, b[2]) > max(x0, b[0]) and min(y1, b[3]) > max(y0, b[1]):
            bad.append(f"the box overlaps the region « {reg['nom']} »")
        if reg["id"] == spec.get("id"):
            bad.append(f"a region « {spec['id']} » exists already")
    names = set(d["lieux"]) | set(spec.get("lieux", {}))
    for pid in spec.get("lieux", {}):
        if pid in d["lieux"]:
            bad.append(f"place id « {pid} » exists already")
    ids = {r["id"] for r in d["routes"]}
    for r in spec.get("routes", []):
        if r.get("de") not in names or r.get("a") not in names:
            bad.append(f"road {r.get('id')}: unknown end ({r.get('de')} / {r.get('a')})")
        if r.get("id") in ids:
            bad.append(f"road id « {r.get('id')} » exists already")
        if not isinstance(r.get("jours"), (int, float)) or r["jours"] <= 0:
            bad.append(f"road {r.get('id')}: jours, a number of days")
    for key in ("id", "nom", "peinture"):
        if not spec.get(key):
            bad.append(f"{key} missing")
    return bad


def with_region(d: dict, spec: dict) -> dict:
    d = json.loads(json.dumps(d))
    lieux, routes = placed(spec)
    d["lieux"].update(lieux)
    d["routes"] += routes
    d["regions"].append({"id": spec["id"], "nom": spec["nom"], "boite": spec["boite"], "aventures": spec.get("aventures", [])})
    d["aventures"] += [a for a in spec.get("aventures", []) if a not in d["aventures"]]
    return d


def region(spec_path: Path, essai: bool) -> None:
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    path = world_path(spec.get("monde", "terres"))
    d = json.loads(path.read_text(encoding="utf-8"))
    bad = check_spec(d, spec)
    if bad:
        raise SystemExit("spec refused:\n- " + "\n- ".join(bad))
    pic = picture_path(d)
    im = Image.open(pic).convert("RGB")
    x0, y0, x1, y1 = spec["boite"]
    box = (round(x0 * im.width), round(y0 * im.height), round(x1 * im.width), round(y1 * im.height))
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rectangle(box, fill=255)
    new = with_region(d, spec)
    OUT.mkdir(parents=True, exist_ok=True)
    if essai:
        look = im.copy()
        dr = ImageDraw.Draw(look)
        dr.rectangle(box, outline=(242, 181, 68), width=4)
        for p in new["lieux"].values():
            x, y = p["x"] * im.width, p["y"] * im.height
            dr.ellipse((x - 9, y - 9, x + 9, y + 9), outline=(255, 255, 255), width=3)
        for r in new["routes"]:
            pts = [(new["lieux"][r["de"]]["x"], new["lieux"][r["de"]]["y"]), *map(tuple, r.get("trace", [])), (new["lieux"][r["a"]]["x"], new["lieux"][r["a"]]["y"])]
            dr.line([(x * im.width, y * im.height) for x, y in pts], fill=(255, 255, 255), width=2)
        look.save(OUT / f"{spec['id']}_essai.jpg", quality=88)
        print("essai:", OUT / f"{spec['id']}_essai.jpg")
        return
    painted = paint(im, mask, spec["peinture"])
    keep(path, pic)
    painted.save(pic, quality=92)
    path.write_text(json.dumps(new, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"region {spec['nom']} painted in {box}, {len(spec.get('lieux', {}))} places, {len(spec.get('routes', []))} roads")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("etendre")
    e.add_argument("--monde", default="terres")
    e.add_argument("--fois", type=float, default=1.5)
    e.add_argument("--essai", action="store_true")
    g = sub.add_parser("agrandir")
    g.add_argument("--monde", default="terres")
    g.add_argument("--large", type=float, default=1.5)
    g.add_argument("--haut", type=float, default=1.8)
    g.add_argument("--dessus", type=float, default=0.75, help="share of the new height put above the picture (0.5 centred)")
    g.add_argument("--essai", action="store_true")
    q = sub.add_parser("reechelonner")
    q.add_argument("--monde", default="terres")
    q.add_argument("--largeur", type=int, default=4096)
    q.add_argument("--terre", type=int, default=2400, help="width of the land as first painted, in pixels")
    q.add_argument("--hauteur", type=int, default=3400)
    q.add_argument("--dessus", type=int, default=1350, help="pixels above the land")
    q.add_argument("--essai", action="store_true")
    r = sub.add_parser("region")
    r.add_argument("spec", type=Path)
    r.add_argument("--essai", action="store_true")
    a = ap.parse_args()
    if a.cmd == "etendre":
        etendre(a.monde, a.fois, a.essai)
    elif a.cmd == "reechelonner":
        reechelonner(a.monde, a.largeur, a.terre, a.hauteur, a.dessus, a.essai)
    elif a.cmd == "agrandir":
        agrandir(a.monde, a.large, a.haut, a.dessus, a.essai)
    else:
        region(a.spec, a.essai)
