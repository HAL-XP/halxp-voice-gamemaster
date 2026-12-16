"""DND-d3p, phase 0 of docs/etude_code_vs_mj.html: the maps out of the GM's system prompt, the turn's state out of the cached
conversation, and the GM journal for replays. Pure Python: no server, no model, no network.

  1. the system prompt holds an index of the places (a line each, the adventure's first), never a place's sheet;
  2. the sheet of the place where the party is (zones, scenery, every exit with its squares and where it leads, by id and by name,
     the interiors, the linked places with their zones) comes with the next table message, once per conversation, and again after a
     restart of the engine; a place the GM names that the adventure never listed is loaded and its sheet sent the same way;
  3. each message's state (board note with a « sorties : » line, the dice) is apart from what stays in the conversation;
  4. the API engine: two cache marks (instructions, newest message), the state as a one-turn system message kept in place;
  5. the journal: every field, no secret, a size bound; tools/replay_turn.py rebuilds a call from it.
"""
import asyncio
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DND_TTS", "off")
from server import app as A, engines  # noqa: E402
from server.brain import Brain  # noqa: E402
from server.tactical import Board  # noqa: E402

results = []


def check(name, ok, detail=""):
    results.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""))


# ---------------------------------------------------------------- 1. the index in the system prompt
b = Board(ROOT / "data", ROOT / "web" / "art")
adv = (ROOT / "data" / "adventures" / "couronne-1-les-bannieres-de-hautemure.md").read_text(encoding="utf-8")
sec = b.prompt_section(adv)
maps = b._all_maps()
check("the index names every place with a map, a line each", all(f"- `{p}` (" in sec for p in maps) and sec.count("\n- `") == len(maps), f"{sec.count(chr(10) + '- `')}/{len(maps)}")
check("no place's sheet in the system prompt: no grid size, no squares, no ways out, no things",
      "Lieu `" not in sec and "colonnes sur" not in sec and "passage vers" not in sec and "objet « " not in sec and "Zones :" not in sec)
first = sec.split("## Les autres lieux")[0]
check("the adventure's places (and their interiors) come first", "## Les lieux de cette partie" in sec and "`grande_salle_de_hautemure`" in first
      and "`caves_de_hautemure`" in first and "`village`" not in first)
check("an index line says the kind, a few words and the interiors",
      "- `haut_corn` (dehors) : La place de Haut-Corn" in sec and "intérieurs : `chapelle_de_haut_corn`" in sec
      and "- `maison_villageoise` (intérieur commun" in sec and "- `auberge_du_corn` (intérieur)" in sec)
check("the index is small next to the old catalogue", len(sec) < 45_000, str(len(sec)))

# ---------------------------------------------------------------- 2. the sheets with the messages
t = A.Table()
t.world.open("couronne-1-les-bannieres-de-hautemure")
system = t.system_prompt("couronne-1-les-bannieres-de-hautemure")
check("the table's system prompt has the index and no sheet", "## Les lieux de cette partie" in system and "colonnes sur" not in system and "Lieu `grande_salle_de_hautemure` (" not in system and "objet « " not in system)
engines.Script.lines, engines.Script.heard = [], []
t.brain = Brain(system, model="x", engine="script")
asyncio.run(t.brain.start())
t.board.reset([{"nom": "Golgoth"}])
t.board.apply({"lieu": "haut_corn"})
msg, state = t.turn_message("je regarde", "Golgoth")
check("the first message on a place carries its whole sheet", "(fiche du lieu `haut_corn`, pour toi seul :" in msg and "Lieu `haut_corn` (" in msg and "Zones :" in msg)
check("every exit is listed with its squares and where it leads, by id and by name",
      "passage vers `auberge_du_corn` (L'auberge du Corn) : " in msg and "(entrer) depuis [" in msg, msg[msg.find("passage vers"):][:160])
