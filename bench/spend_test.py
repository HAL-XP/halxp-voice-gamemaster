"""The GM's spending counter (server/spend.py, Settings): evenings that turn at 6 in the morning, month and total, turns
counted from the session's running cost, billed or not. No server, no model."""
import datetime as dt
import os
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from server.spend import Ledger, evening, PARIS  # noqa: E402

fails = []


def check(ok, what):
    print(("PASS " if ok else "FAIL ") + what)
    if not ok:
        fails.append(what)


at = lambda d, h, m=0: dt.datetime(2026, 12, d, h, m, tzinfo=PARIS)
check(evening(at(11, 21)) == "2026-12-11", "9 pm is tonight")
check(evening(at(12, 1, 30)) == "2026-12-11", "1:30 am still belongs to last evening")
check(evening(at(12, 7)) == "2026-12-12", "7 am is a new day")
check(evening(dt.datetime(2026, 12, 12, 0, 30, tzinfo=dt.timezone.utc)) == "2026-12-11", "a UTC time is read in Paris time")

with tempfile.TemporaryDirectory() as d:
    led = Ledger(Path(d) / "depenses.json")
    check(led.summary(at(11, 21))["total"]["usd"] == 0, "an empty ledger shows 0")
    led.add(0.40, "claude-sonnet-5-5", True, at(11, 21))
    led.add(0.60, "claude-sonnet-5-5", True, at(12, 1))
    led.add(2.00, "claude-opus-5-5", False, at(3, 21))
    led.add(5.00, "claude-opus-5-5", True, dt.datetime(2026, 11, 20, 21, tzinfo=PARIS))
    led.add(0, "x", True, at(11, 22))
    led.add(None, "x", True, at(11, 22))
    s = led.summary(at(12, 2))
    check(s["ce_soir"] == {"usd": 1.0, "tours": 2, "non_facture": 0}, f"tonight: two turns, $1.00 ({s['ce_soir']})")
    check(s["mois"]["usd"] == 3.0 and s["mois"]["non_facture"] == 2.0, f"December: $3.00, $2.00 of it not billed ({s['mois']})")
    check(s["total"]["usd"] == 8.0 and s["total"]["tours"] == 4, f"in all: $8.00 in 4 turns ({s['total']})")
    check(s["modeles"] == {"claude-sonnet-5-5": 1.0}, "tonight's models")

    os.environ.pop("DND_ENGINE", None)
    from server import app  # noqa: E402
    fake = SimpleNamespace(cost_seen=0.0, spend=Ledger(Path(d) / "t.json"),
                           brain=SimpleNamespace(engine="anthropic-api", model="claude-sonnet-5-5"))
    for running in (0.10, 0.25, 0.45, 0.05, 0.20):          # the session started again after 0.45
        app.Table.count_cost(fake, running)
    got = fake.spend.summary()["ce_soir"]
    check(abs(got["usd"] - 0.65) < 0.011 and got["tours"] == 5 and got["non_facture"] == 0, f"turns from the running cost, a restart counted from 0 ({got})")
    fake.brain.engine = "claude-cli"
    app.Table.count_cost(fake, 0.30)
    got = fake.spend.summary()["ce_soir"]
    check(abs(got["non_facture"] - 0.10) < 0.011, f"the subscription's turns are kept as not billed ({got})")

print("RESULT " + ("FAIL" if fails else "PASS"))
sys.exit(1 if fails else 0)
