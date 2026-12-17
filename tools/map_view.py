"""How a battle map is painted, its "vue" (DND-l2n0, Alex 17 Dec 2026): "dessus", straight from above (the Horn Inn), or "oblique", at an
angle (the village quay). The figurines are seen from 60° on the first and 42° on the second (web/figs.js).

Each map's "vue" was set by eye, looking at its painting. A builder that writes a map's json afresh calls keep() before writing: the
"vue" already in the file stays; a new map takes the builder's own way of painting when it has one (its prompt says "straight from
above": "dessus"), else none, and bench/map_view_test.py fails until somebody looks at the painting and writes it.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VIEWS = ("dessus", "oblique")


def keep(place: str, data: dict, new: str | None = None, maps_dir: Path | None = None) -> dict:
    """The map's json to write, with its "vue" right after "image": the one already written for this place, else `new`."""
    path = (maps_dir or ROOT / "data" / "maps") / f"{place}.json"
    old = None
    if path.exists():
        try:
            old = json.loads(path.read_text(encoding="utf-8")).get("vue")
        except ValueError:
            old = None
    view = old if old in VIEWS else new if new in VIEWS else None
    out = {}
    for k, v in data.items():
        if k == "vue":
            continue
        out[k] = v
        if k == "image" and view:
            out["vue"] = view
    if view and "vue" not in out:
        out["vue"] = view
    return out
