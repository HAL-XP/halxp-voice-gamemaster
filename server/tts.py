"""Speech for the table: one voice per speaker, cached by content hash.

Engines: "eleven" (ElevenLabs, paid, fastest), "edge" (Edge TTS, free cloud). The voice table lives in
data/voices.json so a voice can be changed without touching code.
"""
import asyncio
import hashlib
import shutil
import subprocess
import json
import os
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
        try:          # a file one may not read (another user's home on a server) is a file one does not have
            text = path.read_text(encoding="utf-8")
        except OSError:
            continue
        for line in text.splitlines():
            m = re.match(rf"\s*(?:export\s+)?{name}=[\"']?([^\"'\s]+)", line)
            if m:
                return m.group(1)
    return None


def load_voices(lang: str = "fr", choices: dict | None = None) -> dict:
    """The voice table of the table's language: data/voices.json (French), data/voices_<lang>.json for another one; with the table's
    own choices over it when given (apply_choices)."""
    other = VOICES_FILE.with_name(f"voices_{lang}.json")
    voices = json.loads((other if lang != "fr" and other.exists() else VOICES_FILE).read_text(encoding="utf-8"))
    return apply_choices(voices, choices, lang) if choices else voices


ENGINES = ("edge", "eleven")


def apply_choices(voices: dict, choices: dict, lang: str) -> dict:
    """The table's choices from Settings → Voices (the table's voix_choix.json):
    {"engine": "edge" | "eleven", "<lang>": {"<engine>": {"speakers": {role: pool voice name}, "off": [pool voice names],
    "desc": {pool voice name: the table's own description}}}}.
    The engine chosen (ElevenLabs still needs its key, engine_in_use); a named role (the narrator "MJ" first) given a voice of the pool,
    that voice then left out of the pool so no passing character shares it; the voices turned off left out of the pool (never all)."""
    out = json.loads(json.dumps(voices))
    if choices.get("engine") in ENGINES:
        out["engine"] = choices["engine"]
    engine = engine_in_use(out)
    mine = ((choices.get(lang) or {}).get(engine) or {})
    table = out[engine]
    by_name = {v["name"]: v for v in table["pool"] if v.get("name")}
    taken = set()
    for role, name in (mine.get("speakers") or {}).items():
        if role in table["speakers"] and name in by_name:
            table["speakers"][role] = dict(by_name[name])
            taken.add(name)
    off = set(mine.get("off") or []) | taken
    table["pool"] = [v for v in table["pool"] if v.get("name") not in off] or table["pool"]
    for v in table["pool"]:                          # the table's own words for a voice, which the GM casts by
        said = str((mine.get("desc") or {}).get(v.get("name"), "")).strip()
        if said:
            v["description"] = said
    return out


def traits(v: dict) -> str:
    """A voice as its platform describes it (gender, age, tone): what the table reads first and may rewrite."""
    return ", ".join(x for x in (v.get("genre"), v.get("age"), v.get("ton")) if x)


SAMPLES = {          # what each voice says on the Voices panel, in the table's language
    "fr": {"MJ": "La brume monte du port, et quelque part sous vos pieds, quelque chose gratte.",
           "pool": ["Halte ! Personne ne passe sans l'accord du capitaine.", "Trois pièces d'argent la nuit, la soupe est comprise.",
                    "J'ai vu des lanternes dans la crique, mais je n'ai rien dit à personne.", "Vous cherchez des ennuis, étrangers ? Vous êtes au bon endroit.",
                    "Ah, de mon temps, la marée ne montait pas si haut, ça non.", "Prenez ce que vous voulez, mais laissez-moi la vie sauve !"]},
    "en": {"MJ": "Mist rises from the harbour, and somewhere beneath your feet, something is scratching.",
           "pool": ["Halt! Nobody passes without the captain's word.", "Three silver a night, and the soup comes with it.",
                    "I saw lanterns down in the cove, but I told no one.", "Looking for trouble, strangers? You've come to the right place.",
                    "Ah, in my day the tide never came up this high, no sir.", "Take whatever you want, just let me live!"]},
}


