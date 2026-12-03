"use strict";
/* Settings → Voices: hear every voice the table can speak with, and choose. The engine (Edge, free; ElevenLabs when its key is in
   .credentials), the narrator's and the named characters' voices, and which voices passing characters may be given (the GM casts
   them by gender, age and tone). Server: /api/voice-setup (server/app.py, server/tts.py setup). Loaded after app.js: it uses el, $ and L10N. */
const voices = {
  data: null, player: new Audio(), playing: null,

  async open() {
    const d = $("#voices");
    if (!d.open) d.showModal();
    await this.load();
  },
  close() { this.stop(); $("#voices").close(); },
  async load() {
    try {
      const r = await fetch("/api/voice-setup", { cache: "no-store" });
      if (r.status === 404) {          // the Pages demo: its lines are recorded, there is no voice to choose
        $("#voices-body").replaceChildren(el("p", { className: "muted", textContent: L10N.t("voices.not_here") }));
        return;
      }
      if (!r.ok) throw new Error(r.status);
      this.data = await r.json();
    } catch {
      $("#voices-body").replaceChildren(el("p", { className: "warn", textContent: L10N.t("voices.no_answer") }));
      return;
    }
    this.render();
  },
  say(text) { $("#voices-status").textContent = text || ""; },

  /* "homme, adulte, grave" in the table's own words: the traits are written in the voice table's language */
  traits(v) { return [v.genre, v.age, v.ton].filter(Boolean).join(", "); },

  render() {
    const d = this.data, edit = d.edit;
    $("#voices-readonly").hidden = edit;
    const engine = el("fieldset", { className: "vengine" }, el("legend", { textContent: L10N.t("voices.engine") }),
      ...[["edge", L10N.t("voices.edge"), L10N.t("voices.edge_hint")], ["eleven", L10N.t("voices.eleven"), d.eleven_key ? L10N.t("voices.eleven_hint") : L10N.t("voices.eleven_no_key")]]
        .map(([id, name, hint]) => {
          const box = el("input", { type: "radio", name: "vengine", value: id, checked: d.engine === id, disabled: !edit || (id === "eleven" && !d.eleven_key) });
          box.onchange = () => this.change({ engine: id });
          return el("label", { className: "vradio" }, box, el("span", {}, el("b", { textContent: name }), el("small", { textContent: hint })));
        }));
    if (d.engine === "eleven") {          // expressive voices (Eleven v3): whispers, cries, laughs, slower to make; narrator and characters apart
      const v3 = d.v3 || { MJ: true, pnj: true };
      engine.append(el("div", { className: "vexpress" }, el("p", { className: "muted small", textContent: L10N.t("voices.v3_hint") }),
        ...[["MJ", L10N.t("voices.v3_mj")], ["pnj", L10N.t("voices.v3_pnj")]].map(([k, label]) => {
          const box = el("input", { type: "checkbox", checked: v3[k] !== false, disabled: !edit });
          box.onchange = () => this.change({ v3: { [k]: box.checked } });
          return el("label", { className: "vcheck" }, box, el("span", { textContent: label }));
        })));
    }
    const roles = el("section", { className: "vpart" }, el("h3", { className: "mfam", textContent: L10N.t("voices.roles") }),
      el("p", { className: "muted small", textContent: L10N.t("voices.roles_hint") }),
      el("ul", { className: "mpieces" }, ...d.roles.map(r => this.roleRow(r))));
    const usual = d.pool.filter(p => !p.child), kids = d.pool.filter(p => p.child);
    const pool = el("section", { className: "vpart" }, el("h3", { className: "mfam", textContent: L10N.t("voices.pool") }),
      el("p", { className: "muted small", textContent: L10N.t("voices.pool_hint") }),
      el("ul", { className: "mpieces" }, ...usual.map(p => this.poolRow(p))),
      ...(kids.length ? [el("p", { className: "muted small vkids", textContent: L10N.t("voices.children_hint") }), el("ul", { className: "mpieces" }, ...kids.map(p => this.poolRow(p)))] : []));
    $("#voices-body").replaceChildren(engine, roles, pool);
    if (this.playing) this.mark(this.playing, true);
  },

  playButton(who, label) {
    const b = el("button", { type: "button", className: "mplay", textContent: "▶", onclick: () => this.play(who) });
    b.setAttribute("aria-label", L10N.t("voices.listen", { name: label }));
    b.dataset.who = who;
    return b;
  },

  roleRow(r) {
    const d = this.data, name = r.role === "MJ" ? L10N.t("voices.narrator") : r.role;
    const pick = el("select", { disabled: !d.edit },
      el("option", { value: "", textContent: L10N.t("voices.own_voice", { name: r.default }) }),
      ...d.pool.map(p => el("option", { value: p.name, textContent: `${p.name} (${this.traits(p)})`, selected: p.name === r.voice })));
    pick.setAttribute("aria-label", L10N.t("voices.voice_of", { name }));
    pick.onchange = () => this.change({ role: r.role, voice: pick.value });
    const what = el("div", { className: "mwhat" }, el("b", { textContent: name }),
      el("small", { textContent: r.voice ? this.traits(d.pool.find(p => p.name === r.voice) || {}) : this.traits(r) }));
    const li = el("li", { className: "mpiece on vrole" }, this.playButton(r.voice || r.role, name), what, pick);
    li.dataset.who = r.voice || r.role;
    return li;
  },

  poolRow(p) {
    const d = this.data, usualOn = d.pool.filter(x => !x.child && !x.role && x.on).length;
    const last = p.on && !p.child && !p.role && usualOn <= 1;
    const box = el("input", { type: "checkbox", checked: p.on && !p.role, disabled: !d.edit || last || !!p.role });
    box.setAttribute("role", "switch");
    box.onchange = () => this.change({ voice: p.name, on: box.checked });
    const sw = el("label", { className: "mswitch", title: last ? L10N.t("voices.last_on") : "" }, box, el("span", { textContent: L10N.t("voices.in_game") }));
    const tags = p.role ? [el("span", { className: "mtag live", textContent: L10N.t("voices.taken", { name: p.role === "MJ" ? L10N.t("voices.narrator") : p.role }) })] : [];
    /* the words the GM casts this voice by: the platform's at first, the table's own once written (empty = the platform's again) */
    const words = el("textarea", { className: "mnote vdesc", value: p.description || p.default, placeholder: p.default, maxLength: 240, rows: 2, disabled: !d.edit });
    words.setAttribute("aria-label", L10N.t("voices.describe", { name: p.name }));
    const origin = el("small", { className: "vorigin", textContent: p.description ? L10N.t("voices.platform_said", { words: p.default }) : "" });
    let timer = null;
    const keep = async () => {
      clearTimeout(timer);
      const text = words.value.trim(), now = p.description || p.default;
      if (text === now || (!text && !p.description)) return;
      if (await this.describe(p, text)) {
        origin.textContent = p.description ? L10N.t("voices.platform_said", { words: p.default }) : "";
        if (!text) words.value = p.default;
        words.classList.add("kept"); setTimeout(() => words.classList.remove("kept"), 1200);
      }
    };
    words.oninput = () => { clearTimeout(timer); timer = setTimeout(keep, 1200); };
    words.onblur = keep;
    const what = el("div", { className: "mwhat" }, el("b", { textContent: p.name }), ...tags, words, origin);
    const li = el("li", { className: "mpiece" + (p.on && !p.role ? " on" : "") }, this.playButton(p.name, p.name), what, sw);
    li.dataset.who = p.name;
    return li;
  },

  /* a description saved without drawing the panel again (the box keeps its focus and its caret) */
  async describe(p, text) {
    const r = await fetch("/api/voice-setup", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ voice: p.name, description: text }) }).catch(() => null);
    if (!r || !r.ok) { this.say(!r ? L10N.t("voices.no_answer") : L10N.t("voices.err_other", { code: r.status })); return false; }
    this.data = await r.json();
    Object.assign(p, this.data.pool.find(x => x.name === p.name) || {});
    this.say(L10N.t("voices.saved"));
    return true;
  },

  async change(body) {
    this.say("");
    const r = await fetch("/api/voice-setup", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) }).catch(() => null);
    if (!r || !r.ok) {
      let key = "";
      try { key = (await r.json()).detail?.key || ""; } catch { /* no answer */ }
      this.say(!r ? L10N.t("voices.no_answer") : L10N.has("voices.err_" + key) ? L10N.t("voices.err_" + key) : L10N.t("voices.err_other", { code: r.status }));
      this.render();          // the switch or the list goes back to what the table keeps
      return;
    }
    this.data = await r.json();
    this.render();
    this.say(L10N.t("voices.saved"));
  },

  mark(who, on) {
    for (const b of $$(`#voices .mplay[data-who="${CSS.escape(who)}"]`)) {
      b.textContent = on ? "■" : "▶";
      b.closest(".mpiece")?.classList.toggle("playing", on);
    }
  },
  stop() {
    this.player.pause();
    if (this.playing) this.mark(this.playing, false);
    this.playing = null;
  },
  play(who) {
    const again = this.playing === who;
    this.stop();
    if (again) return;
    this.playing = who;
    this.mark(who, true);
    this.say(L10N.t("voices.loading"));
    const vol = Number($("#vol-voice")?.value ?? 100) / 100;
    this.player.volume = Math.max(0.05, Math.min(1, vol));
    this.player.src = `/api/voice-setup/sample?who=${encodeURIComponent(who)}&engine=${this.data.engine}`;
    this.player.play().then(() => this.say("")).catch(() => {});
  },
};
voices.player.onended = () => voices.stop();
voices.player.onerror = () => { if (voices.playing) { voices.say(L10N.t("voices.cannot_play")); voices.stop(); } };

$("#open-voices").onclick = () => voices.open();
$("#voices-close").onclick = () => voices.close();
$("#voices").addEventListener("close", () => voices.stop());
if (new URLSearchParams(location.search).has("voix")) addEventListener("load", () => setTimeout(() => voices.open(), 400));
