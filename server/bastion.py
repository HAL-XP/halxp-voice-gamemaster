"""Bastions (Dungeon Master's Guide 2024, chapter 8): a character's home from level 5, its facilities, its orders and its events.

The rules in our own words are data/bastion.json. A character's bastion lives on their sheet, under "bastion":
  {"nom", "lieu": a place of the world map (or free text),
   "basiques": [{"type": id, "espace": "exigu|spacieux|vaste"}],          two free ones, one Cramped and one Roomy
   "installations": [special facility ids],                               2 at level 5, 4 at 9, 5 at 13, 6 at 17
   "ordres": {facility id: option id},                                    what the player wants done on the next bastion turn
   "etat": {...}}                                                         the table's own (defenders, works, storage, journal): never written by a screen

Time is counted in days of the game (the campaign's "jour"): a day of travel on the world map, or days the GM says pass. Every 7 days
is a bastion turn. A character at their bastion (the party stands at its place on the world map, or the GM calls the turn with them home)
has the orders written on their sheet carried out; one away has the Maintain order, and the table rolls the Bastion Events for it.
The dice of the events are thrown here; what needs a choice (a bribe, an opportunity, help asked by a neighbour) goes to the GM, who
settles it with a [BASTION] line."""
from __future__ import annotations

import json
import random
import re
import unicodedata
from pathlib import Path

TURN = 7
KEEP_JOURNAL = 12


def fold(text) -> str:
    text = unicodedata.normalize("NFD", str(text or "")).encode("ascii", "ignore").decode().lower()
    return " ".join(text.replace("-", " ").replace("_", " ").replace("'", " ").split())


class Rules:
    def __init__(self, path: Path):
        self.path = path
        self.data: dict = {}
        try:
            self.data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            pass
        self.facilities = {f["id"]: f for f in self.data.get("installations", [])}
        self.turn = int(self.data.get("tour_jours") or TURN)

    def __bool__(self):
        return bool(self.facilities)

    def allowed(self, level) -> int:
        """How many special facilities a character of this level has."""
        try:
            level = int(level or 0)
        except (TypeError, ValueError):
            return 0
        return max([n for lv, n in self.data.get("niveaux", {}).items() if level >= int(lv)] or [0])

    def facility(self, ref) -> dict | None:
        if ref in self.facilities:
            return self.facilities[ref]
        want = fold(ref)
        return next((f for f in self.facilities.values() if want in (fold(f["id"]), fold(f.get("fr")), fold(f.get("en")))), None)

    def option(self, fac: dict, ref) -> dict | None:
        want = fold(ref)
        return next((o for o in fac.get("options") or [] if want in (fold(o.get("id")), fold(o.get("fr")), fold(o.get("en")))), None)

    def event(self, roll: int) -> dict | None:
        return next((e for e in self.data.get("evenements", []) if e["de"] <= roll <= e["a"]), None)


# ---- who may have what ------------------------------------------------------------------------------------------------------------
ARCANE = {"ensorceleur", "occultiste", "magicien", "artificier"}
ARCANE_SUB = {"chevalier occulte", "escroc arcanique"}          # Eldritch Knight, Arcane Trickster: Wizard spells, an Arcane Focus
DIVINE = {"clerc", "druide", "paladin", "rodeur"}
EXPERT = {"barde", "roublard", "rodeur"}                          # Expertise from their class (PHB 2024: Bard 2, Rogue 1, Ranger's Deft Explorer)
STYLE = {"guerrier", "paladin", "rodeur", "barbare", "moine"}    # Fighting Style, or Unarmored Defense (Barbarian, Monk)


def qualifies(sheet: dict, fac: dict) -> bool:
    try:
        level = int(sheet.get("niveau") or 1)
    except (TypeError, ValueError):
        level = 1
    if level < int(fac.get("niveau") or 5):
        return False
    cls, sub = fold(sheet.get("classe")), fold(sheet.get("sous_classe"))
    need = fac.get("prerequis_code")
    if need == "focaliseur_arcanique":
        return cls in ARCANE or sub in ARCANE_SUB
    if need == "focaliseur_divin":
        return cls in DIVINE
    if need == "focaliseur":
        return cls in ARCANE | DIVINE | {"barde"} or sub in ARCANE_SUB
    if need == "expertise":
        return cls in EXPERT or bool(sheet.get("expertises"))
    if need == "style_combat":
        return cls in STYLE or bool(sheet.get("style_de_combat"))
    return True