def sample_line(lang: str, who: str) -> str:
    lines = SAMPLES["en" if lang == "en" else "fr"]
    if who in lines:
        return lines[who]
    return lines["pool"][int(hashlib.sha1(who.encode("utf-8")).hexdigest(), 16) % len(lines["pool"])]


def setup(lang: str, choices: dict) -> dict:
    """What Settings → Voices shows: the engine in use and whether ElevenLabs can be chosen (its key), the narrator with the voice
    chosen for it ("" = its own), and every voice of the pool with its traits, on or off. Never the adventure's named characters."""
    raw = load_voices(lang)
    wanted = choices.get("engine") if choices.get("engine") in ENGINES else raw["engine"]
    engine = engine_in_use({**raw, "engine": wanted})
    mine = (choices.get(lang) or {}).get(engine) or {}
    speakers, off, desc = mine.get("speakers") or {}, set(mine.get("off") or []), mine.get("desc") or {}
    table = raw[engine]
    names = {v.get("name") for v in table["pool"]}
    roles = [{"role": r, "voice": speakers.get(r, "") if speakers.get(r) in names else "", "default": v.get("name") or v["voice"],
              **{k: v.get(k, "") for k in ("genre", "age", "ton")}} for r, v in table["speakers"].items() if r == "MJ"]          # only the narrator:
    # the adventure's named characters are its secret (Alex, 2 Dec: their names on the panel spoil the story)
    held = {r["voice"]: r["role"] for r in roles if r["voice"]}
    pool = [{"name": v["name"], "genre": v.get("genre", ""), "age": v.get("age", ""), "ton": v.get("ton", ""), "on": v["name"] not in off,
             "child": bool(v.get("sur_demande")), "role": held.get(v["name"], ""), "default": traits(v), "description": str(desc.get(v["name"], ""))}
            for v in table["pool"] if v.get("name")]
    v3 = {"MJ": True, "pnj": True, **((choices or {}).get("v3") or {})}
    return {"engine": engine, "wanted": wanted, "eleven_key": bool(credential("ELEVENLABS_API_KEY")), "lang": lang, "roles": roles, "pool": pool, "v3": v3}


def setup_voice(lang: str, engine: str, who: str) -> dict | None:
    """The voice a sample of the panel plays: a voice of the pool by its name, or the narrator's own ("MJ")."""
    table = load_voices(lang)[engine]
    hit = next((v for v in table["pool"] if v.get("name") == who), None)
    return hit or (table["speakers"].get("MJ") if who == "MJ" else None)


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


def casting_section(lang: str = "fr", choices: dict | None = None) -> str:
    """For the GM's instructions: the voices a passing character can be given, by name."""
    voices = load_voices(lang, choices)
    pool = [v for v in voices[engine_in_use(voices)]["pool"] if v.get("name") and (v.get("description") or v.get("genre"))]
    if not pool:
        return ""
    lines = [f"- {v['name']} : {v.get('description') or traits(v)}" for v in pool]          # the table's words when it wrote some (Settings → Voices)
    return ("# VOIX DES PERSONNAGES NON JOUEURS\n\nLes personnages nommés dans l'aventure ont déjà leur voix. Pour tout autre personnage qui parle, choisis sa voix dans cette liste "
            "d'après sa description (sexe, âge, caractère, ce que la table en dit), et donne-la dans `[ETAT]` avec la clé `voix`, AVANT sa première ligne `[PNJ]` : "
            '`[ETAT] {"voix": {"Brunehaut": "Mamie Clo"}}`. Une voix choisie reste celle du personnage jusqu\'à la fin. Deux personnages d\'une même scène ne partagent pas une voix. '
            "Sans choix de ta part, une voix est tirée au hasard, sans tenir compte du sexe.\n\n" + "\n".join(lines))


