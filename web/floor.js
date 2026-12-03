/* The grid on the painted floor (DND-9j9, Alex 3 Dec 2026: "grille qui suit le sol"). Most maps are painted in perspective, so a flat
   grid of squares stretched over the picture does not lie on the ground. A map may give "sol": where the four corners of its grid
   are on the picture, as fractions of its width and height (they may lie outside it), in the order (0, 0), (cols, 0), (cols, rows),
   (0, rows). Then a square of the grid is a quadrilateral on the floor: a homography takes grid coordinates to the picture and back.

   floor.set(carte)           the map's calibration (none: the flat grid, as before)
   floor.toBoard(x, y)        a point of the grid (squares, may be fractional) -> [fx, fy], fractions of the board
   floor.toGrid(fx, fy)       the other way: where a click on the board falls on the grid, in squares
   floor.css(w, h)            the CSS transform that lays an element of w x h pixels, drawn as the flat grid (x in squares * w / cols),
                              onto the floor of a board of the same size (transform-origin 0 0); the homography only, without the pins
   A map may also give "sol_pins": [gx, gy, fx, fy], points of the grid and where they must fall on the picture (the foot of a wall, the
   edge of a pier): a painting is not exact perspective, so the grid bends through them (a thin-plate spline on what the homography
   misses there). The layers drawn in squares (light, fog, areas, previews) are bent with it:
   floor.flat(x, y)           a point of the grid -> the flat grid's coordinates of the same spot of the board (what a layer drawn in
                              squares over the whole board uses): the identity without a calibration
   floor.cell(fx, fy)         the square under a point of the board (fractions), or null off the grid
   floor.scale(x, y)          how big a square is there, against a square of the flat grid (1 without a calibration)
   floor.warpCanvas(g, src)   draws a canvas drawn in squares (src, as large as the board) onto g bent on the floor
   floor.warpSvg(svg)         bends the shapes of an SVG drawn in squares (viewBox 0 0 cols rows), each only once
   floor.edge()               the outline of the grid on the board, in fractions
   Works in a browser (window.floor) and in node (module.exports) for the tests. */
