"""Construit les consignes des 4 bras de T25 depuis des sources épinglées, sans exécuter de code tiers.

`uv run --no-project python -I construire_consignes.py CLONES` (CLONES : dossier des clones du scratchpad).
A : corps de `agents/dev-story.md` du kit au tag v0.38.0 (sans l'en-tête YAML).
P : A + en-tête de licence + « PONYTAIL MODE ACTIVE — level: full » + corps du SKILL.md, ligne `full` seule du
    tableau des niveaux (reproduction de `filterSkillBodyForMode` de `hooks/ponytail-instructions.js`).
C : A + en-tête + « CHISLE ACTIVE » + corps du SKILL.md (sections prose et code actives, réglage par défaut).
B : A + en-tête + `injected-instruction.md` de benjamin-plus, tel quel.
Les blobs sont lus par `git cat-file` (fins de ligne LF du dépôt, pas la copie de travail CRLF).
"""

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
KIT = Path(r"C:\Users\Utilisateur\Documents\GitHub\agent-cost-kit")
KIT_TAG = "v0.38.0"
SOURCES = {
    "p": ("ponytail", "DietrichGebert/ponytail", "4b36f09c2754e7663f93afe1ee8b79b684e59356", "skills/ponytail/SKILL.md",
          "Copyright (c) 2026 DietrichGebert"),
    "c": ("Chisle", "JayPokale/Chisle", "bda2483c27e66f84e16b7b1ece9cfaf74c839753", "skills/chisle/SKILL.md",
          "Copyright (c) 2026 Jay Pokale"),
    "b": ("benjamin-plus-skill", "JetBrains/benjamin-plus-skill", "0f7b2df6887d18afb73e60b3a696e765e86eea5b",
          "injected-instruction.md", "Copyright (c) 2026 benjamin-plus contributors"),
}  # fmt: skip
MODES = {"lite", "full", "ultra"}


def blob(depot: Path, rev: str, chemin: str) -> str:
    r = subprocess.run(["git", "-C", str(depot), "cat-file", "blob", f"{rev}:{chemin}"], capture_output=True, check=True)
    return r.stdout.decode("utf-8")


def sans_entete(texte: str) -> str:
    return re.sub(r"^---[\s\S]*?---\s*", "", texte, count=1)


def ponytail_full(texte: str) -> str:
    garde = []
    for ligne in sans_entete(texte).split("\n"):
        m = re.match(r"^\|\s*\*\*(.+?)\*\*\s*\|", ligne) or re.match(r'^-\s*([^:]+):\s*"', ligne)
        if m and m.group(1).strip().lower() in MODES and m.group(1).strip().lower() != "full":
            continue
        garde.append(ligne)
    return "\n".join(garde)


def sha(t: str) -> str:
    return hashlib.sha256(t.encode("utf-8")).hexdigest()


def main() -> int:
    clones = Path(sys.argv[1])
    a = sans_entete(blob(KIT, KIT_TAG, "agents/dev-story.md")).strip() + "\n"
    kit_commit = subprocess.run(["git", "-C", str(KIT), "rev-parse", f"{KIT_TAG}^{{commit}}"], capture_output=True,
                                text=True, check=True).stdout.strip()  # fmt: skip
    consignes = {"a": a}
    meta = {"a": {"source": f"agent-cost-kit {KIT_TAG}", "commit": kit_commit, "sha256": sha(a), "octets": len(a.encode())}}
    for bras, (dossier, depot, commit, chemin, droit) in SOURCES.items():
        brut = blob(clones / dossier, commit, chemin)
        if bras == "p":
            ajout = "PONYTAIL MODE ACTIVE — level: full\n\n" + ponytail_full(brut)
        elif bras == "c":
            ajout = "CHISLE ACTIVE\n\n" + sans_entete(brut)
        else:
            ajout = brut
        entete = (f"<!-- Texte ajouté pour le banc T25 : {depot}, commit {commit[:7]}, fichier {chemin}, licence MIT, "
                  f"{droit}. Copié tel quel, en anglais. -->")  # fmt: skip
        ajout = ajout.strip() + "\n"
        consignes[bras] = a + "\n" + entete + "\n\n" + ajout
        meta[bras] = {"source": depot, "commit": commit, "fichier": chemin, "sha256_source_lf": sha(brut),
                      "sha256_ajout": sha(ajout), "octets_ajout": len(ajout.encode()),
                      "sha256": sha(consignes[bras]), "octets": len(consignes[bras].encode())}  # fmt: skip
    for bras, texte in consignes.items():
        (ICI / f"dev_story_{bras}.md").write_text(texte, encoding="utf-8", newline="\n")
    (ICI / "consignes.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(meta, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
