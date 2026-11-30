"use strict";
/* The table's music: what the game may play for each mood, chosen in Settings → Music, and the pieces the table adds itself
   (a file, or a YouTube link played through YouTube's own player, hidden). Loaded after app.js: it uses its audio, el, $ and fade. */

/* ---------- A YouTube video as a music bed: the same few things as an <audio> (volume, loop, play, pause), so the beds,
   the fades and the ducking of app.js drive it unchanged. The volume is stepped through setVolume. ---------- */
const YT_API = {
  ready: null,
  load() {
    if (window.YT?.Player) return Promise.resolve();
    if (!this.ready) this.ready = new Promise((ok, ko) => {
      const before = window.onYouTubeIframeAPIReady;
      window.onYouTubeIframeAPIReady = () => { if (typeof before === "function") before(); ok(); };
      const s = document.createElement("script");
      s.src = "https://www.youtube.com/iframe_api";
      s.onerror = () => { this.ready = null; ko(new Error("YouTube unreachable")); };
      document.head.append(s);
    });
    return this.ready;
  },
};
const YT_GONE = [2, 100, 101, 150];          // not found, or its owner does not let other sites play it: the table is told
class YouTubeBed {
  constructor(video, onFail) { this.video = video; this.onFail = onFail; this._vol = 0; this.loop = true; this.state = -1; this.dead = false; }
  get volume() { return this._vol; }
  set volume(v) {
    this._vol = Math.max(0, Math.min(1, Number(v) || 0));
    try { this.player?.setVolume?.(Math.round(this._vol * 100)); } catch { /* not ready yet: set on ready */ }
  }
  get playing() { return this.state === 1; }
  play() {
    if (this.started) return this.started;
    this.started = new Promise((ok, ko) => {
      this._ok = ok; this._ko = ko;
      this.timer = setTimeout(() => this.fail("timeout"), 25000);          // an advert or a slow network may hold it a while
      YT_API.load().then(() => {
        if (this.dead) return;
        const spot = document.createElement("div");
        this.host = el("div", { className: "yt-bed" }, spot);
        this.host.setAttribute("aria-hidden", "true");
        document.body.append(this.host);
        this.player = new YT.Player(spot, {
          videoId: this.video, width: 220, height: 124,
          playerVars: { autoplay: 1, controls: 0, disablekb: 1, playsinline: 1, rel: 0, fs: 0, iv_load_policy: 3, origin: location.origin },
          events: {
            onReady: e => { if (this.dead) return; e.target.setVolume(Math.round(this._vol * 100)); e.target.unMute(); e.target.playVideo(); },
            onStateChange: e => {
              this.state = e.data;
              if (e.data === 1 && this._ok) { clearTimeout(this.timer); this._ok(); this._ok = this._ko = null; }
              if (e.data === 0 && this.loop && !this.dead) { e.target.seekTo(0, true); e.target.playVideo(); }
            },
            onError: e => this.fail(e.data),
          },
        });
      }).catch(() => this.fail("api"));
    });
    this.started.catch(() => {});
    return this.started;
  }
  fail(code) {
    if (this.dead) return;
    const ko = this._ko;
    this.pause();
    if (ko) ko(code);
    if (this.onFail) this.onFail(code);
  }
  pause() {            // a bed that stops is done with: the hidden player goes
    this.dead = true;
    clearTimeout(this.timer); clearInterval(this._fade);
    this._ok = this._ko = null;
    try { this.player?.destroy?.(); } catch { /* already gone */ }
    this.host?.remove();
  }
}
/* "yt:<video>:<piece>" from /api/music-tracks. A video YouTube refuses is marked in the table's list; the bed moves on (gone). */
function youTubeBed(src, gone) {
  const [, video, piece] = src.split(":");
  return new YouTubeBed(video, code => {
    if (YT_GONE.includes(code) && piece) {
      fetch(`/api/musics/${encodeURIComponent(piece)}/probleme`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ code }) })
        .then(() => { if ($("#music")?.open) music.load(); }).catch(() => {});
    }
    gone();
  });
}

/* ---------- Settings → Music and ambient sounds: two tabs. Each tab lists, family by family, every mood (or place) the GM can
   call, as a card closed by default: its name, when the GM plays it, how many of its pieces are in game; opened, the adventures
   that call it and its pieces, on or off, with the table's own additions. Names, families and "when" come from
   data/audio_families.json through /api/musics, in the screen's language. ---------- */
