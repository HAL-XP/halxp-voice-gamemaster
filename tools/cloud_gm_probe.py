"""One real turn of the GM on the rented server (docs/plan_cloud.html), without touching the family's table: run ON the server,
it starts a second table on 127.0.0.1:8450 with its own sheets folder (a test character) and no accounts, opens the trial
adventure, says one line, waits for the GM's answer and its voice, then stops that table. Costs a few cents (API, voice).
Usage (on the server, as dnd, in /opt/dnd): .venv/bin/python tools/cloud_gm_probe.py"""
import asyncio
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import websockets

ROOT = Path(__file__).resolve().parent.parent
PORT = 8450
HOME = ROOT / "runtime" / "probe"


async def turn():
    async with websockets.connect(f"ws://127.0.0.1:{PORT}/ws", max_size=None) as ws:
        await ws.send(json.dumps({"type": "hello", "sound": True, "seat": ["test-lysa"], "id": "probe"}))
        await ws.send(json.dumps({"type": "start", "adventure": "phare-de-brumesel"}))
        said, audio, t0, asked = [], 0, time.time(), False
        while time.time() - t0 < 240:
            try:
                m = json.loads(await asyncio.wait_for(ws.recv(), 30))
            except asyncio.TimeoutError:
                continue
            if m.get("type") == "say":
                said.append(m.get("text", ""))
            elif m.get("type") == "audio":
                audio += 1
            elif m.get("type") == "error":
                print("ERROR", m.get("text"))
            elif m.get("type") == "thinking" and not m.get("on"):
                if not asked:
                    asked = True
                    print(f"opening in {time.time() - t0:.0f} s: {' '.join(said)[:300]}")
                    said = []
                    await ws.send(json.dumps({"type": "say", "text": "Lysa regarde autour d'elle et demande au passeur où est le phare."}))
                else:
                    print(f"answer: {' '.join(said)[:300]}")
                    break
        print(f"voice lines: {audio}")
        return bool(said) and audio > 0


def main():
    shutil.rmtree(HOME, ignore_errors=True)
    (HOME / "characters").mkdir(parents=True)
    shutil.copy(ROOT / "bench" / "characters" / "test-lysa.json", HOME / "characters" / "test-lysa.json")
    env = {**os.environ, "DND_PORT": str(PORT), "DND_PROXY": "1", "DND_ACCOUNTS": "off", "DND_TABLES": "", "DND_CHARS": str(HOME / "characters"),
           "DND_TABLES_DIR": str(HOME / "tables"), "DND_LIGHTS": "off", "DND_EDIT": "free", "DND_BACKUP_DIR": str(HOME / "sauvegardes")}
    proc = subprocess.Popen([sys.executable, "-m", "server.app"], cwd=ROOT, env=env, stdout=open(HOME / "server.log", "w"), stderr=subprocess.STDOUT)
    try:
        for _ in range(60):
            try:
                urllib.request.urlopen(f"http://127.0.0.1:{PORT}/api/health", timeout=2)
                break
            except Exception:
                time.sleep(1)
        ok = asyncio.run(turn())
        print("RESULT", "PASS" if ok else "FAIL")
    finally:
        proc.terminate()
        proc.wait(10)


if __name__ == "__main__":
    main()
