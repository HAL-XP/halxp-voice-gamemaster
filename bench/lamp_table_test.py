"""Online, the family plays at its own table (/t/<id>, with members and invitations), not the server's own (Alex, 4 Dec 2026,
the online table): DND_LIGHTS_TABLE names the family's table, which takes the salon's lamps when it has chosen nothing; since
DND-ds4 (16 Dec 2026) any table picks its room in Settings.
No network, no server: the game objects are built in this process. Usage: python bench/lamp_table_test.py"""
import os
import shutil
import sys
import tempfile
from pathlib import Path

home = Path(tempfile.mkdtemp())
os.environ.update({"DND_TABLES": "multi", "DND_TABLES_DIR": str(home), "DND_TTS": "off"})
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
results = {}


def check(name, ok, detail=""):
    results[name] = bool(ok)
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""), flush=True)


try:
    from server import tables
    reg = tables.Registry(home, lambda tid, chosen, folder: None)
    made = reg.create("Table de famille", "books")
    os.environ["DND_LIGHTS_TABLE"] = made["id"]
    from server import app as A
    fam = A.registry.get(made["id"])
    check("the family's table online takes the salon when nothing is chosen (DND-ds4)", fam is not None and fam.lights.room == "salon", str(fam and fam.lights.room))
    check("the server's own table then has none", A.famille.lights.room == "", repr(A.famille.lights.room))
    check("the relay at home serves the family's table", A.lamp_tables() == [fam], str(A.lamp_tables()))
    other = A.registry.get(A.registry.create("Une autre", "srd")["id"])
    check("another table of the server has no lamp until it picks a room", other.lights.room == "" and not other.lights.enabled)
    other.lights.choice.parent.mkdir(parents=True, exist_ok=True)
    other.lights.choice.write_text('{"room": "salon"}', encoding="utf-8")
    check("any table may pick a room in its Settings (kept in its lumieres.json)", other.lights.room == "salon" and other in A.lamp_tables())
    fam.lights.choice.write_text('{"room": ""}', encoding="utf-8")
    check("the family's table may choose none", fam.lights.room == "" and fam not in A.lamp_tables())
    os.environ.pop("DND_LIGHTS_TABLE")
    check("without the setting, the server's own table is the family's (the PC)", A.Table().lights.family)
finally:
    shutil.rmtree(home, ignore_errors=True)
print("RESULT", "PASS" if all(results.values()) else "FAIL")
sys.exit(0 if all(results.values()) else 1)
