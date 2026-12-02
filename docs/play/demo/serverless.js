/* The table with no server, for the GitHub Pages demo (built by tools/build_pages_demo.py, loaded before every other script of the page).

The page's own code (web/app.js and the rest) runs unchanged: it opens a WebSocket and fetches /api/... as it does at home. Here the
WebSocket is a stand-in that talks to the table's Python code (tools/pages_demo/demo_table.py, with server/tactical.py, traps.py,
rules.py) run in the browser by Pyodide, and the /api/ answers are the ones the server would give, written at build time
(demo/api.js). Every file comes from the same static host: nothing else is called. */
(() => {
  const ROOT = new URL("./", location.href).href;

  const INSTALL = "https://github.com/HAL-XP/halxp-voice-gamemaster#install";
  // the demo's language: ?lang=fr or ?lang=en in the address (kept for the next visit), else the last one chosen, else English;
  // the screen and the table speak it (web/l10n.js reads the table's language from <html data-lang>)
  const asked = new URLSearchParams(location.search).get("lang");
  if (asked === "fr" || asked === "en") try { localStorage.setItem("dnd-lang", asked); } catch { /* not kept */ }
  const lang = (asked || (() => { try { return localStorage.getItem("dnd-lang") || "en"; } catch { return "en"; } })()) === "fr" ? "fr" : "en";
  document.documentElement.dataset.lang = lang;
  const API = (lang === "fr" ? window.DEMO_API_FR : window.DEMO_API) || window.DEMO_API || {};
  const T = {
    en: { banner: "The game master follows a script and knows only a few actions. The real table's AI GM improvises, voices everyone and hears you.",
          short: "A script, not the real AI GM.", tag: "Scripted demo", gm: "The GM (scripted)", install: "Install", loading: "Setting up the table",
          loadingNote: "The table's own code is loading into your browser (about 15 MB the first time).", failed: "The demo could not start in this browser.",
          endTitle: "The end of the demo", endText: "This game master followed a script. At the real table an AI game master answers whatever you say or do, voices every character, keeps the rules and runs whole campaigns, at home, with your friends.",
          again: "Play again", installLong: "Install the real table",
          micNote: "Speaking to the game master works at the real table: your voice is understood on the computer that runs it. In this demo, type what you do.",
          introTitle: "A ten-minute demo", introList: ["The game master follows a script: no AI here, it answers a few actions only.", "No voice from you: you type what you do (the GM's voices are recorded).", "The map, figurines, 3D dice, fog, light, traps and rules are the real table's code, running in your browser."],
          introReal: "The real table runs on your computer with Claude: an AI game master that answers anything, voices every character and understands you when you speak.",
          introGo: "Play the demo", otherLang: "Version française" },
    fr: { banner: "Le maître du jeu suit un script et ne connaît que quelques actions. Le vrai MJ IA improvise, fait parler chacun et vous entend.",
          short: "Un script, pas le vrai MJ IA.", tag: "Démo scriptée", gm: "Le maître du jeu (scripté)", install: "Installer", loading: "La table se prépare",
          loadingNote: "Le code de la table se charge dans votre navigateur (environ 15 Mo la première fois).", failed: "La démo n'a pas pu démarrer dans ce navigateur.",
          endTitle: "Fin de la démo", endText: "Ce maître du jeu suivait un script. À la vraie table, un maître du jeu IA répond à tout ce que vous dites ou faites, donne une voix à chaque personnage, tient les règles et mène des campagnes entières, chez vous, entre amis.",
          again: "Rejouer", installLong: "Installer la vraie table",
          micNote: "Parler au maître du jeu marche à la vraie table : votre voix y est comprise par l'ordinateur qui la fait tourner. Dans cette démo, écrivez ce que vous faites.",
          introTitle: "Une démo de dix minutes", introList: ["Le maître du jeu suit un script : pas d'IA ici, il ne répond qu'à quelques actions.", "Pas de voix de votre côté : vous écrivez ce que vous faites (les voix du MJ sont enregistrées).", "La carte, les figurines, les dés 3D, le brouillard, la lumière, les pièges et les règles sont le vrai code de la table, dans votre navigateur."],
          introReal: "La vraie table tourne sur votre ordinateur avec Claude : un maître du jeu IA qui répond à tout, donne une voix à chaque personnage et vous comprend quand vous parlez.",
          introGo: "Jouer la démo", otherLang: "English version" },
  }[lang];

  // the demo's screen: both characters sit here (one player runs the fighter and the wizard) and this screen plays the sound,
  // unless the visitor chose otherwise before (a seat kept from the one-character demo gets the wizard too)
  try {
    const was = JSON.parse(localStorage.getItem("dnd-device") || "null");
    if (!was || JSON.stringify(was.seat) === '["wren"]') localStorage.setItem("dnd-device", JSON.stringify({ ...(was || { sound: true, watch: false }), seat: ["wren", "ansel"] }));
  } catch { /* storage blocked: the start panel asks */ }

  /* ---------- the table, in Python ---------- */
  let table = null, socket = null;
  const ready = (async () => {
    const s = document.createElement("script");
    s.src = ROOT + "demo/pyodide/pyodide.js";
    await new Promise((ok, ko) => { s.onload = ok; s.onerror = ko; document.head.append(s); });
    const py = await loadPyodide({ indexURL: ROOT + "demo/pyodide/" });
    const zip = await (await fetch(ROOT + "demo/table.zip")).arrayBuffer();
    py.unpackArchive(zip, "zip", { extractDir: "/demo" });
    py.globals.set("deliver", text => deliver(text));
    py.globals.set("demo_lang", lang);
    py.runPython(`
import sys, json
from pathlib import Path
sys.path[:0] = ["/demo", "/demo/tools/pages_demo"]
from demo_table import DemoTable
_sheets = [json.loads(Path("/demo/tools/pages_demo/" + n).read_text(encoding="utf-8")) for n in ("character.json", "character_wizard.json")]
_table = DemoTable(lambda text: deliver(text), Path("/demo/data"), Path("/demo/web/art"), _sheets, lang=demo_lang)
`);
    table = { receive: py.globals.get("_table").receive, connected: py.runPythonAsync.bind(py, "await _table.connected()"), sheet: py.globals.get("_table").sheet_saved };
    for (const c of API["/api/characters"] || []) table.sheet(JSON.stringify(c));          // sheets saved while the table was loading
  })();

  function deliver(text) {
    let m;
    try { m = JSON.parse(text); } catch { return; }
    if (m.type === "demo_end") return endCard();
    setTimeout(() => socket?.onmessage?.({ data: text }), 0);
  }

  class DemoSocket {
    constructor(url) {
      this.url = url; this.readyState = 0; this.onopen = this.onclose = this.onmessage = this.onerror = null;
      socket = this;
      ready.then(async () => {
        this.readyState = 1;
        overlay(false);
        this.onopen?.({});
        await table.connected();
      }, err => { console.warn("demo table:", err); overlay(true, T.failed); });
    }
    send(data) { if (this.readyState === 1 && table) table.receive(String(data)); }
    close() { this.readyState = 3; }
    addEventListener(kind, fn) { this["on" + kind] = fn; }
  }
  DemoSocket.CONNECTING = 0; DemoSocket.OPEN = 1; DemoSocket.CLOSING = 2; DemoSocket.CLOSED = 3;
  const RealSocket = window.WebSocket;
  window.WebSocket = function (url, ...rest) { return /\/ws$/.test(String(url)) ? new DemoSocket(url) : new RealSocket(url, ...rest); };
  Object.assign(window.WebSocket, { CONNECTING: 0, OPEN: 1, CLOSING: 2, CLOSED: 3 });

  /* ---------- a sheet saved (spells chosen, notes, the bag): kept in this page for the game, as server/app.py save_character keeps it
     on disk, with its rules: what the class, the level and the books decide, and the purse, stay as they were ---------- */
  const LOCKED = ["niveau", "classe", "espece", "historique", "sauvegardes", "emplacements", "caracteristiques", "modificateurs", "pv_max", "maitrise", "po", "pa", "pc"];
  function saveSheet(id, body) {
    let sheet;
    try { sheet = JSON.parse(body || "{}"); } catch { return json({ detail: "invalid sheet" }, 400); }
    delete sheet._avant; delete sheet._code;
    sheet.id = id;
    const list = API["/api/characters"] || (API["/api/characters"] = []), i = list.findIndex(c => c.id === id), before = list[i];
    if (before) for (const k of [...LOCKED, ...(String(before.sous_classe || "").trim() ? ["sous_classe"] : [])]) {
      if (k in before) sheet[k] = before[k]; else delete sheet[k];
    }
    if (i >= 0) list[i] = sheet; else list.push(sheet);
    try { table?.sheet?.(JSON.stringify(sheet)); } catch { /* the table is not up yet: it reads the list when it starts */ }
    return json(sheet);
  }

  /* ---------- what the server's other addresses answer ---------- */
  const realFetch = window.fetch.bind(window);
  const json = (body, status = 200) => Promise.resolve(new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json" } }));
  window.fetch = (url, options = {}) => {
    const u = typeof url === "string" ? url : url instanceof URL ? url.href : url?.url || "";
    const path = u.startsWith(location.origin) ? u.slice(location.origin.length) : u;
    if (path.startsWith("/api/")) {
      const bare = path.split("?")[0], method = (options.method || "GET").toUpperCase();
      if (method === "PUT" && /^\/api\/characters\/[\w-]+$/.test(bare)) return saveSheet(bare.split("/").pop(), options.body);
      if (method !== "GET") return json({ ok: false, detail: "demo" }, 403);          // nothing else is kept: a demo has no server to write to
      if (bare in API) return json(API[bare]);
      if (bare === "/api/music-tracks") return json({});
      if (bare === "/api/voice-setup") return json({ detail: { key: "demo" } }, 404);          // the demo's lines are recorded: no voice to choose
      return json([], 200);
    }
    if (/^\/(static|audio|l10n)\//.test(path)) return realFetch(ROOT + path.slice(1), options);          // an address written for the server, served next to the page
    return realFetch(url, options);
  };

  /* ---------- sounds addressed from the server's root (/audio/..., /tts/...): served next to the page here ---------- */
  const near = u => typeof u === "string" && /^\/(audio|static|l10n|tts)\//.test(u) ? ROOT + u.slice(1) : u;
  const RealAudio = window.Audio;
  window.Audio = function (src) { return src === undefined ? new RealAudio() : new RealAudio(near(src)); };
  window.Audio.prototype = RealAudio.prototype;
  const srcProp = Object.getOwnPropertyDescriptor(HTMLMediaElement.prototype, "src");
  Object.defineProperty(HTMLMediaElement.prototype, "src", { configurable: true, enumerable: srcProp.enumerable,
    get() { return srcProp.get.call(this); }, set(v) { srcProp.set.call(this, near(v)); } });

  /* ---------- what the page shows around the table ---------- */
  function overlay(on, text) {
    let box = document.getElementById("demo-loading");
    if (!on) { box?.remove(); return; }
    if (!box) {
      box = Object.assign(document.createElement("div"), { id: "demo-loading", role: "status" });
      document.body.append(box);
    }
    box.innerHTML = `<div><b></b><p></p></div>`;
    box.querySelector("b").textContent = text || T.loading;
    box.querySelector("p").textContent = text ? "" : T.loadingNote;
    box.classList.toggle("failed", !!text);
  }
  function micNote() {          // the microphone settings cannot understand anything without the table's computer: say so instead
    const res = document.getElementById("mic-test-result");
    if (!res) return;
    res.textContent = T.micNote; res.classList.remove("muted"); res.classList.add("demo-mic-note");
    new MutationObserver(() => { if (res.textContent !== T.micNote) res.textContent = T.micNote; }).observe(res, { childList: true, characterData: true, subtree: true });
  }
  function banner() {
    const bar = Object.assign(document.createElement("div"), { id: "demo-banner", role: "note" });
    const tag = Object.assign(document.createElement("b"), { className: "demo-tag", textContent: T.tag });
    const p = Object.assign(document.createElement("span"), { className: "demo-long", textContent: T.banner });
    const brief = Object.assign(document.createElement("span"), { className: "demo-short", textContent: T.short });          // a phone: one line, never over the buttons
    const a = Object.assign(document.createElement("a"), { href: INSTALL, target: "_blank", rel: "noopener", textContent: T.install });
    bar.append(tag, p, brief, a);
    if (window.L10N_TABLE) window.L10N_TABLE["world.the_gm"] = T.gm;          // every line of the GM says it is the scripted one (Alex, 2 Dec)
    document.body.prepend(bar);
    document.body.classList.add("pages-demo");
    // on a phone the game's bar fills the bottom and the subtitles sit right above it: in play the banner joins that bar, so the
    // subtitles are placed above both (web/app.js measures the bar), never under the banner
    const narrow = matchMedia("(max-width: 900px)"), place = () => {
      const docked = narrow.matches && document.body.classList.contains("playing"), talk = document.getElementById("talk");
      if (docked && talk && bar.parentElement !== talk) talk.append(bar);
      else if (!docked && bar.parentElement !== document.body) document.body.prepend(bar);
    };
    new MutationObserver(place).observe(document.body, { attributes: true, attributeFilter: ["class"] });
    narrow.addEventListener?.("change", place);
  }
  function introCard() {          // what this page is, before anything else: a scripted GM, no voice from the player, the real board
    const card = Object.assign(document.createElement("div"), { id: "demo-intro", role: "dialog" });
    card.setAttribute("aria-modal", "true");
    card.innerHTML = `<div class="demo-end-card"><h2></h2><ul></ul><p></p><div class="demo-end-row"><button type="button" class="primary"></button><a></a></div></div>`;
    card.querySelector("h2").textContent = T.introTitle;
    for (const line of T.introList) card.querySelector("ul").append(Object.assign(document.createElement("li"), { textContent: line }));
    card.querySelector("p").textContent = T.introReal;
    const go = card.querySelector("button");
    go.textContent = T.introGo;
    go.onclick = () => { try { audio.unlock?.(); } catch { /* not there yet */ } card.remove(); };
    Object.assign(card.querySelector("a"), { href: INSTALL, target: "_blank", rel: "noopener", textContent: T.installLong });
    const other = Object.assign(document.createElement("a"), { className: "demo-lang", href: "?lang=" + (lang === "fr" ? "en" : "fr"), textContent: T.otherLang });
    card.querySelector(".demo-end-card").append(other);          // the same demo in the other language
    document.body.append(card);
    go.focus();
  }
  function endCard() {
    const show = () => {
      if (document.getElementById("demo-end")) return;
      const card = Object.assign(document.createElement("div"), { id: "demo-end", role: "dialog" });
      card.setAttribute("aria-modal", "true");
      card.innerHTML = `<div class="demo-end-card"><h2></h2><p></p><div class="demo-end-row"><a class="primary"></a><button type="button"></button></div></div>`;
      card.querySelector("h2").textContent = T.endTitle;
      card.querySelector("p").textContent = T.endText;
      Object.assign(card.querySelector("a"), { href: INSTALL, target: "_blank", rel: "noopener", textContent: T.installLong });
      const again = card.querySelector("button");
      again.textContent = T.again;
      again.onclick = () => { socket?.send(JSON.stringify({ type: "reset" })); card.remove(); };
      document.body.append(card);
    };
    let waited = 0;
    const idle = () => {          // after the last words: the voice of the page (web/app.js audio) has nothing left to say
      let busy = false;
      try { busy = !!(audio.speaking || audio.waiting || audio.timeline.size); } catch { /* not there */ }
      if (busy && (waited += 500) < 90000) return setTimeout(idle, 500);
      setTimeout(show, 1200);
    };
    setTimeout(idle, 800);
  }
  document.addEventListener("DOMContentLoaded", () => {
    banner(); micNote(); introCard();
    if (!table) overlay(true);
  });
  window.demoTable = { ready };
})();