(function (root) {
  function solve(a, b) {            // Gauss-Jordan with partial pivoting: a n x n, b n
    const n = b.length, m = a.map((row, i) => [...row, b[i]]);
    for (let c = 0; c < n; c++) {
      let p = c;
      for (let r = c + 1; r < n; r++) if (Math.abs(m[r][c]) > Math.abs(m[p][c])) p = r;
      [m[c], m[p]] = [m[p], m[c]];
      for (let r = 0; r < n; r++) if (r !== c && m[c][c]) { const f = m[r][c] / m[c][c]; for (let k = c; k <= n; k++) m[r][k] -= f * m[c][k]; }
    }
    return m.map((row, i) => row[n] / row[i]);
  }
  /* the 3x3 matrix (row-major, h33 = 1) taking the four src points to the four dst points */
  function homography(src, dst) {
    const a = [], b = [];
    src.forEach(([x, y], i) => {
      const [u, v] = dst[i];
      a.push([x, y, 1, 0, 0, 0, -u * x, -u * y]); b.push(u);
      a.push([0, 0, 0, x, y, 1, -v * x, -v * y]); b.push(v);
    });
    const h = solve(a, b);
    return [[h[0], h[1], h[2]], [h[3], h[4], h[5]], [h[6], h[7], 1]];
  }
  function invert(m) {
    const [[a, b, c], [d, e, f], [g, h, i]] = m;
    const A = e * i - f * h, B = -(d * i - f * g), C = d * h - e * g, det = a * A + b * B + c * C;
    return [[A / det, -(b * i - c * h) / det, (b * f - c * e) / det], [B / det, (a * i - c * g) / det, -(a * f - c * d) / det], [C / det, -(a * h - b * g) / det, (a * e - b * d) / det]];
  }
  const apply = (m, x, y) => { const w = m[2][0] * x + m[2][1] * y + m[2][2]; return [(m[0][0] * x + m[0][1] * y + m[0][2]) / w, (m[1][0] * x + m[1][1] * y + m[1][2]) / w]; };
  const mul = (p, q) => p.map(row => [0, 1, 2].map(j => row[0] * q[0][j] + row[1] * q[1][j] + row[2] * q[2][j]));

  const U = r2 => r2 > 1e-12 ? .5 * r2 * Math.log(r2) : 0;
  function tps(pts, vals) {          // thin-plate spline through the points taking the values: weights, then the affine part
    const n = pts.length;
    if (n < 3) return null;
    const a = Array.from({ length: n + 3 }, () => new Array(n + 3).fill(0));
    pts.forEach(([x, y], i) => {
      pts.forEach(([u, v], j) => { a[i][j] = U((x - u) ** 2 + (y - v) ** 2); });
      a[i][n] = 1; a[i][n + 1] = x; a[i][n + 2] = y;
      a[n][i] = 1; a[n + 1][i] = x; a[n + 2][i] = y;
    });
    return solve(a, [...vals, 0, 0, 0]);
  }
  const tpsAt = (f, pts, x, y) => { const n = pts.length; let s = f[n] + f[n + 1] * x + f[n + 2] * y; for (let i = 0; i < n; i++) s += f[i] * U((x - pts[i][0]) ** 2 + (y - pts[i][1]) ** 2); return s; };
  const NS = "http://www.w3.org/2000/svg";

  const floor = {
    H: null, inv: null, cols: 1, rows: 1, pts: [], fx: null, fy: null, key: "",
    set(carte) {
      const sol = carte && Array.isArray(carte.sol) && carte.sol.length === 4 ? carte.sol : null;
      const key = sol ? JSON.stringify([carte.cols, carte.rows, sol, carte.sol_pins || []]) : "";
      this.cols = carte?.cols || 1; this.rows = carte?.rows || 1;
      if (key === this.key) return !!this.H;
      this.key = key; this.mesh = null;
      this.H = sol ? homography([[0, 0], [this.cols, 0], [this.cols, this.rows], [0, this.rows]], sol) : null;
      this.inv = this.H ? invert(this.H) : null;
      const pins = this.H && Array.isArray(carte.sol_pins) ? carte.sol_pins : [];
      this.pts = pins.map(p => [p[0], p[1]]);
      const miss = pins.map(p => { const [u, v] = apply(this.H, p[0], p[1]); return [p[2] - u, p[3] - v]; });
      this.fx = tps(this.pts, miss.map(m => m[0])); this.fy = this.fx && tps(this.pts, miss.map(m => m[1]));
      return !!this.H;
    },
    get on() { return !!this.H; },
    toBoard(x, y) {
      if (!this.H) return [x / this.cols, y / this.rows];
      const [u, v] = apply(this.H, x, y);
      return this.fx ? [u + tpsAt(this.fx, this.pts, x, y), v + tpsAt(this.fy, this.pts, x, y)] : [u, v];
    },
    toGrid(fx, fy) {
      if (!this.inv) return [fx * this.cols, fy * this.rows];
      let [x, y] = apply(this.inv, fx, fy);
      if (!this.fx) return [x, y];
      for (let i = 0; i < 12; i++) {          // Newton on the bent map, from the homography's answer
        const [u, v] = this.toBoard(x, y), ex = u - fx, ey = v - fy;
        if (Math.abs(ex) + Math.abs(ey) < 1e-9) break;
        const e = 1e-4, [ux, vx] = this.toBoard(x + e, y), [uy, vy] = this.toBoard(x, y + e);
        const a = (ux - u) / e, b = (uy - u) / e, c = (vx - v) / e, d = (vy - v) / e, det = a * d - b * c;
        if (!det) break;
        x -= (d * ex - b * ey) / det; y -= (-c * ex + a * ey) / det;
      }
      return [x, y];
    },
    flat(x, y) { if (!this.H) return [x, y]; const [u, v] = this.toBoard(x, y); return [u * this.cols, v * this.rows]; },
    cell(fx, fy) {
      const [x, y] = this.toGrid(fx, fy), i = Math.floor(x), j = Math.floor(y);
      return i < 0 || j < 0 || i >= this.cols || j >= this.rows || !isFinite(i + j) ? null : [i, j];
    },
    scale(x, y) {
      if (!this.H) return 1;
      const e = .5, [ax, ay] = this.flat(x - e, y), [bx, by] = this.flat(x + e, y), [cx, cy] = this.flat(x, y - e), [dx, dy] = this.flat(x, y + e);
      return Math.sqrt(Math.abs((bx - ax) * (dy - cy) - (by - ay) * (dx - cx)));
    },
    edge(step = 1) {
      const out = [], C = this.cols, R = this.rows;
      for (let x = 0; x < C; x += step) out.push(this.toBoard(x, 0));
      for (let y = 0; y < R; y += step) out.push(this.toBoard(C, y));
      for (let x = C; x > 0; x -= step) out.push(this.toBoard(x, R));
      for (let y = R; y > 0; y -= step) out.push(this.toBoard(0, y));
      return out;
    },
    /* the canvas drawn in squares, bent: triangle by triangle, each drawn with the affine map of its three corners (half a square a side) */
    warpCanvas(g, src) {
      const W = g.canvas.width, Hh = g.canvas.height, sx = src.width / this.cols, sy = src.height / this.rows, n = 2;
      const key = [W, Hh].join("x");
      if (!this.mesh || this.mesh.key !== key) {
        const pts = [];
        for (let j = 0; j <= this.rows * n; j++) { const row = []; for (let i = 0; i <= this.cols * n; i++) { const [u, v] = this.toBoard(i / n, j / n); row.push([u * W, v * Hh]); } pts.push(row); }
        this.mesh = { key, pts };
      }
      const P = this.mesh.pts;
      const tri = (a, b, c, A, B, C) => {          // source points a, b, c (squares) -> board pixels A, B, C
        const [x0, y0] = [a[0] * sx, a[1] * sy], [x1, y1] = [b[0] * sx, b[1] * sy], [x2, y2] = [c[0] * sx, c[1] * sy];
        const d = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0);
        if (!d) return;
        const ma = ((B[0] - A[0]) * (y2 - y0) - (C[0] - A[0]) * (y1 - y0)) / d, mc = ((C[0] - A[0]) * (x1 - x0) - (B[0] - A[0]) * (x2 - x0)) / d;
        const mb = ((B[1] - A[1]) * (y2 - y0) - (C[1] - A[1]) * (y1 - y0)) / d, md = ((C[1] - A[1]) * (x1 - x0) - (B[1] - A[1]) * (x2 - x0)) / d;
        const me = A[0] - ma * x0 - mc * y0, mf = A[1] - mb * x0 - md * y0;
        const cx = (A[0] + B[0] + C[0]) / 3, cy = (A[1] + B[1] + C[1]) / 3, grow = p => { const dx = p[0] - cx, dy = p[1] - cy, l = Math.hypot(dx, dy) || 1; return [p[0] + dx / l * .7, p[1] + dy / l * .7]; };
        g.save(); g.beginPath();
        const [p, q, r] = [grow(A), grow(B), grow(C)];          // a hair larger: no seam between two triangles
        g.moveTo(p[0], p[1]); g.lineTo(q[0], q[1]); g.lineTo(r[0], r[1]); g.closePath(); g.clip();
        g.setTransform(ma, mb, mc, md, me, mf);
        g.drawImage(src, 0, 0);
        g.restore();
      };
      for (let j = 0; j < this.rows * n; j++) for (let i = 0; i < this.cols * n; i++) {
        const a = [i / n, j / n], b = [(i + 1) / n, j / n], c = [(i + 1) / n, (j + 1) / n], d = [i / n, (j + 1) / n];
        tri(a, b, c, P[j][i], P[j][i + 1], P[j + 1][i + 1]);
        tri(a, c, d, P[j][i], P[j + 1][i + 1], P[j + 1][i]);
      }
    },
    /* the shapes of an SVG drawn in squares, bent: each becomes a path through its points carried onto the floor (a straight side cut in
       short pieces, so that it bends with the floor); a text moves to where its anchor falls. An element is bent once (data-floor). */
    warpSvg(svg) {
      if (!this.H || !svg) return;
      for (const e of [...svg.querySelectorAll("*")]) this.warpEl(e);
    },
    warpEl(e) {
      if (!this.H || e.dataset.floor) return;
      const n = k => parseFloat(e.getAttribute(k)) || 0, tag = e.tagName.toLowerCase();
      const bend = pts => {          // a polyline in squares -> a path on the floor, each side in pieces of a quarter square at most
        const out = [];
        pts.forEach((p, i) => {
          if (i) { const q = pts[i - 1], k = Math.max(1, Math.ceil(Math.hypot(p[0] - q[0], p[1] - q[1]) * 4)); for (let s = 1; s < k; s++) out.push(this.flat(q[0] + (p[0] - q[0]) * s / k, q[1] + (p[1] - q[1]) * s / k)); }
          out.push(this.flat(p[0], p[1]));
        });
        return out.map((p, i) => (i ? "L" : "M") + p[0].toFixed(3) + "," + p[1].toFixed(3)).join("");
      };
      const swap = (d, closed) => {
        const p = document.createElementNS(NS, "path");
        for (const a of e.attributes) if (!["x", "y", "width", "height", "rx", "ry", "cx", "cy", "r", "x1", "y1", "x2", "y2", "points", "d"].includes(a.name)) p.setAttribute(a.name, a.value);
        p.setAttribute("d", d + (closed ? "Z" : ""));
        p.dataset.floor = "1";
        e.replaceWith(p);
      };
      const ring = (cx, cy, rx, ry) => { const pts = []; for (let i = 0; i <= 32; i++) pts.push([cx + rx * Math.cos(i / 32 * 2 * Math.PI), cy + ry * Math.sin(i / 32 * 2 * Math.PI)]); return pts; };
      if (tag === "text") { const [x, y] = this.flat(n("x"), n("y")); e.setAttribute("x", x); e.setAttribute("y", y); e.dataset.floor = "1"; }
      else if (tag === "line") swap(bend([[n("x1"), n("y1")], [n("x2"), n("y2")]]));
      else if (tag === "polyline" || tag === "polygon") swap(bend((e.getAttribute("points") || "").trim().split(/\s+/).map(q => q.split(",").map(Number))), tag === "polygon");
      else if (tag === "rect") { const x = n("x"), y = n("y"), w = n("width"), h = n("height"); swap(bend([[x, y], [x + w, y], [x + w, y + h], [x, y + h], [x, y]]), true); }
      else if (tag === "circle") swap(bend(ring(n("cx"), n("cy"), n("r"), n("r"))), true);
      else if (tag === "ellipse") swap(bend(ring(n("cx"), n("cy"), n("rx"), n("ry"))), true);
      else if (tag === "path") {          // a jump's arc: M x,y Q cx,cy x,y; its points carried, its curve kept (it rises in the air, off the floor)
        const v = (e.getAttribute("d") || "").match(/-?[\d.]+/g)?.map(Number) || [];
        if (v.length === 6) {
          const [a, b] = this.flat(v[0], v[1]), [c, d] = this.flat(v[4], v[5]), [mx, my] = this.flat((v[0] + v[4]) / 2, (v[1] + v[5]) / 2), up = (v[1] + v[5]) / 2 - v[3];
          e.setAttribute("d", `M${a},${b} Q${mx},${my - up} ${c},${d}`);
        }
        e.dataset.floor = "1";
      }
    },
    /* element pixels (u, v) = grid (u * cols / w, v * rows / h)  ->  board fractions by H  ->  board pixels (fx * w, fy * h) */
    css(w, h) {
      if (!this.H) return "";
      const m = mul(mul([[w, 0, 0], [0, h, 0], [0, 0, 1]], this.H), [[this.cols / w, 0, 0], [0, this.rows / h, 0], [0, 0, 1]]);
      const k = m[2][2], [[a, b, c], [d, e, f], [g, hh, i]] = m.map(r => r.map(v => v / k));
      return `matrix3d(${a}, ${d}, 0, ${g}, ${b}, ${e}, 0, ${hh}, 0, 0, 1, 0, ${c}, ${f}, 0, ${i})`;
    },
    homography, invert, apply,
  };
  if (typeof module !== "undefined" && module.exports) module.exports = floor;
  else root.floor = floor;
})(typeof window !== "undefined" ? window : globalThis);
