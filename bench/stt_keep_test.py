"""The last voice recordings and what was understood of them, kept a while when the table asks for it (Alex, 14 Dec 2026: « souvent
quand Mathis parle, ça transcrit n'importe quoi », then « Oui, 24 h puis effacé » for the 20 last ones). No server, no network.
Prints PASS/FAIL lines, ends with RESULT PASS or RESULT FAIL; exit code 0 or 1.
"""
import json
import os
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import server.app as app  # noqa: E402

results = {}


def check(name, ok, detail=""):
    results[name] = bool(ok)
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""), flush=True)


with tempfile.TemporaryDirectory() as tmp:
    app.RUNTIME = Path(tmp)
    app.table.folder = None
    folder = Path(tmp) / "stt_echos"
    app.STT_KEEP_HOURS = 0
    app.stt_keep(b"x" * 3000, "Mathis", "bonjour", ["Golgoth"])
    check("off by default: nothing kept", not folder.exists())
    app.STT_KEEP_HOURS = 24
    app.stt_keep(b"x" * 3000, "numegonov", "Es-tu sûr que Poulain…", ["Golgoth", "numegonov"])
    clips = sorted(folder.glob("*.webm"))
    meta = json.loads(clips[0].with_suffix(".json").read_text(encoding="utf-8")) if clips else {}
    check("on: the recording and what was understood, with who spoke and the words listened for", len(clips) == 1 and meta.get("qui") == "numegonov"
          and meta.get("texte", "").startswith("Es-tu") and meta.get("mots") == ["Golgoth", "numegonov"], str(meta))
    old = clips[0]
    past = time.time() - 25 * 3600
    os.utime(old, (past, past))
    for i in range(22):
        app.stt_keep(b"y" * 3000, "Golgoth", f"phrase {i}", None)
        time.sleep(0.002)
    left = sorted(folder.glob("*.webm"))
    check("one older than the hours set is deleted, with its text", not old.exists() and not old.with_suffix(".json").exists())
    check("never more than the last twenty", len(left) == 20 and len(list(folder.glob("*.json"))) == 20, str(len(left)))

bad = [k for k, v in results.items() if not v]
print(f"RESULT {'PASS' if not bad else 'FAIL'} {len(results) - len(bad)}/{len(results)}")
sys.exit(1 if bad else 0)
