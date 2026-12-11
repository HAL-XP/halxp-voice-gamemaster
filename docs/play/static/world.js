/* The map of the world: a painted region the party travels across by stages. No grid. The screens draw only what the party knows,
   the places and roads of the maps it carries and those it has been to; the rest of the picture stays in the dark.
   The data comes in the state (state.monde, see server/world.py). */
(() => {
  const NS = "http://www.w3.org/2000/svg";
  const KINDS = { ville: t("world.place_kind.city"), village: t("world.place_kind.village"), port: t("world.place_kind.port"), phare: t("world.place_kind.lighthouse"), ruine: t("world.place_kind.ruins"), abbaye: t("world.place_kind.abbey"), foret: t("world.place_kind.forest"), danger: t("world.place_kind.disreputable_place"), lieu: t("world.place_kind.place") };
  const svg = (tag, attrs = {}) => { const e = document.createElementNS(NS, tag); for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v); return e; };
  const html = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; };
  /* The part of the picture shown: the land as first painted ("cadre"), grown to take in every known place and road that lies outside it
     (a region added later in the unknown lands around), at the picture's own proportions. Coordinates 0..1 on the whole picture. */
  const view = (d, ratio) => {
    let [x0, y0, x1, y1] = d.cadre || [0, 0, 1, 1];
    const pad = .035;
    for (const q of [...d.lieux.map(p => [p.x, p.y]), ...d.routes.flatMap(r => r.trace)]) {
      x0 = Math.min(x0, q[0] - pad); y0 = Math.min(y0, q[1] - pad); x1 = Math.max(x1, q[0] + pad); y1 = Math.max(y1, q[1] + pad);
    }
    const want = (d.cadre ? (d.cadre[2] - d.cadre[0]) / (d.cadre[3] - d.cadre[1]) : 1);          // keep the frame's shape: widen or heighten around the middle
    let w = x1 - x0, h = y1 - y0;
    if (w / h < want) { const g = h * want - w; x0 -= g / 2; w = h * want; } else { const g = w / want - h; y0 -= g / 2; h = w / want; }
    w = Math.min(w, 1); h = Math.min(h, 1);
    x0 = Math.max(0, Math.min(1 - w, x0)); y0 = Math.max(0, Math.min(1 - h, y0));
    return { x: x0, y: y0, w, h };
  };
  const days = n => `${String(n).replace(".", ",")} jour${n > 1 ? "s" : ""}`;

  const world = {
    data: null, ratio: 0.66, shown: false, card: null, picked: null,
    box: () => document.getElementById("world"),
    isOpen() { return !this.box().hidden; },
    open() { if (!this.data) return; this.box().hidden = false; document.body.classList.add("world-open"); this.draw(); },
    close() { this.box().hidden = true; document.body.classList.remove("world-open"); },

    /* called with every state of the table */
    update(next) {
      const had = this.data;
      this.data = next || null;
      document.getElementById("open-world").hidden = !this.data;
      if (!this.data) { this.shown = false; this.card = this.picked = null; return this.close(); }
      if (this.data.montre !== this.shown) { this.shown = this.data.montre; this.shown ? this.open() : this.close(); }          // the GM unrolls the map on every screen, or puts it away
      if (this.card && !this.data.cartes.some(c => c.id === this.card)) this.card = null;
      if (this.isOpen()) this.draw(had);
    },

    draw(had) {
      const d = this.data, W = 1000 * (d.echelle || 1), H = Math.round(W * this.ratio), v = view(d, this.ratio), frame = document.getElementById("world-frame"), art = document.getElementById("world-art");
      document.getElementById("world-name").textContent = d.nom;
      document.getElementById("world-where").textContent = d.groupe?.route ? t("world.group_traveling", {location: d.groupe.nom, days: days(d.groupe.jours - d.groupe.jour)})
        : d.groupe?.nom ? t("world.group_at", {location: d.groupe.nom}) : "";
      const fog = document.getElementById("world-fog");
      if (fog.getAttribute("src") !== d.image) {
        fog.onload = () => { this.ratio = fog.naturalHeight / fog.naturalWidth || 0.66; this.draw(); };
        fog.src = d.image;
      }
      // W is 1000 units for the land as first painted, whatever the picture grew to around it: patches, roads and blur keep their size on the land
      const pos = q => [(q[0] - v.x) / v.w * 100, (q[1] - v.y) / v.h * 100];
      frame.style.aspectRatio = `${v.w * W} / ${v.h * H}`;
      frame.style.setProperty("--wide", (v.w * W) / (v.h * H));
      Object.assign(fog.style, { inset: "auto", width: 100 / v.w + "%", height: 100 / v.h + "%", left: -v.x / v.w * 100 + "%", top: -v.y / v.h * 100 + "%" });
      art.setAttribute("viewBox", `${v.x * W} ${v.y * H} ${v.w * W} ${v.h * H}`);
      art.replaceChildren();
      const at = p => [p[0] * W, p[1] * H], line = r => r.trace.map(p => at(p).map(v => v.toFixed(1)).join(",")).join(" ");
      // what is known shows through the dark: a soft patch around each place, a ribbon along each road
      const defs = svg("defs"), blur = svg("filter", { id: "world-soft", x: "-20%", y: "-20%", width: "140%", height: "140%" }), mask = svg("mask", { id: "world-known", maskUnits: "userSpaceOnUse", x: 0, y: 0, width: W, height: H });
      blur.append(svg("feGaussianBlur", { stdDeviation: 26 }));
      const lit = svg("g", { filter: "url(#world-soft)" });
      lit.append(svg("rect", { x: 0, y: 0, width: W, height: H, fill: "#000" }));
      for (const r of d.routes) lit.append(svg("polyline", { points: line(r), fill: "none", stroke: "#fff", "stroke-width": 78, "stroke-linecap": "round", "stroke-linejoin": "round" }));
      for (const p of d.lieux) { const [x, y] = at([p.x, p.y]); lit.append(svg("circle", { cx: x, cy: y, r: 92, fill: "#fff" })); }
      mask.append(lit); defs.append(blur, mask); art.append(defs);
      art.append(svg("image", { href: d.image, x: 0, y: 0, width: W, height: H, preserveAspectRatio: "none", mask: "url(#world-known)" }));
      const onCard = this.card && d.cartes.find(c => c.id === this.card);
      for (const r of d.routes) {
        const cls = `road ${r.genre}` + (d.groupe?.route === r.id ? " taken" : "") + (onCard && !onCard.routes.includes(r.id) ? " off" : "");
        art.append(svg("polyline", { points: line(r), class: "road-bed" + (onCard && !onCard.routes.includes(r.id) ? " off" : "") }), svg("polyline", { points: line(r), class: cls }));
      }

      const pins = document.getElementById("world-pins");
      pins.replaceChildren();
      for (const r of d.routes) {                 // how long each road is, written at its middle
        const mid = r.trace[Math.floor((r.trace.length - 1) / 2)], nxt = r.trace[Math.floor((r.trace.length - 1) / 2) + 1] || mid;
        const tag = html("span", "world-days" + (onCard && !onCard.routes.includes(r.id) ? " off" : ""), days(r.jours));
        [tag.style.left, tag.style.top] = pos([(mid[0] + nxt[0]) / 2, (mid[1] + nxt[1]) / 2]).map(n => n + "%");
        pins.append(tag);
      }
      for (const p of d.lieux) {
        const pin = html("button", `world-pin ${p.genre}` + (d.groupe?.lieu === p.id ? " here" : "") + (this.picked === p.id ? " picked" : "") + (onCard && !onCard.lieux.includes(p.id) ? " off" : ""));
        pin.type = "button"; pin.dataset.id = p.id;
        [pin.style.left, pin.style.top] = pos([p.x, p.y]).map(n => n + "%");
        pin.append(html("i"), html("span", "", p.nom));
        pin.onclick = () => { this.picked = this.picked === p.id ? null : p.id; this.draw(); };
        pins.append(pin);
      }
      const point = d.groupe?.point;
      if (point) {
        const was = had?.groupe?.point, party = html("div", "world-party" + (d.groupe.route ? " walking" : ""));
        party.id = "world-party"; party.title = t("world.party_title");
        [party.style.left, party.style.top] = pos(was || point).map(n => n + "%");
        pins.append(party);
        if (was && (was[0] !== point[0] || was[1] !== point[1])) requestAnimationFrame(() => requestAnimationFrame(() => { [party.style.left, party.style.top] = pos(point).map(n => n + "%"); }));      // a day's march is seen
      }

      const side = document.getElementById("world-side");
      side.replaceChildren();
      const picked = d.lieux.find(p => p.id === this.picked);
      if (picked) {
        const card = html("section", "world-place");
        card.append(html("h3", "", picked.nom), html("p", "muted", KINDS[picked.genre] || KINDS.lieu));
        const ends = d.routes.map(r => { const a = r.trace[0], b = r.trace[r.trace.length - 1], near = q => Math.hypot(q[0] - picked.x, q[1] - picked.y) < 1e-6;
          const other = near(a) ? b : near(b) ? a : null, to = other && d.lieux.find(p => Math.hypot(p.x - other[0], p.y - other[1]) < 1e-6);
          return to ? `${to.nom} : ${days(r.jours)}${r.genre === "mer" ? " par la mer" : r.genre === "sentier" ? " par le sentier" : ""}` : null; }).filter(Boolean);
        if (ends.length) { const ul = html("ul"); for (const e of ends) ul.append(html("li", "", e)); card.append(html("p", "", "D'ici :"), ul); }
        else card.append(html("p", "muted", t("world.no_known_roads")));
        side.append(card);
      }
      side.append(html("h3", "", t("world.group_maps")));
      if (!d.cartes.length) side.append(html("p", "muted", t("world.no_maps")));
      for (const c of d.cartes) {
        const b = html("button", "world-card" + (this.card === c.id ? " on" : ""));
        b.type = "button"; b.dataset.id = c.id; b.setAttribute("aria-pressed", this.card === c.id);
        b.append(html("b", "", c.nom));
        if (c.aspect) b.append(html("small", "", c.aspect));
        if (c.note && this.card === c.id) b.append(html("p", "", c.note));
        b.onclick = () => { this.card = this.card === c.id ? null : c.id; this.draw(); };
        side.append(b);
      }
      if (d.cartes.length) side.append(html("p", "muted small", t("world.touch_map")));
      if (d.presages?.length) {          // what the party has seen of the two old powers under the land: words only, last seen first
        const box = html("section", "world-omens");
        box.append(html("h3", "", t("world.omens")), html("p", "muted small", t("world.omens_note")));
        const ul = html("ul");
        for (const o of [...d.presages].reverse()) ul.append(html("li", "", o.texte));
        box.append(ul);
        side.append(box);
      }
    },
  };
  window.world = world;
  document.addEventListener("DOMContentLoaded", () => {
    document.getElementById("open-world").onclick = () => (world.isOpen() ? world.close() : world.open());
    document.getElementById("world-close").onclick = () => world.close();
    document.addEventListener("keydown", e => { if (e.key === "Escape" && world.isOpen()) world.close(); });
  });
})();
