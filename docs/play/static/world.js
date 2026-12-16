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
  /* The quickest way, in days, on the roads the party knows (the server finds the same one when the party sets out). */
  const way = (d, from, to) => {
    const best = { [from]: 0 }, prev = {}, left = new Set([from]);
    while (left.size) {
      const at = [...left].reduce((a, b) => (best[a] <= best[b] ? a : b));
      left.delete(at);
      if (at === to) { const out = [to]; while (out[0] !== from) out.unshift(prev[out[0]]); return { places: out, days: best[to] }; }
      for (const r of d.routes) {
        if (r.de !== at && r.a !== at) continue;
        const next = r.de === at ? r.a : r.de;
        if (best[at] + r.jours < (best[next] ?? Infinity)) { best[next] = best[at] + r.jours; prev[next] = at; left.add(next); }
      }
    }
    return null;
  };

  const world = {
    data: null, ratio: 0.66, shown: false, card: null, picked: null,
    box: () => document.getElementById("world"),
    isOpen() { return !this.box().hidden; },
    open() {
      if (!this.data) return;
      this.box().hidden = false; document.body.classList.add("world-open");
      const bar = document.getElementById("topbar")?.getBoundingClientRect();          // on a narrow screen the top buttons stand over the map's title and its close button
      this.box().style.paddingTop = bar && innerWidth <= 820 && bar.bottom > 0 ? `${Math.ceil(bar.bottom) + 4}px` : "";
      this.draw();
    },
    close() { this.box().hidden = true; document.body.classList.remove("world-open"); },

    /* called with every state of the table */
    update(next) {
      const had = this.data;
      this.data = next || null;
      document.getElementById("open-world").hidden = !this.data;
      if (!this.data) { this.shown = false; this.card = this.picked = null; this.lobby(); return this.close(); }
      if (this.data.montre !== this.shown) { this.shown = this.data.montre; this.shown ? this.open() : this.close(); }          // the GM unrolls the map on every screen, or puts it away
      const road = this.data.groupe?.route, wasRoad = had?.groupe?.route;
      if (road && this.data.montre !== false && (road !== wasRoad || this.data.groupe.jour !== had?.groupe?.jour) && had) this.open();          // on the road the world map is what the table sees: at the start and at each day's march (Alex, 14 Dec 2026)
      if (this.card && !this.data.cartes.some(c => c.id === this.card)) this.card = null;
      if (this.isOpen()) this.draw(had);
    },

    draw(had) {
      if (!this.data) return;          // a picture that finished loading after the world was put away (game over, another table): nothing to draw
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

      for (const o of d.autres || []) {          // the other characters of this world, greyed at their place (DND-e38)
        if (!o.point) continue;
        const pin = html("div", "world-other" + (o.en_partie ? " playing" : ""));
        const said = t("world.other_pin", { name: o.nom, place: o.lieu || "?", day: o.jour }) + (o.en_partie ? ", " + t("world.char_playing", { table: o.en_partie }) : "");
        pin.title = said; pin.setAttribute("aria-label", said);
        pin.append(html("i"), html("span", "", o.nom));
        [pin.style.left, pin.style.top] = pos(o.point).map(n => n + "%");
        pins.append(pin);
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
        const here = d.groupe?.lieu;
        if (here && here !== picked.id) {          // touch a place, then set out: no need to say it aloud (Alex, 14 Dec 2026)
          const plan = way(d, here, picked.id);
          if (plan) {
            const via = plan.places.slice(1, -1).map(id => d.lieux.find(p => p.id === id)?.nom).filter(Boolean);
            const go = html("button", "world-go", t("world.travel_go", { place: picked.nom }));
            go.type = "button"; go.id = "world-go";
            card.append(html("p", "world-plan", t("world.travel_plan", { days: days(plan.days) }) + (via.length ? " " + t("world.travel_via", { places: via.join(", ") }) : "")), go);
            go.onclick = () => {
              go.disabled = true;
              const by = typeof who === "string" ? who : "Table";
              if (typeof send === "function") send({ type: "voyage", vers: picked.id, who: by, text: t("world.travel_said", { place: picked.nom }) });
              this.picked = null;
            };
          } else card.append(html("p", "muted", t("world.travel_none")));
        }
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
      this.partySide(side);
    },

    /* ---- split up, join again (Alex, 15 Dec 2026, DND-e38) ---- */
    api(path, body) {
      return fetch(path, body === undefined ? {} : { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
    },
    mine() { return typeof device !== "undefined" && device.mine ? device.mine() : []; },
    master() { const me = typeof accountsUI !== "undefined" ? accountsUI.me : null; return !me?.comptes || ["maitre", "super_admin"].includes(me.role); },
    partySide(side) {
      const fight = typeof state !== "undefined" && state.combat;
      const mine = this.mine();
      if (mine.length || this.master()) {
        const box = html("section", "world-split");
        box.id = "world-split";
        box.append(html("h3", "", t("world.mine_here")));
        for (const c of mine) {
          const b = html("button", "world-part", t("world.part_ways") + " : " + c.nom);
          b.type = "button"; b.dataset.id = c.id; b.disabled = !!fight;
          b.title = fight ? t("world.not_in_fight") : t("world.part_ways_note");
          b.onclick = () => this.partWays(c, b);
          box.append(b);
        }
        if (mine.length) box.append(html("p", "muted small", fight ? t("world.not_in_fight") : t("world.part_ways_note")));
        if (this.master()) {
          const s = html("button", "world-splitup quiet", t("world.split_up"));
          s.type = "button"; s.id = "world-splitup";
          s.onclick = async () => {
            if (!confirm(t("world.split_up_confirm"))) return;
            s.disabled = true;
            const r = await this.api("/api/monde/separer", {});
            if (!r.ok) { s.disabled = false; this.notice({ type: "erreur", text: (await r.json().catch(() => ({}))).detail?.text || t("world.failed") }); }
          };
          box.append(s);
        }
        side.append(box);
      }
      const roster = html("section", "world-roster");
      roster.id = "world-roster-side";
      side.append(roster);
      this.roster(roster);
    },
    async partWays(c, b) {
      if (b) b.disabled = true;
      const r = await this.api("/api/monde/partir", { id: c.id });
      const body = await r.json().catch(() => ({}));
      if (!r.ok) { if (b) b.disabled = false; return this.notice({ type: "erreur", text: body.detail?.text || body.detail || t("world.failed") }); }
      this.untick([c.nom]);
      this.notice({ type: "parti", nom: c.nom, table: body.url ? body : null });
    },
    untick(names) {
      if (typeof device === "undefined") return;
      device.seat = device.seat.filter(id => !names.includes((characters.find(c => c.id === id) || {}).nom));
      device.save();
      for (const f of ["renderWho", "renderSeat", "renderState"]) if (typeof window[f] === "function") window[f]();
    },
    /* « Dans ce monde »: every character of this world instance, where it stands, its day, the table it plays at (Alex: « Tous ceux du monde ») */
    async roster(box) {
      if (!box) return;
      let got;
      try { const r = await fetch("/api/monde/persos"); if (!r.ok) { box.hidden = true; return; } got = await r.json(); } catch { box.hidden = true; return; }
      box.hidden = false;
      box.replaceChildren(html("h3", "", t("world.in_this_world")));
      const list = got.persos.filter(c => !c.en_jeu_ici);
      if (!list.length) { box.append(html("p", "muted small", t("world.nobody_else"))); return; }
      const ul = html("ul", "world-chars");
      for (const c of list) {
        const li = html("li", "world-char" + (c.a_moi ? " mine" : ""));
        const img = html("img"); img.src = "./static/art/" + (c.portrait || "tok_inconnu.jpg"); img.alt = "";
        const where = [c.lieu ? t("world.char_where", { place: c.lieu, day: c.jour }) : "", c.en_partie ? t("world.char_playing", { table: c.en_partie }) : "", c.ici ? t("world.char_here") : ""].filter(Boolean).join(" ; ");
        li.append(img, html("b", "", c.nom), html("small", "", where));
        if (c.a_moi && !c.ici) {
          const go = html("button", "world-bring", t("world.bring"));
          go.type = "button"; go.dataset.id = c.id;
          go.onclick = async () => {
            go.disabled = true;
            const r = await this.api("/api/characters/amener", { id: c.id });
            const body = await r.json().catch(() => ({}));
            this.notice(r.ok ? { type: "info", text: t("world.brought", { name: c.nom }) } : { type: "erreur", text: body.detail || t("world.failed") });
            if (r.ok && typeof loadCharacters === "function") loadCharacters();
            this.roster(box);
          };
          li.append(go);
        }
        ul.append(li);
      }
      box.append(ul);
    },
    lobby() {          // the start panel's list, between games
      const box = document.getElementById("world-roster");
      const now = Date.now();
      if (!box || now - (this.lobbyAt || 0) < 4000) return;
      this.lobbyAt = now;
      this.roster(box);
    },
    /* what the server says of one's characters: playing elsewhere (« Le reprendre »), gone their own way, the group split up */
    notice(m) {
      let dlg = document.getElementById("world-notice");
      if (!dlg) {
        dlg = html("div", "world-notice"); dlg.id = "world-notice"; dlg.setAttribute("role", "alertdialog");
        document.body.append(dlg);
      }
      dlg.replaceChildren();
      const line = (text) => dlg.append(html("p", "", text));
      const openMine = (name, id) => {
        const b = html("button", "primary world-open-mine", t("world.open_my_table"));
        b.type = "button";
        b.onclick = async () => {
          b.disabled = true;
          const c = (typeof characters !== "undefined" ? characters : []).find(x => x.nom === name || x.id === id);
          const r = await this.api("/api/monde/partir", { id: c?.id || id });
          const body = await r.json().catch(() => ({}));
          if (r.ok && body.url) location.href = body.url; else { b.disabled = false; line(body.detail?.text || body.detail || t("world.failed")); }
        };
        dlg.append(b);
      };
      if (m.type === "verrou") {
        this.untick(m.persos.map(p => p.nom));
        for (const p of m.persos) {
          line(t("world.held", { name: p.nom, table: p.table }));
          if (!p.a_moi) continue;
          const b = html("button", "primary world-take-back", t("world.take_back"));
          b.type = "button"; b.dataset.id = p.id;
          b.onclick = async () => {
            b.disabled = true;
            const r = await this.api("/api/monde/reprendre", { id: p.id });
            if (!r.ok) { b.disabled = false; return line(t("world.failed")); }
            if (typeof device !== "undefined" && !device.seat.includes(p.id)) { device.seat.push(p.id); device.watch = false; device.save(); }
            for (const f of ["renderWho", "renderSeat", "renderState"]) if (typeof window[f] === "function") window[f]();
            if (typeof hello === "function") hello([p.nom]);
            line(t("world.taken_back", { name: p.nom }));
          };
          dlg.append(b);
        }
      } else if (m.type === "parti") {
        this.untick([m.nom]);
        line(t("world.parted", { name: m.nom }));
        if (m.table?.url) { const a = html("a", "primary world-open-mine", t("world.open_my_table")); a.href = m.table.url; dlg.append(a); }
        else openMine(m.nom);
      } else if (m.type === "separes") {
        line(t("world.split_done"));
        for (const c of this.mine().filter(c => (m.noms || []).includes(c.nom))) { line(c.nom); openMine(c.nom, c.id); }
      } else line(m.text || "");
      const close = html("button", "quiet", t("world.close"));
      close.type = "button"; close.onclick = () => dlg.remove();
      dlg.append(close);
    },
  };
  window.world = world;
  document.addEventListener("DOMContentLoaded", () => {
    document.getElementById("open-world").onclick = () => (world.isOpen() ? world.close() : world.open());
    document.getElementById("world-close").onclick = () => world.close();
    document.addEventListener("keydown", e => { if (e.key === "Escape" && world.isOpen()) world.close(); });
  });
})();
