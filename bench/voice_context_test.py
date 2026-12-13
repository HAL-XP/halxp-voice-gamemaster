"""Alex, 4 Dec 2026 (solo game, family table): "le narrateur changeait de voix d'une phrase à l'autre", and « Golgoth, que fais-tu ? »
sounded "like a voice recorded in advance" (it was: the same cached file, played ten times). Each line now goes to ElevenLabs with the
speaker's previous line ("previous_text"), so the tone carries on, and a line said again in another context is its own recording.
No network: the request is caught, not sent. Usage: python bench/voice_context_test.py"""
import asyncio
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from server import tts  # noqa: E402

results, sent = {}, []


def check(name, ok, detail=""):
    results[name] = bool(ok)
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""), flush=True)


async def fake_eleven(text, voice, out, model, lang="fr", before=None):
    sent.append({"text": text, "model": model, "before": before})
    out.write_bytes(b"ID3fake")


tmp = Path(tempfile.mkdtemp())
tts.CACHE, tts._eleven, tts.level = tmp, fake_eleven, (lambda p, target=-16.0: False)
real_credential = tts.credential
tts.credential = lambda name: "test-key" if name == "ELEVENLABS_API_KEY" else real_credential(name)          # a copy without a key (the public one) tests the same
voices = tts.load_voices("fr", None)
voices["engine"] = "eleven"
tts.load_voices = lambda lang="fr", choices=None: voices          # noqa: E731
choices = {"v3": {"MJ": True, "pnj": True}}


async def main():
    a = await tts.synth("Golgoth, que fais-tu ?", "MJ", lang="fr", choices=choices, before="La porte grince et s'ouvre sur un escalier.")
    b = await tts.synth("Golgoth, que fais-tu ?", "MJ", lang="fr", choices=choices, before="Le gobelin recule en grognant.")
    c = await tts.synth("Golgoth, que fais-tu ?", "MJ", lang="fr", choices=choices, before="Le gobelin recule en grognant.")
    d = await tts.synth("[whispers] Approche.", "MJ", lang="fr", choices=choices, before="Le gobelin recule en grognant.")
    was = voices["eleven"].get("model")
    voices["eleven"]["model"] = "eleven_flash_v2_5" if was != "eleven_flash_v2_5" else "eleven_v4_turbo"
    try:
        e = await tts.synth("Golgoth, que fais-tu ?", "MJ", lang="fr", choices=choices, before="Le gobelin recule en grognant.")
    finally:
        voices["eleven"]["model"] = was
    return a, b, c, d, e

try:
    a, b, c, d, e = asyncio.run(main())
    check("the previous line goes with the request", sent and sent[0]["before"] == "La porte grince et s'ouvre sur un escalier.", str(sent[:1]))
    check("a plain narrator line goes to the steady model, not v3 (v3 drifted from line to line)", sent[0]["model"] != tts.EXPRESSIVE, sent[0]["model"])
    check("the same question after another line is a new recording", a != b and len(sent) >= 2)
    check("the same question after the same line is the same recording (no cost twice)", b == c)
    steady = voices["eleven"].get("model")
    if steady.startswith(tts.ACTS):
        check("a line acted with a tag stays on the table's model (v4 Turbo acts the tags), with its context", sent[-2]["model"] == steady and sent[-2]["before"], str(sent[-2]))
    else:
        check("a line acted by v3 (a tag) goes without context (v3 does not take it)", sent[-2]["model"] == tts.EXPRESSIVE and sent[-2]["before"] is None, str(sent[-2]))
    check("after a change of model the same line is recorded again (an old file would sound like another narrator)", e != c and sent[-1]["model"] != sent[1]["model"], str(sent[-1]))
finally:
    shutil.rmtree(tmp, ignore_errors=True)
print("RESULT", "PASS" if all(results.values()) else "FAIL")
sys.exit(0 if all(results.values()) else 1)
