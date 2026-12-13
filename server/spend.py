"""What the game master's model has cost a table: tonight, this month, since the start (Alex, 11 Dec 2026: no cap, a counter in Settings).

Kept per table in depenses.json next to its character sheets, per evening: a game that runs past midnight is still tonight's,
the day turns at six in the morning, Paris time. On the subscription (claude-cli) nothing is billed: the amounts are what the
same turns would cost at API prices, and kept apart so the screen can say so.
"""
import datetime as dt
import json
import os
from pathlib import Path
from zoneinfo import ZoneInfo

PARIS = ZoneInfo("Europe/Paris")


def evening(now: dt.datetime | None = None) -> str:
    """The evening a moment belongs to, as 2026-12-11."""
    now = now or dt.datetime.now(PARIS)
    return (now.astimezone(PARIS) - dt.timedelta(hours=6)).date().isoformat()


class Ledger:
    def __init__(self, path: Path):
        self.path = Path(path)

    def load(self) -> dict:
        try:
            got = json.loads(self.path.read_text(encoding="utf-8"))
            return got if isinstance(got, dict) else {}
        except (OSError, ValueError):
            return {}

    def add(self, usd: float | None, model: str, billed: bool, now: dt.datetime | None = None) -> None:
        """One turn's cost added to its evening."""
        if not isinstance(usd, (int, float)) or usd <= 0:
            return
        data = self.load()
        day = data.setdefault("soirs", {}).setdefault(evening(now), {"usd": 0.0, "tours": 0})
        day["usd"] = round(day.get("usd", 0) + usd, 6)
        day["tours"] = day.get("tours", 0) + 1
        models = day.setdefault("modeles", {})
        models[model] = round(models.get(model, 0) + usd, 6)
        if not billed:
            day["non_facture"] = round(day.get("non_facture", 0) + usd, 6)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
        os.replace(tmp, self.path)

    def summary(self, now: dt.datetime | None = None) -> dict:
        """Tonight, this month and since the start: dollars, turns, and how much of it was not billed (subscription)."""
        days = self.load().get("soirs", {})
        tonight = evening(now)

        def total(keys):
            picked = [days[k] for k in keys]
            return {"usd": round(sum(d.get("usd", 0) for d in picked), 2), "tours": sum(d.get("tours", 0) for d in picked),
                    "non_facture": round(sum(d.get("non_facture", 0) for d in picked), 2)}
        return {"ce_soir": total([k for k in days if k == tonight]), "mois": total([k for k in days if k[:7] == tonight[:7]]),
                "total": total(list(days)), "modeles": (days.get(tonight) or {}).get("modeles", {})}
