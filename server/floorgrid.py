"""The grid laid on the painted floor of a map (DND-9j9): the map's cols x rows squares mapped onto the floor of its picture by the
homography of four points ("sol": the picture positions, as fractions, of the grid's corners (0, 0), (cols, 0), (cols, rows), (0, rows)),
bent through pins ("sol_pins": [gx, gy, fx, fy], a point of the grid and where it must fall on the picture) by a thin-plate spline on what
the homography misses there. The same maths as web/floor.js. Used by the server (calibration page) and tools/floor_grid.py."""
import math


def homography(src, dst):
    """The 3x3 matrix taking the four src points to the four dst points (direct linear transform, h33 = 1)."""
    a, b = [], []
    for (x, y), (u, v) in zip(src, dst):
        a.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); b.append(u)
        a.append([0, 0, 0, x, y, 1, -v * x, -v * y]); b.append(v)
    h = solve(a, b) + [1.0]
    return [h[0:3], h[3:6], h[6:9]]


def solve(a, b):
    n = len(b)
    m = [row[:] + [b[i]] for i, row in enumerate(a)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(m[r][c]))
        m[c], m[p] = m[p], m[c]
        for r in range(n):
            if r != c and m[c][c]:
                f = m[r][c] / m[c][c]
                m[r] = [x - f * y for x, y in zip(m[r], m[c])]
    return [m[i][n] / m[i][i] for i in range(n)]


def apply(h, x, y):
    w = h[2][0] * x + h[2][1] * y + h[2][2]
    return (h[0][0] * x + h[0][1] * y + h[0][2]) / w, (h[1][0] * x + h[1][1] * y + h[1][2]) / w


def tps_fit(pts, vals):
    """Thin-plate spline through the points (grid) taking the values (one number each): (weights, affine)."""
    n = len(pts)
    if n < 3:
        return None
    a = [[0.0] * (n + 3) for _ in range(n + 3)]
    for i, (x, y) in enumerate(pts):
        for j, (u, v) in enumerate(pts):
            a[i][j] = _u((x - u) ** 2 + (y - v) ** 2)
        a[i][n:n + 3] = [1.0, x, y]
        a[n][i], a[n + 1][i], a[n + 2][i] = 1.0, x, y
    return solve(a, list(vals) + [0.0, 0.0, 0.0])


def _u(r2):
    return 0.5 * r2 * math.log(r2) if r2 > 1e-12 else 0.0


def tps_at(fit, pts, x, y):
    n = len(pts)
    return fit[n] + fit[n + 1] * x + fit[n + 2] * y + sum(w * _u((x - u) ** 2 + (y - v) ** 2) for w, (u, v) in zip(fit, pts))


class Floor:
    """grid squares <-> picture fractions: the homography of the four corners ("sol"), bent through the pins ("sol_pins": [gx, gy, fx,
    fy], a point of the grid and where it must fall on the picture) by a thin-plate spline on what the homography misses there."""
    def __init__(self, cols, rows, quad, pins=None):
        self.h = homography([(0, 0), (cols, 0), (cols, rows), (0, rows)], quad)
        self.back = invert(self.h)
        pins = pins or []
        self.pts = [(p[0], p[1]) for p in pins]
        miss = [(p[2] - apply(self.h, p[0], p[1])[0], p[3] - apply(self.h, p[0], p[1])[1]) for p in pins]
        self.fx = tps_fit(self.pts, [m[0] for m in miss])
        self.fy = tps_fit(self.pts, [m[1] for m in miss])

    def to_pic(self, x, y):
        u, v = apply(self.h, x, y)
        if self.fx:
            u, v = u + tps_at(self.fx, self.pts, x, y), v + tps_at(self.fy, self.pts, x, y)
        return u, v

    def to_grid(self, fx, fy):
        x, y = apply(self.back, fx, fy)
        if not self.fx:
            return x, y
        for _ in range(12):          # Newton on the bent map, from the homography's answer
            u, v = self.to_pic(x, y)
            ex, ey = u - fx, v - fy
            if abs(ex) + abs(ey) < 1e-9:
                break
            e = 1e-4
            ux, vx = self.to_pic(x + e, y); uy, vy = self.to_pic(x, y + e)
            a, b, c, d = (ux - u) / e, (uy - u) / e, (vx - v) / e, (vy - v) / e
            det = a * d - b * c
            x, y = x - (d * ex - b * ey) / det, y - (-c * ex + a * ey) / det
        return x, y


def floor_of(m, quad=None, pins=None):
    return Floor(m["cols"], m["rows"], quad or m.get("sol") or [[0, 0], [1, 0], [1, 1], [0, 1]],
                 m.get("sol_pins") if pins is None else pins)


def invert(m):
    (a, b, c), (d, e, f), (g, h, i) = m
    A, B, C = e * i - f * h, -(d * i - f * g), d * h - e * g
    det = a * A + b * B + c * C
    return [[A / det, -(b * i - c * h) / det, (b * f - c * e) / det], [B / det, (a * i - c * g) / det, -(a * f - c * d) / det],
            [C / det, -(a * h - b * g) / det, (a * e - b * d) / det]]


def convert(m: dict, quad=None, places: bool = True) -> dict:
    """quad None: the map's own "sol" and "sol_pins". A hand-made "sol_grille" already there is kept (the flat grid read through the
    picture is only a first draft: a flat grid on a perspective painting puts its walls where the picture's walls are not).
    places False: the places, things and decor already set on the floor are kept too (only what is missing is carried over)."""
    cols, rows, flat = m["cols"], m["rows"], m.get("grille") or []
    fl = floor_of(m, quad)
    old = lambda fx, fy: flat[int(fy * rows)][int(fx * cols)] if 0 <= fx < 1 and 0 <= fy < 1 and int(fy * rows) < len(flat) else "#"
    grid = m.get("sol_grille") if quad is None and m.get("sol_grille") else [
        "".join(old(*fl.to_pic(x + .5, y + .5)) for x in range(cols)) for y in range(rows)]

    def cell(c):          # a square of the flat grid -> the floor square under the same spot of the picture
        gx, gy = fl.to_grid((c[0] + .5) / cols, (c[1] + .5) / rows)
        x, y = max(0, min(cols - 1, int(gx // 1))), max(0, min(rows - 1, int(gy // 1)))
        if grid[y][x] in "#x~":          # landed on a wall or in the water: the nearest square one can stand on
            free = [((i + .5 - gx) ** 2 + (j + .5 - gy) ** 2, i, j) for j in range(rows) for i in range(cols) if grid[j][i] not in "#x~"]
            if free:
                _, x, y = min(free)
        return [x, y]

    def rect(r):          # [x0, y0, x1, y1] or [x, y]
        if len(r) == 4:
            a, b = cell(r[:2]), cell(r[2:])
            return [min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])]
        return cell(r)

    if quad is not None:
        m["sol"] = [[round(x, 4), round(y, 4)] for x, y in quad]
    m["sol_grille"] = grid
    if places or "sol_zones" not in m:
        m["sol_zones"] = {k: cell(v) for k, v in (m.get("zones") or {}).items()}
    if places or "sol_objets" not in m:
        m["sol_objets"] = [{k: v for k, v in {**o, "case": cell(o["case"])}.items() if k not in ("dx", "dy")} if isinstance(o.get("case"), list) else o
                           for o in m.get("objets") or []]
    if places or "sol_decor" not in m:
        m["sol_decor"] = [{**d, "cases": [rect(r) for r in d.get("cases") or []]} for d in m.get("decor") or []]
    return m