def fresh_state() -> dict:
    return {"defenseurs": 0, "travaux": [], "stock": [], "fermees": {}, "journal": [], "tour": 0, "invite": None}


def clean(rules: Rules, sheet: dict, before: dict | None, free: bool = False) -> None:
    """A sheet saved by a screen: its bastion keeps the table's state, and only facilities the character may have."""
    b = sheet.get("bastion")
    old = (before or {}).get("bastion") if isinstance((before or {}).get("bastion"), dict) else None
    if not isinstance(b, dict):
        if old:
            sheet["bastion"] = old          # a screen that does not know bastions (an older page) never removes one
        return
    b["etat"] = (old or {}).get("etat") or b.get("etat") if free else ((old or {}).get("etat") or fresh_state())
    if not free:          # defensive walls are built with money and time: the GM's to add
        b["remparts"] = bool((old or {}).get("remparts"))
    b["nom"] = str(b.get("nom") or "")[:60]
    b["lieu"] = str(b.get("lieu") or "")[:60]
    kinds = {k["id"] for k in rules.data.get("basiques", {}).get("types", [])}
    b["basiques"] = [{"type": x.get("type"), "espace": x.get("espace") if x.get("espace") in rules.data.get("espaces", {}) else "exigu"}
                     for x in (b.get("basiques") or []) if isinstance(x, dict) and x.get("type") in kinds][:12]
    if not free:          # bought basic facilities cost money and time: past the two free ones, the GM adds them
        kept = (old or {}).get("basiques") or []
        if len(b["basiques"]) > max(2, len(kept)):
            b["basiques"] = b["basiques"][:max(2, len(kept))]
    seen, facs = set(), []
    for ref in b.get("installations") or []:
        f = rules.facility(ref)
        if f and (f["id"] not in seen or f.get("plusieurs")) and (free or qualifies(sheet, f)):
            seen.add(f["id"])
            facs.append(f["id"])
    b["installations"] = facs[:max(rules.allowed(sheet.get("niveau")), 0 if not free else len(facs))]
    orders = {}
    for fid, opt in (b.get("ordres") or {}).items():
        f = rules.facility(fid)
        if f and f["id"] in b["installations"] and (opt == "rien" or rules.option(f, opt)):
            orders[f["id"]] = opt
    b["ordres"] = orders


# ---- dice -----------------------------------------------------------------------------------------------------------------------
DICE_RE = re.compile(r"^\s*(\d*)d(\d+)\s*(?:[x×*]\s*(\d+))?\s*$", re.I)


def roll(expr, rng: random.Random) -> int:
    m = DICE_RE.match(str(expr or ""))
    if not m:
        try:
            return int(expr)
        except (TypeError, ValueError):
            return 0
    n, sides, mult = int(m.group(1) or 1), int(m.group(2)), int(m.group(3) or 1)
    return sum(rng.randint(1, sides) for _ in range(n)) * mult


# ---- a bastion turn -------------------------------------------------------------------------------------------------------------
def _log(b: dict, day: int, text: str) -> None:
    b["etat"]["journal"] = (b["etat"].get("journal") or [])[-(KEEP_JOURNAL - 1):] + [{"jour": day, "texte": text}]


def has_bastion(rules: Rules, sheet: dict) -> bool:
    return isinstance(sheet.get("bastion"), dict) and rules.allowed(sheet.get("niveau")) > 0


