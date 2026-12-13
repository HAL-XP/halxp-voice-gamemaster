"""The GM's model picked in Settings (server/models.py): the catalog, the engine that plays each model, the model's own prompt in
the GM's instructions, the choice kept per table and read before the server's default. No server, no model."""
import json
import os
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.pop("DND_ENGINE", None)
os.environ.pop("DND_MODEL", None)
from server import app, engines, models  # noqa: E402

fails = []


def check(ok, what):
    print(("PASS " if ok else "FAIL ") + what)
    if not ok:
        fails.append(what)


check({m["id"] for m in models.CATALOG} >= {"sonnet", "opus"}, "Sonnet and Opus in the catalog")
check(models.known("claude-sonnet-5-5")["id"] == "sonnet" and models.known("nope") is None, "a full model name is recognised, an unknown one is not")
for m in models.CATALOG:
    text = models.prompt(m["id"])
    check(text.startswith("# ") and 200 < len(text) < 3000, f"{m['id']} has its own prompt ({len(text)} characters)")
check(models.engine_for("sonnet", "claude-cli", engines.ENGINES) == "claude-cli", "the subscription plays Claude models")
check(models.engine_for("opus", "anthropic-api", engines.ENGINES) == "anthropic-api", "the API key plays Claude models")
check(models.engine_for("sonnet", "script", engines.ENGINES) == "script", "the script engine plays anything (tests)")

# another vendor: a fake engine and a catalog line are all it takes
class Other:
    name, provider = "other-api", "other"
    ready = staticmethod(lambda: True)
fake_engines = {**engines.ENGINES, "other-api": Other}
models.CATALOG.append({"id": "other-1", "label": "Other 1", "provider": "other", "engine": "other-api", "price": (1.0, 2.0)})
models.BY_ID["other-1"] = models.CATALOG[-1]
check(models.engine_for("other-1", "anthropic-api", fake_engines) == "other-api", "a model of another provider gets its own engine")
check("other-1" in [m["id"] for m in models.offered("anthropic-api", fake_engines, lambda e: True)], "offered when its engine has its key")
check("other-1" not in [m["id"] for m in models.offered("anthropic-api", fake_engines, lambda e: False)], "not offered without its key")
os.environ["DND_ENGINE"] = "claude-cli"
check(engines.named("anthropic-api").name == "claude-cli" and engines.named("anthropic-api", exact=True).name == "anthropic-api",
      "DND_ENGINE wins unless the engine was picked for the model")
os.environ.pop("DND_ENGINE")
models.CATALOG.pop(); models.BY_ID.pop("other-1")

with tempfile.TemporaryDirectory() as d:
    t = app.Table("essai-abc123", {"rules": "srd"}, Path(d))
    check(t.config().get("model") in (None, "opus", "sonnet"), "no choice: the server's model")
    os.environ["DND_MODEL"] = "sonnet"
    check(t.config()["model"] == "sonnet", "DND_MODEL sets the server's default")
    t.choice_file.write_text(json.dumps({"model": "opus"}), encoding="utf-8")
    check(t.config()["model"] == "opus", "the table's choice in Settings wins over the server's default")
    prompt = t.system_prompt("phare-de-brumesel")
    check("Le combat traîne quand chaque coup" in prompt and "Tu parles trop" not in prompt, "the chosen model's own prompt is in the GM's instructions, not the other's")
    t.choice_file.write_text(json.dumps({"model": "gpt-zero"}), encoding="utf-8")
    check(t.config()["model"] == "sonnet", "a choice no longer in the catalog is ignored")
    os.environ.pop("DND_MODEL")

print("RESULT " + ("FAIL" if fails else "PASS"))
sys.exit(1 if fails else 0)
