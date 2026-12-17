"""The plan of a character's bastion (DND-1a0 follow-up, Alex 3 Dec 2026: "plan sur mesure"): its rooms laid out on a grid from the sheet
(a Cramped room is 2 by 2 squares, a Roomy one 4 by 4, a Vast one 6 by 6, as the book's 4, 16 and 36 squares), a coloured sketch of
it, then the sketch painted into a realistic top-down picture by the image model the other maps use (Gemini 3 Pro image edit, through
tools/repaint_rues.py), and a map the GM plays like any place: `[CARTE] {"lieu": "bastion_<id>"}`.

Layout (Alex: "un mini château, avec cour intérieure"): four wings of rooms round an open courtyard, a round tower at each corner, a
gatehouse in the middle of the south wing; each room opens onto the courtyard through a doorway two squares wide.
Files: the map JSON in <the table's folder>/bastions/bastion_<id>.json, its picture in web/art/bastions/<table>_<id>.jpg (both kept out of
git: they are the family's, like the sheets). With DND_ART=off (tests) the sketch itself is the picture and nothing leaves the PC."""
from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SIZE = {"exigu": 2, "spacieux": 4, "vaste": 6}
C = 64

# what each room looks like from above, for the painting (English: the image model's language)
LOOK = {
    "chambre": "a bedroom with a wooden bed, a chest and a rug", "salle_a_manger": "a dining room with a long wooden table and benches",
    "salon": "a parlor with armchairs, a low table and a fireplace", "cour": "an open courtyard of flagstones with a well",
    "cuisine": "a kitchen with a hearth, a big table, pots and hanging herbs", "entrepot": "a storeroom with crates, sacks and barrels",
    "etude_arcanique": "an arcane study with desks covered in open books, scrolls and a glowing crystal",
    "armurerie": "an armory with weapon racks, armor on stands and shields on the walls", "caserne": "a barrack with rows of bunk beds and footlockers",
    "demi_plan": "a bare room of smooth grey stone with a shimmering magic doorway drawn on the floor",
    "salle_de_jeux": "a gaming hall with card tables, a dartboard and dice tables", "jardin": "an indoor garden of flower and herb beds with paths",
    "serre": "a greenhouse with glass panels, potted exotic plants and one glowing magical plant",
    "maison_de_guilde": "a guildhall meeting room with a long table, banners and a strongbox",
    "laboratoire": "an alchemy laboratory with glass flasks, a burner and shelves of jars", "bibliotheque": "a library with tall bookshelves and a reading table",
    "salle_de_meditation": "a meditation chamber with cushions on the floor and candles", "menagerie": "a menagerie with straw-filled animal pens behind wooden fences",
    "observatoire": "an observatory with a big brass telescope and star charts on the floor", "taverne": "a pub with a bar counter, barrels and small tables",
    "reliquaire": "a reliquary with a stone altar and small glass cases holding relics", "sacristie": "a sacristy with vestments, chalices and a holy water basin",
    "sanctuaire": "a sanctuary with an altar, candles and a holy symbol on the floor", "sanctum": "a sanctum with a stone altar under a ring of runes",
    "scriptorium": "a scriptorium with writing desks, ink pots and a small printing press", "forge": "a smithy with a glowing forge, an anvil and a water trough",
    "ecurie": "a stable with horse stalls, hay and saddles", "cercle_teleportation": "a room with a large glowing magic circle inscribed on the floor",
    "theatre": "a small theater with a wooden stage, a curtain and rows of benches", "salle_entrainement": "a training area with sand floor, training dummies and weapon racks",
    "salle_trophees": "a trophy room with mounted monster heads, a stuffed bear and display cases",
    "archives": "an archive with shelves of scroll cases and a large map table", "atelier": "a workshop with workbenches, tools on the walls and lumber",
    "salle_guerre": "a war room with a big table holding a campaign map and figurines",
}
COLOUR = {"chambre": (150, 110, 80), "salle_a_manger": (160, 120, 70), "salon": (140, 90, 90), "cour": (170, 165, 150), "cuisine": (170, 130, 90),
          "entrepot": (120, 100, 70), "forge": (200, 90, 40), "jardin": (70, 140, 60), "serre": (90, 170, 120), "bibliotheque": (110, 70, 50),
          "etude_arcanique": (90, 80, 160), "caserne": (110, 110, 100), "armurerie": (90, 95, 110)}


