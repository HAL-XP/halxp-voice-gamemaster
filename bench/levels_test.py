"""No server, no browser: every class and every subclass the table offers, levelled from 1 to 20 through the rules the level-up and
the screens use (web/levels.js, run by node through bench/levels_harness.js, and the server's Table.attacks_allowed), checked against
the rules at the key levels (DND-gxd, Alex 15 Dec 2026: « que tous les effets/bonus soient bien pris en compte pour toutes les classes,
sous-classes »; « il faut que ça marche pour les règles open sources et les règles des livres »).

Both modes: the books (the family table: every subclass of the table's books) and the free rules (DND_CONTENT=srd: the files as
server/content.py sorts them; only the SRD 5.2.1's classes and subclasses, and none of the books' names).
The expected numbers are written here from the rules (SRD 5.2.1 class tables; the 2024 Player's Handbook for the book subclasses),
not read back from the data under test. Usage: python bench/levels_test.py"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.setdefault("DND_TTS", "off")
os.environ.setdefault("DND_LIGHTS", "off")
from server import content  # noqa: E402
from server.app import Table  # noqa: E402

WEB = ROOT / "web"
results = {}


def check(name, ok, detail=""):
    results[name] = bool(ok)
    print(("PASS " if ok else "FAIL ") + name + (f" — {detail}" if detail else ""), flush=True)


prof = lambda l: 2 + (l - 1) // 4
FULL = {1: [2], 2: [3], 3: [4, 2], 4: [4, 3], 5: [4, 3, 2], 6: [4, 3, 3], 7: [4, 3, 3, 1], 8: [4, 3, 3, 2], 9: [4, 3, 3, 3, 1], 10: [4, 3, 3, 3, 2],
        11: [4, 3, 3, 3, 2, 1], 12: [4, 3, 3, 3, 2, 1], 13: [4, 3, 3, 3, 2, 1, 1], 14: [4, 3, 3, 3, 2, 1, 1], 15: [4, 3, 3, 3, 2, 1, 1, 1],
        16: [4, 3, 3, 3, 2, 1, 1, 1], 17: [4, 3, 3, 3, 2, 1, 1, 1, 1], 18: [4, 3, 3, 3, 3, 1, 1, 1, 1], 19: [4, 3, 3, 3, 3, 2, 1, 1, 1], 20: [4, 3, 3, 3, 3, 2, 2, 1, 1]}
HALF = {1: [2], 2: [2], 3: [3], 4: [3], 5: [4, 2], 6: [4, 2], 7: [4, 3], 8: [4, 3], 9: [4, 3, 2], 10: [4, 3, 2], 11: [4, 3, 3], 12: [4, 3, 3],
        13: [4, 3, 3, 1], 14: [4, 3, 3, 1], 15: [4, 3, 3, 2], 16: [4, 3, 3, 2], 17: [4, 3, 3, 3, 1], 18: [4, 3, 3, 3, 1], 19: [4, 3, 3, 3, 2], 20: [4, 3, 3, 3, 2]}
PACT = {l: (1 if l == 1 else 2 if l < 11 else 3 if l < 17 else 4, min(5, (l + 1) // 2)) for l in range(1, 21)}
THIRD = {3: [2], 4: [3], 7: [4, 2], 10: [4, 3], 13: [4, 3, 2], 16: [4, 3, 3], 19: [4, 3, 3, 1]}
CASTERS = {"Barde": FULL, "Clerc": FULL, "Druide": FULL, "Ensorceleur": FULL, "Magicien": FULL, "Paladin": HALF, "Rôdeur": HALF}
SCORES = {"FOR": 16, "DEX": 14, "CON": 12, "INT": 10, "SAG": 18, "CHA": 8}          # the harness's sample character
MOD = {k: (v - 10) // 2 for k, v in SCORES.items()}
upto = lambda table, l: next((table[k] for k in sorted(table, reverse=True) if k <= l), None)
# What the subclasses of the table's books do, as expected numbers: kept beside the test in a file of the family's copy only (the public
# copy names no subclass outside the SRD). Without it the books mode is not run.
BOOKS_FILE = ROOT / "bench" / "levels_livres.json"
BK = json.loads(BOOKS_FILE.read_text(encoding="utf-8")) if BOOKS_FILE.exists() else {}
EMPTY = {"sauvegardes": {}, "initiative_sag": [], "avantage_initiative": [], "vitesse_3": {}, "ca_cha": {}, "ressources": {}, "incantation": {},
         "attaques_2": {}, "bonus_1": {}, "choix": {}, "expertises": {}}
BK = {**EMPTY, **BK}
CASTERS.update({c: HALF for c in BK.get("demi_lanceurs", [])})
lvl_up = lambda table, l: {int(k): v for k, v in table.items()} and upto({int(k): v for k, v in table.items()}, l)


def mode_dir(free: bool) -> Path:
    d = Path(tempfile.mkdtemp(prefix="levels_"))
    for name in ("class_mechanics", "class_levels", "subclass_levels", "options"):
        data = content.filtered(name, WEB, free=free) if free else None
        data = data if data is not None else json.loads((WEB / f"{name}.json").read_text(encoding="utf-8"))
        (d / f"{name}.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    return d


def run(free: bool) -> tuple[dict, dict]:
    d = mode_dir(free)
    try:
        p = subprocess.run(["node", str(ROOT / "bench" / "levels_harness.js"), str(d)], capture_output=True, text=True, encoding="utf-8", timeout=120)
        if p.returncode:
            raise RuntimeError(p.stderr[-800:])
        data = {n: json.loads((d / f"{n}.json").read_text(encoding="utf-8")) for n in ("class_levels", "subclass_levels", "options")}
        return json.loads(p.stdout), data
    finally:
        shutil.rmtree(d, ignore_errors=True)


def sheet_text(cls: str, sub: str, level: int, data: dict) -> dict:
    """The sheet as the level-up writes it (web/app.js classFacts): the class line with every feature so far (an upgraded one replaces
    its earlier form), the subclass lines with their effects, the cards."""
    rows, subs = data["class_levels"]["classes"][cls], data["subclass_levels"]["sous_classes"]
    feats = []
    base = lambda x: re.sub(r" \(.*\)$", "", x)
    for l in range(1, level + 1):
        for x in rows[str(l)]["capacites"]:
            i = next((k for k, y in enumerate(feats) if base(y) == base(x)), None)
            if i is None:
                feats.append(x)
            else:
                feats[i] = x
    lines = [f"{cls} niveau {level} : {', '.join(feats)}"]
    cards = [{"nom": f} for f in feats if f not in ("Sous-classe", "Capacité de sous-classe", "Amélioration de caractéristique", "Faveur épique")]
    if sub and sub in subs:
        for l in range(1, level + 1):
            for n, effect in subs[sub]["niveaux"].get(str(l), []):
                lines.append(f"{n} ({sub}) : {effect}")
                cards.append({"nom": n})
    return {"nom": "X", "classe": cls, "sous_classe": sub, "niveau": level, "capacites": "\n".join(lines), "capacites_liste": cards, "attaques": []}


class Fake:          # Table.attacks_allowed on one sheet, without a table
    BONUS_ATTACK = Table.BONUS_ATTACK
    features_text = staticmethod(Table.features_text)
    feature_numbers = staticmethod(Table.feature_numbers)

    def __init__(self, sheet):
        self.sheet = sheet

    def sheet_of(self, name):
        return self.sheet


def expected_attacks(cls: str, sub: str, l: int) -> int:
    n = 1
    if cls in ("Barbare", "Guerrier", "Moine", "Paladin", "Rôdeur") and l >= 5:
        n = 2
    if cls == "Guerrier":
        n = 4 if l >= 20 else 3 if l >= 11 else n
    if sub in BK["attaques_2"] and l >= BK["attaques_2"][sub]:
        n = 2
    bonus = 0
    if cls == "Moine":
        bonus = 3 if l >= 10 else 2 if l >= 2 else 1          # Martial Arts, Flurry of Blows (two strikes; three with Heightened Focus)
    if sub in BK["bonus_1"] and l >= BK["bonus_1"][sub]:
        bonus = max(bonus, 1)
    return n + bonus


def check_mode(free: bool) -> None:
    tag = "srd" if free else "livres"
    out, data = run(free)
    classes = {c["nom"]: c for c in data["options"]["classes"]}
    subs_data = data["subclass_levels"]["sous_classes"]
    book_subs = {k for k, v in json.loads((WEB / "subclass_levels.json").read_text(encoding="utf-8"))["sous_classes"].items() if not v.get("srd") or v.get("livre")}
    print(f"--- mode {tag}: {len(classes)} classes, {sum(len(c.get('sous_classes', [])) for c in classes.values())} sous-classes", flush=True)

    # what each mode holds
    if free:
        whole = json.loads((WEB / "options.json").read_text(encoding="utf-8"))["classes"]
        check(f"{tag}: only the free classes, 12 of them", not any(c.get("livre") and c["nom"] in classes for c in whole) and len(classes) == 12, str(list(classes)))
        leak = sorted(book_subs & (set(subs_data) | {s["nom"] for c in classes.values() for s in c.get("sous_classes", [])} | set(out["sous_classes"])))
        check(f"{tag}: no subclass of the books in the lists nor in the rules of the features", not leak, str(leak))
        text = json.dumps(out, ensure_ascii=False)
        check(f"{tag}: the computed sheets name no book subclass", not any(n in text for n in book_subs), str([n for n in book_subs if n in text][:5]))
        check(f"{tag}: one subclass per class (the SRD's)", all(len(c.get("sous_classes", [])) == 1 for c in classes.values()))
    else:
        check(f"{tag}: 13 classes and every subclass with its features", len(classes) == 13 and all(s["nom"] in subs_data for c in classes.values() for s in c.get("sous_classes", [])))

    bad = {}
    def fail(key, why):
        bad.setdefault(key, []).append(why)

    for key, rows in out["classes"].items():
        cls, _, sub = key.partition(" / ")
        c = classes[cls]
        for r in rows:
            l = r["niveau"]
            s = sub if l >= 3 else ""
            # spell slots of the class table
            cl = data["class_levels"]["classes"][cls][str(l)]
            slots = [cl["emplacements"].get(str(n), 0) for n in range(1, 10)]
            if cls in CASTERS and slots[:len(CASTERS[cls][l])] != CASTERS[cls][l]:
                fail(key, f"emplacements niveau {l} : {slots} au lieu de {CASTERS[cls][l]}")
            if cls == "Occultiste":
                n, top = PACT[l]
                if cl["emplacements"] != {str(top): n}:
                    fail(key, f"magie de pacte niveau {l} : {cl['emplacements']} au lieu de {n} de niveau {top}")
            # saving throws
            want = set(c["sauvegardes"])
            if cls == "Moine" and l >= 14:
                want = {"FOR", "DEX", "CON", "INT", "SAG", "CHA"}
            if cls == "Roublard" and l >= 15:
                want |= {"SAG", "CHA"}
            if s in BK["sauvegardes"] and l >= BK["sauvegardes"][s][0]:
                want |= set(BK["sauvegardes"][s][1])
            if set(r["sauvegardes"]) != want:
                fail(key, f"sauvegardes niveau {l} : {r['sauvegardes']} au lieu de {sorted(want)}")
            aura = max(1, MOD["CHA"]) if cls == "Paladin" and l >= 6 else 0
            if r["bonus_sauvegardes"] != aura:
                fail(key, f"aura de protection niveau {l} : {r['bonus_sauvegardes']} au lieu de {aura}")
            # skills: Jack of All Trades on a skill without proficiency (Histoire, INT 10), Thaumaturge on Religion
            hist = MOD["INT"] + (prof(l) // 2 if cls == "Barde" and l >= 2 else 0)
            if r["histoire"] != hist:
                fail(key, f"Histoire niveau {l} : {r['histoire']} au lieu de {hist}")
            rel = hist + (max(1, MOD["SAG"]) if cls == "Clerc" else 0)
            if r["religion"] != rel:
                fail(key, f"Religion (Thaumaturge) niveau {l} : {r['religion']} au lieu de {rel}")
            if r["perception"] != MOD["SAG"] + prof(l):
                fail(key, f"Perception niveau {l} : {r['perception']}")
            if r["plancher_perception"] != (10 if cls == "Roublard" and l >= 7 else 0):
                fail(key, f"talent fiable niveau {l} : {r['plancher_perception']}")
            # advantage, initiative, critical hits
            adv = set()
            if cls == "Barbare" and l >= 2:
                adv.add("sauvegarde:DEX")
            if (cls == "Barbare" and l >= 7) or ((s == "Champion" or s in BK["avantage_initiative"]) and l >= 3):
                adv.add("initiative")
            if s == "Champion" and l >= 3:
                adv.add("competence:Athlétisme")
            if set(r["avantage"]) != adv:
                fail(key, f"avantage niveau {l} : {r['avantage']} au lieu de {sorted(adv)}")
            ini = MOD["SAG"] if s in BK["initiative_sag"] and l >= 3 else 0
            if r["initiative"] != ini:
                fail(key, f"initiative niveau {l} : +{r['initiative']} au lieu de +{ini}")
            crit = 18 if s == "Champion" and l >= 15 else 19 if s == "Champion" and l >= 3 else 20
            if r["critique"] != crit:
                fail(key, f"critique niveau {l} : {r['critique']} au lieu de {crit}")
            # speed (metres) bare, in Heavy armour, in Light armour
            nu = (3 if cls == "Barbare" and l >= 5 else 0) + ({2: 3, 6: 4.5, 10: 6, 14: 7.5, 18: 9}[max(k for k in (2, 6, 10, 14, 18) if k <= l)] if cls == "Moine" and l >= 2 else 0) \
                + (3 if s in BK["vitesse_3"] and l >= BK["vitesse_3"][s] else 0)
            lourde = (3 if s in BK["vitesse_3"] and l >= BK["vitesse_3"][s] else 0)
            legere = (3 if cls == "Barbare" and l >= 5 else 0) + lourde
            if (r["vitesse"]["nu"], r["vitesse"]["lourde"], r["vitesse"]["legere"]) != (nu, lourde, legere):
                fail(key, f"vitesse niveau {l} : {r['vitesse']} au lieu de nu {nu}, lourde {lourde}, légère {legere}")
            # Armor Class without armour (no shield / with a shield)
            ca = []
            if cls == "Barbare":
                ca.append((10 + MOD["DEX"] + MOD["CON"], True))
            if cls == "Moine":
                ca.append((10 + MOD["DEX"] + MOD["SAG"], False))
            if l >= 3 and s == "Sorcellerie draconique":
                ca.append((10 + MOD["DEX"] + MOD["CHA"], True))
            if l >= 3 and s in BK["ca_cha"]:
                ca.append((10 + MOD["DEX"] + MOD["CHA"], BK["ca_cha"][s]))
            want_ca = {"nu": max([x for x, _ in ca], default=None), "bouclier": max([x for x, ok in ca if ok], default=None)}
            if r["ca"] != want_ca:
                fail(key, f"CA sans armure niveau {l} : {r['ca']} au lieu de {want_ca}")
            # capstones
            cap = {"FOR": 4, "CON": 4, "max": 25} if cls == "Barbare" and l == 20 else {"DEX": 4, "SAG": 4, "max": 25} if cls == "Moine" and l == 20 else None
            if r["carac"] != cap:
                fail(key, f"capacité ultime niveau {l} : {r['carac']} au lieu de {cap}")
            # resources the class table does not carry
            res = dict(r["ressources"])
            want_res = {}
            if cls == "Paladin":
                want_res["imposition des mains"] = str(5 * l)
            if cls in ("Paladin", "Rôdeur", "Roublard"):
                want_res["bottes d'arme"] = "2"
            if cls == "Barde":
                want_res["inspirations bardiques"] = str(max(1, MOD["CHA"]))
            for name, how in BK["ressources"].get(s, {}).items():          # by level, or an ability modifier (at least 1)
                want_res[name] = str(max(1, MOD[how])) if isinstance(how, str) else lvl_up(how, l)
            if res != want_res:
                fail(key, f"ressources niveau {l} : {res} au lieu de {want_res}")
            # subclasses that cast
            if s in BK["incantation"]:
                k = r["incantation"] or {}
                want_slots = {str(i + 1): v for i, v in enumerate(upto(THIRD, l))}
                want_pre = upto({3: 3, 4: 4, 7: 5, 8: 6, 10: 7, 11: 8, 13: 9, 14: 10, 16: 11, 19: 12, 20: 13}, l)
                want_can = BK["incantation"][s] + (1 if l >= 10 else 0)
                if (k.get("emplacements"), k.get("prepares"), k.get("sorts_mineurs"), k.get("carac")) != (want_slots, want_pre, want_can, "INT"):
                    fail(key, f"incantation niveau {l} : {k}")
            elif r["incantation"]:
                fail(key, f"incantation inattendue niveau {l}")
            if r["listes"] != (["Clerc", "Druide", "Magicien"] if cls == "Barde" and l >= 10 else []):
                fail(key, f"listes de sorts niveau {l} : {r['listes']}")
            # Martial Arts
            md = upto({1: "1d6", 5: "1d8", 11: "1d10", 17: "1d12"}, l) if cls == "Moine" else None
            if r["arts_martiaux"] != md:
                fail(key, f"arts martiaux niveau {l} : {r['arts_martiaux']} au lieu de {md}")
            a = max(MOD["FOR"], MOD["DEX"]) if md else MOD["FOR"]
            if r["mains_nues"]["degats"] != f"{md or '1'}+{a} contondant" or r["mains_nues"]["bonus"] != a + prof(l):
                fail(key, f"frappe à mains nues niveau {l} : {r['mains_nues']}")
            staff = md if md and int(md[2:]) > 6 else "1d6"
            if r["baton"]["degats"] != f"{staff}+{a} contondant":
                fail(key, f"bâton niveau {l} : {r['baton']}")
            # damage riders
            sneak = f"{(l + 1) // 2}d6" if cls == "Roublard" else None
            rap = {n: d for n, d, auto in r["riders"]["rapiere"]}
            hache = {n: d for n, d, auto in r["riders"]["hache"]}
            if rap.get("Attaque sournoise") != sneak or "Attaque sournoise" in hache:
                fail(key, f"attaque sournoise niveau {l} : {rap.get('Attaque sournoise')} (hache : {hache.get('Attaque sournoise')})")
            rs = [x for x in r["riders"]["hache"] if x[0] == "Frappes radiantes"]
            if (rs and (rs[0][1], rs[0][2]) != ("1d8", True)) or bool(rs) != (cls == "Paladin" and l >= 11):
                fail(key, f"frappes radiantes niveau {l} : {rs}")
            div = hache.get("Frappes bénies")
            if div != (("2d8" if l >= 14 else "1d8") if cls == "Clerc" and l >= 7 else None):
                fail(key, f"frappe divine niveau {l} : {div}")
            prim = hache.get("Furie élémentaire")
            if prim != (("2d8" if l >= 15 else "1d8") if cls == "Druide" and l >= 7 else None):
                fail(key, f"frappe primitive niveau {l} : {prim}")
            brutal = {n: d for n, d, auto in r["riders"]["hache_rage"]}.get("Frappe brutale")
            if brutal != (("2d10" if l >= 17 else "1d10") if cls == "Barbare" and l >= 9 else None) or ("Frappe brutale" in hache):
                fail(key, f"frappe brutale niveau {l} : {brutal}")
            frenzy = {n: d for n, d, auto in r["riders"]["hache_rage"]}.get("Frénésie")
            if frenzy != ((f"{4 if l >= 16 else 3 if l >= 9 else 2}d6") if s == "Voie du Berserker" else None):
                fail(key, f"frénésie niveau {l} : {frenzy}")
            if s == "Chasseur" and hache.get("Proie du chasseur") != "1d8":
                fail(key, f"tueur de colosses niveau {l}")
            # weapon attacks the server allows on the turn, from the sheet the level-up writes
            n = Table.attacks_allowed(Fake(sheet_text(cls, s, l, data)), "X")
            if n != expected_attacks(cls, s, l):
                fail(key, f"attaques permises niveau {l} : {n} au lieu de {expected_attacks(cls, s, l)}")
            crit_srv = Table.feature_numbers(sheet_text(cls, s, l, data))["critique"]
            if crit_srv != crit:
                fail(key, f"critique côté serveur niveau {l} : {crit_srv}")
            # what the level-up asks at this level
            got = sorted((x["type"], x["nombre"]) for x in r["choix"])
            want = []
            if l > 1:
                if cls == "Barde" and l in (2, 9) or cls == "Roublard" and l == 6 or cls == "Rôdeur" and l == 9:
                    want.append(("expertise", 2))
                if cls == "Rôdeur" and l == 2 or cls == "Magicien" and l == 2:
                    want.append(("expertise", 1))
                if cls == "Magicien" and l in (18, 20):
                    want.append(("texte", 1))
                if cls == "Ensorceleur" and l in (2, 10, 17):
                    want.append(("option", 2))
                if cls == "Occultiste":
                    inv = {2: 2, 5: 2, 7: 1, 9: 1, 12: 1, 15: 1, 18: 1}.get(l)
                    if inv:
                        want.append(("option", inv))
                    if l in (11, 13, 15, 17):
                        want.append(("sort", 1))
                if cls == "Barbare" and l == 3:
                    want.append(("competence", 1))
                if (cls == "Barbare" and l in (4, 10)) or (cls == "Guerrier" and l in (4, 10, 16)):
                    want.append(("botte", 1))
                if cls in ("Clerc", "Druide") and l == 7:
                    want.append(("un_parmi", 1))
                sub_want = {("Collège du Savoir", 3): [("competence", 3)], ("Collège du Savoir", 6): [("texte", 1)],
                            ("Chasseur", 3): [("un_parmi", 1)], ("Chasseur", 7): [("un_parmi", 1)], ("Sorcellerie draconique", 6): [("un_parmi", 1)]}
                want += sub_want.get((s, l), []) + [tuple(x) for x in BK["choix"].get(f"{s}|{l}", [])]
            if got != sorted(want):
                fail(key, f"choix niveau {l} : {got} au lieu de {sorted(want)}")
            if r["choix"] and any(x["type"] == "option" and x["groupe"] not in ("Métamagie", "Manifestation occulte") for x in r["choix"]):
                fail(key, f"groupe d'options inconnu niveau {l}")
        # the class line names a feature at every level where the class table has one
        rows_ = data["class_levels"]["classes"][cls]
        if any(sorted(x for x in r["capacites"] if x in rows_[str(r["niveau"])]["capacites"]) != sorted(rows_[str(r["niveau"])]["capacites"]) for r in rows):
            fail(key, "capacités de classe manquantes")
        if sub:
            want_lv = sorted(int(k) for k in subs_data[sub]["niveaux"])
            got_lv = sorted({r["niveau"] for r in rows if any(n in [f for f, _ in subs_data[sub]["niveaux"].get(str(r["niveau"]), [])] for n in r["capacites"])})
            if got_lv != want_lv:
                fail(key, f"niveaux des capacités de sous-classe : {got_lv} au lieu de {want_lv}")
    total = len(out["classes"])
    for key in out["classes"]:
        if key in bad:
            print(f"   {key}: " + " | ".join(bad[key][:4]) + (f" (+{len(bad[key]) - 4})" if len(bad[key]) > 4 else ""), flush=True)
    check(f"{tag}: {total} class and class/subclass paths levelled 1 to 20, every number as the rules give it", not bad, f"{len(bad)} paths wrong")


node = shutil.which("node")
if not node:
    print("SKIP: node is not installed (web/levels.js runs in node for this test)")
    sys.exit(0)
if BK.get("sauvegardes") and any(v.get("livre") for v in json.loads((WEB / "subclass_levels.json").read_text(encoding="utf-8"))["sous_classes"].values()):
    check_mode(False)
else:
    print("books mode skipped: this copy holds the free rules only")
check_mode(True)
print(f"RESULT: {'PASS' if all(results.values()) else 'FAIL'} {sum(results.values())}/{len(results)}")
sys.exit(0 if all(results.values()) else 1)