check("the buildings' interiors are named in the sheet", "(intérieur : `chapelle_de_haut_corn`, par sa porte)" in msg)
check("the linked places come with a line and their zones", "Lieux reliés" in msg and "- `auberge_du_corn` (intérieur) : L'auberge du Corn" in msg and "salle commune" in msg.split("Lieux reliés")[1])
check("the state is apart: the board note with its exits line, and the dice", "(carte : " in state and "sorties : " in state and "→ L'auberge du Corn (`auberge_du_corn`)" in state
      and "(dés du MJ" in state and "(carte : " not in msg and "(dés du MJ" not in msg, state[-300:])
msg2, _ = t.turn_message("encore", "Golgoth")
check("the sheet is sent once per conversation", "fiche du lieu" not in msg2)
check("the exits line says where each door is", "porte de l'auberge du Corn [17,9] → L'auberge du Corn (`auberge_du_corn`)" in t.board.exits_line(), t.board.exits_line()[:200])
t.board.apply({"lieu": "auberge_du_corn"})
msg3, state3 = t.turn_message("j'entre", "Golgoth")
check("going through a door: the next message has the new place's sheet", "(fiche du lieu `auberge_du_corn`" in msg3 and "passage vers `haut_corn` (La place de Haut-Corn)" in msg3
      and "→ La place de Haut-Corn (`haut_corn`)" in state3)
check("a place the adventure never names is loaded and its sheet sent next message", "## Les autres lieux" in system and "`phare_haut`" in system.split("## Les autres lieux")[1])
t.board.apply({"lieu": "phare_haut"})
msg4, _ = t.turn_message("on va ailleurs", "Golgoth")
check("… the top of Brumesel's lighthouse, not in this chapter's places, arrives whole", t.board.place == "phare_haut" and "(fiche du lieu `phare_haut`" in msg4 and "Lieu `phare_haut` (" in msg4)
t.board.apply({"lieu": "village"})
t.turn_message("dehors", "Golgoth")
t.board.apply({"lieu": "maison_villageoise"})
msg5, state5 = t.turn_message("dans la maison", "Golgoth")
check("a common interior's way out names the place the party came from, by id and by name",
      "passage vers `village` (Le quai de Brumesel, le lieu d’où le groupe est entré)" in msg5 and "→ Le quai de Brumesel (`village`)" in state5, state5[-200:])
asyncio.run(t.brain.stop())
msg6, _ = t.turn_message("après un redémarrage", "Golgoth")
check("an engine that starts again gets the sheet of the place again", "(fiche du lieu `maison_villageoise`" in msg6)
check("a place that is not a map: no sheet, nothing breaks", t.board.place_sheet("nulle_part") == "")
t2 = A.Table()
t2.brain = type("Conversation", (), {"alive": True, "told": set()})()
t2.first_place = "auberge_du_corn"
check("a campaign taken up again: the opening message carries the sheet of the place it stopped at",
      "(fiche du lieu `auberge_du_corn`, pour toi seul, où le groupe en était resté" in t2.map_sheets())

# ---------------------------------------------------------------- 3. the API engine: cache marks and the turn's state
api = engines.AnthropicApi("sonnet")
api.system = "consignes"
api._ask("[Golgoth] un", "(carte : A)")
api.messages.append({"role": "assistant", "content": [{"type": "text", "text": "[MJ] Bien."}]})
api._ask("[Golgoth] deux", "(carte : B)")
req = api._request()
marks = json.dumps(req).count('"cache_control"')
check("two cache marks: the instructions and the newest table message (the API takes four at most)", marks == 2 and req["system"][0]["cache_control"]["ttl"] == "1h"
      and req["messages"][3]["content"][-1].get("cache_control") and "cache_control" not in json.dumps(req["messages"][:3]), str(marks))
check("the turn's state is a one-turn system message after the message, kept in place, cleared afterwards",
      [m["role"] for m in req["messages"]] == ["user", "system", "assistant", "user", "system"] and req["messages"][1] == {"role": "system", "clear_at": "next_user_message", "content": "(carte : A)"}
      and req["messages"][4]["content"] == "(carte : B)")