def rooms_of(rules, bastion: dict) -> list[dict]:
    """The rooms of a bastion, as the plan draws them: basic ones then special ones, with their size in squares."""
    kinds = {k["id"]: k for k in rules.data.get("basiques", {}).get("types", [])}
    out = []
    for b in bastion.get("basiques") or []:
        k = kinds.get(b.get("type"))
        if k:
            out.append({"id": b["type"], "nom": k["fr"], "taille": SIZE.get(b.get("espace"), 2)})
    for fid in bastion.get("installations") or []:
        f = rules.facilities.get(fid)
        if f:
            out.append({"id": fid, "nom": f["fr"], "taille": SIZE.get(f.get("espace"), 4)})
    seen = {}
    for r in out:                          # two bedrooms: « Chambre », « Chambre 2 »
        seen[r["nom"]] = seen.get(r["nom"], 0) + 1
        if seen[r["nom"]] > 1:
            r["nom"] = f"{r['nom']} {seen[r['nom']]}"
    return out


def signature(rules, bastion: dict) -> str:
    return hashlib.sha1(json.dumps([[(r["id"], r["taille"]) for r in rooms_of(rules, bastion)], bool(bastion.get("remparts"))]).encode()).hexdigest()[:12]


WINGS = ("nord", "est", "sud", "ouest")
D, CW, CH, M = 6, 14, 13, 1          # wing depth (a Vast room), courtyard width and height, the ground outside
# the eight places of the castle, in the order they are given (the first rooms of the sheet in the north wing, the main hall), as
# (wing, start along the wing, length): north and south run west to east from the courtyard's west edge, east and west north to south
SLOTS = [("nord", 0, 6), ("nord", 7, 7), ("ouest", 0, 6), ("est", 0, 6), ("ouest", 7, 6), ("est", 7, 6), ("sud", 0, 6), ("sud", 10, 4)]
GATE = ("sud", 7, 2)
SLOT_NAMES = {0: "aile nord, côté ouest", 1: "aile nord, côté est", 2: "aile ouest, au nord", 3: "aile est, au nord", 4: "aile ouest, au sud",
              5: "aile est, au sud", 6: "aile sud, à l'ouest de la porterie", 7: "aile sud, à l'est de la porterie"}


def layout(rooms: list[dict], walls: bool = False) -> dict:
    """The castle (Alex 3 Dec 2026: "un mini château presque vide qu'on fait évoluer"): the same footprint from level 5 on, four wings round
    an open courtyard, eight places for rooms that never move (the sheet's rooms in their order; the places left are empty wings still
    to be fitted out), a gatehouse in the south wing. Corner towers and the curtain wall come with the defensive walls bought (the book's
    250 GP per square); before that the corners are open ground. Every room opens onto the courtyard through a doorway two squares wide."""
    x_w0 = M + 1; x_c0 = x_w0 + D + 1; x_e0 = x_c0 + CW + 1
    y_n0 = M + 1; y_c0 = y_n0 + D + 1; y_s0 = y_c0 + CH + 1
    cols, nrows = x_e0 + D + 1 + M, y_s0 + D + 1 + M
    g = [["."] * cols for _ in range(nrows)]
    for y in range(M, nrows - M):
        for x in range(M, cols - M):
            g[y][x] = "#"
    for y in range(y_c0, y_c0 + CH):
        for x in range(x_c0, x_c0 + CW):
            g[y][x] = "."
    if not walls:          # no towers yet: open ground at the four corners
        for xs in (range(M, x_w0 + D), range(x_e0, cols - M)):
            for ys in (range(M, y_n0 + D), range(y_s0, nrows - M)):
                for y in ys:
                    for x in xs:
                        g[y][x] = "."

    def box(wing, start, length):
        if wing in ("nord", "sud"):
            x0, x1 = x_c0 + start, x_c0 + start + length - 1
            y0 = y_n0 if wing == "nord" else y_s0
            mid = (x0 + x1 + 1) // 2
            wall = y_c0 - 1 if wing == "nord" else y_s0 - 1
            return [x0, y0, x1, y0 + D - 1], [(mid - 1, wall), (mid, wall)]
        y0, y1 = y_c0 + start, y_c0 + start + length - 1
        x0 = x_w0 if wing == "ouest" else x_e0
        mid = (y0 + y1 + 1) // 2
        wall = x_c0 - 1 if wing == "ouest" else x_e0 - 1
        return [x0, y0, x0 + D - 1, y1], [(wall, mid - 1), (wall, mid)]

    def open_(b, doors):
        for y in range(b[1], b[3] + 1):
            for x in range(b[0], b[2] + 1):
                g[y][x] = "."
        for x, y in doors:
            g[y][x] = "."

    taken: dict[int, dict] = {}
    extra = []
    for r in rooms:          # each room, in the sheet's order, in a free place big enough for it: the same place every time
        free = [k for k, sl in enumerate(SLOTS) if k not in taken and sl[2] >= r["taille"]]
        k = min(free, key=lambda k: (SLOTS[k][2], k)) if free else None          # the smallest place that holds it: the big ones stay for big rooms
        if k is None:
            extra.append(r["nom"])
        else:
            taken[k] = r
    placed = []
    for k, slot in enumerate(SLOTS):
        b, doors = box(*slot)
        open_(b, doors)
        r = taken.get(k) or {"id": "vide", "nom": f"Aile vide ({SLOT_NAMES[k]})", "taille": 0}
        placed.append({**r, "box": b, "porte": [*doors[0], *doors[-1]], "aile": slot[0], "place": k,
                       "alcove": 0 < r["taille"] ** 2 < (b[2] - b[0] + 1) * (b[3] - b[1] + 1)})
    b, doors = box(*GATE)
    open_(b, doors)
    for x, _ in doors:
        g[nrows - M - 1][x] = "."
    gate = [doors[0][0], nrows - 1]
    return {"cols": cols, "rows": nrows, "grille": ["".join(r) for r in g], "pieces": placed, "porterie": b, "remparts": walls,
            "cour": [x_c0, y_c0, x_c0 + CW - 1, y_c0 + CH - 1], "entree": gate, "en_trop": extra}


