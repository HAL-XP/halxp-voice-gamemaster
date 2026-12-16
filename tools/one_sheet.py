"""One sheet per character: gather the copies a character has on its player's tables into the one shared sheet (DND-e38, Alex
15 Dec 2026: « Une seule fiche »; server/sheets.py).

Before, every table kept a whole copy of a character and each write was copied to the owner's other tables; the family table
(data/characters) was left out, so copies could differ. For each character that belongs to an account (its "compte"), this script:
  - finds its copies: <tables>/*/characters/<id>.json, the family table's folder, and a shared sheet already in <tables>/persos;
  - keeps the copy with the highest level (the newest file among those at that level): a level carries its hit points, its slots,
    its features, so a sheet is never patched across levels; a newer copy at a lower level is named in the output;
  - adds to it what the others lived: « deja_joue » (adventures played, by id) and « contrats_faits » (contracts done, by name and
    adventure), without duplicates;
  - writes it as <tables>/persos/<account>/<id>.json and turns each table's copy into a stub (server/sheets.py) — only with --write.
Without --write it only prints what it would change (dry run). With --write it first copies every file it touches into
<tables>/sauvegarde_une_fiche_<date>/ (same tree), then writes.

Usage:
  python tools/one_sheet.py                                  dry run on data/tables and data/characters (or DND_TABLES_DIR / DND_CHARS)
  python tools/one_sheet.py --tables DIR --family DIR        other folders (a copy of the server's, to look first)
  python tools/one_sheet.py --write                          do it
  --first NAME   this character first in the output (default: numegonov)
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from server.sheets import Store, is_stub  # noqa: E402


def read(p: Path):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def level(s: dict) -> int:
    try:
        return int(s.get("niveau") or 1)
    except (TypeError, ValueError):
        return 1


def merge_list(lists: list[list], key) -> list:
    out, seen = [], set()
    for lst in lists:
        for x in lst or []:
            if not isinstance(x, dict):
                continue
            k = key(x)
            if k in seen:
                continue
            seen.add(k)
            out.append(x)
    return out


def merge(copies: list[tuple[str, Path, dict, float]]) -> tuple[dict, dict]:
    """copies: (where, file, sheet, mtime). Returns the merged sheet and notes: {"base": where, "plus_recent_niveau_bas": [...]}."""
    top = max(level(s) for _, _, s, _ in copies)
    at_top = [c for c in copies if level(c[2]) == top]
    base = max(at_top, key=lambda c: c[3])
    newest = max(copies, key=lambda c: c[3])
    merged = json.loads(json.dumps(base[2]))
    ordered = [base] + sorted([c for c in copies if c is not base], key=lambda c: -c[3])
    played = merge_list([c[2].get("deja_joue") for c in ordered], lambda x: x.get("id"))
    done = merge_list([c[2].get("contrats_faits") for c in ordered], lambda x: (x.get("contrat"), x.get("aventure")))
    if played:
        merged["deja_joue"] = played
    if done:
        merged["contrats_faits"] = done
    notes = {"base": base[0]}
    if newest is not base and level(newest[2]) < top:
        notes["plus_recent_niveau_bas"] = f"{newest[0]} (niveau {level(newest[2])}, {dt.datetime.fromtimestamp(newest[3]):%d/%m %H:%M}) n'est pas gardée : niveau {top} ailleurs"
    return merged, notes


def differs(a: dict, b: dict) -> list[str]:
    keys = sorted(set(a) | set(b))
    same = lambda x, y: json.dumps(x, sort_keys=True, ensure_ascii=False) == json.dumps(y, sort_keys=True, ensure_ascii=False)
    return [k for k in keys if not same(a.get(k), b.get(k))]


def plan(tables: Path, family: Path | None) -> dict[str, list]:
    """key -> [(where, file, sheet, mtime)] for every character with an owner."""
    store = Store(tables)
    found: dict[str, list] = {}
    folders = [(p.parent.name, p) for p in sorted(tables.glob("*/characters"))] + ([("famille", family)] if family and family.is_dir() else [])
    for where, folder in folders:
        for f in sorted(folder.glob("*.json")):
            s = read(f)
            if not isinstance(s, dict) or is_stub(s):
                continue
            key = store.key({**s, "id": s.get("id") or f.stem})
            if key:
                found.setdefault(key, []).append((where, f, {**s, "id": s.get("id") or f.stem}, f.stat().st_mtime))
    for key in list(found):
        canon = store.canonical(key)
        s = read(canon)
        if isinstance(s, dict):
            found[key].append(("persos (déjà partagée)", canon, s, canon.stat().st_mtime))
    return found


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--tables", default=os.environ.get("DND_TABLES_DIR") or str(ROOT / "data" / "tables"))
    ap.add_argument("--family", default=os.environ.get("DND_CHARS") or str(ROOT / "data" / "characters"))
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--first", default="numegonov")
    a = ap.parse_args(argv)
    tables, family = Path(a.tables), Path(a.family) if a.family else None
    store = Store(tables)
    found = plan(tables, family)
    first = a.first.casefold()
    order = sorted(found, key=lambda k: (first not in json.dumps([c[2].get("nom", "") for c in found[k]] + [k], ensure_ascii=False).casefold(), k))
    print(f"{'ÉCRITURE' if a.write else 'ESSAI À BLANC (rien n est écrit ; --write pour le faire)'} — tables : {tables} ; table de famille : {family}")
    print(f"{len(found)} personnage(s) avec un compte.\n")
    backup = tables / f"sauvegarde_une_fiche_{dt.datetime.now():%Y%m%d-%H%M%S}"
    changed = 0
    for key in order:
        copies = found[key]
        merged, notes = merge(copies)
        name = merged.get("nom") or key
        print(f"== {name} ({key}) : {len(copies)} copie(s)")
        for where, f, s, m in copies:
            diff = differs(merged, s)
            print(f"   - {where:<28} niveau {level(s):>2}  {dt.datetime.fromtimestamp(m):%d/%m %H:%M}  "
                  + ("identique à la fiche gardée" if not diff else "diffère sur : " + ", ".join(diff[:12]) + (" …" if len(diff) > 12 else "")))
        print(f"   gardée : {notes['base']} ; aventures jouées : {len(merged.get('deja_joue') or [])} ; contrats faits : {len(merged.get('contrats_faits') or [])}")
        if notes.get("plus_recent_niveau_bas"):
            print(f"   ATTENTION : {notes['plus_recent_niveau_bas']}")
        print(f"   → {store.canonical(key).relative_to(tables)} ; {sum(1 for c in copies if c[1].parent.name == 'characters' or c[0] == 'famille')} fichier(s) de table deviennent des renvois")
        changed += 1
        if a.write:
            for _, f, _, _ in copies:
                rel = Path("famille") / f.name if f.parent == family else f.relative_to(tables)
                (backup / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(f, backup / rel)
            table_files = [c[1] for c in copies if c[1] != store.canonical(key)]
            if table_files:
                store.save(table_files[0], merged, table_files)
    print(f"\n{changed} fiche(s) {'écrites' if a.write else 'à écrire'}." + (f" Copies d'avant : {backup}" if a.write and changed else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