def turn(rules: Rules, sheet: dict, day: int, present: bool, rng: random.Random) -> list[str]:
    """One bastion turn for one character. Changes the sheet (its bastion, its purse); returns lines for the GM."""
    b = sheet["bastion"]
    st = b.setdefault("etat", fresh_state())
    for k, v in fresh_state().items():
        st.setdefault(k, v)
    st["tour"] = int(st.get("tour") or 0) + 1
    name, where = sheet.get("nom") or "?", b.get("nom") or "son bastion"
    out = []
    done = [w for w in st["travaux"] if w.get("fin", 0) <= day]          # works begun on earlier turns that are now finished
    st["travaux"] = [w for w in st["travaux"] if w.get("fin", 0) > day]
    for w in done:
        st["stock"].append(w["produit"])
        out.append(f"terminé : {w['produit']} ({w['installation_nom']}), rangé au bastion.")
    closed = {f for f, until in (st.get("fermees") or {}).items() if until >= st["tour"]}
    st["fermees"] = {f: until for f, until in (st.get("fermees") or {}).items() if until > st["tour"]}
    orders = {f: o for f, o in (b.get("ordres") or {}).items() if o and o != "rien"}
    if present and orders:
        for fid, oid in orders.items():
            fac = rules.facility(fid)
            opt = rules.option(fac, oid) if fac else None
            if not opt:
                continue
            label = f"{fac['fr']} : {opt.get('fr')}"
            if fid in closed:
                out.append(f"{label} : impossible, l'installation est fermée ce tour-ci.")
                continue
            if opt.get("ordre") in ("fabriquer", "recolter") and any(w["installation"] == fid for w in st["travaux"]):
                out.append(f"{label} : l'installation travaille encore à sa commande précédente.")
                continue
            if opt.get("niveau_min") and int(sheet.get("niveau") or 1) < int(opt["niveau_min"]):
                out.append(f"{label} : demande le niveau {opt['niveau_min']}.")
                continue
            cost = opt.get("po") if isinstance(opt.get("po"), (int, float)) else 0
            if opt.get("cout_des") and DICE_RE.match(str(opt["cout_des"])):
                cost += roll(opt["cout_des"], rng)
            if opt.get("cout_formule") == "armurerie":          # 100 GP and 100 more per defender, halved with a Smithy
                cost = (100 + 100 * int(st["defenseurs"])) // (2 if "forge" in (b.get("installations") or []) else 1)
            if cost and (sheet.get("po") or 0) < cost:
                out.append(f"{label} : il faut {cost} po, la bourse n'en a que {sheet.get('po') or 0}. Rien n'est commencé.")
                continue
            if cost:
                sheet["po"] = int(sheet.get("po") or 0) - int(cost)
            line = f"{label}" + (f" ({cost} po payées)" if cost else "")
            if opt.get("defenseurs"):
                st["defenseurs"] = int(st["defenseurs"]) + int(opt["defenseurs"])
                line += f" : {opt['defenseurs']} défenseur(s) de plus, {st['defenseurs']} en tout"
            if opt.get("arme"):
                st["arme"] = True
                line += " : l'armurerie est garnie (d8 au lieu de d6 pour les pertes de défenseurs, jusqu'au prochain événement qui les fait lancer)"
            if opt.get("gain") or opt.get("gain_table"):
                d100 = rng.randint(1, 100) if opt.get("gain_table") else None
                expr = next((e for lo, hi, e in opt["gain_table"] if lo <= d100 <= hi), "0") if d100 else opt["gain"]
                got = roll(expr, rng)
                sheet["po"] = int(sheet.get("po") or 0) + got
                line += f" : {got} po gagnées" + (f" ({d100} au d100, {expr})" if d100 else "")
            product = opt.get("produit_fr")
            days = opt.get("jours") if isinstance(opt.get("jours"), (int, float)) else None
            if product and days is None:          # its time and price follow the crafting rules: the GM sets them
                line += f" : commande passée ({product}). Durée et prix selon les règles de fabrication" + (f" ({opt['prix_fr']})" if opt.get("prix_fr") else "") +                         f" : fixe-les avec le joueur, puis range l'objet fini avec `stock`"
                product = None
            elif opt.get("prix_fr") and not cost:
                line += f" (prix : {opt['prix_fr']}, à retirer avec `po`)"
            if product and days > rules.turn:
                st["travaux"].append({"installation": fid, "installation_nom": fac["fr"], "option": opt.get("id"), "produit": product, "fin": day + int(days) - rules.turn})
                line += f" : commencé, prêt dans {int(days)} jours ({product})"
            elif product:
                st["stock"].append(product)
                line += f" : {product}, rangé au bastion"
            effect = opt.get("effet_fr")
            if effect and not (opt.get("defenseurs") or opt.get("gain") or opt.get("gain_table") or opt.get("arme") or product):
                line += f". Effet : {effect}"
            out.append(line + ".")
        b["ordres"] = {}          # orders are for one turn
        _log(b, day, "Ordres : " + " ".join(out) if out else "Tour sans effet.")
        return [f"(bastion de {name}, « {where} », jour {day} : ordres exécutés. " + " ".join(out)
                + " Raconte-le en une ou deux phrases quand le joueur regarde son bastion, pas avant.)"]
    # away, or nothing asked: the Maintain order, and an event
    b["ordres"] = {}
    out += event(rules, sheet, day, rng)
    _log(b, day, " ".join(out))
    return [f"(bastion de {name}, « {where} », jour {day} : ordre Entretenir. " + " ".join(out) + ")"]


