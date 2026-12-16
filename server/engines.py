"""Where the GM's words come from: one engine per way of reaching a language model.

The GM (server/brain.py) knows nothing of the model behind it. It hands an engine the GM's instructions once, then one
table message per turn, and reads back the text as it is written, then the cost of the turn. To add a model or a vendor,
write a class with the five members of `ClaudeCli` below and name it in ENGINES.

  claude-cli   the headless Claude Code program, on the subscription of whoever is logged in on this PC: the family table.
               A subscription cannot back a product handed to other people; a public version needs a pay-per-use engine.
  anthropic-api  pay-per-use calls to the Messages API (key DND_ANTHROPIC_API_KEY in .credentials).
  script       no model at all: replays lines given in advance. For tests of everything that sits after the model.

reply(message, state): `message` is what stays in the conversation (the players' words, the sheets handed over, the decisions
of the table); `state` is what is true for this turn only (positions, the enemies' hit points, the GM's dice), superseded by
the next one. An engine that can show a text for one turn only (anthropic-api) never keeps `state` in the conversation it
caches; the others put it at the end of the message (DND-d3p).
"""
import asyncio
import json
import os
from pathlib import Path
from typing import AsyncIterator

ROOT = Path(__file__).resolve().parent.parent
BRAIN_CWD = ROOT / "runtime" / "brain_cwd"  # neutral directory: no project CLAUDE.md, no hooks


class ClaudeCli:
    """One persistent headless Claude Code session, streamed. It keeps the conversation itself, and caches the instructions."""
    name = "claude-cli"
    provider = "anthropic"

    def __init__(self, model: str, extra: list[str] | None = None, env: dict[str, str] | None = None):
        self.model, self.extra, self.env = model, list(extra or []), dict(env or {})
        self.proc: asyncio.subprocess.Process | None = None

    @staticmethod
    def _env() -> dict[str, str]:
        # Drop API keys so the session bills the subscription, never an API account.
        return {k: v for k, v in os.environ.items() if not k.startswith(("ANTHROPIC_", "CLAUDE"))}

    async def start(self, system_prompt: str) -> None:
        BRAIN_CWD.mkdir(parents=True, exist_ok=True)
        prompt_file = BRAIN_CWD / "system_prompt.md"
        prompt_file.write_text(system_prompt, encoding="utf-8")
        exe = "claude.cmd" if os.name == "nt" else "claude"
        self.proc = await asyncio.create_subprocess_exec(
            exe, "-p", "--model", self.model,
            "--input-format", "stream-json", "--output-format", "stream-json",
            "--include-partial-messages", "--verbose",
            "--system-prompt-file", str(prompt_file),
            "--tools", "", "--strict-mcp-config", "--setting-sources", "",
            "--no-session-persistence", *self.extra,
            cwd=BRAIN_CWD, env={**self._env(), **self.env},
            stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.DEVNULL, limit=2**24,
        )

    @property
    def alive(self) -> bool:
        return self.proc is not None and self.proc.returncode is None

    async def stop(self) -> None:
        if self.alive:
            try:
                self.proc.stdin.close()
                await asyncio.wait_for(self.proc.wait(), 5)
            except Exception:
                self.proc.kill()
        self.proc = None

    async def reply(self, message: str, state: str = "") -> AsyncIterator[tuple[str, object]]:
        """One table message in; ("text", piece) as it is written, then ("end", {cost_usd, usage, error}). ("dead", None) if the session is gone.
        Claude Code keeps the conversation and caches it itself (the instructions, then the turns so far): the turn's state rides at the end of the message."""
        payload = {"type": "user", "message": {"role": "user", "content": message + ("\n" + state if state else "")}}
        self.proc.stdin.write((json.dumps(payload, ensure_ascii=False) + "\n").encode("utf-8"))
        await self.proc.stdin.drain()
        while True:
            raw = await self.proc.stdout.readline()
            if not raw:
                yield "dead", None
                return
            try:
                ev = json.loads(raw)
            except ValueError:
                continue
            if ev.get("type") == "stream_event":
                delta = ev["event"].get("delta", {})
                if delta.get("type") == "text_delta":
                    yield "text", delta["text"]
            elif ev.get("type") == "result":
                # cost is what the session so far would cost at API prices; on the subscription nothing is billed
                yield "end", {"cost_usd": ev.get("total_cost_usd"), "usage": ev.get("usage"),
                              "error": str(ev.get("result"))[:300] if ev.get("is_error") else None}
                return

    @classmethod
    async def ask(cls, system_prompt: str, message: str, model: str, timeout: float) -> str:
        """One question, one answer, outside the game session."""
        BRAIN_CWD.mkdir(parents=True, exist_ok=True)
        prompt_file = BRAIN_CWD / "ask_prompt.md"
        prompt_file.write_text(system_prompt, encoding="utf-8")
        exe = "claude.cmd" if os.name == "nt" else "claude"
        proc = await asyncio.create_subprocess_exec(
            exe, "-p", "--model", model, "--output-format", "json", "--system-prompt-file", str(prompt_file),
            "--tools", "", "--strict-mcp-config", "--setting-sources", "", "--no-session-persistence",
            cwd=BRAIN_CWD, env=cls._env(), stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.DEVNULL)
        try:
            out, _ = await asyncio.wait_for(proc.communicate(message.encode("utf-8")), timeout)
        except asyncio.TimeoutError:
            proc.kill()
            return ""
        try:
            return str(json.loads(out).get("result") or "")
        except ValueError:
            return ""


