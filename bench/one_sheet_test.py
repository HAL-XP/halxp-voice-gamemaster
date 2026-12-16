"""One sheet per character (DND-e38, Alex 15 Dec 2026: « Une seule fiche »), no server, no network.

A character that belongs to an account is one file (<tables>/persos/<account>/<id>.json) that every table it sits at reads and writes;
each table keeps a stub. The family table (outside the tables' folder) too. A sheet nobody owns stays whole at its table. Another
player's character with the same id is left alone. tools/one_sheet.py gathers the old copies (dry run first): the highest level kept,
adventures played and contracts done merged without duplicates. Prints PASS/FAIL lines, ends with RESULT PASS or RESULT FAIL."""
import io
import json
import os
import sys
import tempfile
import time
from contextlib import redirect_stdout
from pathlib import Path

HOME = Path(tempfile.mkdtemp(prefix="dnd-onesheet-"))
os.environ.update({"DND_TABLES_DIR": str(HOME / "tables"), "DND_CHARS": str(HOME / "famille"), "DND_ACCOUNTS": "on", "DND_TABLES": "multi"})
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from server import app as srv  # noqa: E402
from server.sheets import Store, is_stub  # noqa: E402
sys.path.insert(0, str(ROOT / "tools"))
import one_sheet  # noqa: E402

results = {}


def check(name, ok, detail=""):
    results[name] = bool(ok)
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""), flush=True)


