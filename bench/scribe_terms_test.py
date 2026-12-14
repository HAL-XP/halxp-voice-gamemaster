"""The names sent to ElevenLabs Scribe stay within what it takes (no server, no network).

Scribe refuses a whole sentence when one of its key terms has more than 4 spaces (13 Dec 2026: an adventure's long title made every
sentence of a game fail with 400). Prints PASS/FAIL lines, ends with RESULT PASS or RESULT FAIL; exit code 0 or 1.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from server.app import scribe_terms  # noqa: E402

fails = 0


def check(ok, msg):
    global fails
    print(("PASS " if ok else "FAIL ") + msg)
    fails += not ok


title = "Les Brumes de Bremesel : chapitre un, le phare qui ne dort pas"
t = scribe_terms(["Brune Kane", "Tao", "", None, "  Ysaline  ", title, "Gobelin 2"])
check(all(len(x.split()) <= 5 for x in t), f"no term over five words: {t}")
check({"Brune Kane", "Tao", "Ysaline", "Gobelin 2"} <= set(t), "short names kept as they are")
check({"Brumes", "Bremesel"} <= set(t) and title not in t, "a long title gives its capitalised words")
check(all(x and len(x) <= 40 for x in t), "none empty, 40 characters at most")
check(len(scribe_terms([f"Nom{i}" for i in range(80)])) == 50, "50 terms at most")
check(scribe_terms(None) == [] and scribe_terms([]) == [], "no names: nothing sent")
print("RESULT " + ("PASS" if not fails else "FAIL"))
sys.exit(1 if fails else 0)
