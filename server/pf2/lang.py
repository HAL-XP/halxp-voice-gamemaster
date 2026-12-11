"""Pathfinder's rules data in the table's language (DND-dfr, 11 Dec 2026). data/pf2/<file>.json holds the numbers with the French words
already laid over them (tools/pf2_build.py); data/pf2/en/<file>.json holds the same words in English, keyed by the English name, in the
same shape as data/pf2/fr/. An English table gets the entries with the English laid over the French: names, texts, abilities, strikes."""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent.parent / "data" / "pf2"


@lru_cache(maxsize=None)
def overlay(file: str, lang: str) -> dict:
    """The words of one file in one language, keyed by English name ({} when there are none)."""
    folder = DATA / lang
    path = folder / f"{file}.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    parts = sorted(folder.glob(f"_{file}_*.json")) if folder.exists() else []          # a file written in parts (the creatures)
    out: dict = {}
    for p in parts:
        out.update(json.loads(p.read_text(encoding="utf-8")))
    return out


def dress(entry: dict, words: dict | None) -> dict:
    """The entry with these words over it, as tools/pf2_build.py lays the French: strikes by their English name, degrees beside the list."""
    if not words:
        return entry
    entry = dict(entry)
    for k, v in words.items():
        if k == "frappes" and isinstance(v, dict) and isinstance(entry.get("frappes"), list):
            entry["frappes"] = [{**s, **v.get(s.get("en"), {})} for s in entry["frappes"]]
        elif k == "degres" and isinstance(v, dict) and isinstance(entry.get("degres"), list):
            entry["degres_texte"] = v
        else:
            entry[k] = v
    return entry


@lru_cache(maxsize=None)
def _data(file: str, lang: str) -> str:
    rows = json.loads((DATA / f"{file}.json").read_text(encoding="utf-8"))
    if lang != "fr":
        words = overlay(file, lang)
        rows = [dress(e, words.get(e.get("en"))) for e in rows]
        if file == "ascendances":
            her = overlay("heritages", lang)
            rows = [{**e, "heritages": [dress(h, her.get(h.get("en"))) for h in e.get("heritages") or []]} for e in rows]
    return json.dumps(rows, ensure_ascii=False)


def data(file: str, lang: str = "fr") -> list[dict]:
    """The entries of data/pf2/<file>.json for a table of this language (a fresh copy each time)."""
    return json.loads(_data(file, lang if (DATA / lang).exists() else "fr"))