def _pick(table: list | None, n: int) -> dict | None:
    return next((r for r in table or [] if r.get("de", 0) <= n <= r.get("a", 0)), None)


def event(rules: Rules, sheet: dict, day: int, rng: random.Random, again: bool = False) -> list[str]:
    b = sheet["bastion"]
    st = b["etat"]
    n = rng.randint(1, 100)
    ev = rules.event(n)
    if not ev:
        return []
    kind = fold(ev.get("en"))
    if again and "opportunity" in kind:          # rolled again after an opportunity: never the same one twice
        return event(rules, sheet, day, rng, again=True)
    head = f"Événement ({n} au d100) : {ev['fr']}."
    facs = b.get("installations") or []

    def gold(expr) -> int:
        got = roll(expr, rng)
        sheet["po"] = int(sheet.get("po") or 0) + got
        return got
    if "all is well" in kind:
        d = rng.randint(1, 8)
        row = _pick(ev.get("table"), d)
        return [head + (f" Détail ({d} au d8) : {row['fr']}" if row else "")]
    if "attack" in kind:
        if st.get("invite") == "monstre":
            st["invite"] = None
            return [head + " Le monstre ami hébergé au bastion le défend : aucun défenseur perdu, puis il s'en va."]
        dice, sides = 6 - (2 if b.get("remparts") else 0), 8 if st.get("arme") else 6
        ones = sum(1 for _ in range(dice) if rng.randint(1, sides) == 1)
        st["arme"] = False          # the armory's equipment is spent by the event
        if st["defenseurs"] > 0:
            lost = min(ones, st["defenseurs"])
            st["defenseurs"] -= lost
            return [head + f" Les assaillants sont repoussés. {dice}d{sides}, {ones} « 1 » : {lost} défenseur(s) tué(s), il en reste {st['defenseurs']}."]
        if facs:
            hit = rng.choice(facs)
            st["fermees"][hit] = st["tour"] + 1
            return [head + f" Aucun défenseur : les assaillants endommagent {rules.facilities[hit]['fr']}, fermée au prochain tour (réparée ensuite sans frais)."]
        return [head + " Aucun défenseur et aucune installation à abîmer : ils pillent un peu et repartent."]
    if "criminal" in kind:
        bribe = roll("1d6x100", rng)
        return [head + f" La justice vient arrêter un employé au passé criminel. Demande au joueur s'il paie un pot-de-vin de {bribe} po pour le garder "
                f"(`[BASTION] {{\"qui\": \"{sheet.get('nom')}\", \"po\": -{bribe}}}`) ; sinon il est emmené et remplacé au tour suivant "
                f"(si l'installation n'avait que lui, `[BASTION] {{\"qui\": \"{sheet.get('nom')}\", \"ferme\": \"nom de l'installation\"}}`)."]
    if "opportunity" in kind:
        return [head + f" Le bastion peut accueillir une fête, financer un savant ou apaiser un noble : demande au joueur s'il paie 500 po. "
                f"S'il accepte : `[BASTION] {{\"qui\": \"{sheet.get('nom')}\", \"po\": -500, \"evenement\": true}}` (la renommée attire un autre événement)."]
    if "visitors" in kind:
        g = gold("1d6x100")
        what = rules.facilities[rng.choice(facs)]["fr"] if facs else "le bastion"
        return [head + f" Des visiteurs payent pour se servir de {what} : {g} po ajoutées à la bourse."]
    if "guest" in kind:
        d = rng.randint(1, 4)
        row = _pick(ev.get("table"), d)
        extra = ""
        if d == 2:
            extra = f" Cadeau en partant : {gold('1d6x100')} po ajoutées à la bourse."
        elif d == 3:
            st["defenseurs"] += 1
            extra = f" Un défenseur de plus ({st['defenseurs']} en tout)."
        elif d == 4:
            st["invite"] = "monstre"
            extra = " Il défendra le bastion à la prochaine attaque."
        elif d == 1:
            st["stock"].append("Lettre de recommandation")
            extra = " Une lettre de recommandation est rangée au bastion."
        return [head + f" Invité ({d} au d4) : {row['fr'] if row else ''}{extra}"]
    if "lost" in kind:
        if facs:
            hit = rng.choice(facs)
            st["fermees"][hit] = st["tour"] + 1
            return [head + f" Les employés de {rules.facilities[hit]['fr']} sont partis : fermée au prochain tour, remplacés ensuite."]
        return [head + " Personne à perdre : rien ne change."]
    if "magical" in kind:
        st["stock"].append("Potion ou parchemin peu commun (au choix du joueur)")
        return [head + " Les employés trouvent ou fabriquent une potion ou un parchemin peu commun, au choix du joueur : rangé au bastion. "
                f"Une fois choisi, nomme-le : `[BASTION] {{\"qui\": \"{sheet.get('nom')}\", \"stock\": [\"nom de l'objet\"], \"retire\": [\"Potion ou parchemin peu commun (au choix du joueur)\"]}}`."]
    if "refugees" in kind:
        many = roll("2d4", rng)
        g = gold("1d6x100")
        st["refugies"] = many
        return [head + f" {many} réfugiés demandent asile ; ils paient {g} po (ajoutées à la bourse) et restent jusqu'à ce qu'on leur trouve un foyer."]
    if "aid" in kind:
        return [head + f" Un dirigeant du coin demande de l'aide. Demande au joueur combien de défenseurs il envoie (il en a {st['defenseurs']}) ; "
                f"puis `[BASTION] {{\"qui\": \"{sheet.get('nom')}\", \"aide\": N}}` : la table lance les dés et te dit le résultat."]
    if "treasure" in kind:
        d = rng.randint(1, 100)
        row = _pick(ev.get("table"), d)
        what = row["fr"] if row else "un trésor"
        st["stock"].append(f"Trésor : {what}")
        return [head + f" Trésor ({d} au d100) : {what}. Rangé au bastion ; choisis l'objet précis et nomme-le avec `stock`/`retire`."]
    return [head + " " + (ev.get("texte_fr") or "")]


