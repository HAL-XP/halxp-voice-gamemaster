"""Short sound effects for the table, generated through fal.ai (ElevenLabs sound effects), trimmed and levelled like the others.
Usage: python tools/gen_sfx.py [id ...]   with no id: every effect of the list that has no file yet. Output: audio/sfx/<id>.mp3
"""
import json, subprocess, sys, time, urllib.request
from pathlib import Path

from gen_art import cred

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "audio" / "sfx"
# id: (seconds, prompt, what the GM reads in its list of cues)
SOUNDS = {
    "fleche": (1.5, "a single arrow shot from a wooden longbow: bowstring twang then the arrow whistling away, close, dry, no reverb, no music", "Flèche décochée"),
    "fleche_impact": (1.0, "a single arrow hitting its target with a hard wooden thunk and a short quiver, close, dry, no music", "Flèche qui se plante"),
    "lame": (1.0, "a single fast sword swing ending in a sharp slicing hit on leather armour, close, dry, no music", "Coup de lame qui porte"),
    "rate": (0.8, "a single fast weapon swing missing its target: a clean air whoosh, close, dry, no impact, no music", "Coup dans le vide"),
    "bouclier": (1.0, "a single heavy weapon blow blocked by a metal shield: a loud dull clang, close, dry, no music", "Coup paré, métal contre métal"),
    "masse": (1.0, "a single heavy blunt mace blow landing on a body with a deep thud and a crack, close, dry, no music", "Coup de masse, choc sourd"),
    "griffe": (1.2, "a large beast swiping with its claws and snapping its jaws, a short fierce snarl, fantasy creature sound effect, close, dry, no music", "Griffes ou morsure d'une créature"),
    "blesse": (0.9, "a short effort grunt of a fighter taking a blow, single voice, close, dry, no music", "Grognement de douleur"),
    "chute": (1.3, "a heavy suit of armour falling onto a stone floor, one thud and a clatter of metal gear, close, dry, no music", "Corps qui s'effondre"),
    "magie_impact": (1.3, "a magic bolt striking its target: a crackling arcane burst with a short sizzle, fantasy sound effect, no music", "Sort qui frappe"),
    "soin": (1.8, "a gentle healing spell: a warm shimmering chime rising softly, fantasy sound effect, no melody", "Soin magique"),
    "critique": (1.6, "a critical hit sting for a fantasy game: a bright ringing sword shing, a deep powerful impact and a short sparkling shimmer, triumphant, no melody, no voice", "Vingt naturel, coup critique"),
    "echec_critique": (1.4, "a fumble sound for a failed dice roll in a fantasy game: a dull hollow wooden clunk followed by a short low descending tone, no voice, no melody", "Un naturel, échec critique"),
    "arbalete": (1.2, "a single crossbow shot: mechanical click and snap of the string, the bolt whizzing away, close, dry, no music", "Carreau d'arbalète tiré"),
}


def generate(name):
    seconds, prompt, _ = SOUNDS[name]
    body = {"text": prompt, "duration_seconds": max(0.5, seconds), "prompt_influence": 0.5, "output_format": "mp3_44100_128"}
    req = urllib.request.Request("https://fal.run/fal-ai/elevenlabs/sound-effects/v2", data=json.dumps(body).encode(),
                                 headers={"Authorization": f"Key {cred('FAL_KEY')}", "Content-Type": "application/json"})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=180) as r:
        res = json.load(r)
    raw = OUT / f"{name}.raw.mp3"
    raw.write_bytes(urllib.request.urlopen(res["audio"]["url"], timeout=120).read())
    # leading silence cut, short fade at the end, peak brought to the level of the other effects
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af",
                    "silenceremove=start_periods=1:start_threshold=-45dB,loudnorm=I=-16:TP=-1.5:LRA=11,afade=t=out:st=" + str(max(0.2, seconds - 0.15)) + ":d=0.15",
                    "-ar", "44100", "-b:a", "128k", str(OUT / f"{name}.mp3")], check=True)
    raw.unlink()
    print(f"{name}.mp3 {(OUT / f'{name}.mp3').stat().st_size // 1024} Ko in {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    for name in sys.argv[1:] or [n for n in SOUNDS if not (OUT / f"{n}.mp3").exists()]:
        generate(name)
