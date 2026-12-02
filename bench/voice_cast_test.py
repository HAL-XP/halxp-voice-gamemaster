"""Voices of passing NPCs, with and without an ElevenLabs key (Reddit feedback, 2 Dec 2026: on the free voices an adult guard spoke
with a little girl's voice, and "Hm" was spelt out as the letters H, M).

- without the key the table speaks Edge, and the GM's casting list is Edge's own (names it can really be given);
- every voice of each pool has a name, a gender, an age and a tone, so the GM can match a character;
- a child's voice is never drawn by chance, only given when the GM asks for it by name;
- "Hm" reaches the voice as "Hmm"; words that contain "hm" are left alone.
No network, no key, no model."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from server import tts  # noqa: E402

fails = []


def check(ok: bool, what: str) -> None:
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        fails.append(what)


real = tts.credential
try:
    tts.credential = lambda name: None          # a table without the ElevenLabs key
    for lang in ("en", "fr"):
        voices = tts.load_voices(lang)
        check(tts.engine_in_use(voices) == "edge", f"{lang}: no key, the table speaks Edge")
        pool = voices["edge"]["pool"]
        check(all(v.get("name") and v.get("genre") and v.get("age") and v.get("ton") for v in pool), f"{lang}: every Edge voice is labelled")
        section = tts.casting_section(lang)
        check(all(f"- {v['name']} :" in section for v in pool), f"{lang}: the GM's casting list is the Edge pool")
        names = [v["name"] for v in pool]
        check(len(names) == len(set(names)), f"{lang}: no two Edge voices share a name")
        men = [v for v in pool if v["genre"] in ("man", "homme") and not v.get("sur_demande")]
        women = [v for v in pool if v["genre"] in ("woman", "femme") and not v.get("sur_demande")]
        check(len(men) >= 4 and len(women) >= 4, f"{lang}: enough men and women to cast a scene ({len(men)} / {len(women)})")
        children = [v for v in pool if v["age"] in ("child", "enfant")]
        check(all(v.get("sur_demande") for v in children), f"{lang}: a child's voice is only given on demand")
        drawn = {tts.voice_for(f"Guard {i}", voices)["voice"] for i in range(400)}
        check(not drawn & {v["voice"] for v in children}, f"{lang}: 400 unnamed speakers, none gets a child's voice")
        for v in pool:
            got = tts.voice_for("Somebody", voices, v["name"])
            if got["voice"] != v["voice"]:
                check(False, f"{lang}: the GM's choice {v['name']} is the voice given")
                break
        else:
            check(True, f"{lang}: each voice the GM names is the one it gets")
    tts.credential = lambda name: "key" if name == "ELEVENLABS_API_KEY" else None
    check(tts.engine_in_use(tts.load_voices("en")) == "eleven", "with the key, the table speaks ElevenLabs")
finally:
    tts.credential = real

check(tts.clean("Hm, hm. The gate.") == "Hmm, hmm. The gate.", "'Hm' becomes 'Hmm' for the voice")
check(tts.clean("Them? Hmm. Ohm.") == "Them? Hmm. Ohm.", "words containing 'hm' are left alone")

print("RESULT", "FAIL" if fails else "PASS")
sys.exit(1 if fails else 0)
