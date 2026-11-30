"""The table's sheets and campaigns are copied when a game starts and when it ends, and nothing of the table's own is ever touched.

First part: no server. Second part: the test server on 8444, started with DND_ENGINE=script (no model, no cost):
  DND_ENGINE=script bash tools/test_server.sh 8444
"""
import asyncio
import json
import os
import ssl
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from server import backup  # noqa: E402

results = []


def check(name, ok, detail=""):
    results.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""))


def tree(folder: Path) -> dict:
    return {str(p.relative_to(folder)).replace("\\", "/"): p.read_bytes() for p in sorted(folder.rglob("*")) if p.is_file()}


with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    chars, camps, home, second = tmp / "table" / "characters", tmp / "table" / "campaigns", tmp / "runtime" / "sauvegardes", tmp / "autre-disque"
    chars.mkdir(parents=True); (camps / "corbeille").mkdir(parents=True)
    (chars / "brannoc.json").write_text('{"nom": "Brannoc", "pv": 12}', encoding="utf-8")
    (camps / "brumes.json").write_text('{"nom": "Les Brumes", "seances": [1]}', encoding="utf-8")
    (camps / "corbeille" / "vieille.json").write_text("{}", encoding="utf-8")
    before = tree(tmp / "table")
    backup.ROOT, os.environ["DND_BACKUP_DIR"] = tmp, str(second)
    made = backup.snapshot(chars, "début")
    check("a copy in the table's backups and a second one where DND_BACKUP_DIR says", len(made) == 2 and made[0].parent == home and made[1].parent == second, str([str(m) for m in made]))
    check("each copy holds the sheets and the campaigns, byte for byte", all(tree(m) == {f"characters/{k}" if "/" not in k and k == "brannoc.json" else k: v for k, v in tree(m).items()} for m in made)
          and all(tree(m) == {"characters/brannoc.json": before["characters/brannoc.json"], "campaigns/brumes.json": before["campaigns/brumes.json"],
                              "campaigns/corbeille/vieille.json": before["campaigns/corbeille/vieille.json"]} for m in made))
    check("the table's own files are untouched", tree(tmp / "table") == before)
    for i in range(backup.KEEP + 5):          # many games later
        (home / f"2020010{i % 9 + 1}-0000{i:02d}-vieux").mkdir(parents=True, exist_ok=True)
    (home / "notes-a-moi").mkdir()
    time.sleep(1.1)
    backup.snapshot(chars, "fin")
    left = sorted(p.name for p in home.iterdir())
    check("only the oldest copies are pruned, never a folder it did not name", len([n for n in left if n[:8].isdigit()]) == backup.KEEP and "notes-a-moi" in left
          and any(n.endswith("-fin") for n in left) and any(n.endswith("-dbut") or n.endswith("-début") for n in left), str(left[-3:]))
    empty = tmp / "vide" / "characters"
    empty.mkdir(parents=True)
    check("a table with nothing to lose makes no copy", backup.snapshot(empty, "debut") == [])
    os.environ["DND_BACKUP_DIR"] = str(tmp / "table" / "characters" / "brannoc.json" / "impossible")
    check("an unusable second folder never stops the game", len(backup.snapshot(chars, "debut")) == 1)
    del os.environ["DND_BACKUP_DIR"]
    backup.ROOT = ROOT

if "--no-server" not in sys.argv:
    import websockets

    async def live():
        ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
        home = ROOT / "runtime" / "sauvegardes"
        sheets = tree(ROOT / "runtime" / "test" / "characters")
        seen = set(p.name for p in home.iterdir()) if home.exists() else set()
        async with websockets.connect(f"wss://localhost:{os.environ.get('DND_TEST_PORT', '8444')}/ws", ssl=ctx, max_size=None) as ws:
            await ws.recv()
            await ws.send(json.dumps({"type": "reset"})); await asyncio.sleep(1.5)
            await ws.send(json.dumps({"type": "start", "adventure": "phare-de-brumesel"})); await asyncio.sleep(6)
            new = sorted(set(p.name for p in home.iterdir()) - seen)
            check("server: a copy is taken when the game starts", len(new) == 1 and new[0].endswith("-debut"), str(new))
            check("server: it holds the table's sheets as they are", bool(new) and {k.split("/", 1)[1]: v for k, v in tree(home / new[0]).items() if k.startswith("characters/")} == sheets)
            await asyncio.sleep(1.2)
            await ws.send(json.dumps({"type": "reset"})); await asyncio.sleep(4)
            new = sorted(set(p.name for p in home.iterdir()) - seen)
            check("server: and another when it ends", len(new) == 2 and new[1].endswith("-fin"), str(new))
        check("server: the table's sheets are untouched", tree(ROOT / "runtime" / "test" / "characters") == sheets)

    asyncio.run(live())

print(f"RESULT {'PASS' if all(results) else 'FAIL'} {sum(results)}/{len(results)}")
