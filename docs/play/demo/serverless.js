/* The table with no server, for the GitHub Pages demo (built by tools/build_pages_demo.py, loaded before every other script of the page).

The page's own code (web/app.js and the rest) runs unchanged: it opens a WebSocket and fetches /api/... as it does at home. Here the
WebSocket is a stand-in that talks to the table's Python code (tools/pages_demo/demo_table.py, with server/tactical.py, traps.py,
rules.py) run in the browser by Pyodide, and the /api/ answers are the ones the server would give, written at build time
(demo/api.js). Every file comes from the same static host: nothing else is called. */
(() => {
  const ROOT = new URL("./", location.href).href;
  const API = window.DEMO_API || {};
  const INSTALL = "https://github.com/HAL-XP/halxp-voice-gamemaster#install";
  const lang = (() => { try { return localStorage.getItem("dnd-lang") || "en"; } catch { return "en"; } })() === "fr" ? "fr" : "en";
  const T = {
    en: { banner: "Demo with a scripted game master: install it to play with the real AI GM.", install: "Install", loading: "Setting up the table",
          loadingNote: "The table's own code is loading into your browser (about 15 MB the first time).", failed: "The demo could not start in this browser.",
          endTitle: "The end of the demo", endText: "This game master followed a script. At the real table an AI game master answers whatever you say or do, voices every character, keeps the rules and runs whole campaigns, at home, with your friends.",
          again: "Play again", installLong: "Install the real table" },
    fr: { banner: "Démo avec un maître du jeu scripté : installez-la pour jouer avec le vrai MJ IA.", install: "Installer", loading: "La table se prépare",
          loadingNote: "Le code de la table se charge dans votre navigateur (environ 15 Mo la première fois).", failed: "La démo n'a pas pu démarrer dans ce navigateur.",
          endTitle: "Fin de la démo", endText: "Ce maître du jeu suivait un script. À la vraie table, un maître du jeu IA répond à tout ce que vous dites ou faites, donne une voix à chaque personnage, tient les règles et mène des campagnes entières, chez vous, entre amis.",
          again: "Rejouer", installLong: "Installer la vraie table" },
  }[lang];

  // the demo's screen: this character sits here and this screen plays the sound, unless the visitor chose otherwise before
  try { if (!localStorage.getItem("dnd-device")) localStorage.setItem("dnd-device", JSON.stringify({ seat: ["wren"], sound: true, watch: false })); } catch { /* storage blocked: the start panel asks */ }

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
    py.runPython(`
import sys, json
from pathlib import Path
sys.path[:0] = ["/demo", "/demo/tools/pages_demo"]
from demo_table import DemoTable
_sheets = [json.loads(Path("/demo/tools/pages_demo/character.json").read_text(encoding="utf-8"))]
_table = DemoTable(lambda text: deliver(text), Path("/demo/data"), Path("/demo/web/art"), _sheets, lang="en")
`);
    table = { receive: py.globals.get("_table").receive, connected: py.runPythonAsync.bind(py, "await _table.connected()") };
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

  /* ---------- what the server's other addresses answer ---------- */
  const realFetch = window.fetch.bind(window);
  const json = (body, status = 200) => Promise.resolve(new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json" } }));
  window.fetch = (url, options = {}) => {
    const u = typeof url === "string" ? url : url instanceof URL ? url.href : url?.url || "";
    const path = u.startsWith(location.origin) ? u.slice(location.origin.length) : u;
    if (path.startsWith("/api/")) {
      const bare = path.split("?")[0], method = (options.method || "GET").toUpperCase();
      if (method !== "GET") return json({ ok: false, detail: "demo" }, 403);          // nothing is kept: a demo has no server to write to
      if (bare in API) return json(API[bare]);
      if (bare === "/api/music-tracks") return json({});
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
  function banner() {
    const bar = Object.assign(document.createElement("div"), { id: "demo-banner" });
    const p = Object.assign(document.createElement("span"), { textContent: T.banner });
    const a = Object.assign(document.createElement("a"), { href: INSTALL, target: "_blank", rel: "noopener", textContent: T.install });
    bar.append(p, a);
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
    banner();
    if (!table) overlay(true);
  });
  window.demoTable = { ready };
})();
