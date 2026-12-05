"""Online, the family plays at its own table (/t/<id>, with members and invitations), not the server's own (Alex, 4 Dec 2026,
the online table): DND_LIGHTS_TABLE names the table the room's lamps answer to, and the relay at home serves it.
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
    check("the family's table online has the room's lamps", fam is not None and fam.lights.config.name == "lights.json", str(fam and fam.lights.config))
    check("the server's own table then has none", A.famille.lights.config.name != "lights.json", str(A.famille.lights.config))
    check("the relay at home serves the family's table", A.lamp_table() is fam)
    other = A.registry.get(A.registry.create("Une autre", "srd")["id"])
    check("another table of the server has no lamp", other.lights.config.name != "lights.json")
    os.environ.pop("DND_LIGHTS_TABLE")
    check("without the setting, the server's own table keeps the lamps (the PC)", A.lamp_table() is A.famille)
finally:
    shutil.rmtree(home, ignore_errors=True)
print("RESULT", "PASS" if all(results.values()) else "FAIL")
sys.exit(0 if all(results.values()) else 1)