check("the conversation kept is never marked (marks are put on a copy)", "cache_control" not in json.dumps(api.messages))
api.turn_scoped = False
api2 = engines.AnthropicApi("sonnet")
api2.turn_scoped = False
api2._ask("[Golgoth] un", "(carte : A)")
check("without one-turn messages the state rides at the end of the message", api2.messages == [{"role": "user", "content": [{"type": "text", "text": "[Golgoth] un"}, {"type": "text", "text": "(carte : A)"}]}])

# ---------------------------------------------------------------- 3b. compaction during the game (no network: a stand-in client)
class _NS:
    def __init__(self, **k):
        self.__dict__.update(k)

    def model_dump(self):
        return {k: v for k, v in self.__dict__.items() if not isinstance(v, list)}


class _Client:
    def __init__(self):
        self.asked = []
        self.beta = _NS(messages=_NS(create=self.create))

    async def create(self, **req):
        self.asked.append(req)
        return _NS(stop_reason="compaction", content=[_NS(type="compaction", content="Résumé : Ysolde a donné la clé d'argent à tête de hibou.", signature="sig")],
                   usage=_NS(input_tokens=0, output_tokens=0, iterations=[_NS(type="compaction", input_tokens=900, output_tokens=300)]))


async def compaction():
    api = engines.AnthropicApi("sonnet")
    api.system, api.client, api.COMPACT_AT = "consignes", _Client(), 1000
    events = []
    api.on_event = events.append
    for i in range(6):
        api._ask(f"[Golgoth] tour {i}", f"(carte : {i})")
        api.messages.append({"role": "assistant", "content": [{"type": "text", "text": f"[MJ] réponse {i}"}]})
        api._maybe_compact(_NS(input_tokens=10, cache_read_input_tokens=5000 + 400 * i, cache_creation_input_tokens=400, output_tokens=50))
    started = api.compacting is not None and api.compacting[1] == 12
    req = api.client.asked
    await asyncio.sleep(0)
    await asyncio.wait([api.compacting[0]])
    api._ask("[Golgoth] pendant le résumé", "(carte : 9)")          # a turn played while the summary was written stays after it
    api.messages.append({"role": "assistant", "content": [{"type": "text", "text": "[MJ] suite"}]})
    api._swap()
    return api, events, started, req


api, events, started, asked = asyncio.run(compaction())
# the 4th turn passes 1 000 tokens of conversation (counted from the first call): the 12 messages so far are summarized
check("past the threshold the engine asks the API for a summary in the background (instructions kept, the GM's summary prompt)", started and asked
      and asked[0]["extra_body"]["compaction"]["type"] == "summarize" and "PNJ" in asked[0]["extra_body"]["compaction"]["instructions"]
      and asked[0]["system"][0]["text"] == "consignes" and engines.AnthropicApi.COMPACT in asked[0]["betas"], str(asked[:1])[:300])
check("the summary takes the place of exactly the turns it covers; the turns played meanwhile stay after it",
      len(api.messages) == 10 and api.messages[0]["role"] == "assistant" and api.messages[0]["content"][0].type == "compaction"
      and api.messages[1]["content"] == "[Golgoth] tour 4" and api.messages[-3]["content"] == "[Golgoth] pendant le résumé" and api.compacted, str([m["role"] for m in api.messages]))
check("every later call says the conversation was compacted, and the cache marks stay two", api.compacted and json.dumps(api._request(), default=str).count('"cache_control"') == 2)
check("the compaction is told to the journal: tokens before, turns covered, the summary, its cost", events and events[-1]["ok"] and events[-1]["turns_summarized"] == 4
      and events[-1]["tokens_before"] >= 1000 and "Ysolde" in events[-1]["summary"] and events[-1]["cost_usd"] > 0, str(events)[:300])
with tempfile.TemporaryDirectory() as tmp:
    row = json.loads(A.gm_journal(Path(tmp) / "s.jsonl", {**events[-1], "session": 1}).read_text(encoding="utf-8"))
    check("… written as a gm_compaction line", row["type"] == "gm_compaction" and row["turns_summarized"] == 4)

