/* The table on a phone (Alex, 3 Dec 2026): tabs at the bottom (the map, the sheet, the log), the character's sheet as a drawer over the
   map, and the map zoomed on a phone: two fingers, the + and − buttons, and a button to centre on one's own figurine (a computer
   shows the whole map: no zoom there, Alex 3 Dec 2026). The map's own code reads the board's place on screen (getBoundingClientRect), so a zoomed board is moved and scaled with a
   CSS transform and nothing else changes. */
const phone = {
  mq: matchMedia("(max-width: 900px)"),
  z: 1, x: 0, y: 0, MAX: 3,
  touches: new Map(), pinch: null, place: null,

  init() {
    if (PROJECTOR) return;
    const tab = (id, icon, key) => {
      const b = el("button", { type: "button", className: "ptab" }, el("i", { textContent: icon, ariaHidden: "true" }), el("span", { textContent: t(key) }));
      b.dataset.tab = id; b.onclick = () => this.show(id);
      return b;
    };
    this.tabs = el("nav", { id: "phone-tabs" }, tab("map", "🗺", "phone.map"), tab("sheet", "📜", "phone.sheet"), tab("dice", "🎲", "phone.dice"), tab("log", "💬", "phone.log"));
    this.tabs.setAttribute("aria-label", t("phone.tabs"));
    const zb = (label, text, fn) => { const b = el("button", { type: "button", textContent: text, onclick: fn }); b.setAttribute("aria-label", label); return b; };
    this.ctl = el("div", { id: "zoom-ctl" }, zb(t("phone.zoom_in"), "+", () => this.zoomBy(1.4)), zb(t("phone.zoom_out"), "−", () => this.zoomBy(1 / 1.4)),
      zb(t("phone.on_me"), "◎", () => this.onMe()));
    document.body.append(this.tabs, this.ctl);
    const stage = $("#stage");
    stage.addEventListener("wheel", e => {          // a phone or a narrow window only (Alex, 3 Dec 2026: no zoom on a computer)
      if ($("#board").hidden || !this.mq.matches) return;
      e.preventDefault();
      this.zoomAt(this.z * Math.exp(-e.deltaY * 0.0015), e.clientX, e.clientY);
    }, { passive: false });
    // two fingers: zoom and slide together; the board's own handlers keep the one-finger presses (move a figurine, open a thing)
    stage.addEventListener("pointerdown", e => {
      if (e.pointerType !== "touch") return;
      this.touches.set(e.pointerId, [e.clientX, e.clientY]);
      if (this.touches.size === 2) { this.pinch = this.gesture(); this.pinch.z = this.z; this.pinch.x = this.x; this.pinch.y = this.y; e.stopPropagation(); }
    }, true);
    stage.addEventListener("pointermove", e => {
      if (!this.touches.has(e.pointerId)) return;
      this.touches.set(e.pointerId, [e.clientX, e.clientY]);
      if (!this.pinch || this.touches.size < 2) return;
      e.preventDefault(); e.stopPropagation();
      const g = this.gesture(), p = this.pinch, c = this.centre(), z = Math.min(this.MAX, Math.max(1, p.z * g.d / p.d));
      // the point of the map under the fingers' middle stays under it
      const qx = (p.mx - (c[0] + p.x)) / p.z, qy = (p.my - (c[1] + p.y)) / p.z;
      this.set(z, g.mx - c[0] - qx * z, g.my - c[1] - qy * z);
    }, true);
    const up = e => { this.touches.delete(e.pointerId); if (this.touches.size < 2) this.pinch = null; };
    stage.addEventListener("pointerup", up, true); stage.addEventListener("pointercancel", up, true);
    addEventListener("resize", () => this.set(this.z, this.x, this.y));
    new MutationObserver(() => this.refresh()).observe(document.body, { attributes: true, attributeFilter: ["class"] });
    new MutationObserver(() => this.refresh()).observe($("#history"), { attributes: true, attributeFilter: ["hidden"] });
    setInterval(() => {          // another place: the whole map again
      const at = state.carte?.lieu || null;
      if (at !== this.place) { this.place = at; this.set(1, 0, 0); }
    }, 500);
    this.mq.addEventListener("change", () => { if (!this.mq.matches) this.set(1, 0, 0); this.refresh(); });          // a computer shows the whole map
    this.refresh();
  },

  /* Shown on a phone, in a game, on a screen that is not the map on the wall. */
  refresh() {
    const on = this.mq.matches && document.body.classList.contains("playing");
    if (document.body.classList.contains("phone-ui") !== on) document.body.classList.toggle("phone-ui", on);
    if (!on && document.body.classList.contains("sheet-open")) document.body.classList.remove("sheet-open");
    // an attack or a spell chosen on the sheet: the drawer gives way to the map, where the target is tapped and the bar offers to strike
    // (Alex, 3 Dec 2026: "on ne voit plus le bouton Attaquer qui est caché derrière")
    const docked = document.body.classList.contains("docked");
    if (on && docked && !this.docked && document.body.classList.contains("sheet-open")) document.body.classList.remove("sheet-open");
    this.docked = docked;
    const mine = document.body.classList.contains("has-sheet");
    this.tabs.querySelector('[data-tab="sheet"]').disabled = !mine;
    if (!mine && document.body.classList.contains("sheet-open")) document.body.classList.remove("sheet-open");
    const now = document.body.classList.contains("sheet-open") ? "sheet" : !$("#history").hidden ? "log" : document.body.classList.contains("dice-open") ? "dice" : "map";
    for (const b of this.tabs.querySelectorAll(".ptab")) { const sel = b.dataset.tab === now; if (b.classList.contains("on") !== sel) b.classList.toggle("on", sel); b.setAttribute("aria-pressed", String(sel)); }
  },
  show(id) {
    document.body.classList.toggle("sheet-open", id === "sheet" && !document.body.classList.contains("sheet-open"));
    // the dice row only on its tab (Alex, 3 Dec 2026: on the map tab they took the whole screen); the end of turn stays in sight
    document.body.classList.toggle("dice-open", id === "dice" && !document.body.classList.contains("dice-open"));
    if (id === "log") { if ($("#history").hidden) openOnly("history"); } else $("#history").hidden = true;
    $("#settings").hidden = true;
    this.refresh();
  },

  gesture() {
    const [a, b] = [...this.touches.values()];
    return { d: Math.max(20, Math.hypot(a[0] - b[0], a[1] - b[1])), mx: (a[0] + b[0]) / 2, my: (a[1] + b[1]) / 2 };
  },
  centre() { const r = $("#stage").getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; },
  /* zoom z, the board's middle moved by (x, y) from the stage's middle; never smaller than the whole map, never leaving an edge empty */
  set(z, x, y) {
    const b = $("#board"), s = $("#stage").getBoundingClientRect();
    z = Math.min(this.MAX, Math.max(1, z || 1));
    const w = b.offsetWidth * z, h = b.offsetHeight * z, mx = Math.max(0, (w - s.width) / 2), my = Math.max(0, (h - s.height) / 2);
    this.z = z; this.x = z === 1 ? 0 : Math.min(mx, Math.max(-mx, x)); this.y = z === 1 ? 0 : Math.min(my, Math.max(-my, y));
    b.style.transform = this.z === 1 ? "" : `translate(${this.x}px, ${this.y}px) scale(${this.z})`;
    b.style.setProperty("--unzoom", String(1 / this.z));          // the panel to confirm a move, the area's name: their own size
    document.body.classList.toggle("zoomed", this.z > 1);
    this.ctl.dataset.zoom = this.z.toFixed(1);
  },
  zoomAt(z, px, py) {
    const c = this.centre(), nz = Math.min(this.MAX, Math.max(1, z)), qx = (px - (c[0] + this.x)) / this.z, qy = (py - (c[1] + this.y)) / this.z;
    this.set(nz, px - c[0] - qx * nz, py - c[1] - qy * nz);
  },
  zoomBy(k) { const c = this.centre(); this.zoomAt(this.z * k, c[0], c[1]); },
  onMe() {          // one's own figurine in the middle, the map zoomed in if it was not
    const me = device.mine()[0], tok = me && board.els.get(me.nom);
    if (!tok) return;
    const z = Math.max(this.z, 2), c = this.centre(), r = tok.getBoundingClientRect();
    const qx = (r.left + r.width / 2 - (c[0] + this.x)) / this.z, qy = (r.top + r.height / 2 - (c[1] + this.y)) / this.z;
    this.set(z, -qx * z, -qy * z);
  },
};
phone.init();
