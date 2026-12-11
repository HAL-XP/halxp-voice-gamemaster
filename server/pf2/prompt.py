"""The GM prompt for Pathfinder: the D&D prompt (prompts/gm_system.md) with prompts/gm_system_pf2.md laid over it. A section of the
overlay replaces the base's section of the same title (# RÔLE, # DÉS, # COMBAT); a new one is added before # SECRET; « # RETIRER »
lists the starts of the base's lines to drop (the D&D-only ones). What both games share (style, map, audio, table) stays written once."""
import re


def _sections(text: str) -> list[tuple[str, str]]:
    out, title, buf = [], "", []
    for line in text.splitlines():
        if line.startswith("# "):
            out.append((title, "\n".join(buf)))
            title, buf = line[2:].strip(), [line]
        else:
            buf.append(line)
    out.append((title, "\n".join(buf)))
    return [(t, b) for t, b in out if b.strip()]


def merge(base: str, overlay: str) -> str:
    over = dict(_sections(overlay))
    drop = [re.sub(r"^\s*-\s*", "", l).strip() for l in over.pop("RETIRER", "").splitlines()[1:] if l.strip()]
    out, used = [], set()
    for title, body in _sections(base):
        if title in over:
            body, _ = over[title], used.add(title)
        if title == "SECRET":
            out += [b for t, b in _sections(overlay) if t in over and t not in used and t not in ("RETIRER",)]
            used |= {t for t in over}
        lines = [l for l in body.splitlines() if not any(l.strip().lstrip("- ").startswith(d) for d in drop)]
        out.append("\n".join(lines))
    out += [b for t, b in _sections(overlay) if t in over and t not in used]
    return "\n\n".join(s.strip("\n") for s in out) + "\n"
