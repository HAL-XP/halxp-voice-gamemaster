"""List French voices of the ElevenLabs shared library, to pick candidates for the table's audition page (web/voix.html).
Usage: python tools/voice_library.py            prints one line per voice (id, owner, name, gender, age, accent, tone, use, uses in a year)
The candidates kept for the audition are written by hand in data/voices_candidates.json."""
import json, sys
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from server import tts

ROOT = Path(__file__).resolve().parent.parent


def library(pages=4, **more):
    key = tts.credential("ELEVENLABS_API_KEY")
    out = []
    for page in range(pages):
        r = httpx.get("https://api.elevenlabs.io/v1/shared-voices", headers={"xi-api-key": key}, timeout=60,
                      params={"language": "fr", "page_size": 100, "page": page, "sort": "usage_character_count_1y", **more})
        r.raise_for_status()
        d = r.json()
        out += d.get("voices", [])
        if not d.get("has_more"):
            break
    return out


if __name__ == "__main__":
    voices = library()
    (ROOT / "runtime" / "voice_library.json").write_text(json.dumps(voices, ensure_ascii=False, indent=1), encoding="utf-8")
    for v in voices:
        print(" | ".join(str(x) for x in (v["voice_id"], v["public_owner_id"][:8], v["name"][:44], v.get("gender"), v.get("age"), v.get("accent"), v.get("descriptive"), v.get("use_case"),
                                           v.get("category"), v.get("usage_character_count_1y"), v.get("free_users_allowed"), v.get("rate"))))