def sketch(plan: dict):
    """The layout the painter works over: dark walls, light neutral floors (strong colours bleed into the painting), the courtyard's
    cobbles, grass outside, round towers at the corners when the walls are bought."""
    from PIL import Image, ImageDraw, ImageFilter
    cols, nrows = plan["cols"], plan["rows"]
    im = Image.new("RGB", (cols * C, nrows * C), (40, 38, 36))
    d = ImageDraw.Draw(im)
    cx0, cy0, cx1, cy1 = plan["cour"]
    inside = lambda x, y, b: b[0] <= x <= b[2] and b[1] <= y <= b[3]
    for y, row in enumerate(plan["grille"]):
        for x, ch in enumerate(row):
            if ch != ".":
                continue
            if inside(x, y, [cx0, cy0, cx1, cy1]) or inside(x, y, plan["porterie"]):
                col = (140, 136, 128)                      # cobbles
            elif any(inside(x, y, p["box"]) for p in plan["pieces"]):
                col = (196, 178, 150)                      # a room's floor
            elif any(abs(x - a) + abs(y - b) == 1 and inside(a, b, p["box"]) for p in plan["pieces"] for a, b in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))):
                col = (170, 150, 120)                      # a doorway
            else:
                col = (92, 130, 64)                        # grass
            d.rectangle([x * C, y * C, (x + 1) * C - 1, (y + 1) * C - 1], fill=col)
    for p in plan["pieces"]:
        if p["id"] == "vide":
            x0, y0, x1, y1 = p["box"]
            d.rectangle([x0 * C, y0 * C, (x1 + 1) * C - 1, (y1 + 1) * C - 1], fill=(168, 160, 148))
    if plan["remparts"]:
        r = 3.5 * C
        for cx, cy in ((M + 3.5, M + 3.5), (cols - M - 3.5, M + 3.5), (M + 3.5, nrows - M - 3.5), (cols - M - 3.5, nrows - M - 3.5)):
            d.ellipse([cx * C - r, cy * C - r, cx * C + r, cy * C + r], fill=(70, 74, 82))
    d.ellipse([((cx0 + cx1) / 2) * C - C * .8, ((cy0 + cy1) / 2) * C - C * .8, ((cx0 + cx1) / 2) * C + C * 1.8, ((cy0 + cy1) / 2) * C + C * 1.8], fill=(60, 60, 64))
    return im.filter(ImageFilter.GaussianBlur(1.2))


def prompt(plan: dict, name: str) -> str:
    side = {"nord": "In the top wing, from left to right", "est": "In the right wing, from top to bottom",
            "sud": "In the bottom wing, on the left and on the right of the gatehouse", "ouest": "In the left wing, from top to bottom"}
    look = lambda p: "an empty bare stone room still being fitted out, with a few stacked building stones, planks and a ladder" if p["id"] == "vide" else LOOK.get(p["id"], "a room")
    parts = [side[w] + ": " + "; ".join(look(p) for p in sorted((p for p in plan["pieces"] if p["aile"] == w), key=lambda p: (p["box"][1], p["box"][0]))) + "."
             for w in WINGS]
    corners = ("A thick curtain wall all round, with a round stone tower at each of the four corners (their conical slate roofs seen from straight "
               "above, closed)." if plan["remparts"] else
               "No towers yet: at the four corners there is only grass and a few building stones, the four wings are joined only at the courtyard's corners.")
    return ("Turn this rough colour layout into one realistic orthographic plan view of a small fantasy stone castle, like a top-down tabletop "
            "battle map. ONE single camera far above the centre looks straight down at the whole castle: no perspective at all, no vanishing points, "
            "every room seen from exactly the same angle. Every object is seen only from its top: a bed shows its blanket and pillow from above, "
            "bookshelves and racks show only their narrow top edges against the walls, tables show their tabletops, chairs their seats; never the "
            "front, side or headboard of any furniture, never the face of a wall. Every block keeps its exact place and size: the near-black "
            "lines are the walls, exactly as thick and exactly where they are drawn, light blocks are room floors, grey is the cobbled courtyard, "
            "green is grass; the castle fills the picture the same way the layout does. A realistic photograph, not a drawing. Four wings of rooms "
            "with thick stone outer walls, their roofs removed so the rooms show, round an open courtyard of cobblestones with a stone well in its "
            f"middle. {corners} A gatehouse with an open wooden gate in the bottom wing. Every room opens onto the courtyard through a wide doorway. "
            f"{' '.join(parts)} Outside, grass and a dirt path leading to the gate. Warm daylight. Real materials, sharp detail, no people, no text, "
            "no grid lines, no frame.")