def gm(rules: Rules, sheet: dict, patch: dict, day: int, rng: random.Random) -> list[str]:
    """A [BASTION] line about one character: coins, defenders, storage, a closed facility, help sent, another event."""
    if not isinstance(sheet.get("bastion"), dict):
        return [f"{sheet.get('nom')} n'a pas de bastion."]
    b = sheet["bastion"]
    st = b.setdefault("etat", fresh_state())
    for k, v in fresh_state().items():
        st.setdefault(k, v)
    out = []
    if "remparts" in patch:
        b["remparts"] = bool(patch["remparts"])
    if isinstance(patch.get("po"), (int, float)):
        sheet["po"] = max(0, int(sheet.get("po") or 0) + int(patch["po"]))
    if isinstance(patch.get("defenseurs"), (int, float)):
        st["defenseurs"] = max(0, int(st["defenseurs"]) + int(patch["defenseurs"]))
    for item in patch.get("retire") or []:
        if item in st["stock"]:
            st["stock"].remove(item)
    st["stock"] += [str(x)[:80] for x in patch.get("stock") or []]
    if patch.get("ferme"):
        f = rules.facility(patch["ferme"])
        if f:
            st["fermees"][f["id"]] = int(st.get("tour") or 0) + 1
    if isinstance(patch.get("aide"), (int, float)) and patch["aide"] > 0:
        n = min(int(patch["aide"]), int(st["defenseurs"]))
        dice = [rng.randint(1, 8 if st.get("arme") else 6) for _ in range(n)]
        st["arme"] = False
        reward = roll("1d6x100", rng)
        if sum(dice) >= 10:
            sheet["po"] = int(sheet.get("po") or 0) + reward
            out.append(f"aide envoyée ({n} défenseurs, {sum(dice)} aux dés) : problème réglé, {reward} po de récompense ajoutées.")
        else:
            reward //= 2
            st["defenseurs"] = max(0, st["defenseurs"] - 1)
            sheet["po"] = int(sheet.get("po") or 0) + reward
            out.append(f"aide envoyée ({n} défenseurs, {sum(dice)} aux dés, moins de 10) : problème réglé quand même, {reward} po, un défenseur tué ({st['defenseurs']} restants).")
    if patch.get("evenement"):
        out += event(rules, sheet, day, rng, again=True)
    if patch.get("note"):
        _log(b, day, str(patch["note"])[:300])
    if out:
        _log(b, day, " ".join(out))
    return out