# ---------------------------------------------------------------- 4. the journal
with tempfile.TemporaryDirectory() as tmp:
    log = Path(tmp) / "20261215-210000.jsonl"
    engines.Script.lines = ["[MJ] La porte s'ouvre.\n[CARTE] {\"lieu\": \"taverne\"}", "[MJ] Bien."]
    calls = []
    br = Brain("consignes du MJ\nclé : sk-ant-api03-ABCDEFGHIJKLMNOPQRST", model="sonnet", engine="script")
    br.on_call = lambda e: (calls.append(e), A.gm_journal(log, e))
    asyncio.run(br.start())

    async def two():
        [e async for e in br.turn("[Golgoth] j'ouvre", "(carte : X)\n(dés du MJ : d20 : 4)")]
        [e async for e in br.turn("[Golgoth] et après", "(carte : Y)")]
    asyncio.run(two())
    path = log.with_suffix(".mj.jsonl")
    rows = [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines()]
    r = rows[0]
    need = {"type", "ts", "session", "n", "engine", "model", "message", "state", "raw", "ttft_ms", "ms", "system_sha", "system_chars", "tokens", "cost_usd", "usage", "error"}
    check("each GM call is in the journal with every field", len(rows) == 2 and need <= set(r) and r["type"] == "gm_call" and r["n"] == 1 and rows[1]["n"] == 2, str(sorted(set(r))))
    check("what was sent and what came back, word for word", r["message"] == "[Golgoth] j'ouvre" and r["state"].startswith("(carte : X)")
          and r["raw"] == "[MJ] La porte s'ouvre.\n[CARTE] {\"lieu\": \"taverne\"}", r["raw"])
    check("tokens counted in, cached, written and out", set(r["tokens"]) == {"input", "cache_read", "cache_write", "output"})
    check("the wait for the first word is measured", isinstance(r["ttft_ms"], int) and r["ms"] >= r["ttft_ms"] >= 0)
    prompt = Path(tmp) / "prompts" / f"{r['system_sha']}.md"
    check("the system prompt is kept once, by its hash", prompt.exists() and rows[1]["system_sha"] == r["system_sha"] and len(list((Path(tmp) / "prompts").iterdir())) == 1)
    text = path.read_text(encoding="utf-8") + prompt.read_text(encoding="utf-8")
    key = engines._secret("DND_ANTHROPIC_API_KEY")
    check("nothing secret in the journal", "sk-ant-api03-ABCDEFGHIJKLMNOPQRST" not in text and (not key or key not in text) and "[secret]" in prompt.read_text(encoding="utf-8"))
    out = subprocess.run([sys.executable, str(ROOT / "tools" / "replay_turn.py"), str(path), "--turn", "2"], capture_output=True, text=True, encoding="utf-8", timeout=60)
    check("tools/replay_turn.py rebuilds the second call: the instructions, the first turn, the message and its state", out.returncode == 0 and "[Golgoth] j'ouvre" in out.stdout
          and "[Golgoth] et après" in out.stdout and "(carte : Y)" in out.stdout and r["system_sha"] in out.stdout, (out.stdout + out.stderr)[-400:])
    engines.Script.lines = ["[MJ] Rejoué."]
    out = subprocess.run([sys.executable, str(ROOT / "tools" / "replay_turn.py"), str(path), "--turn", "2", "--run", "--engine", "script"], capture_output=True, text=True, encoding="utf-8", timeout=60)
    check("… and sends it to the engine chosen with --run", out.returncode == 0 and "Rien ne se passe." in out.stdout, (out.stdout + out.stderr)[-300:])
    keep = A.GM_JOURNAL_MAX
    A.GM_JOURNAL_MAX = 10
    A.gm_journal(log, {**calls[0], "message": "x" * 5000})
    A.GM_JOURNAL_MAX = keep
    last = json.loads(path.read_text(encoding="utf-8").splitlines()[-1])
    check("past its size bound the journal keeps the numbers, not the texts", last.get("tronque") and "message" not in last and "raw" not in last and "tokens" in last)

print(f"RESULT {'PASS' if all(results) else 'FAIL'} {sum(results)}/{len(results)}")
sys.exit(0 if all(results) else 1)