TAG = re.compile(r"\[[a-z][a-z' -]{1,29}\]")          # an audio tag of Eleven v3, lower-case English: [whispers], [laughs], [angry]...


def strip_tags(text: str) -> str:
    """The text without its audio tags: what a screen shows, and what a voice that cannot act them reads."""
    text = re.sub(r"\s*" + TAG.pattern + r"(?=[.,…])", "", text)          # "Enfin [sighs]." -> "Enfin." (French spaces before ! ? : stay)
    return re.sub(r"\s{2,}", " ", TAG.sub("", text)).strip()


EXPRESSIVE = "eleven_v3"          # the model that acts the tags when the table's own model cannot (Flash, Multilingual v2)
ACTS = ("eleven_v3", "eleven_v4")          # models that act the tags themselves: v4 and v4 Turbo play every line, acted or not (Alex, 13 Dec 2026)


def acts_tags(voices: dict, engine: str, speaker: str = "MJ", choices: dict | None = None) -> bool:
    """Eleven v3 plays the tags (a whisper, a laugh); Flash and Edge would read them out. Per the table's choice in Settings → Voices
    ("v3": {"MJ": narrator, "pnj": the other characters}), both on unless turned off (Alex, 3 Dec 2026)."""
    if engine != "eleven":
        return False
    v3 = {"MJ": True, "pnj": True, **((choices or {}).get("v3") or {})}
    return bool(v3["MJ" if speaker == "MJ" else "pnj"])


def clean(text: str) -> str:
    text = re.sub(r"[*_`#]", "", text)
    text = re.sub(r"\b([Hh])m\b", r"\1mm", text)          # "Hm" is spelt out as the letters H, M by Edge voices; "Hmm" is heard as a hum
    return re.sub(r"\s+", " ", text).strip()


async def _edge(text: str, voice: dict, out: Path) -> None:
    import edge_tts
    com = edge_tts.Communicate(text, voice["voice"], rate=voice.get("rate", "+0%"), pitch=voice.get("pitch", "+0Hz"))
    await com.save(str(out))


# ElevenLabs takes only so many lines at once (Starter plan: 3); the rest were refused ("concurrent_limit_exceeded") and fell back to
# Edge, so the narrator changed voice from one sentence to the next (Alex, 3 Dec 2026). The lines of a reply wait their turn instead.
ELEVEN_AT_ONCE = max(1, int(os.environ.get("DND_ELEVEN_CONCURRENT", "3")))
_eleven_gates: dict[int, asyncio.Semaphore] = {}


def _gate() -> asyncio.Semaphore:          # one per event loop (the server has one; scripts and tests may run several)
    loop = id(asyncio.get_running_loop())
    if loop not in _eleven_gates:
        _eleven_gates.clear()
        _eleven_gates[loop] = asyncio.Semaphore(ELEVEN_AT_ONCE)
    return _eleven_gates[loop]


async def _eleven(text: str, voice: dict, out: Path, model: str, lang: str = "fr", before: str | None = None) -> None:
    key = credential("ELEVENLABS_API_KEY")
    if not key:
        raise RuntimeError("ELEVENLABS_API_KEY absent de .credentials")
    body = {"text": text, "model_id": model}
    if "v2_5" in model or "v4" in model:
        body["language_code"] = lang
    if voice.get("settings"):
        body["voice_settings"] = voice["settings"]
    if before and not model.startswith("eleven_v3"):          # the line before, for the tone to carry on (v3 does not take it)
        body["previous_text"] = before
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice['voice']}?output_format=mp3_44100_128"
    async with _gate(), httpx.AsyncClient(timeout=60) as client:
        for wait in (0.6, 1.5, 3.0, None):          # still refused for too many at once (another table, the auditions): a moment, then again
            r = await client.post(url, json=body, headers={"xi-api-key": key})
            if r.status_code != 429 or wait is None:
                break
            await asyncio.sleep(wait)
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


