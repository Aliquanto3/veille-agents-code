"""T15 : tire 10 liens de la carte (graine fixe) pour la vérification à la main par Anaël.

5 liens HTTP (appel -> route), 4 liens d'import entre fichiers de src/ et le seul lien de données déclaré.
Aucun verdict de l'orchestrateur : le fichier de notation donne seulement ce que dit la carte et où regarder.
Usage : uv run python tests-pratiques/T15-floorplan/scripts/tirer_liens.py <chemin de graph.json>
"""
import json
import random
import re
import sys
from pathlib import Path

G = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
racine = Path(sys.argv[1]).parent.parent
rnd = random.Random(15)
L = G["links"]
http = [l for l in L if l["k"] == "http"]
imp = [l for l in L if l["k"] == "import" and l["a"].startswith("f:src/") and l["b"].startswith("f:src/")]
data = [l for l in L if l["k"] == "data"]
choix = rnd.sample(http, 5) + rnd.sample(imp, 4) + data[:1]
noms = {f"f:{f['p']}": f for f in G["files"]} | {f"n:{n['id']}": n for n in G["nodes"]}


def ligne_import(chemin: str, cible: str) -> int | None:
    mod = cible.removeprefix("src/").removesuffix(".py").removesuffix("/__init__").replace("/", ".")
    feuille = mod.rsplit(".", 1)[-1]
    try:
        lignes = (racine / chemin).read_text(encoding="utf-8").splitlines()
    except OSError:
        return None
    for i, t in enumerate(lignes, 1):
        if re.match(r"\s*(from|import)\s", t) and (mod in t or re.search(rf"\b{feuille}\b", t)):
            return i
    return None


sortie = []
for i, l in enumerate(choix, 1):
    a, b = l["a"].removeprefix("f:"), l["b"].removeprefix("f:")
    if l["k"] == "http":
        # calls = [[index de la route dans G["routes"], ligne de l'appel]] (build.mjs, l. 169)
        appels = "; ".join(
            f"appel `{a}:{c[1]}` → route {G['routes'][c[0]]['m']} {G['routes'][c[0]]['p']} "
            f"`{G['routes'][c[0]]['f']}:{G['routes'][c[0]]['l']}`" for c in l.get("calls", []))
        dit = f"`{a}` appelle {', '.join('`' + x + '`' for x in l['labels'])} servie par `{b}`" + (
            " (lien déduit)" if l.get("inferred") else "")
        ou = appels or f"`{a}` (cherche les labels ci-dessus)"
    elif l["k"] == "import":
        n = ligne_import(a, b)
        dit = f"`{a}` importe `{b}` ({', '.join('`' + x + '`' for x in l.get('names', [])[:6]) or 'module'})"
        ou = f"`{a}:{n}`" if n else f"`{a}` (en-tête)"
    else:
        na, nb = noms.get(l["a"], {}), noms.get(l["b"], {})
        dit = (f"le module « {na.get('label', a)} » ({', '.join(na.get('paths', []))}) "
               f"{'/'.join(l.get('labels', []))} « {nb.get('label', b)} » : {l.get('desc', '')}")
        ou = f"code de {', '.join(na.get('paths', []))}"
    sortie.append({"n": i, "type": l["k"], "carte": dit, "ou_verifier": ou, "lien": l})
print(json.dumps(sortie, ensure_ascii=False, indent=1))
