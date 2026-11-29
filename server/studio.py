"""Portrait studio: a player's own portrait, then its painted figurine, made on request from the character's species, class, sex and
a few words of the player. Tries are drafts (web/art/brouillon) until one is kept; a kept portrait joins the gallery (pj_perso_*.jpg)
and gets its figurine. Pictures come from fal.ai (FLUX, then TRELLIS); with DND_ART=off nothing leaves this PC and stand-ins are used,
for the tests. Only the description of the character is sent out: never a name."""
import base64, json, os, re, secrets, shutil, sys, threading, time, unicodedata, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ART = ROOT / "web" / "art"
DRAFTS = ART / "brouillon"
sys.path.insert(0, str(ROOT / "tools"))

FACE = (". circular token portrait for a tabletop RPG, head and shoulders, centered, dark neutral background, painterly digital illustration, "
        "muted teal and slate palette with warm lantern rim light, high detail, no text, no frame")
BODY = (", full-body character illustration, whole body visible from head to feet, standing, seen straight from the front, body and face square to the viewer, looking at the viewer, centered, "
         "realistic anatomy and natural lifelike proportions, small head, long legs, plain flat light grey background, soft even studio light, "
         "no pedestal, no text, realistic dark fantasy concept art, classic fantasy roleplaying rulebook illustration, detailed oil painting")
SPECIES = {            # key -> (words for the picture, height in metres of a man, of a woman)
    "humain": ("human", 1.8, 1.68), "elfe": ("elf with pointed ears", 1.8, 1.72), "demi elfe": ("half-elf with slightly pointed ears", 1.78, 1.68),
    "nain": ("dwarf, short broad and sturdy", 1.45, 1.4), "halfelin": ("halfling, small and slight, adult face", 1.25, 1.2),
    "gnome": ("gnome, very short, adult face", 1.25, 1.2), "drakeide": ("dragonborn with a scaled reptilian head and a tail", 2.0, 1.9),
    "orc": ("orc with grey-green skin and small tusks", 1.95, 1.85), "demi orc": ("half-orc with greyish skin and small tusks", 1.9, 1.8),
    "tieffelin": ("tiefling with horns and a tail", 1.8, 1.7), "aasimar": ("aasimar with a faint glow and luminous eyes", 1.82, 1.72),
    "goliath": ("goliath, very tall and muscular, grey skin with dark markings, bald", 2.3, 2.15),
}
CLASSES = {            # key -> (the face, the whole figure)
    "artificier": ("artificer, brass goggles on the forehead, leather tool harness", "artificer, leather apron and tool harness, a wrench in one hand and a small clockwork device in the other"),
    "barbare": ("barbarian, fur mantle, war paint", "barbarian, fur mantle, bare arms with war paint, a great axe in both hands"),
    "barde": ("bard, feathered hat, a lute neck over the shoulder", "bard, feathered hat, colourful doublet, playing a lute, a rapier at the belt"),
    "clerc": ("cleric, a holy symbol on a chain, chain coif", "cleric, chain mail under a tabard, a holy symbol on a chain, a mace in one hand and a shield on the arm"),
    "druide": ("druid, leaves and feathers in the hair, moss green cloak", "druid, moss green cloak of leaves and hides, a gnarled wooden staff, a sickle at the belt"),
    "ensorceleur": ("sorcerer, dark travelling coat with a high collar, a small ember of magic floating beside the face", "sorcerer, dark travelling coat, wild magic curling around one open hand"),
    "guerrier": ("fighter, steel gorget and pauldron", "fighter, plate and mail armour, a longsword in hand and a shield on the arm"),
    "magicien": ("wizard, robe with a high collar", "wizard, long robe, a wooden staff in one hand and an open spellbook in the other"),
    "moine": ("monk, simple saffron and grey wraps", "monk, simple saffron and grey wraps, barefoot, a quarterstaff held in a martial stance"),
    "occultiste": ("warlock, dark high-collared coat, one eye glowing faintly", "warlock, long dark high-collared coat, a thin rod in one hand, eerie light around the other hand"),
    "paladin": ("paladin, polished plate gorget with a sun emblem", "paladin, polished plate armour with a sun emblem, a cloak, a longsword in hand and a shield on the arm"),
    "rodeur": ("ranger, green hood pushed back, a bow over the shoulder", "ranger, green hooded cloak, leather armour, a longbow in hand and a quiver on the back"),
    "roublard": ("rogue, dark leather hood", "rogue, dark leather armour and hood, a dagger in each hand, ready stance"),
}
jobs: dict[str, dict] = {}
lock = threading.Lock()