def aspect(cols: int, rows: int) -> str:
    choices = {"21:9": 21 / 9, "16:9": 16 / 9, "3:2": 1.5, "4:3": 4 / 3, "5:4": 1.25, "1:1": 1.0}
    return min(choices, key=lambda k: abs(choices[k] - cols / rows))


def build(rules, sheet: dict, maps_dir: Path, art_dir: Path, table: str = "famille") -> dict:
    """Lay out, paint and write the plan of this character's bastion. Returns {"carte", "sig", "image"}. Slow (a painting): run it in a thread."""
    b = sheet.get("bastion") or {}
    cid = str(sheet.get("id") or "x")
    place = f"bastion_{cid}".replace("-", "_")
    plan = layout(rooms_of(rules, b), bool(b.get("remparts")))
    im = sketch(plan)
    art_dir.mkdir(parents=True, exist_ok=True)
    maps_dir.mkdir(parents=True, exist_ok=True)
    picture = art_dir / f"{table}_{cid}.jpg"
    if os.environ.get("DND_ART") == "off":
        im.save(picture, quality=90)
    else:
        sys.path.insert(0, str(ROOT / "tools"))
        import repaint_rues
        body = {"prompt": prompt(plan, b.get("nom") or ""), "image_urls": [repaint_rues.uri(im)], "num_images": 1,
                "aspect_ratio": aspect(plan["cols"], plan["rows"]), "output_format": "jpeg", "resolution": "2K"}
        from PIL import Image
        got = repaint_rues.call(repaint_rues.MODELS["banana-pro"], body)
        got.resize((plan["cols"] * C, plan["rows"] * C), Image.LANCZOS).save(picture, quality=92)
    owner = sheet.get("nom") or ""
    cx0, cy0, cx1, cy1 = plan["cour"]
    gx0, gy0, gx1, gy1 = plan["porterie"]
    zones = {"entrée": plan["entree"], "porterie": [gx0, (gy0 + gy1) // 2], "cour": [(cx0 + cx1) // 2, (cy0 + cy1) // 2 + 2]}
    for p in plan["pieces"]:
        x0, y0, x1, y1 = p["box"]
        zones[p["nom"].lower() if p["id"] != "vide" else SLOT_NAMES[p["place"]]] = [(x0 + x1) // 2, (y0 + y1) // 2]
    data = {"cols": plan["cols"], "rows": plan["rows"], "image": f"bastions/{picture.name}", "vue": "dessus", "sombre": False, "arrivee": "entrée",
            "description": (f"Le bastion de {owner}, « {b.get('nom') or 'sans nom'} », vu de haut sans son toit : " +
"un petit château carré" + (" avec une tour ronde à chaque coin et une enceinte" if plan["remparts"] else ", sans tours pour l'instant (les coins sont de l'herbe)")
                            + ", une cour pavée avec un puits au milieu, et autour d'elle "
                            + ", ".join(f"{p['nom'].lower()} ({SLOT_NAMES[p['place']]})" for p in plan["pieces"] if p["id"] != "vide")
                            + (f" ; {sum(p['id'] == 'vide' for p in plan['pieces'])} ailes encore vides, à aménager" if any(p["id"] == "vide" for p in plan["pieces"]) else "")
                            + " ; chaque pièce s'ouvre sur la cour ; on entre par la porterie au milieu de l'aile sud."),
            "zones": zones, "grille": plan["grille"],
            "decor": [{"nom": p["nom"], "cases": [p["box"]], "note": ("installation du bastion" if p["id"] in rules.facilities else "vide, à aménager" if p["id"] == "vide" else "pièce ordinaire")
                      + (f" ({p['taille'] * p['taille']} cases utiles, le reste est une alcôve)" if p.get("alcove") else "")} for p in plan["pieces"]],
            "objets": [], "bastion": {"proprietaire": owner, "sig": signature(rules, b)}}
    (maps_dir / f"{place}.json").write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return {"carte": place, "sig": data["bastion"]["sig"], "image": data["image"]}