def raw(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


try:
    T = HOME / "tables"
    for tid in ("atelier", "perso", "voyage"):
        (T / tid / "characters").mkdir(parents=True)
    (HOME / "famille").mkdir()
    # the family table has an old whole copy of Brune (before 15 Dec 2026)
    (HOME / "famille" / "brune.json").write_text(json.dumps({"id": "brune", "nom": "Brune", "compte": 7, "niveau": 1}), encoding="utf-8")
    srv.write_sheet(T / "atelier" / "characters" / "brune.json", {"id": "brune", "nom": "Brune", "compte": 7, "niveau": 2, "notes": "faite à l'atelier"})
    canon = T / "persos" / "7" / "brune.json"
    check("a character with an account is written once, in the store", canon.exists() and raw(canon)["notes"] == "faite à l'atelier")
    check("its table keeps a stub that names it", is_stub(raw(T / "atelier" / "characters" / "brune.json")) and raw(T / "atelier" / "characters" / "brune.json")["fiche"] == "7/brune")
    check("the family table's old whole copy became a stub too (it used to be left out)", is_stub(raw(HOME / "famille" / "brune.json")))
    srv.write_sheet(T / "perso" / "characters" / "brune.json", srv.read_sheet(T / "atelier" / "characters" / "brune.json"))          # brought to his own table
    sheet = srv.read_sheet(T / "perso" / "characters" / "brune.json")
    srv.write_sheet(T / "perso" / "characters" / "brune.json", {**sheet, "pv": 3, "inventaire": ["corde"]})
    check("what she lives at one table, the others read: the same file", srv.read_sheet(T / "atelier" / "characters" / "brune.json").get("inventaire") == ["corde"]
          and srv.read_sheet(HOME / "famille" / "brune.json").get("pv") == 3)
    check("only one whole sheet exists for her", sum(1 for p in T.rglob("brune.json") if not is_stub(raw(p))) + (0 if is_stub(raw(HOME / "famille" / "brune.json")) else 1) == 1)
    check("a table lists her through its stub", [s["nom"] for s in srv.SHEETS.sheets(T / "atelier" / "characters")] == ["Brune"])

    (T / "voyage" / "characters" / "brune.json").write_text(json.dumps({"id": "brune", "nom": "Brune d'Emma", "compte": 9}), encoding="utf-8")
    srv.write_sheet(T / "perso" / "characters" / "brune.json", {**sheet, "pv": 5})
    check("another player's « Brune » (same id, other account) is left alone", raw(T / "voyage" / "characters" / "brune.json")["nom"] == "Brune d'Emma")

    srv.write_sheet(T / "perso" / "characters" / "lia.json", {"id": "lia", "nom": "Lia"})
    check("a sheet nobody owns stays whole at its table", not is_stub(raw(T / "perso" / "characters" / "lia.json")) and not (T / "persos").joinpath("lia.json").exists())
    srv.write_sheet(T / "perso" / "characters" / "lia.json", {"id": "lia", "nom": "Lia", "compte": 9})
    check("given to a player, it moves to the store", is_stub(raw(T / "perso" / "characters" / "lia.json")) and (T / "persos" / "9" / "lia.json").exists())
    srv.write_sheet(T / "perso" / "characters" / "lia.json", {"id": "lia", "nom": "Lia", "compte_email": "x@exemple.test"})
    check("given away by address (no owner any more), it is whole at the table again", raw(T / "perso" / "characters" / "lia.json").get("compte_email") == "x@exemple.test")
    (T / "perso" / "characters" / "lost.json").write_text(json.dumps({"fiche": "7/lost", "id": "lost", "compte": 7, "nom": "Perdu"}), encoding="utf-8")
    check("a stub whose sheet is missing is skipped, not an error", "Perdu" not in [s.get("nom") for s in srv.SHEETS.sheets(T / "perso" / "characters")])
    (T / "perso" / "characters" / "lost.json").unlink()

    off = Store(T, on=lambda: False)
    p = HOME / "maison" / "x.json"
    off.save(p, {"id": "x", "nom": "X", "compte": 7})
    check("without accounts (the family PC) a sheet stays a whole file", raw(p)["nom"] == "X")

    # ---- tools/one_sheet.py: the old copies gathered (numegonov had three on the server) ----
    M = HOME / "migr" / "tables"
    fam = HOME / "migr" / "famille"
    for tid in ("atelier-n", "perso-n", "golgoth-voyage"):
        (M / tid / "characters").mkdir(parents=True)
    fam.mkdir(parents=True)
    base = {"id": "numegonov", "nom": "Numegonov", "compte": 3, "classe": "Guerrier"}
    copies = [("atelier-n", {**base, "niveau": 2, "deja_joue": [{"id": "a1", "date": "2026-12-10"}]}),
              ("perso-n", {**base, "niveau": 3, "notes": "Archerie", "deja_joue": [{"id": "a1", "date": "2026-12-10"}, {"id": "a2", "date": "2026-12-12"}],
                           "contrats_faits": [{"contrat": "Les loups", "aventure": "monde-ouvert"}]}),
              ("golgoth-voyage", {**base, "niveau": 2, "notes": "plus récent mais niveau 2", "contrats_faits": [{"contrat": "Le pont", "aventure": "monde-ouvert"}, {"contrat": "Les loups", "aventure": "monde-ouvert"}]})]
    for n, (tid, s) in enumerate(copies):
        f = M / tid / "characters" / "numegonov.json"
        f.write_text(json.dumps(s), encoding="utf-8")
        os.utime(f, (time.time() - 3600 + n * 600,) * 2)
    (fam / "numegonov.json").write_text(json.dumps({**base, "niveau": 1}), encoding="utf-8")
    os.utime(fam / "numegonov.json", (time.time() - 7200,) * 2)
    (M / "perso-n" / "characters" / "sansmaitre.json").write_text(json.dumps({"id": "sansmaitre", "nom": "Sans maître"}), encoding="utf-8")
    before = {p: p.read_bytes() for p in (HOME / "migr").rglob("*.json")}
    out = io.StringIO()
    with redirect_stdout(out):
        one_sheet.main(["--tables", str(M), "--family", str(fam)])
    text = out.getvalue()
    check("dry run: nothing written", before == {p: p.read_bytes() for p in (HOME / "migr").rglob("*.json")} and not (M / "persos").exists())
    check("dry run: it says what it would keep, numegonov first, the four copies and the newer lower-level one", text.split("\n== ")[1].startswith("Numegonov") and "4 copie(s)" in text
          and "gardée : perso-n" in text and "ATTENTION : golgoth-voyage (niveau 2" in text, text[:900])
    with redirect_stdout(io.StringIO()):
        one_sheet.main(["--tables", str(M), "--family", str(fam), "--write"])
    got = raw(M / "persos" / "3" / "numegonov.json")
    check("written: the highest level kept", got["niveau"] == 3 and got["notes"] == "Archerie")
    check("adventures played merged without duplicates", [x["id"] for x in got["deja_joue"]] == ["a1", "a2"])
    check("contracts done merged without duplicates", sorted(x["contrat"] for x in got["contrats_faits"]) == ["Le pont", "Les loups"])
    check("every table's copy, the family's too, is now a stub", all(is_stub(raw(p)) for p in [*M.glob("*/characters/numegonov.json"), fam / "numegonov.json"]))
    check("a sheet nobody owns is not touched", not is_stub(raw(M / "perso-n" / "characters" / "sansmaitre.json")))
    saved = list(M.glob("sauvegarde_une_fiche_*/**/numegonov.json"))
    check("the files as they were are copied first", len(saved) == 4, str(saved))
    out = io.StringIO()
    with redirect_stdout(out):
        one_sheet.main(["--tables", str(M), "--family", str(fam)])
    check("run again: nothing more to do", "0 personnage(s)" in out.getvalue(), out.getvalue()[:300])
finally:
    import shutil
    shutil.rmtree(HOME, ignore_errors=True)

bad = [k for k, v in results.items() if not v]
print(f"RESULT {'PASS' if not bad else 'FAIL'} {len(results) - len(bad)}/{len(results)}")
sys.exit(1 if bad else 0)
