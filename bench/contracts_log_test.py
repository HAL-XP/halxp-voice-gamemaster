"""A contract of the open world done goes on the sheets of those who played it (no server, no network).

Alex, 14 Dec 2026: characters made and levelled up on other tables (the open world, one-shots) join the family's table, whose GM must
know what they lived. [MONDE] {"contrat_fait": "..."} writes it under "contrats_faits" on each sheet of the party; the GM gets the
sheets whole. Prints PASS/FAIL lines, ends with RESULT PASS or RESULT FAIL; exit code 0 or 1.
"""
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from server.app import Table  # noqa: E402
from server.brain import parse_line  # noqa: E402

results = {}


def check(name, ok, detail=""):
    results[name] = bool(ok)
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""), flush=True)


with tempfile.TemporaryDirectory() as tmp:
    folder = Path(tmp)
    (folder / "characters").mkdir()
    for cid, name in (("brune", "Brune"), ("tao", "Tao"), ("absent", "Absente")):
        (folder / "characters" / f"{cid}.json").write_text(json.dumps({"id": cid, "nom": name, "niveau": 2}, ensure_ascii=False), encoding="utf-8")
    t = Table("table-essai", {"name": "Table de Mathis"}, folder)
    t.cast = {"Brune", "Tao"}          # who plays tonight
    t.state["adventure"] = "monde-ouvert"
    t.world.open("monde-ouvert")
    t.world.apply({"lieu": "Haut-Corn"})
    ev = parse_line('[MONDE] {"contrat_fait": "Les loups des bergeries"}')
    check("the GM's line is read as a world line", ev == {"kind": "world", "patch": {"contrat_fait": "Les loups des bergeries"}}, str(ev))
    check("a sheet was written", t.record_contract(ev["patch"]["contrat_fait"]))
    sheet = lambda cid: json.loads((folder / "characters" / f"{cid}.json").read_text(encoding="utf-8"))
    log = sheet("brune").get("contrats_faits") or []
    check("on the sheet of each one who played it", len(log) == 1 and (sheet("tao").get("contrats_faits") or [{}])[0].get("contrat") == "Les loups des bergeries", str(log))
    check("with where, which table and which game", log and log[0].get("lieu") == "Haut-Corn" and log[0].get("table") == "Table de Mathis"
          and log[0].get("aventure") == "monde-ouvert" and len(log[0].get("date", "")) == 10, str(log))
    check("not on the sheet of one who did not play", "contrats_faits" not in sheet("absent"))
    t.record_contract("Les loups des bergeries")
    check("the same contract said twice is written once", len(sheet("brune")["contrats_faits"]) == 1)
    t.record_contract("Le pont de corde")
    check("another one is added after it", [x["contrat"] for x in sheet("brune")["contrats_faits"]] == ["Les loups des bergeries", "Le pont de corde"])
    check("nothing written for an empty name", not t.record_contract("  "))
    t.party = lambda: [sheet("brune"), sheet("tao")]
    prompt = t.system_prompt("monde-ouvert")
    check("the GM of any table reads it on the sheets", '"contrats_faits"' in prompt and "Le pont de corde" in prompt)
    check("the GM is told how to write it", '"contrat_fait"' in prompt)

bad = [k for k, v in results.items() if not v]
print(f"RESULT {'PASS' if not bad else 'FAIL'} {len(results) - len(bad)}/{len(results)}")
sys.exit(1 if bad else 0)