class Script:
    """No model: each turn replays the next reply of `lines` (class attribute, set by a test), cut in small pieces as a model would send it."""
    name = "script"
    lines: list[str] = []
    heard: list[str] = []

    def __init__(self, model: str, extra: list[str] | None = None, env: dict[str, str] | None = None):
        self.model, self.on, self.prompt = model, False, ""

    async def start(self, system_prompt: str) -> None:
        self.on, self.prompt = True, system_prompt
        if os.environ.get("DND_SCRIPT"):          # a test server plays a written game: the replies of that file, in order, a line of "---" between two
            Script.lines = [part.strip() for part in Path(os.environ["DND_SCRIPT"]).read_text(encoding="utf-8").split("\n---\n") if part.strip()]

    @property
    def alive(self) -> bool:
        return self.on

    async def stop(self) -> None:
        self.on = False

    async def reply(self, message: str, state: str = "") -> AsyncIterator[tuple[str, object]]:
        Script.heard.append(message + ("\n" + state if state else ""))
        text = Script.lines.pop(0) if Script.lines else "[MJ] Rien ne se passe."
        for i in range(0, len(text), 7):
            yield "text", text[i:i + 7]
        yield "end", {"cost_usd": 0.0, "usage": {}, "error": None}

    @classmethod
    async def ask(cls, system_prompt: str, message: str, model: str, timeout: float) -> str:
        cls.heard.append(message)
        return cls.lines.pop(0) if cls.lines else ""


def _secret(name: str) -> str:
    """A value of this repo's .credentials (never committed, never printed)."""
    path = ROOT / ".credentials"
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.startswith(name + "="):
                return line.split("=", 1)[1].strip()
    return ""


