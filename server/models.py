"""The game master's models a table may pick in Settings (Alex, 11 Dec 2026: « supporter le switch dans les paramètres (sonnet, opus,
prêt à prendre même d'autres fournisseurs) et avoir un prompt spécifique par modèle »).

Each entry names its provider, the engine that runs it when the server's own engine cannot (engines.ENGINES, one class per vendor:
another vendor is a new engine class with its `provider` and a line here), its price per million tokens for the screen, and its own
prompt in prompts/models/<id>.md, laid after the rules: what this model tends to get wrong at a spoken table, and how not to.
"""
from pathlib import Path

PROMPTS = Path(__file__).resolve().parent.parent / "prompts" / "models"

CATALOG = [
    {"id": "sonnet", "label": "Claude Sonnet 5.5", "provider": "anthropic", "engine": "anthropic-api", "price": (2.0, 10.0)},
    {"id": "opus", "label": "Claude Opus 5.5", "provider": "anthropic", "engine": "anthropic-api", "price": (4.0, 20.0)},
]
BY_ID = {m["id"]: m for m in CATALOG}


def known(model_id: str | None) -> dict | None:
    """A catalog entry from its id, or from a full model name such as claude-sonnet-5-5."""
    if not model_id:
        return None
    if model_id in BY_ID:
        return BY_ID[model_id]
    return next((m for m in CATALOG if m["id"] in str(model_id)), None)


def engine_for(model_id: str, engine_name: str, engines: dict) -> str:
    """The engine that plays this model: the server's own when it serves the model's provider (the subscription or the API key for
    Claude), else the model's engine. The script engine plays anything (tests)."""
    entry, own = known(model_id), engines.get(engine_name)
    if entry is None or own is None or getattr(own, "provider", None) in (None, entry["provider"]):
        return engine_name
    return entry["engine"]


def offered(engine_name: str, engines: dict, has_key=lambda engine: True) -> list[dict]:
    """The models a screen may choose on this server: those of the server engine's provider, and those of another provider whose
    engine has its key."""
    own = getattr(engines.get(engine_name), "provider", None)
    return [{"id": m["id"], "label": m["label"], "provider": m["provider"], "price": list(m["price"])} for m in CATALOG
            if own in (None, m["provider"]) or has_key(m["engine"])]


def prompt(model_id: str | None) -> str:
    """This model's own prompt, empty when it has none."""
    entry = known(model_id)
    path = PROMPTS / f"{entry['id']}.md" if entry else None
    try:
        return path.read_text(encoding="utf-8").strip() if path else ""
    except OSError:
        return ""