def summary(rules: Rules, sheet: dict) -> str:
    """One paragraph per bastion for the GM's prompt."""
    b = sheet.get("bastion") or {}
    st = b.get("etat") or {}
    facs = ", ".join(rules.facilities[f]["fr"] for f in b.get("installations") or [] if f in rules.facilities) or "aucune choisie"
    parts = [f"- {sheet.get('nom')} : « {b.get('nom') or 'bastion sans nom'} »" + (f" à {b['lieu']}" if b.get("lieu") else "") + f". Installations : {facs}."
             f" Défenseurs : {st.get('defenseurs', 0)}."]
    if st.get("travaux"):
        parts.append(" En cours : " + ", ".join(f"{w['produit']} (fini le jour {w['fin']})" for w in st["travaux"]) + ".")
    if st.get("stock"):
        parts.append(" Rangé au bastion, à récupérer sur place : " + ", ".join(st["stock"]) + ".")
    if b.get("ordres"):
        parts.append(" Ordres pour le prochain tour : " + ", ".join(
            f"{rules.facilities[f]['fr']} → {(rules.option(rules.facilities[f], o) or {}).get('fr', o)}" for f, o in b["ordres"].items() if f in rules.facilities) + ".")
    return "".join(parts)


def plan_line(sheet: dict, maps_dir: Path | None) -> str:
    """The bastion's plan, when it has been painted: a place the GM can put on the screens."""
    plan = ((sheet.get("bastion") or {}).get("etat") or {}).get("plan") or {}
    path = maps_dir / f"{plan.get('carte')}.json" if maps_dir and plan.get("carte") else None
    if not path or not path.exists():
        return ""
    m = json.loads(path.read_text(encoding="utf-8"))
    zones = "; ".join(f"{n} [{c[0]},{c[1]}]" for n, c in m.get("zones", {}).items())
    return (f"  Plan du bastion : `[CARTE] {{\"lieu\": \"{plan['carte']}\"}}` ({m['cols']} colonnes sur {m['rows']} lignes). {m.get('description', '')} "
            f"Zones : {zones}. Entrée : {m.get('arrivee')}.")


def prompt_section(rules: Rules, sheets: list[dict], day: int, maps_dir: Path | None = None) -> str:
    owners = [s for s in sheets if has_bastion(rules, s)]
    if not rules or not owners:
        return ""
    next_turn = (day // rules.turn + 1) * rules.turn
    lines = ["# BASTIONS (Guide du maître 2024, chapitre 8)", "",
             f"Les personnages de niveau 5 ou plus ont un bastion : leur maison, avec des installations spéciales et leurs employés. Jour de la campagne : {day}. "
             f"Un tour de bastion tous les {rules.turn} jours ; le prochain au jour {next_turn}. La table compte les jours et joue les tours toute seule :",
             "- un personnage qui est à son bastion (le groupe est à ce lieu sur la carte du monde) voit exécuter les ordres écrits sur sa fiche ;",
             "- un personnage absent laisse l'ordre Entretenir : la table tire l'événement du bastion (dés compris) et te le dit entre parenthèses.",
             "Tu racontes ce qui en sort quand c'est le moment (un messager, une lettre, le retour au bastion), en deux phrases, et tu fais parler les employés.",
             "Ce qui demande un choix du joueur (pot-de-vin, opportunité, aide demandée) : pose la question, puis règle-le avec une ligne `[BASTION]`.", "",
             "Lignes de bastion :",
             '- `[BASTION] {"jours": 7}` : du temps passe sans voyage (repos en ville, semaines entre deux aventures). Les tours de bastion tombent tout seuls. '
             "Les journées de voyage sur la carte du monde comptent déjà : ne les ajoute pas.",
             '- `[BASTION] {"tour": true}` : le groupe passe à son bastion assez longtemps pour un tour (les ordres des présents sont exécutés).',
             '- `[BASTION] {"qui": "Nom", "po": -300, "defenseurs": 1, "stock": ["objet"], "retire": ["objet"], "ferme": "installation", "aide": 3, "evenement": true, "note": "..."}` : '
             "ce que tu règles pour un personnage (n'écris que les clés utiles). Un objet rangé au bastion se récupère sur place : donne-le alors avec `butin` et retire-le d'ici.",
             "Les ordres se choisissent sur la fiche (onglet Bastion) ; si un joueur te les dit à voix haute, dis-lui de les cocher sur sa fiche.", "",
             "Bastions du groupe :"]
    for s in owners:
        lines.append(summary(rules, s))
        plan = plan_line(s, maps_dir)
        if plan:
            lines.append(plan)
    return "\n".join(lines)
