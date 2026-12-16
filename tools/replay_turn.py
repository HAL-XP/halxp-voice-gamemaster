"""Rebuild one GM call from the GM journal (DND-d3p) and show it, or send it again: the first stone of the replay bench.

The journal of a session is <journal folder>/<session>.mj.jsonl (one line per GM call, see Table.journal_call in server/app.py);
the system prompts are kept once each, by hash, in <journal folder>/prompts/<hash>.md.

  python tools/replay_turn.py <session>.mj.jsonl                 # the last call: what was sent, dry (nothing is sent)
  python tools/replay_turn.py <file> --turn 12                    # the 12th call of the file
  python tools/replay_turn.py <file> --turn 12 --full             # print the whole system prompt and history too
  python tools/replay_turn.py <file> --turn 12 --run [--engine anthropic-api|claude-cli|script] [--model sonnet]

--run sends the call again. On anthropic-api it is the same call: the instructions, every earlier turn of that conversation as
it was (the players' messages, each turn's state as a one-turn message, the GM's replies), then the message and its state. That
costs money (the instructions are written to the cache once). The subscription engine (claude-cli) cannot be handed a past
conversation: the earlier turns are folded into the message as a transcript, an approximation (said so in the output).
The key, when needed, is read from .credentials by the engine itself; it is never printed.
"""
import argparse
import asyncio
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from server import engines  # noqa: E402


def load(path: Path) -> list[dict]:
    if not path.name.endswith(".mj.jsonl"):          # the session's own log given: its GM journal is beside it
        path = path.with_suffix(".mj.jsonl")
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]


def rebuild(rows: list[dict], turn: int, folder: Path, compactions: list[dict] | None = None) -> dict:
    """The call number `turn` (1-based, in the file's order): its system prompt, the earlier turns of its conversation, its message."""
    if not rows:
        raise SystemExit("aucun appel du MJ dans ce journal")
    row = rows[turn - 1] if turn else rows[-1]
    if row.get("tronque") or "message" not in row:
        raise SystemExit("cet appel a été écrit après la taille limite du journal : son texte n'a pas été gardé")
    prompt = folder / "prompts" / f"{row['system_sha']}.md"
    system = prompt.read_text(encoding="utf-8") if prompt.exists() else ""
    history = [r for r in rows if r.get("session") == row.get("session") and r.get("n", 0) < row.get("n", 0) and r.get("system_sha") == row.get("system_sha")]
    # the conversation was compacted before this call (anthropic-api): the summary stands for the turns it covered (an approximation:
    # the API's own block and its signature are not kept, the summary goes back as plain text)
    done = [c for c in compactions or [] if c.get("ok") and c.get("session") == row.get("session") and c.get("ts", 0) < row.get("ts", 0) and c.get("turns_summarized")]
    summary = ""
    if done:
        covered = sum(c["turns_summarized"] for c in done)          # a later summary counts only the turns after the one before
        history, summary = history[covered:], done[-1].get("summary") or ""
    gaps = [r["n"] for r in history if r.get("tronque") or "message" not in r]
    return {"row": row, "system": system, "prompt_file": prompt, "history": history, "gaps": gaps, "summary": summary}


def show(call: dict, full: bool) -> None:
    row = call["row"]
    print(f"appel {row.get('n')} de la conversation {row.get('session')} — moteur {row.get('engine')}, modèle {row.get('model')}")
    print(f"prompt système {row['system_sha']} ({row.get('system_chars')} caractères) : {call['prompt_file'] if call['system'] else 'introuvable'}")
    if full and call["system"]:
        print(call["system"])
    if call.get("summary"):
        print(f"--- résumé de la conversation (compaction) :\n{call['summary'] if full else call['summary'][:600]}")
    print(f"tours précédents : {len(call['history'])}" + (f" (textes manquants : {call['gaps']})" if call["gaps"] else ""))
    for r in call["history"] if full else call["history"][-3:]:
        print(f"--- tour {r.get('n')} : message\n{r.get('message', '')}\n--- tour {r.get('n')} : état du tour\n{r.get('state', '')}\n--- tour {r.get('n')} : réponse du MJ\n{r.get('raw', '')}")
    print(f"=== message envoyé\n{row['message']}\n=== état du tour\n{row.get('state', '')}")
    t = row.get("tokens") or {}
    print(f"=== réponse d'origine ({row.get('ms')} ms, premier mot {row.get('ttft_ms')} ms ; jetons entrée {t.get('input')}, lus en cache {t.get('cache_read')}, "
          f"écrits en cache {t.get('cache_write')}, sortie {t.get('output')} ; coût {row.get('cost_usd')} $)\n{row.get('raw', '')}")


async def run(call: dict, engine: str, model: str | None) -> None:
    row = call["row"]
    cls = engines.ENGINES[engine]
    backend = cls(model or row.get("model") or "sonnet")
    await backend.start(call["system"])
    message, state = row["message"], row.get("state") or ""
    if isinstance(backend, engines.AnthropicApi):          # the same conversation, turn by turn
        if call.get("summary"):
            backend.messages = [{"role": "user", "content": "(résumé de la partie jusqu'ici, écrit par toi :)\n" + call["summary"]},
                                {"role": "assistant", "content": [{"type": "text", "text": "[MJ] Bien, je reprends."}]}]
        for r in call["history"]:
            backend._ask(r.get("message", ""), r.get("state") or "")
            backend.messages.append({"role": "assistant", "content": [{"type": "text", "text": r.get("raw") or "…"}]})
    elif call["history"]:
        print("(rejeu approché : ce moteur ne reçoit pas une conversation passée, les tours précédents sont joints au message)")
        told = (f"(résumé :)\n{call['summary']}\n" if call.get("summary") else "") + "\n".join(f"[tour {r.get('n')}] table :\n{r.get('message', '')}\n[tour {r.get('n')}] toi :\n{r.get('raw', '')}" for r in call["history"])
        message = f"(rejeu : voici la conversation jusqu'ici, ne la répète pas)\n{told}\n(fin de la conversation passée)\n{message}"
    print(f"=== réponse rejouée ({engine})")
    async for what, data in backend.reply(message, state):
        if what == "text":
            print(data, end="", flush=True)
        elif what == "end":
            u = data.get("usage") or {}
            print(f"\n=== fin : jetons entrée {u.get('input_tokens')}, lus en cache {u.get('cache_read_input_tokens')}, écrits en cache {u.get('cache_creation_input_tokens')}, "
                  f"sortie {u.get('output_tokens')} ; coût {data.get('cost_usd')} $" + (f" ; erreur : {data['error']}" if data.get("error") else ""))
        else:
            print("\n=== la session du moteur s'est arrêtée")
    await backend.stop()


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("journal", type=Path)
    ap.add_argument("--turn", type=int, default=0, help="numéro de l'appel dans le fichier (1 = le premier ; par défaut le dernier)")
    ap.add_argument("--full", action="store_true")
    ap.add_argument("--run", action="store_true", help="envoyer l'appel au moteur choisi")
    ap.add_argument("--engine", default="anthropic-api", choices=sorted(engines.ENGINES))
    ap.add_argument("--model", default=None)
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    rows = load(a.journal)
    call = rebuild([r for r in rows if r.get("type") == "gm_call"], a.turn, a.journal.parent, [r for r in rows if r.get("type") == "gm_compaction"])
    show(call, a.full)
    if a.run:
        asyncio.run(run(call, a.engine, a.model))


if __name__ == "__main__":
    main()
