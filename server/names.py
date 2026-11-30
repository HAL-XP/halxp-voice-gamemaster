"""The names of the settings are English (data/config.json, a table's settings, the API, the environment). Names written before
in French are still read and turned into the English ones, so an older config or table keeps working:
"moteur" -> "engine", "regles" -> "rules" (its value "livres" -> "books"), "nom" -> "name", "langue" -> "language";
DND_EDIT=libre -> free, DND_EDIT=regles -> locked; an account's pack "livres" -> "books"."""
import os

KEYS = {"moteur": "engine", "regles": "rules", "nom": "name", "langue": "language", "unites": "units"}
RULES = {"livres": "books"}


def settings(d: dict | None) -> dict:
    """A settings dict with English names (the English one wins when both are there)."""
    out: dict = {}
    for k, v in (d or {}).items():
        key = KEYS.get(k, k)
        if key == "rules":
            v = RULES.get(v, v)
        if key not in out or k == key:
            out[key] = v
    return out


def edit_free() -> bool:
    """Sheets edited freely (a test server), not locked to the rules: DND_EDIT=free (or the older "libre")."""
    return os.environ.get("DND_EDIT", "") in ("free", "libre")


def has_books(packs) -> bool:
    return any(p in ("books", "livres") for p in packs or [])
