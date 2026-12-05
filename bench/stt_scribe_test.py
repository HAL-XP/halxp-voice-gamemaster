"""Listening to the players on a server without a GPU (DND_STT=scribe, docs/plan_cloud.html; Alex chose Scribe on 4 Dec 2026):
the table's speech goes to ElevenLabs Scribe in the table's language, with the names of its characters as words to listen for,
and Whisper is never loaded. No network: the request is caught. Usage: python bench/stt_scribe_test.py"""
import os
import sys
import tempfile
from pathlib import Path

os.environ["DND_STT"] = "scribe"
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import httpx  # noqa: E402
from server import app as A  # noqa: E402

results, sent = {}, []


def check(name, ok, detail=""):
    results[name] = bool(ok)
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""), flush=True)


class Answer:
    status_code = 200

    def raise_for_status(self):
        pass

    def json(self):
        return {"text": " Golgoth attaque le zombi. "}


def fake_post(url, headers=None, data=None, files=None, timeout=None):
    sent.append({"url": url, "data": data, "file": files and files["file"][0]})
    return Answer()


httpx.post = fake_post
A.gpu = lambda: False          # a rented server; this PC's GPU is put back for the spare's check below
with tempfile.NamedTemporaryFile(suffix=".webm", delete=False) as f:
    f.write(b"\x1a\x45\xdf\xa3" + b"0" * 3000)
try:
    text = A.transcribe(f.name, "fr", ["Brannoc", "Lysa", "", "Brannoc"])
    d = sent[0]["data"] if sent else {}
    check("the speech goes to Scribe, its text comes back trimmed", sent and sent[0]["url"].endswith("/v1/speech-to-text") and text == "Golgoth attaque le zombi.", text)
    check("in the table's language, with the characters' names to listen for, each once", d.get("language_code") == "fra" and d.get("keyterms") == ["Brannoc", "Lysa"], str(d))
    A.transcribe(f.name, "en", [])
    check("an English table: English, and no empty list of names", sent[-1]["data"].get("language_code") == "eng" and "keyterms" not in sent[-1]["data"], str(sent[-1]["data"]))
    check("Whisper is never loaded on a server without a GPU", A.load_whisper() is None and A._whisper is None)
    from fastapi.testclient import TestClient
    A.famille.state.update({"adventure": "phare-de-brumesel", "carte": {"pions": [{"nom": "Ysolde"}, {"nom": "Zombi traînard"}]}})
    r = TestClient(A.app).post("/api/stt", files={"audio": ("a.webm", open(f.name, "rb"), "audio/webm")})
    terms = sent[-1]["data"].get("keyterms", [])
    check("a player speaks during a game: Scribe also listens for the map's figurines and the adventure's places",
          r.status_code == 200 and r.json()["text"] and "Ysolde" in terms and "Zombi traînard" in terms and any("Brumesel" in t for t in terms), str(terms))
    A.famille.state.pop("adventure"); A.famille.state.pop("carte")
    r = TestClient(A.app).post("/api/stt", files={"audio": ("a.webm", open(f.name, "rb"), "audio/webm")})
    check("before any game: still heard, without names of a game", r.status_code == 200 and r.json()["text"], r.text[:120])

    class Spare:          # Whisper, as the PC keeps it
        def transcribe(self, path, **kw):
            return iter([type("Seg", (), {"text": " Le maillet tombe. "})()]), None

    def down(*a, **k):
        raise httpx.ConnectError("no Internet")
    httpx.post = down
    try:
        A.transcribe(f.name, "fr", [])
        check("no GPU and Scribe unreachable: the error is said, nothing is invented", False)
    except Exception as e:
        check("no GPU and Scribe unreachable: the error is said, nothing is invented", isinstance(e, httpx.ConnectError), repr(e))
    A.gpu, A._whisper = (lambda: True), Spare()
    check("on the PC, Scribe unreachable: Whisper, kept loaded, hears instead", A.transcribe(f.name, "fr", []) == "Le maillet tombe.")
    A._whisper = None
finally:
    Path(f.name).unlink(missing_ok=True)
print("RESULT", "PASS" if all(results.values()) else "FAIL")
sys.exit(0 if all(results.values()) else 1)
