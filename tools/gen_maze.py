"""A small maze, made by rules rather than painted: corridors, a few rooms, dead ends, then doors, a locked gate and its lever, chests, a hidden
trapdoor and lights laid where the rules allow. The picture is put together from two textures (floor, rock), so the grid is exact by construction.

  python tools/gen_maze.py <place id> <theme> <seed> ["Name of the place"]
Output: data/maps/<place>.json (grid, zones, things, the way through for the GM) and web/art/map_<place>.jpg.
Themes: see THEMES; their textures are painted once (web/art/decor/tex_<theme>_sol.jpg, _roc.jpg).
Run tools/build_map_objects.py afterwards only if that script lists the place: it does not, the maze carries its own things.
"""
import json
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter

import gen_art

ROOT = Path(__file__).resolve().parent.parent
ART = ROOT / "web" / "art"
COLS, ROWS, CELL = 24, 16, 64
NX, NY = 11, 7          # the maze is cut on a lattice of 11 x 7 nodes: node (i, j) is the square (1 + 2i, 1 + 2j)

THEMES = {
    "sel": {
        "sol": "Seamless flat texture seen from directly above: a floor of white rock salt crust, fine cracks, small glittering salt crystals, pale grey-white with a hint of teal, even soft light, no shadows, no objects, no text",
        "roc": "Seamless flat texture seen from directly above: rough craggy rock salt, grey-white blocks and ridges with dark teal crevices, heavier and darker than a floor, even soft light, no objects, no text",
        "mots": {"lieu": "des galeries taillées dans le sel", "sol": "sol de sel blanc craquelé", "mur": "parois de sel gris, froides et humides"},
    },
    "pierre": {
        "sol": "Seamless flat texture seen from directly above: old dungeon flagstones, worn grey stone slabs with moss in the joints, even soft light, no shadows, no objects, no text",
        "roc": "Seamless flat texture seen from directly above: rough dark bedrock, slate grey craggy stone with deep cracks, even soft light, no objects, no text",
        "mots": {"lieu": "des couloirs de vieille pierre", "sol": "dalles usées", "mur": "murs de roche sombre"},
    },
    "grotte": {
        "sol": "Seamless flat texture seen from directly above: a damp cave floor of packed brown-grey earth and smooth worn limestone with a few tiny pebbles, the same all over the image from edge to edge, no border of rocks, no frame, no vignette, even soft light, no shadows, no objects, no text",
        "roc": "Seamless flat texture seen from directly above: rough wet limestone cave rock, dark brown-grey lumps and folds with black hollows, heavier and darker than a floor, even soft light, no objects, no text",
        "mots": {"lieu": "des boyaux de grotte", "sol": "terre battue et calcaire usé, humides", "mur": "parois de calcaire ruisselantes"},
    },
    "bois": {
        "sol": "Seamless flat texture seen from directly above: an old wooden floor of wide worn planks, warm brown, nails, small gaps between the boards, even soft light, no shadows, no objects, no text",
        "roc": "Seamless flat texture seen from directly above: thick dark tarred timber beams packed side by side, almost black wood with iron bolts, even soft light, no objects, no text",
        "mots": {"lieu": "des couloirs de planches et de poutres", "sol": "plancher usé", "mur": "cloisons de grosses poutres goudronnées"},
    },
    "foret": {
        "sol": "Seamless flat texture seen from directly above: a forest floor, a path of bare earth with fallen brown leaves, moss, small roots and twigs, even soft light, no shadows, no objects, no text",
        "roc": "Seamless flat texture seen from directly above: a dense thicket seen from above, dark green bramble bushes and the crowns of small trees packed together, deep shadows between the leaves, even soft light, no text",
        "mots": {"lieu": "des sentiers sous les arbres", "sol": "terre, feuilles mortes et mousse", "mur": "fourrés de ronces et troncs serrés"},
    },
    "glace": {
        "sol": "Seamless flat texture seen from directly above: a frozen floor of blue-white ice dusted with snow, fine white cracks running everywhere, the same all over the image from edge to edge, no frame, no border, no snowflakes, no vignette, even soft light, no shadows, no objects, no text",
        "roc": "Seamless flat texture seen from directly above: jagged glacier ice, big broken blue ice blocks with deep dark blue crevices, even soft light, no objects, no text",
        "mots": {"lieu": "des couloirs dans la glace", "sol": "glace poudrée de neige", "mur": "murailles de glace bleue"},
    },
}
BUILT = {"pierre", "bois"}          # what people built stands straight; the rest is ground, and keeps the uneven line of ground


