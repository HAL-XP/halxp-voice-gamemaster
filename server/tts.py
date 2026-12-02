"""Speech for the table: one voice per speaker, cached by content hash.

Engines: "eleven" (ElevenLabs, paid, fastest), "edge" (Edge TTS, free cloud). The voice table lives in
data/voices.json so a voice can be changed without touching code.
"""
import asyncio
import hashlib
import shutil
import subprocess
import json
import re
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "audio_cache" / "tts"
VOICES_FILE = ROOT / "data" / "voices.json"
CRED_FILE = ROOT / ".credentials"


def credential(name: str) -> str | None:
    """Project .credentials first, then the PC-wide file (read only)."""
    for path in (CRED_FILE,):
        if not path.exists():
            continue
        for line in path.read_text(encoding="utf-8").splitlines():
            m = re.match(rf"\s*(?:export\s+)?{name}=[\"']?([^\"'\s]+)", line)
            if m:
                return m.group(1)
    return None


def load_voices(lang: str = "fr") -> dict:
    """The voice table of the table's language: data/voices.json (French), data/voices_<lang>.json for another one."""
    other = VOICES_FILE.with_name(f"voices_{lang}.json")
    return json.loads((other if lang != "fr" and other.exists() else VOICES_FILE).read_text(encoding="utf-8"))


def engine_in_use(voices: dict) -> str:
    """The engine the table really speaks with: ElevenLabs only when its key is there, Edge (free) otherwise. The GM's list of voices
    and every pick come from that engine's table, so a table without the key never gets a voice chosen in a list it cannot play
    (Reddit, 2 Dec: without the key, the voices fell back to a random Edge pick, an adult guard spoke with a little girl's voice)."""
    if voices["engine"] == "eleven" and not credential("ELEVENLABS_API_KEY"):
        return "edge"
    return voices["engine"]


def voice_for(speaker: str, voices: dict, chosen: str | None = None) -> dict:
    """Named speakers keep their voice. Any other character speaks with the voice the GM chose for it by name;
    without a choice it gets a stable pick among the ordinary voices of the pool (those not kept for a special use: a child's voice
    is given only when the GM asks for it)."""
    engine = engine_in_use(voices)
    table = voices[engine]
    if speaker in table["speakers"]:
        return table["speakers"][speaker]
    pool = table["pool"]
    if chosen:
        hit = next((v for v in pool if v.get("name", "").casefold() == chosen.strip().casefold()), None)
        if hit:
            return hit
    usual = [v for v in pool if not v.get("sur_demande")] or pool
    idx = int(hashlib.sha1(speaker.encode("utf-8")).hexdigest(), 16) % len(usual)
    return usual[idx]


def casting_section(lang: str = "fr") -> str:
    """For the GM's instructions: the voices a passing character can be given, by name."""
    voices = load_voices(lang)
    pool = [v for v in voices[engine_in_use(voices)]["pool"] if v.get("name") and v.get("genre")]
    if not pool:
        return ""
    lines = [f"- {v['name']} : {v['genre']}, {v['age']}, {v['ton']}" for v in pool]
    return ("# VOIX DES PERSONNAGES NON JOUEURS\n\nLes personnages nommés dans l'aventure ont déjà leur voix. Pour tout autre personnage qui parle, choisis sa voix dans cette liste "
            "selon son sexe, son âge et son caractère, et donne-la dans `[ETAT]` avec la clé `voix`, AVANT sa première ligne `[PNJ]` : "
            '`[ETAT] {"voix": {"Brunehaut": "Mamie Clo"}}`. Une voix choisie reste celle du personnage jusqu\'à la fin. Deux personnages d\'une même scène ne partagent pas une voix. '
            "Sans choix de ta part, une voix est tirée au hasard, sans tenir compte du sexe.\n\n" + "\n".join(lines))


def clean(text: str) -> str:
    text = re.sub(r"[*_`#]", "", text)
    text = re.sub(r"\b([Hh])m\b", r"\1mm", text)          # "Hm" is spelt out as the letters H, M by Edge voices; "Hmm" is heard as a hum
    return re.sub(r"\s+", " ", text).strip()


async def _edge(text: str, voice: dict, out: Path) -> None:
    import edge_tts
    com = edge_tts.Communicate(text, voice["voice"], rate=voice.get("rate", "+0%"), pitch=voice.get("pitch", "+0Hz"))
    await com.save(str(out))


async def _eleven(text: str, voice: dict, out: Path, model: str, lang: str = "fr") -> None:
    key = credential("ELEVENLABS_API_KEY")
    if not key:
        raise RuntimeError("ELEVENLABS_API_KEY absent de .credentials")
    body = {"text": text, "model_id": model}
    if "v2_5" in model:
        body["language_code"] = lang
    if voice.get("settings"):
        body["voice_settings"] = voice["settings"]
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice['voice']}?output_format=mp3_44100_128"
    async with httpx.AsyncClient(timeout=60) as client:
        r = await client.post(url, json=body, headers={"xi-api-key": key})
        r.raise_for_status()
        out.write_bytes(r.content)


