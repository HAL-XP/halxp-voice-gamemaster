"""Unit check of the streaming line and sentence splitter."""
import sys
sys.path.insert(0, ".")
from server import brain as B

text = ('[AMBIANCE:taverne]\n[MJ] La porte grince. Une odeur de sel vous saisit ! Que faites-vous ?\n'
        '[PNJ:Ysolde] Entrez, mon cœur. Il fait froid.\n[ETAT] {"scene": "La taverne. Le soir"}')
buf, out = "", []
for ch in [text[i:i + 7] for i in range(0, len(text), 7)]:
    buf += ch
    while True:
        if "\n" in buf:
            line, buf = buf.split("\n", 1)
            p = B.parse_line(line); p and out.append(p); continue
        m = B.SPOKEN_RE.match(buf)
        cut = B.SENTENCE_END.search(buf, m.end()) if m else None
        if not cut:
            break
        sent, buf = buf[:cut.end()].strip(), m.group(0) + " " + buf[cut.end():]
        p = B.parse_line(sent); p and out.append(p)
p = B.parse_line(buf); p and out.append(p)
for o in out:
    print(o)
says = [(o["speaker"], o["text"]) for o in out if o["kind"] == "say"]
assert says == [("MJ", "La porte grince."), ("MJ", "Une odeur de sel vous saisit !"), ("MJ", "Que faites-vous ?"),
                ("Ysolde", "Entrez, mon cœur."), ("Ysolde", "Il fait froid.")], says
assert out[0] == {"kind": "ambience", "id": "taverne"} and out[-1] == {"kind": "state", "patch": {"scene": "La taverne. Le soir"}}
print("PASS")