async def synth(text: str, speaker: str = "MJ", voice: dict | None = None, chosen: str | None = None, mood: str | None = None, lang: str = "fr",
                choices: dict | None = None, engine: str | None = None, before: str | None = None) -> Path:
    """Return the audio file for this line, generating it if it is not cached. Falls back to Edge TTS.

    `voice` forces one voice of the table (the page that auditions them), `engine` the engine it belongs to; otherwise the speaker's
    own, with the table's `choices` (apply_choices). `before`: the speaker's previous line, sent to ElevenLabs so that each line goes on
    in the same tone instead of starting afresh (Alex, 4 Dec 2026: the narrator changed voice from one line to the next, and a question
    said again, « Golgoth, que fais-tu ? », came back as the very same recording). A line with its context is its own recording."""
    text = clean(text)
    voices = load_voices(lang, choices)
    engine = engine if engine in ENGINES and voice is not None else engine_in_use(voices)
    forced = voice is not None
    voice = voice or voice_for(speaker, voices, chosen)
    # "combat": faster and livelier, for everyone; "base": the narrator's everyday pace, a touch faster than the voice's own (data/voices.json)
    tuned = voices[engine].get(mood) if mood else (voices[engine].get("base") if speaker == "MJ" and not forced else None)
    if tuned:
        voice = {**voice, "settings": {**voice.get("settings", {}), **tuned}}
    # v3 only for a line that has a tag to act: it changes its timbre from one recording to the next and cannot take the line before,
    # so a whole narration in v3 sounded like a new narrator every sentence (Alex, 4 Dec 2026); the rest stays on the steady model
    tagged = acts_tags(voices, engine, speaker, choices) and bool(TAG.search(text))
    if not tagged:
        text = strip_tags(text)
    steady = voices["eleven"].get("model", "eleven_flash_v2_5") if engine == "eleven" else None
    acted = steady if steady and steady.startswith(ACTS) else EXPRESSIVE          # v4 Turbo acts the tags itself: one model, one voice, half v3's price
    if tagged and acted.startswith("eleven_v3"):          # v3 takes only three stabilities
        st = dict(voice.get("settings", {}))
        if "stability" in st:
            st["stability"] = min((0.0, 0.5, 1.0), key=lambda x: abs(x - float(st["stability"])))
        voice = {**voice, "settings": st} if st else voice
    model = acted if tagged else steady
    before = strip_tags(clean(before))[-300:] if before and engine == "eleven" and not (model or "").startswith("eleven_v3") else None
    # the model is in the key: after a change of model a line kept from the old one would sound like another narrator (Alex, 4 Dec 2026)
    key = hashlib.sha1(json.dumps([engine, voice["voice"], voice.get("rate"), voice.get("pitch"), text] + ([voice["settings"]] if voice.get("settings") else [])
                                  + ([before] if before else [])
                                  + ([model] if engine == "eleven" else []),
                                  ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:20]
    CACHE.mkdir(parents=True, exist_ok=True)
    out = CACHE / f"{key}.mp3"
    if out.exists() and out.stat().st_size > 0:
        return out
    tmp = out.with_suffix(".part")
    try:
        if engine == "eleven":
            await _eleven(text, voice, tmp, model, lang, before)
        else:
            await _edge(text, voice, tmp)
    except Exception as e:
        if engine == "edge":
            raise
        # ElevenLabs out of reach: Edge says this line, kept under Edge's own name, so the next time it is ElevenLabs' again
        print(f"[tts] ElevenLabs refused a line ({str(e)[:120]}): Edge for this one", flush=True)
        fallback = voice_for(speaker, {**voices, "engine": "edge"})
        plain = strip_tags(text)
        alt = CACHE / (hashlib.sha1(json.dumps(["edge", fallback["voice"], fallback.get("rate"), fallback.get("pitch"), plain],
                                               ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:20] + ".mp3")
        if alt.exists() and alt.stat().st_size > 0:
            tmp.unlink(missing_ok=True)
            return alt
        await _edge(plain, fallback, tmp)
        out = alt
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