const MUSIC_MAX_MB = 30;
const STREAMING = /(^|[/.])(spotify\.com|deezer\.com|deezer\.page\.link|spoti\.fi)([/:]|$)/i;
const YT_LINK = /^(?:https?:\/\/)?(?:www\.|m\.|music\.)?(?:youtube\.com\/(?:watch\?(?:.*&)?v=|shorts\/|embed\/|live\/)|youtu\.be\/)([A-Za-z0-9_-]{11})/;
const SOUND_KINDS = ["music", "ambience"];
const music = {
  data: { music: null, ambience: null }, tab: "music", edit: true, preview: null, previewId: null, ducked: false, opened: new Set(),
  /* a text of the panel; an ambience takes its own wording when there is one ("son" rather than "musique") */
  say_: (key, kind, p) => L10N.t(kind === "ambience" && L10N.has(key + "_amb") ? key + "_amb" : key, p),
  lang: () => L10N.lang === "en" ? "en" : "fr",
  list: kind => $(kind === "ambience" ? "#amb-list" : "#music-list"),
  cat(kind, mood) { return (this.data[kind]?.categories || []).find(c => c.id === mood); },
  label(kind, mood) { const c = this.cat(kind, mood); return c ? c[this.lang()].nom : mood; },
  pieces(kind, mood) { return (this.data[kind]?.pieces || []).filter(p => p.ambiance === mood); },

  /* a piece's name a player can read: the house's first piece, a candidate named after what it sounds like, the table's own by its given name */
  name(p) {
    if (p.type !== "maison") return p.nom;
    if (p.origine) return L10N.t("music.original");
    const key = "music.short." + (p.cle || "");
    let base = p.cle && L10N.has(key) ? L10N.t(key) : "";
    if (!base && p.detail) base = p.detail.split(/[;:(]/)[0].trim().replace(/^./, c => c.toUpperCase()).slice(0, 60);
    if (!base) base = L10N.t("music.piece_letter", { letter: (p.lettre || "?").toUpperCase() });
    if (p.n > 1) base = L10N.t("music.nth", { name: base, n: p.n });
    if (p.autre) base = L10N.t("music.alt_version", { name: base });
    return base;
  },
  detail(p) {
    if (p.type === "youtube") return L10N.t("music.from_youtube");
    if (p.type === "fichier") return L10N.t("music.from_file");
    if (p.origine) return this.say_("music.original_detail", p.sorte);
    return p.cle && L10N.has("music.word." + p.cle) ? L10N.t("music.word." + p.cle).replace(/^./, c => c.toUpperCase()) : "";
  },

  async open(kind) {
    const d = $("#music");
    if (kind) this.show(kind, false);
    if (!d.open) d.showModal();
    await this.load();
  },
  close() { this.stop(); $("#music").close(); },
  async load() {
    try {
      const got = await Promise.all(SOUND_KINDS.map(async kind => {
        const r = await fetch(`/api/musics?kind=${kind}`, { cache: "no-store" });
        if (!r.ok) throw new Error(r.status);
        this.edit = r.headers.get("X-Music-Edit") !== "0";
        return [kind, await r.json()];
      }));
      for (const [kind, d] of got) this.data[kind] = d;
    } catch {
      this.list(this.tab).replaceChildren(el("p", { className: "warn", textContent: L10N.t("music.no_answer") }));
      return;
    }
    $("#music-readonly").hidden = this.edit;
    for (const kind of SOUND_KINDS) this.render(kind);
  },
  render(kind) {
    const keep = this.formsOpen(kind), d = this.data[kind], lang = this.lang();
    const out = [el("p", { className: "muted small mlead", textContent: this.say_("music.lead", kind) })];
    for (const fam of d.families) {
      const cats = d.categories.filter(c => c.famille === fam.id);
      if (!cats.length) continue;
      const head = el("h3", { className: "mfam", textContent: fam[lang] || fam.fr });
      out.push(el("section", { className: "mfamily" }, head, ...cats.map(c => this.card(kind, c.id))));
    }
    this.list(kind).replaceChildren(...out);
    for (const m of keep) this.showForm(kind, m, true);
    if (this.previewId) this.mark(this.previewId, true);
  },
  formsOpen(kind) { return $$(".madd:not([hidden])", this.list(kind)).map(f => f.closest(".mcat").dataset.mood); },

  /* adventures that call it, chapters of one campaign together: "La Braise d'En-Dessous (chapitres 1, 3, 7) · Le Phare de Brumesel" */
  usedIn(c) {
    const lang = this.lang(), series = new Map(), alone = [];
    for (const a of c.aventures) {
      const t = a[lang] || a.fr;
      if (t.serie) { if (!series.has(t.serie)) series.set(t.serie, []); series.get(t.serie).push(t); }
      else alone.push(t.titre);
    }
    const parts = [...series].map(([serie, chs]) => {
      chs.sort((x, y) => x.chapitre - y.chapitre);
      return L10N.tn("music.chapters", chs.length, { serie, list: chs.map(x => x.chapitre).join(", ") });
    }).concat(alone.sort((x, y) => x.localeCompare(y, lang)));
    return parts;
  },

  card(kind, mood) {
    const c = this.cat(kind, mood), words = c[this.lang()], mine = this.pieces(kind, mood), on = mine.filter(p => p.on).length;
    const now = (kind === "music" ? audio.beds.music.id : audio.beds.amb.id) === mood;
    const sum = el("summary", {},
      el("span", { className: "mhead" },
        el("b", { className: "mname", textContent: words.nom }),
        ...(now ? [el("span", { className: "mtag live mnow", textContent: L10N.t("music.now") })] : []),
        el("span", { className: "mcount", textContent: L10N.t("music.count", { on, all: mine.length }) })),
      el("span", { className: "mwhen", textContent: words.quand }));
    const used = this.usedIn(c);
    const where = el("p", { className: "small mused" }, el("b", { textContent: L10N.t("music.used_in") + " " }),
      used.length ? used.join(" · ") + ". " + this.say_("music.also_free", kind) : this.say_("music.free_only", kind));
    const add = el("button", { type: "button", className: "madd-open", textContent: this.say_("music.add", kind), hidden: !this.edit, onclick: () => this.showForm(kind, mood) });
    const body = el("div", { className: "mbody" }, where,
      mine.length ? el("ul", { className: "mpieces" }, ...mine.map(p => this.row(p, on))) : el("p", { className: "muted small", textContent: this.say_("music.none", kind) }),
      add, this.form(kind, mood));
    const card = el("details", { className: "mcat", open: this.opened.has(kind + ":" + mood) }, sum, body);
    card.dataset.mood = mood;
    card.dataset.kind = kind;
    card.addEventListener("toggle", () => { this.opened[card.open ? "add" : "delete"](kind + ":" + mood); });
    return card;
  },

  row(p, on) {
    const play = el("button", { type: "button", className: "mplay", textContent: "▶", onclick: () => this.play(p) });
    play.setAttribute("aria-label", L10N.t("music.listen", { name: this.name(p) }));
    const box = el("input", { type: "checkbox", checked: p.on, disabled: !this.edit || (p.on && on <= 1) });
    box.setAttribute("role", "switch");
    box.onchange = () => this.toggle(p, box);
    const sw = el("label", { className: "mswitch", title: p.on && on <= 1 ? this.say_("music.last_on", p.sorte) : "" }, box, el("span", { textContent: L10N.t("music.in_game") }));
    const tags = [];
    if (p.type === "youtube") tags.push(el("span", { className: "mtag", textContent: "YouTube" }));
    else if (p.type === "fichier") tags.push(el("span", { className: "mtag", textContent: this.say_("music.yours", p.sorte) }));
    if (p.en_jeu && !p.on) tags.push(el("span", { className: "mtag live", textContent: L10N.t("music.by_default") }));
    const what = el("div", { className: "mwhat" }, el("b", { textContent: this.name(p) }), ...tags,
      el("small", { textContent: this.detail(p) }),
      ...(p.erreur ? [el("small", { className: "merr", textContent: L10N.t("music.err_row_" + p.erreur) })] : []));          // no comment box (Alex, 30 Nov): the notes already written stay in the file
    const li = el("li", { className: "mpiece" + (p.on ? " on" : "") + (p.erreur ? " broken" : "") }, play, what, sw);
    li.dataset.id = p.id;
    if (p.type !== "maison" && this.edit) {
      const drop = el("button", { type: "button", className: "mdel quiet", textContent: L10N.t("music.remove") });
      drop.onclick = () => this.remove(p);
      li.append(drop);
    }
    return li;
  },
  li(id) { return $(`#music li[data-id="${CSS.escape(id)}"]`); },

  async post(path, body) {
    const r = await fetch(path, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body || {}) }).catch(() => null);
    if (!r || !r.ok) this.say(await this.why(r));
    return r && r.ok ? r : null;
  },
  async why(r, kind) {
    if (!r) return L10N.t("music.no_answer");
    let key = "";
    try { key = (await r.clone().json()).detail?.key || ""; } catch { /* not json */ }
    return L10N.has("music.err_" + key) ? this.say_("music.err_" + key, kind, { mb: MUSIC_MAX_MB }) : L10N.t("music.err_other", { code: r.status });
  },
  say(text, where) {
    const s = where || $("#music-status");
    s.textContent = text;
    clearTimeout(s._t); s._t = setTimeout(() => { s.textContent = ""; }, 7000);
  },

  async toggle(p, box) {
    box.disabled = true;
    const r = await this.post(`/api/musics/${encodeURIComponent(p.id)}/jeu`, { on: box.checked });
    if (!r) { box.checked = !box.checked; box.disabled = false; return; }
    const got = await r.json(), kind = p.sorte, d = this.data[kind];
    d.pieces = d.pieces.filter(x => x.ambiance !== p.ambiance).concat(got.pieces);
    const old = $(`.mcat[data-mood="${p.ambiance}"]`, this.list(kind)), open = !old.querySelector(".madd").hidden;
    old.replaceWith(this.card(kind, p.ambiance));
    if (open) this.showForm(kind, p.ambiance, true);
    if (this.previewId) this.mark(this.previewId, true);
    this.li(p.id)?.querySelector(".mswitch input")?.focus();
  },
  async remove(p) {
    if (!confirm(this.say_("music.remove_ask", p.sorte, { name: this.name(p) }))) return;
    if (this.previewId === p.id) this.stop();
    const r = await fetch(`/api/musics/${encodeURIComponent(p.id)}`, { method: "DELETE" }).catch(() => null);
    if (!r || !r.ok) return this.say(await this.why(r, p.sorte));
    await this.load();
  },

  /* listening to a piece here, on this screen only; the game's music and ambience step back meanwhile */
  play(p) {
    const again = this.previewId === p.id;
    this.stop();
    if (again) return;
    this.previewId = p.id;
    this.mark(p.id, true);
    if (!this.ducked) {
      this.ducked = true;
      for (const b of [audio.beds.music.el, audio.beds.amb.el]) if (b) fade(b, 0, 400);
    }
    const vol = Math.max(p.sorte === "ambience" ? audio.vol.amb : audio.vol.music, 0.3);
    const failed = () => { if (this.previewId !== p.id) return; this.stop(); this.say(L10N.t("music.cannot_play", { name: this.name(p) })); };
    let a;
    if (p.src.startsWith("yt:")) a = youTubeBed(p.src, failed);
    else {
      const own = /\.(mp3|ogg|m4a|wav)$/.test(p.src);
      a = new Audio(own ? p.src : p.src + ".ogg");
      a.onerror = () => { if (!own && !a.src.endsWith(".mp3")) { a.src = p.src + ".mp3"; a.play().catch(() => {}); } else failed(); };
    }
    a.loop = true;
    a.volume = vol;
    this.preview = a;
    a.play().catch(() => {});
  },
  stop() {
    if (this.preview) { this.preview.onerror = null; this.preview.pause(); }
    if (this.previewId) this.mark(this.previewId, false);
    this.preview = null; this.previewId = null;
    if (this.ducked) {
      this.ducked = false;
      const m = audio.beds.music.el, a = audio.beds.amb.el;
      if (m) fade(m, audio.vol.music * (audio.speaking ? 0.45 : 1), 600);
      if (a) fade(a, audio.vol.amb * (audio.speaking ? 0.55 : 1), 600);
    }
  },
  mark(id, on) {
    const li = this.li(id);
    if (!li) return;
    li.classList.toggle("playing", on);
    li.querySelector(".mplay").textContent = on ? "■" : "▶";
  },

  /* adding a piece: a file sent from this device, or a YouTube link */
  form(kind, mood) {
    const kindBox = el("div", { className: "mkind", role: "radiogroup" });
    for (const [v, key] of [["fichier", "music.add_file"], ["lien", "music.add_link"]]) {
      const r = el("input", { type: "radio", name: `mkind-${kind}-${mood}`, value: v, checked: v === "fichier" });
      r.onchange = () => paint();
      kindBox.append(el("label", { className: "check" }, r, el("span", { textContent: L10N.t(key) })));
    }
    const name = el("input", { type: "text", maxLength: 80, placeholder: this.say_("music.name_hint", kind) });
    const file = el("input", { type: "file", accept: ".mp3,.ogg,.m4a,.wav,audio/mpeg,audio/ogg,audio/mp4,audio/wav,audio/x-m4a" });
    const link = el("input", { type: "url", inputMode: "url", placeholder: "https://www.youtube.com/watch?v=…" });
    const hint = el("p", { className: "small mhint" }), status = el("p", { className: "small muted mstatus", role: "status" });
    const go = el("button", { type: "submit", className: "primary", textContent: L10N.t("music.add_go") });
    const cancel = el("button", { type: "button", className: "quiet", textContent: L10N.t("music.cancel"), onclick: () => this.showForm(kind, mood, false) });
    const f = el("form", { className: "madd", hidden: true },
      kindBox,
      el("label", { className: "field" }, el("span", { textContent: L10N.t("music.name") }), name),
      el("label", { className: "field mfile" }, el("span", { textContent: L10N.t("music.file", { mb: MUSIC_MAX_MB }) }), file),
      el("label", { className: "field mlink" }, el("span", { textContent: L10N.t("music.link") }), link),
      hint, el("div", { className: "row" }, go, cancel), status);
    const which = () => f.querySelector("input[type=radio]:checked").value;
    const paint = () => {
      const isLink = which() === "lien", v = link.value.trim();
      f.querySelector(".mfile").hidden = isLink;
      f.querySelector(".mlink").hidden = !isLink;
      hint.classList.toggle("warn", isLink && STREAMING.test(v));
      hint.textContent = !isLink ? L10N.t("music.file_hint") : STREAMING.test(v) ? L10N.t("music.streaming_not_yet") : v && !YT_LINK.test(v) ? L10N.t("music.err_link") : L10N.t("music.youtube_hint");
      go.disabled = isLink ? !YT_LINK.test(v) : !file.files.length;
    };
    link.oninput = paint; file.onchange = paint;
    f.onsubmit = async e => {
      e.preventDefault();
      if (go.disabled) return;
      let r;
      go.disabled = true;
      const at = `/api/musics/${encodeURIComponent(mood)}`;
      if (which() === "lien") {
        this.say(L10N.t("music.checking"), status);
        r = await fetch(`${at}/lien?kind=${kind}`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ lien: link.value.trim(), nom: name.value.trim() }) }).catch(() => null);
      } else {
        const one = file.files[0];
        if (one.size > MUSIC_MAX_MB * 1024 * 1024) { this.say(L10N.t("music.err_size", { mb: MUSIC_MAX_MB }), status); go.disabled = false; return; }
        const body = new FormData();
        body.append("fichier", one);
        body.append("nom", name.value.trim());
        this.say(L10N.t("music.sending"), status);
        r = await fetch(`${at}/fichier?kind=${kind}`, { method: "POST", body }).catch(() => null);
      }
      if (!r || !r.ok) { this.say(await this.why(r, kind), status); paint(); return; }
      const added = await r.json();
      f.reset(); this.showForm(kind, mood, false);
      await this.load();
      this.say(this.say_("music.added", kind, { name: added.nom, mood: this.label(kind, mood) }));
      this.li(added.id)?.scrollIntoView({ block: "nearest" });
    };
    f._paint = paint;
    return f;
  },
  showForm(kind, mood, on = true) {
    const s = $(`.mcat[data-mood="${mood}"]`, this.list(kind));
    if (!s) return;
    if (on) s.open = true;
    const f = s.querySelector(".madd");
    f.hidden = !on;
    s.querySelector(".madd-open").hidden = on || !this.edit;
    if (on) { f._paint(); f.querySelector("input[type=text]").focus({ preventScroll: true }); }
  },

  /* the two tabs */
  show(kind, focus = true) {
    this.tab = kind;
    for (const k of SOUND_KINDS) {
      const tab = $(`#music-tab-${k}`), on = k === kind;
      tab.setAttribute("aria-selected", on ? "true" : "false");
      tab.tabIndex = on ? 0 : -1;
      this.list(k).hidden = !on;
    }
    if (focus) $(`#music-tab-${kind}`).focus();
  },
};

(() => {
  const d = $("#music");
  if (!d) return;
  $("#open-music").onclick = () => music.open();
  $("#music-close").onclick = () => music.close();
  for (const k of SOUND_KINDS) $(`#music-tab-${k}`).onclick = () => music.show(k);
  $("#music-tabs").addEventListener("keydown", e => {          // arrows move between the tabs, as in any tab list
    if (!["ArrowLeft", "ArrowRight", "Home", "End"].includes(e.key)) return;
    e.preventDefault();
    music.show(e.key === "Home" ? SOUND_KINDS[0] : e.key === "End" ? SOUND_KINDS.at(-1) : SOUND_KINDS[(SOUND_KINDS.indexOf(music.tab) + 1) % 2]);
  });
  d.addEventListener("close", () => music.stop());
  d.addEventListener("cancel", () => music.stop());
  const ask = new URLSearchParams(location.search);
  if (ask.has("musiques") || ask.has("ambiances")) addEventListener("load", () => setTimeout(() => music.open(ask.has("ambiances") ? "ambience" : "music"), 400));
})();
