"""A creature that died stays a body (Alex's table, 3 Dec 2026: the hooded woman killed the session before was put back standing when
the campaign went on). Without a server: the board remembers the dead, placed again without "mort" they are bodies; a body raised
again by the GM stands; the session's end keeps them for the next.
Usage: python bench/dead_kept_test.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from server.tactical import Board

ok = {}
b = Board(ROOT / "data", ROOT / "web" / "art")
b.reset([])
b.apply({"lieu": "baie_sacree", "pions": [{"nom": "Femme encapuchonnée", "type": "cultiste", "case": [12, 8]}]})
tok = lambda: b.tokens.get("femme encapuchonnee")
ok["a creature placed standing"] = tok() and not tok().get("mort")
b.apply({"pions": [{"nom": "Femme encapuchonnée", "mort": True}]})
ok["it dies: the board remembers it"] = tok()["mort"] and "femme encapuchonnee" in b.dead
saved = dict(b.dead)
b.reset([])                                   # a new session of the campaign
b.dead = saved
b.apply({"lieu": "baie_sacree", "pions": [{"nom": "Femme encapuchonnée", "type": "cultiste", "case": [12, 8]}]})
ok["placed again next session without 'mort': still a body"] = tok() and tok().get("mort") is True
b.apply({"pions": [{"nom": "Femme encapuchonnée", "mort": False}]})
ok["raised by the GM: it stands, and is forgotten as dead"] = not tok().get("mort") and "femme encapuchonnee" not in b.dead
b.apply({"pions": [{"nom": "Soazig", "type": "villageoise", "case": [9, 9]}]})
ok["somebody else is not touched"] = not b.tokens["soazig"].get("mort")
for k, v in ok.items():
    print(("PASS " if v else "FAIL ") + k)
print(f"\n{sum(map(bool, ok.values()))}/{len(ok)} passed")
sys.exit(0 if all(ok.values()) else 1)