def _key(text) -> str:
    text = unicodedata.normalize("NFD", str(text or "")).encode("ascii", "ignore").decode().lower()
    return " ".join(text.replace("-", " ").split())


def _words(text, limit=300) -> str:
    return re.sub(r"\s+", " ", str(text or "")).strip()[:limit]


def describe(species, cls, sex, details) -> dict:
    """The two descriptions (face, whole figure) and the height, from what the sheet says. Unknown words are passed as they are."""
    woman = _key(sex).startswith("f")
    kind, tall_m, tall_w = SPECIES.get(_key(species), (_words(species, 40) or "human", 1.8, 1.68))
    face, body = CLASSES.get(_key(cls), (_words(cls, 40) or "adventurer",) * 2)
    who = f"{'woman' if woman else 'man'}, {kind}"
    more = _words(details, 400)
    if more:                # the player's own words replace the usual look of the class: only its name and its gear stay
        trade = face.split(",")[0]
        return {"face": f"A {who}, {trade}, {more}", "body": f"a {who}, {trade}, {more}, {body.split(', ', 1)[-1]}", "h": tall_w if woman else tall_m}
    return {"face": f"A {who}, {face}", "body": f"a {who}, {body}", "h": tall_w if woman else tall_m}


def _fal(model, body, timeout=300) -> dict:
    import gen_art
    req = urllib.request.Request(f"https://fal.run/{model}", data=json.dumps(body).encode(),
                                 headers={"Authorization": f"Key {gen_art.cred('FAL_KEY')}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


def _picture(prompt, w, h, out: Path):
    res = _fal("fal-ai/flux/dev", {"prompt": prompt, "image_size": {"width": w, "height": h}, "num_images": 1, "enable_safety_checker": True}, 180)
    out.write_bytes(urllib.request.urlopen(res["images"][0]["url"], timeout=120).read())


def _full_body(face: Path, prompt, out: Path):
    """The same person from head to feet: drawn from the kept portrait so that the figurine looks like it; from words alone if that fails."""
    try:
        data = "data:image/jpeg;base64," + base64.b64encode(face.read_bytes()).decode()
        res = _fal("fal-ai/flux-pro/kontext", {"image_url": data, "aspect_ratio": "3:4", "num_images": 1,
                                                 "prompt": "Show this same person, same face, same hair and same clothes, from head to feet, standing square to the viewer and looking at the viewer, drawn with realistic anatomy, "
                                                           "natural proportions, a small head and long legs, never as a toy or a doll: " + prompt}, 240)
        out.write_bytes(urllib.request.urlopen(res["images"][0]["url"], timeout=120).read())
    except Exception:
        _picture(prompt, 768, 1024, out)


def _model(picture: Path, out: Path):
    data = "data:image/jpeg;base64," + base64.b64encode(picture.read_bytes()).decode()
    res = _fal("fal-ai/trellis", {"image_url": data, "texture_size": 1024, "mesh_simplify": 0.95}, 600)
    mesh = res.get("model_mesh") or res.get("model_glb")
    out.write_bytes(urllib.request.urlopen(mesh["url"], timeout=300).read())


def _offline() -> bool:
    return os.environ.get("DND_ART") == "off"


def _run(job, step):
    try:
        step()
    except Exception as e:
        job.update(etat="erreur", erreur=f"{type(e).__name__}: {e}"[:200])
    if job.get("ferme"):
        _clean(job)


def _draw(job):
    DRAFTS.mkdir(parents=True, exist_ok=True)
    n = len(job["essais"]) + 1
    out = DRAFTS / f"{job['id']}_{n}.jpg"
    if _offline():
        time.sleep(0.4)
        shutil.copy(ART / ("pj_guerriere.jpg" if n % 2 else "pj_guerrier.jpg"), out)
    else:
        _picture(job["texte"]["face"] + FACE, 512, 512, out)
    job["essais"].append(f"brouillon/{out.name}")           # the earlier tries stay, to go back to one of them
    job.update(etat="pret", choisi=n - 1)


def _point(job):
    """The map shows the figurine that is chosen now."""
    fig = job["figures"][job["figure_choisie"]]
    with lock:
        path = ART / "fig" / "index.json"
        index = json.loads(path.read_text(encoding="utf-8"))
        index[job["portrait"]] = {"file": fig["file"], "h": job["texte"]["h"], "turn": 0.0}
        path.write_text(json.dumps(index, ensure_ascii=False, indent=1), encoding="utf-8")


def _figure(job):
    stem = job["portrait"][3:-4]                                                 # pj_perso_ab12.jpg -> perso_ab12_3f9c ; pj_guerrier.jpg -> perso_x_guerrier_3f9c
    name = f"{stem if stem.startswith('perso_') else 'perso_x_' + stem}_{secrets.token_hex(2)}"          # its own name each time: a figurine made earlier is never written over
    body, glb = ART / f"fig_{name}.jpg", ART / "fig" / f"{name}_peint.glb"
    if _offline():
        time.sleep(0.4)
        shutil.copy(ART / "fig_guerrier.jpg", body)
        shutil.copy(ART / "fig" / "guerrier_peint.glb", glb)
    else:
        _full_body(ART / job["portrait"], job["texte"]["body"] + BODY, body)
        _model(body, glb)
    job["figures"].append({"image": body.name, "file": glb.name})
    job["figure_choisie"] = len(job["figures"]) - 1
    _point(job)
    job["etat"] = "fini"


def _start(job, step, state):
    job.update(etat=state, erreur=None)
    threading.Thread(target=_run, args=(job, lambda: step(job)), daemon=True).start()
    return public(job)


def public(job) -> dict:
    return {k: job.get(k) for k in ("id", "etat", "essais", "choisi", "portrait", "figures", "figure_choisie", "erreur")}


def create(species, cls, sex, details) -> dict:
    job = {"id": secrets.token_hex(4), "essais": [], "choisi": None, "figures": [], "figure_choisie": None, "texte": describe(species, cls, sex, details)}
    jobs[job["id"]] = job
    return _start(job, _draw, "portrait")


def redo(job, species, cls, sex, details) -> dict:
    """Another try, with the words as they are now. Before a portrait is kept it draws another portrait; after, another figurine."""
    if job["etat"] in ("portrait", "figurine"):
        return public(job)
    job["texte"] = describe(species, cls, sex, details)
    return _start(job, _figure, "figurine") if job.get("portrait") else _start(job, _draw, "portrait")


def refigure(portrait: str, species, cls, sex, details) -> dict | None:
    """Another figurine for a portrait that already exists (one of the gallery or one made here), from the sheet and the player's words.
    The figurine it has now stays first in the list, to go back to it."""
    if not re.fullmatch(r"pj_[A-Za-z0-9_-]+\.jpg", portrait or "") or not (ART / portrait).is_file():
        return None
    job = {"id": secrets.token_hex(4), "essais": [], "choisi": None, "figures": [], "figure_choisie": None, "portrait": portrait, "texte": describe(species, cls, sex, details)}
    with lock:
        now = json.loads((ART / "fig" / "index.json").read_text(encoding="utf-8")).get(portrait)
    if now:
        image = "fig_" + now["file"].removesuffix("_peint.glb") + ".jpg"
        job["figures"].append({"image": image if (ART / image).is_file() else portrait, "file": now["file"], "fixe": True})
        job["figure_choisie"] = 0
    jobs[job["id"]] = job
    return _start(job, _figure, "figurine")


def choose(job, n: int) -> dict:
    """Go back to an earlier try: of the portrait while none is kept, of the figurine after."""
    if job["etat"] in ("portrait", "figurine"):
        return public(job)
    if job.get("portrait"):
        if 0 <= n < len(job["figures"]):
            job["figure_choisie"] = n
            _point(job)
    elif 0 <= n < len(job["essais"]):
        job["choisi"] = n
    return public(job)


def keep(job) -> dict:
    """The chosen try becomes a portrait of the gallery, and its figurine is started."""
    if job.get("portrait") or job["etat"] != "pret" or job["choisi"] is None:
        return public(job)
    job["portrait"] = f"pj_perso_{job['id']}.jpg"
    shutil.copy(ART / job["essais"][job["choisi"]], ART / job["portrait"])
    return _start(job, _figure, "figurine")


def _clean(job):
    """What was tried and not chosen goes away: the drafts, and the figurines other than the one on the map."""
    for draft in job["essais"]:
        if (ART / draft).is_file():
            (ART / draft).unlink()
    for i, fig in enumerate(job["figures"]):
        if i != job["figure_choisie"] and not fig.get("fixe"):          # the one the portrait had before this visit is never thrown away
            for path in (ART / fig["image"], ART / "fig" / fig["file"]):
                if path.is_file():
                    path.unlink()
    jobs.pop(job["id"], None)


def drop(job):
    """The player closes the studio. Something still being made is cleaned when it ends."""
    job["ferme"] = True
    if job["etat"] not in ("portrait", "figurine"):
        _clean(job)