def level(path: Path, target: float = -16.0) -> bool:
    """Bring a line of speech to the same loudness as the others: library voices differ by up to 20 dB, and a quiet NPC drowns under the ambience.

    Needs ffmpeg; without it the file is left as it is. Returns True when the file was rewritten."""
    exe = shutil.which("ffmpeg")
    if not exe or not path.exists():
        return False
    done = path.with_name(path.name + ".lvl.mp3")
    try:
        heard = subprocess.run([exe, "-hide_banner", "-f", "mp3", "-i", str(path), "-af", "ebur128=framelog=quiet", "-f", "null", "-"],
                               capture_output=True, timeout=30).stderr.decode("utf-8", "replace")
        found = re.findall(r"I:\s+(-?[\d.]+) LUFS", heard)
        if not found or abs(float(found[-1]) - target) <= 1.0:
            return False                                  # already at the right level, or too short to measure
        gain = max(-20.0, min(30.0, target - float(found[-1])))      # one fixed gain for the whole line, then a limiter against clipping
        run = subprocess.run([exe, "-hide_banner", "-loglevel", "error", "-y", "-f", "mp3", "-i", str(path), "-af", f"volume={gain:.1f}dB,alimiter=limit=0.89",
                              "-ar", "44100", "-b:a", "128k", "-f", "mp3", str(done)], capture_output=True, timeout=30)
        if run.returncode == 0 and done.exists() and done.stat().st_size > 0:
            done.replace(path)
            return True
    except (OSError, ValueError, subprocess.SubprocessError):
        pass
    done.unlink(missing_ok=True)
    return False


async def synth(text: str, speaker: str = "MJ", voice: dict | None = None, chosen: str | None = None, mood: str | None = None, lang: str = "fr") -> Path:
    """Return the audio file for this line, generating it if it is not cached. Falls back to Edge TTS.

    `voice` forces one voice of the table (the page that auditions them); otherwise the speaker's own."""
    text = clean(text)
    voices = load_voices(lang)
    engine = engine_in_use(voices)
    forced = voice is not None
    voice = voice or voice_for(speaker, voices, chosen)
    # "combat": faster and livelier, for everyone; "base": the narrator's everyday pace, a touch faster than the voice's own (data/voices.json)
    tuned = voices[engine].get(mood) if mood else (voices[engine].get("base") if speaker == "MJ" and not forced else None)
    if tuned:
        voice = {**voice, "settings": {**voice.get("settings", {}), **tuned}}
    key = hashlib.sha1(json.dumps([engine, voice["voice"], voice.get("rate"), voice.get("pitch"), text] + ([voice["settings"]] if voice.get("settings") else []),
                                  ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:20]
    CACHE.mkdir(parents=True, exist_ok=True)
    out = CACHE / f"{key}.mp3"
    if out.exists() and out.stat().st_size > 0:
        return out
    tmp = out.with_suffix(".part")
    try:
        if engine == "eleven":
            await _eleven(text, voice, tmp, voices["eleven"].get("model", "eleven_flash_v2_5"), lang)
        else:
            await _edge(text, voice, tmp)
    except Exception:
        if engine == "edge":
            raise
        fallback = voice_for(speaker, {**voices, "engine": "edge"})
        await _edge(text, fallback, tmp)
    await asyncio.to_thread(level, tmp)
    tmp.replace(out)
    return out


def cast() -> list[dict]:
    """Every voice the table can use, named speakers first, then the pool given to passing NPCs."""
    voices = load_voices()
    table = voices[engine_in_use(voices)]
    named = [{"role": who, "pool": False, **v} for who, v in table["speakers"].items()]
    return named + [{"role": "", "pool": True, **v} for v in table["pool"]]


CANDIDATES_FILE = ROOT / "data" / "voices_candidates.json"


def candidates() -> list[dict]:
    """Voices on trial for the coming campaigns (ElevenLabs library, picked with tools/voice_library.py): heard on the audition page only."""
    if load_voices()["engine"] != "eleven" or not CANDIDATES_FILE.exists():
        return []
    return json.loads(CANDIDATES_FILE.read_text(encoding="utf-8"))


async def warm_up() -> None:
    """Library voices take about 10 s on their first call: load every named voice before the game starts."""
    voices = load_voices()
    if engine_in_use(voices) != "eleven":
        return
    names = list(voices["eleven"]["speakers"])
    await asyncio.gather(*(synth("Bonsoir.", n) for n in names), return_exceptions=True)


if __name__ == "__main__":
    import sys
    print(asyncio.run(synth(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "MJ")))
