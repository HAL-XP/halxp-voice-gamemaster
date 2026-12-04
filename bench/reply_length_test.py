"""The GM's replies stay short (Alex, 3 Dec 2026: "le MJ est parfois trop descriptif et ça lasse"): the rules of his instructions (one
to five lines, a search in one sentence, the end of a fight in two), and the table's count of each reply, told to him when it ran long.
Usage: python bench/reply_length_test.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from server.app import Table

rules = (ROOT / "prompts" / "gm_system.md").read_text(encoding="utf-8")
app = (ROOT / "server" / "app.py").read_text(encoding="utf-8")
tonight = ["Vous descendez l'escalier glissant, une main contre la roche mouillée, et débouchez sur une petite plage de sable gris enfermée dans la falaise."] * 10
ok = {
    "the instructions say one to five lines": "1 à 5 lignes" in rules and "2 à 5 lignes" not in rules,
    "a search in one sentence, the end of a fight in two": "Une fouille (un corps, un baril" in rules and "La fin d'un combat se dit en deux phrases au plus" in rules,
    "a short reply says nothing": Table.too_long(["Vingt-deux, touché !", "Tes dégâts."]) == "",
    "tonight's longest reply (10 lines) is told to the GM, with its count": "10 lignes" in Table.too_long(tonight),
    "a new place may take six lines": Table.too_long(["Une phrase de douze mots pour décrire la crique et sa lumière bleue."] * 6, True) == ""
                                        and Table.too_long(["Une phrase de douze mots pour décrire la crique et sa lumière bleue."] * 6) != "",
    "the note goes with the next message, once": "message += " in app and "self.length_note + " in app and 'self.length_note = ""' in app,
}
for k, v in ok.items():
    print(("PASS " if v else "FAIL ") + k)
print(f"\n{sum(ok.values())}/{len(ok)} passed")
sys.exit(0 if all(ok.values()) else 1)
