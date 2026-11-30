"""The GM reads from an engine (server/engines.py): the same reply gives the same events whatever the engine.

No server needed. The last part runs two real turns on the subscription engine (claude-cli); pass --no-model to skip it.
"""
import asyncio
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from server import engines  # noqa: E402
from server.brain import Brain, ask  # noqa: E402

results = []


def check(name, ok, detail=""):
    results.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""))


REPLY = ('[AMBIANCE:taverne]\n[MJ] La porte grince. Une odeur de soupe vous accueille ! Personne ne lève la tête.\n'
         '[PNJ:Ysolde] Entrez donc. Il fait froid dehors.\n[DE] {"qui": "Noyé", "jet": "Attaque", "de": "d20", "resultat": 12, "bonus": 3, "total": 15}\n'
         '[ETAT] {"scene": "La taverne"}\n[MJ] Que faites-vous ?')


async def main():
    os.environ.pop("DND_ENGINE", None)
    check("the table's default is the subscription engine", engines.named(None).name == "claude-cli")
    try:
        engines.named("inconnu")
        check("an unknown engine is refused by name", False)
    except ValueError as e:
        check("an unknown engine is refused by name", "inconnu" in str(e) and "claude-cli" in str(e), str(e))
    os.environ["DND_ENGINE"] = "script"
    check("DND_ENGINE picks the engine over the table's setting", engines.named("claude-cli").name == "script")
    os.environ.pop("DND_ENGINE")

    engines.Script.lines, engines.Script.heard = [REPLY, "[MJ] Bien."], []
    b = Brain("consignes du MJ", model="x", engine="script")
    check("not alive before the first turn", not b.alive)
    events = [ev async for ev in b.turn("[TABLE] Brannoc : j'entre.")]
    kinds = [e["kind"] for e in events]
    check("a reply becomes cue, sentences one by one, voice, dice, state, end", kinds == ["ambience", "say", "say", "say", "say", "say", "dice", "state", "say", "end"], str(kinds))
    said = [(e["speaker"], e["text"]) for e in events if e["kind"] == "say"]
    check("each sentence keeps its speaker", said == [("MJ", "La porte grince."), ("MJ", "Une odeur de soupe vous accueille !"), ("MJ", "Personne ne lève la tête."),
                                                       ("Ysolde", "Entrez donc."), ("Ysolde", "Il fait froid dehors."), ("MJ", "Que faites-vous ?")], str(said))
    check("the dice and the state are read", events[6]["roll"]["total"] == 15 and events[7]["patch"] == {"scene": "La taverne"})
    check("the turn ends with its cost", events[-1] == {"kind": "end", "cost_usd": 0.0, "usage": {}})
    check("the engine got the instructions once and the table's message", b.backend.prompt == "consignes du MJ" and engines.Script.heard == ["[TABLE] Brannoc : j'entre."] and b.alive)
    second = [ev async for ev in b.turn("suite")]
    check("a second turn goes to the same session", [e["kind"] for e in second] == ["say", "end"] and engines.Script.heard[-1] == "suite")
    await b.stop()
    check("stopped", not b.alive and b.backend is None)
    engines.Script.lines = ["réponse"]
    check("a question outside the game goes through the engine too", await ask("s", "q", engine="script") == "réponse")

    if "--no-model" not in sys.argv:
        b = Brain("Tu es un maître du jeu. Réponds toujours par une seule ligne qui commence par [MJ] et tient en une phrase courte.", model="haiku")
        costs = []
        for msg in ("Brannoc : je regarde autour de moi.", "Brannoc : j'ouvre la porte."):
            ev = [e async for e in b.turn(msg)]
            costs.append(ev[-1].get("cost_usd"))
            check(f"subscription engine: a real turn is spoken and ends ({msg[10:]})", any(e["kind"] == "say" and e["text"] for e in ev) and ev[-1]["kind"] == "end"
                  and not any(e["kind"] == "error" for e in ev), str([e.get("text", e["kind"]) for e in ev])[:160])
        check("subscription engine: the session's cost is reported and grows", costs[0] is not None and costs[1] > costs[0] > 0, str(costs))
        await b.stop()
        check("subscription engine: stopped, its program has ended", not b.alive)
        answer = await ask("Réponds par le seul mot OUI.", "Es-tu là ?", model="haiku", timeout=90)
        check("subscription engine: a question outside the game is answered", "OUI" in answer.upper(), answer[:60])


asyncio.run(main())
print(f"RESULT {'PASS' if all(results) else 'FAIL'} {sum(results)}/{len(results)}")