class AnthropicApi:
    """Pay-per-use calls to the Messages API with the Anthropic SDK: what a public version must use.

    The API keeps nothing between calls: this engine holds the conversation and sends it whole each turn. Two cache marks, an hour
    each (DND-d3p): the GM's instructions, the same for the whole game, then the newest table message, so each call reads back
    everything said so far and pays full price only for the new message and the reply. The turn's state (positions, ledger, dice)
    goes after the last mark as a system message shown for that turn only (clear_at): it is never part of the cached conversation,
    and it is kept in place, cleared, so the conversation is only ever appended to (the cache and the model's thinking stay valid).
    """
    name = "anthropic-api"
    provider = "anthropic"
    MODELS = {"opus": "claude-opus-5-5", "sonnet": "claude-sonnet-5-5", "haiku": "claude-haiku-5-5"}
    # Dollars per million tokens (input, output, cache read), first-party API, as listed on 2026-11-03. Cache writes: 1.25 x input (5 min), 2 x input (1 h).
    PRICES = {"claude-opus-5-5": (4.0, 20.0, 0.20), "claude-sonnet-5-5": (2.0, 10.0, 0.10), "claude-haiku-5-5": (0.10, 0.50, 0.01)}
    FALLBACK = ("claude-opus-5-5", "claude-sonnet-5-5")          # models whose safety refusals the API can hand to another model

    def __init__(self, model: str, extra: list[str] | None = None, env: dict[str, str] | None = None):
        self.model = self.MODELS.get(model, model)
        extra = list(extra or [])
        self.effort = extra[extra.index("--effort") + 1] if "--effort" in extra[:-1] else None
        self.client, self.system, self.messages, self.cost = None, "", [], 0.0
        self.turn_scoped = True          # the API takes one-turn system messages; False after it refused them: the state goes in the message
        # compaction during the game (DND-d3p): past COMPACT_AT tokens of conversation, the API writes a summary in the background
        # (on-demand compaction) while the game goes on; at the next turn it takes the place of the turns it summarizes
        self.compacting = None           # (task, number of messages it summarizes, conversation tokens then)
        self.compacted = False           # the conversation starts with a compaction block: every call says so (beta)
        self.base_tokens = None          # the first call's input (instructions and opening): what the conversation is counted from
        self.on_event = None             # told of each compaction (the GM journal): set by the brain

    @staticmethod
    def ready() -> bool:
        """Its key is there: a model of this engine can be offered even on a server whose own engine is another (server/models.py)."""
        return bool(_secret("DND_ANTHROPIC_API_KEY"))

    @staticmethod
    def _client():
        import anthropic
        key = _secret("DND_ANTHROPIC_API_KEY")
        if not key:
            raise RuntimeError("moteur anthropic-api : la ligne DND_ANTHROPIC_API_KEY= du fichier .credentials est vide")
        return anthropic.AsyncAnthropic(api_key=key)

    async def start(self, system_prompt: str) -> None:
        self.client, self.system, self.messages, self.cost = self._client(), system_prompt, [], 0.0

    @property
    def alive(self) -> bool:
        return self.client is not None

    async def stop(self) -> None:
        if self.compacting:
            self.compacting[0].cancel()
            self.compacting = None
        if self.client is not None:
            await self.client.close()
        self.client = None

    COMPACT = "compact-2026-09-04"
    COMPACT_AT = int(os.environ.get("DND_COMPACT_AT") or 60_000)          # tokens of conversation (the instructions not counted)
    SUMMARY = ("Tu résumes pour toi-même, maître du jeu, la partie jouée jusqu'ici, pour la continuer sans rien perdre. Écris en français, "
               "en texte simple, sans balises [MJ], [CARTE] ni JSON, sans appeler d'outil. Garde tout ce qui peut servir plus tard : "
               "1. ce qui s'est passé, dans l'ordre, scène par scène ; 2. chaque PNJ rencontré, par son nom exact, ce qu'il sait, ce qu'il veut, "
               "son attitude envers le groupe et la voix qu'on lui a donnée ; 3. les promesses, dettes, marchés et menaces faits ou reçus ; "
               "4. les indices trouvés et les secrets encore cachés aux joueurs ; 5. les objets, l'argent et les récompenses obtenus ou promis ; "
               "6. les fils ouverts et ce que les joueurs comptent faire ; 7. la scène en cours : le lieu exact (son nom de carte), le moment, "
               "qui est là, et le combat en cours s'il y en a un (ordre, tour, points de vie des ennemis). Les règles et la manière de jouer "
               "sont dans tes consignes : ne les résume pas.")

    def _usage_total(self, usage) -> int:
        """Every token the call read (cached or not) and wrote: the size of the conversation the next call sends."""
        return sum(getattr(usage, k, 0) or 0 for k in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens", "output_tokens"))

    def _maybe_compact(self, usage) -> None:
        """Past COMPACT_AT tokens of conversation, ask for a summary in the background (never more than one at a time)."""
        total = self._usage_total(usage)
        if self.base_tokens is None:
            self.base_tokens = total
        talk = total - self.base_tokens
        if self.compacting or talk < self.COMPACT_AT or not self.messages or self.messages[-1]["role"] != "assistant":
            return
        snapshot = list(self.messages)
        req = {**self._request(snapshot), "max_tokens": 8000}
        betas = [self.COMPACT, *([self.CLEAR_AT] if any(m["role"] == "system" for m in snapshot) else [])]
        task = asyncio.ensure_future(self.client.beta.messages.create(**req, betas=betas, extra_body={"compaction": {"type": "summarize", "instructions": self.SUMMARY}}))
        self.compacting = (task, len(snapshot), talk)
        self._snap = snapshot

    def _swap(self) -> None:
        """A summary that has arrived takes the place of exactly the messages it summarizes; the turns played since stay after it."""
        if not self.compacting or not self.compacting[0].done():
            return
        task, sent, before = self.compacting
        self.compacting = None
        try:
            got = task.result()
        except Exception as e:          # no summary: the game goes on with the whole conversation, another try later
            self._tell({"type": "gm_compaction", "ok": False, "error": str(e)[:200], "tokens_before": before})
            return
        cost = None
        its = getattr(got.usage, "iterations", None) or []
        price = self.PRICES.get(self.model)
        if price:
            cost = sum((getattr(i, "input_tokens", 0) or 0) * price[0] + (getattr(i, "cache_read_input_tokens", 0) or 0) * price[2]
                       + (getattr(i, "cache_creation_input_tokens", 0) or 0) * price[0] * 2 + (getattr(i, "output_tokens", 0) or 0) * price[1] for i in its) / 1e6
            self.cost += cost
        if got.stop_reason != "compaction":
            self._tell({"type": "gm_compaction", "ok": False, "error": f"stop_reason {got.stop_reason}", "tokens_before": before, "cost_usd": cost})
            return
        self._snap = self.messages[:sent]
        self.messages[:sent] = [{"role": "assistant", "content": got.content}]
        self.compacted = True
        summary = "".join(getattr(b, "content", "") or "" for b in got.content if getattr(b, "type", "") == "compaction")
        turns = sum(1 for m in got_from[:sent] if m["role"] == "user") if (got_from := getattr(self, "_snap", None)) else None
        self._tell({"type": "gm_compaction", "ok": True, "tokens_before": before, "messages_summarized": sent, "turns_summarized": turns, "summary": summary,
                    "summary_chars": len(summary), "cost_usd": cost, "usage": got.usage.model_dump() if hasattr(got.usage, "model_dump") else None})

    def _tell(self, event: dict) -> None:
        if self.on_event:
            try:
                self.on_event(event)
            except Exception:
                pass

    def _price(self, usage) -> float | None:
        price = self.PRICES.get(self.model)
        if not price or usage is None:
            return None
        base, out, read = price
        made = getattr(usage, "cache_creation", None)
        hour = getattr(made, "ephemeral_1h_input_tokens", None) if made is not None else None
        written = usage.cache_creation_input_tokens or 0
        hour = written if hour is None else hour
        return ((usage.input_tokens or 0) * base + hour * base * 2 + (written - hour) * base * 1.25
                + (usage.cache_read_input_tokens or 0) * read + (usage.output_tokens or 0) * out) / 1e6

    HOUR = {"type": "ephemeral", "ttl": "1h"}
    CLEAR_AT = "mid-conversation-system-clear-at-2026-08-21"

    def _request(self, messages: list | None = None) -> dict:
        """The call: the instructions (mark 1), the conversation with a mark on the newest table message (mark 2), then the turn's state.
        The marks are put on a copy: moving a mark is no change to the conversation, and never more than the API's four."""
        sent = list(self.messages if messages is None else messages)
        last = max((i for i, m in enumerate(sent) if m["role"] == "user"), default=None)
        if last is not None:
            m = sent[last]
            blocks = m["content"] if isinstance(m["content"], list) else [{"type": "text", "text": m["content"]}]
            sent[last] = {**m, "content": [*blocks[:-1], {**blocks[-1], "cache_control": self.HOUR}]}
        req = {"model": self.model, "max_tokens": 16000, "messages": sent,
               "system": [{"type": "text", "text": self.system, "cache_control": self.HOUR}]}
        if self.effort:
            req["output_config"] = {"effort": self.effort}
        return req

    def _stream(self, req: dict):
        betas = ([self.CLEAR_AT] if any(m["role"] == "system" for m in req["messages"]) else []) + ([self.COMPACT] if self.compacted else [])
        if self.model in self.FALLBACK:          # a safety refusal is retried by the API on another model, inside the same call
            return self.client.beta.messages.stream(**req, betas=["server-side-fallback-2026-07-01", *betas], fallbacks="default")
        if betas:
            return self.client.beta.messages.stream(**req, betas=betas)
        return self.client.messages.stream(**req)

    def _ask(self, message: str, state: str) -> int:
        """Append this turn to the conversation; returns how many entries it added (taken back if the call fails)."""
        if state and self.turn_scoped:
            self.messages += [{"role": "user", "content": message}, {"role": "system", "clear_at": "next_user_message", "content": state}]
            return 2
        self.messages.append({"role": "user", "content": [{"type": "text", "text": message}, *([{"type": "text", "text": state}] if state else [])]}
                             if state else {"role": "user", "content": message})
        return 1

    async def reply(self, message: str, state: str = "") -> AsyncIterator[tuple[str, object]]:
        import anthropic
        self._swap()
        added = self._ask(message, state)
        error, usage = None, None
        try:
            try:
                async with self._stream(self._request()) as stream:
                    async for text in stream.text_stream:
                        yield "text", text
                    final = await stream.get_final_message()
            except anthropic.BadRequestError as e:          # an account or model without one-turn system messages: the state goes in the message
                if added != 2 or "system" not in str(e.message).lower() and "clear_at" not in str(e.message):
                    raise
                del self.messages[-added:]
                self.turn_scoped = False
                added = self._ask(message, state)
                async with self._stream(self._request()) as stream:
                    async for text in stream.text_stream:
                        yield "text", text
                    final = await stream.get_final_message()
            usage = final.usage
            self.messages.append({"role": "assistant", "content": final.content})          # whole blocks, thinking included: the next call needs them unchanged
            self._maybe_compact(usage)
            if final.stop_reason == "refusal":
                error = "Le modèle a refusé de répondre à ce tour."
            elif final.stop_reason == "max_tokens":
                error = "La réponse du MJ a été coupée (trop longue)."
        except anthropic.AuthenticationError:
            error = "Clé Anthropic refusée : vérifiez DND_ANTHROPIC_API_KEY dans .credentials."
        except anthropic.RateLimitError:
            error = "Trop de demandes au modèle : réessayez dans un instant."
        except anthropic.APIStatusError as e:
            error = f"Erreur du service du modèle ({e.status_code}) : {str(e.message)[:200]}"
        except anthropic.APIConnectionError:
            error = "Pas de connexion au service du modèle."
        if usage is None and self.messages and self.messages[-1]["role"] in ("user", "system"):
            del self.messages[-added:]           # the turn did not happen: the conversation stays as it was
        turn = self._price(usage)
        if turn is not None:
            self.cost += turn
        yield "end", {"cost_usd": self.cost if usage is not None and turn is not None else None, "error": error,
                      "usage": usage.model_dump() if usage is not None else None}

    @classmethod
    async def ask(cls, system_prompt: str, message: str, model: str, timeout: float) -> str:
        import anthropic
        client = cls._client()
        try:
            got = await asyncio.wait_for(client.messages.create(model=cls.MODELS.get(model, model), max_tokens=16000, system=system_prompt,
                                                                messages=[{"role": "user", "content": message}]), timeout)
            return "" if got.stop_reason == "refusal" else "".join(b.text for b in got.content if b.type == "text")
        except (asyncio.TimeoutError, anthropic.APIError):
            return ""
        finally:
            await client.close()


ENGINES = {e.name: e for e in (ClaudeCli, Script, AnthropicApi)}
DEFAULT = "claude-cli"


def named(engine: str | None = None, exact: bool = False):
    """The engine class a table uses: DND_ENGINE, else the name given (data/config.json "engine", or the older "moteur"), else the subscription.
    exact: the name given wins over DND_ENGINE (a model of another provider than the server's engine, server/models.py)."""
    name = (engine if exact and engine else None) or os.environ.get("DND_ENGINE") or engine or DEFAULT
    if name not in ENGINES:
        raise ValueError(f"moteur inconnu : {name!r}. Moteurs connus : {', '.join(ENGINES)}")
    return ENGINES[name]