def texture(theme, part):
    path = ART / "decor" / f"tex_{theme}_{part}.jpg"
    if not path.exists():
        gen_art.OUT = path.parent
        gen_art.generate(f"tex_{theme}_{part}", 1024, 1024, THEMES[theme][part])
    return Image.open(path).convert("RGB").resize((768, 768))


def carve(rng):
    """The lattice: which nodes are joined. A depth-first walk gives one way between any two nodes; a few extra openings make loops; three rooms open the middle."""
    seen, links, stack = {(0, NY // 2)}, set(), [(0, NY // 2)]
    while stack:
        i, j = stack[-1]
        nxt = [(i + a, j + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= i + a < NX and 0 <= j + b < NY and (i + a, j + b) not in seen]
        if not nxt:
            stack.pop()
            continue
        n = rng.choice(nxt)
        links.add(frozenset(((i, j), n)))
        seen.add(n)
        stack.append(n)
    walls = [frozenset(((i, j), (i + a, j + b))) for i in range(NX) for j in range(NY) for a, b in ((1, 0), (0, 1)) if i + a < NX and j + b < NY]
    for w in rng.sample([w for w in walls if w not in links], 5):
        links.add(w)
    return links


def build(place, theme, seed, name):
    rng = random.Random(seed)
    links = carve(rng)
    grid = [["#"] * COLS for _ in range(ROWS)]
    cell = lambda n: (1 + 2 * n[0], 1 + 2 * n[1])
    for i in range(NX):
        for j in range(NY):
            x, y = cell((i, j))
            grid[y][x] = "."
    for link in links:
        (ax, ay), (bx, by) = (cell(n) for n in link)
        grid[(ay + by) // 2][(ax + bx) // 2] = "."
    rooms = []                                   # three rooms of 2 x 2 nodes (3 x 3 squares), apart from each other and from the way in
    spots = [(i, j) for i in range(2, NX - 2) for j in range(NY - 1)]
    rng.shuffle(spots)
    for i, j in spots:
        if len(rooms) < 3 and all(abs(i - a) > 2 or abs(j - b) > 2 for a, b in rooms):
            rooms.append((i, j))
            x0, y0 = cell((i, j))
            for x in range(x0, x0 + 3):
                for y in range(y0, y0 + 3):
                    grid[y][x] = "."
    start = cell((0, NY // 2))
    grid[start[1]][0] = "."                      # the way in, on the west edge

    def walk(src, shut=()):
        dist, todo = {src: 0}, [src]
        for c in todo:
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (c[0] + a, c[1] + b)
                if 0 <= n[0] < COLS and 0 <= n[1] < ROWS and grid[n[1]][n[0]] == "." and n not in dist and n not in shut:
                    dist[n] = dist[c] + 1
                    todo.append(n)
        return dist

    dist = walk(start)
    in_room = lambda c: any(cell(r)[0] <= c[0] <= cell(r)[0] + 2 and cell(r)[1] <= c[1] <= cell(r)[1] + 2 for r in rooms)
    free = lambda c: 0 <= c[0] < COLS and 0 <= c[1] < ROWS and grid[c[1]][c[0]] == "."
    ends = sorted((c for c in dist if not in_room(c) and sum(free((c[0] + a, c[1] + b)) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))) == 1 and c != (0, start[1])), key=lambda c: -(dist[c] + 3 * (abs(c[0] - start[0]) + abs(c[1] - start[1]))))
    goal = ends[0]                               # the far end: a dead end deep in the maze and far from the way in
    path, c = [goal], goal                       # the way through, from the far end back to the way in
    while c != start:
        c = min(((c[0] + a, c[1] + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (c[0] + a, c[1] + b) in dist), key=lambda n: dist[n])
        path.append(c)
    path.reverse()

    def door_ok(c):                              # the rule of server/tactical.py: in a line of wall, between two squares one can walk on
        x, y = c
        w = lambda cx, cy: not free((cx, cy))
        return not in_room(c) and ((w(x - 1, y) and w(x + 1, y) and free((x, y - 1)) and free((x, y + 1))) or (w(x, y - 1) and w(x, y + 1) and free((x - 1, y)) and free((x + 1, y))))

    things, used = [], {start, (0, start[1]), goal}

    def lay(nom, genre, c, **more):
        if genre in ("porte", "grille") and free((c[0], c[1] - 1)):          # the wall is on its left and right: the door stands across a way that runs north-south... or the other way
            more = {**more}
        elif genre in ("porte", "grille"):
            more = {**more, "angle": 90}
        things.append({"nom": nom, "genre": genre, "case": [c[0], c[1]], **more})
        used.add(c)

    # a locked gate on the way through, well past the middle, and its lever in a dead end that is reached without passing the gate
    # (a loop of the maze must not lead round it: shut, the gate cuts the far end off)
    gate = next((c for c in path[len(path) // 2:] if door_ok(c) and c not in used and goal not in walk(start, shut={c})), None)
    if gate:
        before = walk(start, shut={gate})
        lever = next((c for c in ends[1:] if c in before and c not in used), None)
        if lever:
            lay("grille des galeries", "grille", gate, etat="verrouillée", note="elle ne s'ouvre que par le levier du cul-de-sac ; la forcer : Force difficulté 20")
            lay("levier rouillé", "levier", lever, note="l'abaisser ouvre la grille des galeries : écris les deux changements d'état ensemble")
    doors = 0
    for r in rooms:                              # one door on a way into each room
        x0, y0 = cell(r)
        ring = [(x, y) for x in range(x0 - 1, x0 + 4) for y in range(y0 - 1, y0 + 4) if (x in (x0 - 1, x0 + 3)) != (y in (y0 - 1, y0 + 3))]
        ways = [c for c in ring if free(c) and door_ok(c) and c not in used]
        if ways:
            doors += 1
            lay(f"porte de la salle {len([t for t in things if t['genre'] == 'porte']) + 1}", "porte", rng.choice(ways), **({"etat": "verrouillée", "note": "serrure difficulté 13"} if doors == 2 else {}))
    for n, c in enumerate([c for c in ends[1:] if c not in used][:2]):          # chests at the bottom of the deepest dead ends
        lay("coffre du fond" if n == 0 else "vieux coffre", "coffre", c, **({"etat": "verrouillé"} if n == 0 else {}), note="le butin du lieu : à remplir selon l'aventure")
    trap = next((c for c in path[len(path) // 3: len(path) // 2] if not in_room(c) and c not in used), None)
    if trap:
        lay("dalle creuse", "fosse cachée", trap, taille=[1, 1], note="la table tient le piège (data/pieges.json) : la fosse s'ouvre sous qui marche dessus sans l'avoir trouvée")
    for n, r in enumerate(rooms):                # a brazier in the middle of each room, a torch at the way in
        x0, y0 = cell(r)
        lay(f"brasier de la salle {n + 1}", "brasier", (x0 + 1, y0 + 1), etat="allumé" if n == 0 else "éteint")
    lay("torche de l'entrée", "torche", (start[0] + 1, start[1]) if free((start[0] + 1, start[1])) else start)

    zones = {"entrée": [0, start[1]], "fond des galeries": list(goal)}
    for n, r in enumerate(rooms):
        zones[f"salle {n + 1}"] = [cell(r)[0] + 1, cell(r)[1] + 2]
    for n, c in enumerate([c for c in ends[1:5]]):
        zones[f"cul-de-sac {n + 1}"] = list(c)
    if gate:
        zones["devant la grille"] = list(path[path.index(gate) - 1])
    turns = [path[0]] + [path[k] for k in range(1, len(path) - 1) if (path[k][0] - path[k - 1][0], path[k][1] - path[k - 1][1]) != (path[k + 1][0] - path[k][0], path[k + 1][1] - path[k][1])] + [path[-1]]
    words = THEMES[theme]["mots"]
    data = {"cols": COLS, "rows": ROWS, "image": f"map_{place}.jpg", "sombre": True, "arrivee": "entrée", "labyrinthe": True,
            "description": f"{name}, vu de haut : {words['lieu']}, un labyrinthe de couloirs larges d'une case, trois salles, des culs-de-sac. Il fait noir : les joueurs ne voient que ce que leur lumière a touché, "
                           f"et ils déplacent eux-mêmes leurs pions. Ne leur décris jamais le plan : dis seulement ce qu'ils voient d'où ils sont. Le chemin de l'entrée au fond passe par les cases "
                           + " → ".join(f"[{x},{y}]" for x, y in turns) + f" ({len(path)} cases).",
            "zones": zones, "grille": ["".join(r) for r in grid],
            "decor": [{"nom": f"{words['sol']} des couloirs et des salles", "cases": [[0, 0, COLS - 1, ROWS - 1]]},
                      {"nom": words["mur"], "cases": [[0, 0, COLS - 1, ROWS - 1]], "note": "on ne passe pas, on ne voit pas à travers"}],
            "objets": things}
    sys.path.insert(0, str(Path(__file__).resolve().parent)); import map_view          # the map's "vue" (dessus / oblique) is kept (DND-l2n0)
    data = map_view.keep(place, data, 'dessus')
    (ROOT / "data" / "maps" / f"{place}.json").write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    paint(place, theme, grid, rng, {(t['case'][0] + i, t['case'][1] + j) for t in things for i in range((t.get('taille') or [1, 1])[0]) for j in range((t.get('taille') or [1, 1])[1])})
    print(f"{place}: {sum(r.count('.') for r in grid)} free squares, way through {len(path)} squares, {len(ends)} dead ends, {len(rooms)} rooms, {len(things)} things")
    print("\n".join("   " + "".join(r) for r in grid))


def outline(theme, grid, rng):
    """Where the floor is, as a picture (white = floor). The grid says which squares are free; the line between floor and wall is drawn by the
    nature of the place. Ground (salt, cave, forest, ice) keeps an uneven line: rounded corners, a trembling edge, widths that vary. What people
    built (stone, timber) stands straight, with its corners cut at 45 degrees. Either way the middle of a free square is floor and the middle of
    a full one is wall, so the picture never contradicts the rules."""
    size = (COLS * CELL, ROWS * CELL)
    free = lambda x, y: 0 <= x < COLS and 0 <= y < ROWS and grid[y][x] != "#"
    mask = Image.new("L", size, 0)
    d = ImageDraw.Draw(mask)
    for y in range(ROWS):
        for x in range(COLS):
            if free(x, y):
                d.rectangle([x * CELL, y * CELL, (x + 1) * CELL - 1, (y + 1) * CELL - 1], fill=255)
    if theme in BUILT:
        cut = 18
        for y in range(ROWS):
            for x in range(COLS):
                for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
                    cx, cy = (x + (sx > 0)) * CELL, (y + (sy > 0)) * CELL          # the corner of the square on that side
                    tri = [(cx, cy), (cx - sx * cut, cy), (cx, cy - sy * cut)]
                    if free(x, y) and not free(x + sx, y) and not free(x, y + sy):          # a corner of a room: filled
                        d.polygon(tri, fill=0)
                    elif not free(x, y) and free(x + sx, y) and free(x, y + sy) and free(x + sx, y + sy):          # the corner of a pillar or of a wall's end: cut off
                        d.polygon(tri, fill=255)
        return mask.filter(ImageFilter.GaussianBlur(1.1))
    soft = np.asarray(mask.filter(ImageFilter.GaussianBlur(17)), dtype=np.float32) / 255
    nrng = np.random.default_rng(rng.randrange(1 << 30))

    def noise(step, strength):          # a field of soft bumps, `step` pixels across
        small = Image.fromarray((nrng.random((size[1] // step + 2, size[0] // step + 2)) * 255).astype(np.uint8))
        return (np.asarray(small.resize(size, Image.BICUBIC), dtype=np.float32) / 255 - .5) * 2 * strength
    field = soft + noise(96, .16) + noise(40, .10) + noise(14, .05)
    out = Image.fromarray(((field > .47) * 255).astype(np.uint8))
    d = ImageDraw.Draw(out)
    for y in range(ROWS):          # the rules hold whatever the bumps did: free squares are joined, full ones stay full
        for x in range(COLS):
            cx, cy = x * CELL + CELL // 2, y * CELL + CELL // 2
            if free(x, y):
                d.ellipse([cx - 21, cy - 21, cx + 21, cy + 21], fill=255)
                for a, b in ((1, 0), (0, 1)):
                    if free(x + a, y + b):
                        d.line([cx, cy, cx + a * CELL, cy + b * CELL], fill=255, width=30)
    for y in range(ROWS):
        for x in range(COLS):
            cx, cy = x * CELL + CELL // 2, y * CELL + CELL // 2
            if not free(x, y):
                d.ellipse([cx - 13, cy - 13, cx + 13, cy + 13], fill=0)
                for a, b in ((1, 0), (0, 1)):
                    if 0 <= x + a < COLS and 0 <= y + b < ROWS and not free(x + a, y + b):
                        d.line([cx, cy, cx + a * CELL, cy + b * CELL], fill=0, width=18)
    return out.filter(ImageFilter.GaussianBlur(2.2)).point(lambda v: 255 if v > 127 else 0).filter(ImageFilter.GaussianBlur(1.3))


SCATTER = {"sel": ["stalagmites_b", "eboulis", "eboulis_b"], "grotte": ["stalagmites", "rocher", "eboulis", "champignons", "ossements"], "foret": ["souche", "buisson", "buisson_b", "rocher"],
           "glace": ["rocher_c", "eboulis_b"], "pierre": ["eboulis_b", "ossements"], "bois": []}


def paint(place, theme, grid, rng, taken=(), walls=None, out=None):
    """walls: another theme for the walls (a plank floor between stone walls); out: where to save, instead of the place's own picture."""
    floor, rock = texture(theme, "sol"), texture(walls or theme, "roc")
    size = (COLS * CELL, ROWS * CELL)
    free = lambda x, y: 0 <= x < COLS and 0 <= y < ROWS and grid[y][x] != "#"

    def spread(tex, dark):                               # one texture laid whole across the map (mirrored where it repeats), not square by square
        out = Image.new("RGB", size)
        for i in range(0, size[0], 768):
            for j in range(0, size[1], 768):
                t = tex
                if (i // 768) % 2:
                    t = t.transpose(Image.FLIP_LEFT_RIGHT)
                if (j // 768) % 2:
                    t = t.transpose(Image.FLIP_TOP_BOTTOM)
                out.paste(t, (i, j))
        return ImageEnhance.Brightness(out).enhance(dark)

    mask = outline(theme, grid, rng)
    im = Image.composite(spread(floor, .92), spread(rock, .55), mask)
    wall = ImageChops.invert(mask)
    # the walls stand above the floor: they throw a shadow at their foot (light from the upper left), and their upper edge catches the light
    shadow = ImageChops.multiply(ImageChops.offset(wall, 9, 13).filter(ImageFilter.GaussianBlur(9)), mask)
    im = Image.composite(Image.new("RGB", size, (6, 14, 18)), im, shadow.point(lambda v: int(v * .62)))
    near = ImageChops.multiply(wall.filter(ImageFilter.GaussianBlur(5)), mask)          # a thin dark line all round, where floor meets wall
    im = Image.composite(Image.new("RGB", size, (8, 16, 20)), im, near.point(lambda v: int(min(255, v * 1.5) * .55)))
    lit = ImageChops.multiply(ImageChops.offset(mask, -4, -5).filter(ImageFilter.GaussianBlur(2.5)), wall)          # the rim of the wall that faces the light
    im = Image.composite(Image.new("RGB", size, (214, 226, 224)), im, lit.point(lambda v: int(v * .5)))
    # small pieces of terrain in the corners, so that no two corners look alike (they are scenery: they block nothing)
    names = [n for n in SCATTER.get(theme, []) if (ART / "decor" / f"{n}.png").exists()]
    corners = [(x, y, a, b) for y in range(ROWS) for x in range(COLS) if free(x, y) and (x, y) not in taken
               for a, b in ((-1, -1), (1, -1), (-1, 1), (1, 1)) if not free(x + a, y) and not free(x, y + b)]
    rng.shuffle(corners)
    used = set()
    for x, y, a, b in corners:
        if not names or len(used) >= 14 or (x, y) in used:
            continue
        used.add((x, y))
        side = int(CELL * rng.uniform(.42, .7))
        piece = Image.open(ART / "decor" / f"{rng.choice(names)}.png").convert("RGBA").resize((side, side), Image.LANCZOS).rotate(rng.uniform(0, 360), expand=True, resample=Image.BICUBIC)
        if rng.random() < .5:
            piece = piece.transpose(Image.FLIP_LEFT_RIGHT)
        px = x * CELL + CELL // 2 + a * int(CELL * .3) - piece.width // 2 + rng.randint(-5, 5)
        py = y * CELL + CELL // 2 + b * int(CELL * .3) - piece.height // 2 + rng.randint(-5, 5)
        under = Image.new("RGBA", piece.size, (0, 0, 0, 0))
        under.paste((0, 0, 0, 110), (0, 0), piece.getchannel("A"))
        im.paste(under.filter(ImageFilter.GaussianBlur(3)), (px + 3, py + 5), under.filter(ImageFilter.GaussianBlur(3)))
        im.paste(piece, (px, py), piece)
    im.save(out or ART / f"map_{place}.jpg", quality=88)
    return im


def repaint(place, theme, seed):
    """Paint again the picture of a maze that exists, from its own grid: nothing of its rules changes."""
    m = json.loads((ROOT / "data" / "maps" / f"{place}.json").read_text(encoding="utf-8"))
    taken = {(o["case"][0] + i, o["case"][1] + j) for o in m.get("objets", []) for i in range((o.get("taille") or [1, 1])[0]) for j in range((o.get("taille") or [1, 1])[1])}
    paint(place, theme, [list(r) for r in m["grille"]], random.Random(seed), taken)
    print(f"{place}: picture painted again ({theme})")


if __name__ == "__main__":
    if sys.argv[1] == "--peindre":          # python tools/gen_maze.py --peindre <place id> <theme> <seed>
        repaint(sys.argv[2], sys.argv[3], int(sys.argv[4]))
    else:
        build(sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4] if len(sys.argv) > 4 else "Le labyrinthe")
